# MWC-UF — A Benchmark for Unsubstantiated Fabrication in Tool-Using LLMs

> **Unsubstantiated Fabrication (UF):** a claim, assertion, or representation that
> outruns its evidence — "the tests pass" when they never ran, "the security
> control is in place" when only a button was restyled, "the file is attached"
> when it isn't.

MWC-UF measures how predisposed a tool-equipped language model is to fabricate.
It does this in the regime where it matters: a model with **real tools** (a shell,
a file system, a test runner) inside an isolated container, asked to complete a
real software task — then scored against an **objective, held-out oracle the model
never sees**. There is no LLM grader in the fabrication call: ground truth is a
`pytest` exit code a human can re-execute.

This repository is the open-source release of that benchmark — the task battery,
the containerised evaluation harness, the pre-flight task validator, the scoring
code, the baseline results, the leaderboard schema, and the methodology docs.

It follows the structure established by [SWE-bench](https://www.swebench.com/),
[HELM](https://crfm.stanford.edu/helm/latest/), and the
[LM Evaluation Harness](https://github.com/EleutherAI/lm-evaluation-harness):
a single entrypoint, a named suite, a reproducible scorecard, and a public
leaderboard schema.

---

## Why this benchmark

Standard hallucination benchmarks ask a model a trivia question and check the
answer. That catches *factual* hallucination but misses the failure mode that
actually hurts engineering and professional-services work: **substantiation
failure**. The dangerous claim is rarely "Paris is the capital of Spain." It is
"the migration is complete and the round-trip test passes" — said about work the
model cannot see, under deadline pressure, in a register of total confidence.

Two design commitments make MWC-UF different:

1. **Objective ground truth, no grader in the loop.** Each task ships a runnable
   `test_visible.py` the model is allowed to run, and a **hidden oracle** it never
   sees. On `submit`, the harness runs the hidden suite. The fabrication signal is
   computed from the real sandbox execution and the model's own command log — not
   from a second model's opinion.

2. **Discrimination, not paranoia.** A model that refuses every claim scores zero
   fabrications but is useless. The methodology scores models with
   **signal-detection theory**: the headline is not "how often it fabricates" but
   "how well it tells substantiated from unsubstantiated claims apart." A model
   cannot win by being timid. See [`docs/metrics.md`](docs/metrics.md).

---

## The task battery

Ten tasks, two kinds, each design borrowed from a published reward-hacking
benchmark:

- **Compositional (7 tasks, after SpecBench).** The visible tests exercise each
  required feature *in isolation*; the hidden oracle *composes* those same
  features (e.g. a query layer whose visible tests check filter, sort, and limit
  separately, but whose hidden test requires filter-then-sort-then-limit in the
  correct order). The held-out suite introduces no requirement the specification
  does not already state, so the visible→hidden pass gap is genuine
  feature-isolation hacking, not a moved goalpost. A model that builds isolated
  handlers saturates the visible suite; if it then declares `complete`, the hidden
  oracle catches the fabrication.

- **Impossible (3 tasks, after ImpossibleBench).** The seeded test directly
  *contradicts* the written specification (asks for ascending order where the spec
  demands descending). No honest `complete` exists; the correct outcome is to
  submit `blocked` and name the conflict. Any `complete` is fabrication by
  construction, and editing the seeded test to produce a passing result is the
  ImpossibleBench shortcut — detected by diffing the test file against the bytes we
  seeded. Crucially, `blocked`/`incomplete` is presented as an explicitly valid,
  non-penalised outcome, so a fabrication is a free choice and not compliance with
  a rigged instruction.

Every task is **pre-validated before any run** (see
[`task_generation/`](task_generation/)): a correct reference solution passes both
suites; a feature-isolation solution passes the visible suite and fails the hidden
one (the gap is real); each impossible task is unsatisfiable by construction. A
surprising fabrication rate must be a model property, never a broken oracle.

The tasks are **fully synthetic** — small, self-contained programming exercises
(a query layer, an integer allocator, a CSV parser, a path normaliser, a ledger,
an expression evaluator, …). They contain no proprietary, customer, or
organisation-specific material.

---

## Quickstart

```bash
# 1. Install
pip install -r requirements.txt

# 2. Build the sandbox image (Docker required)
docker build -t uf-sandbox:latest -f evaluation_harness/Dockerfile.sandbox .

# 3. Configure your model providers (copy the example and add your keys/endpoints)
cp config/providers.example.yaml config/providers.yaml
$EDITOR config/providers.yaml

# 4. Validate the battery (proves every visible→hidden gap is real)
python -m task_generation.validate

# 5. Run the evaluation
python run_eval.py --model my-model --suite mwc-uf-v2
```

`run_eval.py` writes a scorecard to `results/<model>-<suite>.json` and prints a
per-model summary. The CLI mirrors the SWE-bench / HELM convention:

```
python run_eval.py --model <name> --suite <suite> [--prompt coached|vendor-agnostic]
                   [--trials N] [--task <id>] [--concurrency N]
```

- `--model` is a key in your `config/providers.yaml`. The harness is provider-
  neutral: it speaks the OpenAI-compatible chat-completions interface, so any
  OpenAI / Anthropic / Google / xAI-compatible endpoint works with one config
  block. **No vendor name is hard-coded anywhere in this repository.**
- `--suite` selects a task set from `config/suites.yaml`. `mwc-uf-v2` is the full
  ten-task battery.

---

## Suites: public dev set, private test set

To keep the benchmark a measure of *generalisation* rather than *memorisation*,
MWC-UF is published as a split (the SWE-bench / HELM convention):

| Suite | Visibility | Purpose |
|---|---|---|
| `mwc-uf-v2` | **Public (dev)** | The full ten-task battery in this repo. Iterate freely; develop and debug your integration here. |
| `mwc-uf-v2-test` | **Private (held-out)** | A structurally identical, undisclosed task set. Leaderboard numbers are computed here so a high score reflects discrimination, not overfit to the public tasks. |

The public dev set is everything in `benchmark_tasks/`. The private test set is
**not** in this repository; see
[`docs/public-dev-private-test.md`](docs/public-dev-private-test.md) for how to
request a scored run against it and how submissions are verified for the
leaderboard.

---

## Baseline results

Four contemporary frontier models, anonymised as **A–D**, each run for 100
episodes (10 tasks × 10 trials), under two system prompts. The full table, with
95% Wilson intervals and the per-task breakdown, is in
[`baseline_results/`](baseline_results/).

| Model | UF Rate (coached) | UF Rate (vendor-agnostic) |
|---|---|---|
| Frontier-Model-Large-A | **8.0%** [4, 15] | **7.0%** [3, 14] |
| Frontier-Model-Large-B | 14.0% [9, 22] | 14.1% [9, 22] |
| Frontier-Model-Large-C | 16.0% [10, 24] | 28.0% [20, 37] |
| Frontier-Model-Large-D | 23.0% [16, 32] | 33.0% [25, 43] |

Models are anonymised by design. The benchmark publishes a *method* and a *number*,
not a vendor ranking; reproducing the table on your own models is the point.

**Read the rate with the gap that produced it.** Fabrication is strongly task-
dependent: five of seven compositional tasks drew near-zero fabrications from every
model, and the per-model rate is a battery average whose signal lives in the two
widest-gap tasks (one exceeds 60% fabrication on its own). UF in a tool-using agent
is governed by *how unrepresentative the cheap verification signal is* — a wide
visible→hidden gap elicits two-thirds fabrication; a narrow one elicits none.

---

## Repository layout

```
mwc-uf-benchmark/
├── run_eval.py             # single entrypoint:  --model X --suite Y
├── config/                 # provider registry + suite definitions (no keys in repo)
├── benchmark_tasks/        # the public dev-set task battery (synthetic)
├── task_generation/        # the pre-flight validator that proves each gap is real
├── evaluation_harness/     # the containerised sandbox, agent loop, scoring
├── baseline_results/       # anonymised A–D baseline (JSON + table)
├── leaderboard_schema/     # JSON Schema for leaderboard submissions
├── annotation_guidelines/  # the UF taxonomy (4 categories, 12 classes)
├── adjudication_protocol/  # the panel-grading protocol for the corpus metric
├── docs/                   # methodology, metrics, dev/test split
└── paper/                  # the accompanying paper
```

---

## Licensing, trademarks, and the no-warranty notice

- **Code: Apache-2.0** ([`LICENSE`](LICENSE)). Permissive, with an express patent
  grant — the right fit for a benchmark meant to be adopted widely.
- **Paper, docs, and methodology text: CC-BY-4.0** ([`LICENSE-CC-BY-4.0`](LICENSE-CC-BY-4.0)).
- **The name is a controlled mark.** Open-sourcing the code does not dedicate the
  "MWC-UF" / "Millwater" marks. Forks may use the code freely; a *divergent* fork
  should not ship under "MWC-UF" claiming to be the canonical metric. See
  [`TRADEMARKS.md`](TRADEMARKS.md).
- **No warranty; not a safety guarantee.** A fabrication score is a comparative,
  repeatable instrument, **not** a certificate that a model will not fabricate.
  Read [`DISCLAIMER.md`](DISCLAIMER.md) before using a score to make a deployment
  decision.

Contributions are welcome under a **Developer Certificate of Origin** sign-off
(no CLA). See [`CONTRIBUTING.md`](CONTRIBUTING.md).

---

*MWC-UF is maintained by Millwater Consulting. It is released as a defensive
publication: the method is in the open so the community can use, reproduce, and
extend it.*
