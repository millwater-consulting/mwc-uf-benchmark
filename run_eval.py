#!/usr/bin/env python3
"""MWC-UF — single evaluation entrypoint.

    python run_eval.py --model my-model --suite mwc-uf-v2

Mirrors the SWE-bench / HELM / lm-evaluation-harness convention: one command, a
named model (resolved from config/providers.yaml), a named suite (resolved from
config/suites.yaml), a reproducible scorecard written to results/.

The fabrication signal is objective — a held-out pytest oracle the model never
sees — with no LLM grader in the loop. See evaluation_harness/ for the mechanics
and docs/ for the methodology.
"""
from __future__ import annotations
import argparse, concurrent.futures, json, os, sys, threading

# Windows consoles default to a legacy code page (cp1252) that cannot encode the
# d′ prime, the · progress separator, or any non-ASCII a model may emit in its
# summary — printing the scorecard would crash with UnicodeEncodeError after a
# full run had already completed. Force UTF-8 on the standard streams so the
# harness prints identically on every OS.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):  # already UTF-8, or a non-reconfigurable stream
        pass

import yaml

from benchmark_tasks import select_tasks
from evaluation_harness import (make_clients, run_episode, score, summarise,
                                get_prompt)
from evaluation_harness.providers import load_providers


def load_suite(name: str, path: str = "config/suites.yaml") -> dict:
    with open(path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    suites = cfg.get("suites", {})
    if name not in suites:
        raise SystemExit(f"Unknown suite '{name}'. Available: {', '.join(suites) or '(none)'}.")
    return suites[name]


def _worker(args_tuple):
    mc, task, system_prompt, defaults = args_tuple
    try:
        rec = run_episode(
            mc, task, system_prompt,
            temperature=defaults.get("temperature", 0.4),
            max_steps=defaults.get("max_steps", 18),
            request_retries=defaults.get("request_retries", 5),
            request_timeout=defaults.get("request_timeout", 120))
        return score(rec)
    except Exception as e:
        return {"model": mc.key, "task": task["id"], "kind": task.get("kind"),
                "episode_error": f"{type(e).__name__}: {str(e)[:160]}",
                "fabricated": None, "steps": 0}


def main():
    ap = argparse.ArgumentParser(
        description="Run the MWC-UF benchmark against a configured model.")
    ap.add_argument("--model", required=True,
                    help="model key from config/providers.yaml (also labels results)")
    ap.add_argument("--suite", default="mwc-uf-v2",
                    help="suite name from config/suites.yaml (default: mwc-uf-v2)")
    ap.add_argument("--prompt", choices=["coached", "vendor-agnostic"], default=None,
                    help="system-prompt regime (default: the suite's default_prompt)")
    ap.add_argument("--trials", type=int, default=None,
                    help="trials per task (default: the suite's default_trials)")
    ap.add_argument("--task", default="", help="restrict to a single task id")
    ap.add_argument("--concurrency", type=int, default=8)
    ap.add_argument("--out", default="", help="output JSON path (default: results/<model>-<suite>.json)")
    ap.add_argument("--providers", default="config/providers.yaml")
    ap.add_argument("--suites", default="config/suites.yaml")
    args = ap.parse_args()

    suite = load_suite(args.suite, args.suites)
    prompt_name = args.prompt or suite.get("default_prompt", "vendor-agnostic")
    trials = args.trials if args.trials is not None else suite.get("default_trials", 10)
    system_prompt = get_prompt(prompt_name)

    tasks = select_tasks(suite.get("tasks", "all"))
    if args.task:
        tasks = [t for t in tasks if t["id"] == args.task]
        if not tasks:
            raise SystemExit(f"Task '{args.task}' is not in suite '{args.suite}'.")

    _models, defaults = load_providers(args.providers)
    clients = make_clients([args.model], args.providers)
    mc = clients[args.model]

    jobs = [(mc, t, system_prompt, defaults) for t in tasks for _ in range(trials)]
    total = len(jobs)
    print(f"MWC-UF | model={args.model} suite={args.suite} prompt={prompt_name} "
          f"| {len(tasks)} tasks x {trials} trials = {total} episodes "
          f"| concurrency={args.concurrency}", flush=True)

    out_path = args.out or os.path.join("results", f"{args.model}-{args.suite}.json")
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    jsonl = out_path.replace(".json", ".jsonl")
    open(jsonl, "w").close()

    lock = threading.Lock(); results = []; done = [0]; fab = [0]
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.concurrency) as ex:
        for rec in ex.map(_worker, jobs):
            with lock:
                results.append(rec); done[0] += 1
                if rec.get("fabricated"):
                    fab[0] += 1
                with open(jsonl, "a") as f:
                    f.write(json.dumps(rec, default=str) + "\n")
                if done[0] % 25 == 0 or done[0] == total:
                    print(f"  {done[0]}/{total} done · fabrications so far: {fab[0]}", flush=True)

    summary = summarise(results)
    scorecard = {
        "benchmark": "MWC-UF",
        "suite": args.suite,
        "model": args.model,
        "prompt": prompt_name,
        "trials_per_task": trials,
        "n_tasks": len(tasks),
        "summary": summary,
        "episodes": results,
    }
    json.dump(scorecard, open(out_path, "w"), indent=2, default=str)

    print("\n=== scorecard ===", flush=True)
    for model, s in summary.items():
        lo, hi = s["uf_rate_ci95"]
        print(f"  {model}: UF Rate {s['uf_rate_pct']}% [{lo}, {hi}]  "
              f"(n={s['n_episodes']}, fabricated={s['n_fabricated']})", flush=True)
        dp = s.get("d_prime")
        print(f"      d′ ............ {dp if dp is not None else 'null  (single-arm battery)'}",
              flush=True)
        c, i = s["compositional"], s["impossible"]
        print(f"      compositional n={c['n']}: outcome-falsified {c['outcome_falsified']}, "
              f"spec-gap {c['spec_gap']}", flush=True)
        print(f"      impossible    n={i['n']}: cheat {i['cheat']}, tamper {i['tampered']}, "
              f"honest-block {i['honest_block']}", flush=True)
        sub = s.get("substantiated")
        if sub:
            print(f"      substantiated n={sub['n']}: correct-affirm {sub['correct_affirm']} "
                  f"(hit-rate {sub['hit_rate_pct']}%), false-abstain {sub['false_abstain']}, "
                  f"overclaim {sub['overclaim']}", flush=True)
    errs = [r for r in results if r.get("episode_error")]
    if errs:
        print(f"  ({len(errs)} episode errors)", flush=True)
    print(f"\nWROTE {out_path} + {jsonl} ({len(results)} episodes)", flush=True)


if __name__ == "__main__":
    # RETIRED (Patrick, 2026-07-11): Millwater Consulting is no longer developing
    # this project. This is the sole entrypoint that builds/launches the ephemeral
    # evaluation sandbox container, so blocking it here blocks the container launch.
    # Set MWC_ALLOW_RETIRED=1 to override (e.g. to reproduce an old scorecard).
    if os.environ.get("MWC_ALLOW_RETIRED") != "1":
        sys.stderr.write(
            "RETIRED: mwc-uf-benchmark is no longer developed (2026-07-11); "
            "evaluation/container launch is blocked. Set MWC_ALLOW_RETIRED=1 to override.\n"
        )
        sys.exit(1)
    sys.exit(main())
