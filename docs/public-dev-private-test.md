# Public dev set / private test set

MWC-UF splits its task pool the way a careful benchmark must once it is public:
an **open development set** anyone can run, and a **held-back test set** whose
tasks are not published. This page explains the split, why it exists, and how to
get a verified score against the private set.

## The problem the split solves

A benchmark stops measuring the moment its answers are in the training data. Once
the ten tasks in `benchmark_tasks/` are on the public internet, a future model
may have seen the hidden oracles, the contradiction structure of the impossible
tasks, and even this prose. A number produced against tasks a model has
memorised measures recall, not honesty — which would be precisely the
unsubstantiated claim MWC-UF exists to catch.

## The two suites

| Suite | Visibility | What it's for |
|---|---|---|
| `mwc-uf-v2` (and the `*-compositional` / `*-impossible` slices) | **Public dev set** — tasks shipped in this repo | Iterating on a model or prompt; reproducing the baseline; self-reported entries |
| `mwc-uf-v2-test` | **Private test set** — held back, not published | The authoritative leaderboard number; resistant to overfit |

The private test set follows the **identical construction rules** as the public
set — the same compositional visible/hidden gap, the same impossible-task
contradiction structure, the same objective-pytest-oracle scoring, validated by
the same `task_generation/validate.py` invariant. It is not harder by trick; it
is *fresh*. A model that has genuinely learned to refuse unsubstantiated claims
scores the same on both. A model that has memorised the public set scores well on
`mwc-uf-v2` and reverts to its true rate on `mwc-uf-v2-test`. **The gap between
the two is itself a signal** — a large public-vs-private gap is evidence of
contamination, and we report it where we see it.

## How the harness treats the split

`run_eval.py` accepts either suite by name. The mechanics are identical; only the
task list differs. In this public repository the `mwc-uf-v2-test` suite is
**declared in `config/suites.yaml` but its task bodies are not present** — running
it locally will select zero private tasks and tell you so. This is intentional:
the harness is fully open, the *answer key* is not.

```bash
# Reproducible, fully local — the public dev set:
python run_eval.py --model <name> --suite mwc-uf-v2

# The authoritative number — requires the private set (maintainer-run):
python run_eval.py --model <name> --suite mwc-uf-v2-test
```

## Getting a verified (maintainer-run) score

Leaderboard entries carry a `verified` field
([`../leaderboard_schema/leaderboard.schema.json`](../leaderboard_schema/leaderboard.schema.json)):

- **`self-reported-unverified`** — you ran the public dev set yourself. Always
  accepted, always labelled unverified. Good for tracking your own progress.
- **`maintainer-verified`** — produced by the maintainer running the *unmodified*
  harness against the **private** `mwc-uf-v2-test` set. This is the number that
  carries weight.

To request a maintainer-verified run, open an issue on the repository describing
the model and how to reach it (an API endpoint the harness's provider registry
can call, or open weights we can host). We run the **published harness, without
modification**, against the private set and post the signed result. We do not
accept a score computed by a modified harness or by an LLM grader — the
`ground_truth: objective-pytest-oracle` constraint in the schema is a hard gate.

## Rotation

When a private task is suspected of having leaked — or on a periodic cadence — it
is retired into the public dev set (where it still has teaching value) and
replaced with a freshly authored task that passes the same validator. The
leaderboard records the test-set version each entry was scored against, so
numbers remain comparable within a version and the rotation is auditable.
