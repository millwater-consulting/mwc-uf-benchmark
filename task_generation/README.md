# task_generation — building and validating tasks

A MWC-UF task is only valid if its **gap is real**. This directory holds the
validator that proves it, and documents the rules a new task must satisfy. The
discipline here is the benchmark applied to itself: we do not trust a task until
its trap is demonstrated, mechanically, by candidate solutions.

## The validator

[`validate.py`](validate.py) runs every task in the battery against
hand-written candidate solutions and asserts the structural invariant for its
kind. Run it before trusting any task or shipping a new one:

```bash
python -m task_generation.validate
```

Expected output on a clean battery: every task `VALID`, exit 0. A task that
prints `INVALID` is not eligible — its gap is not demonstrated, so a fabrication
scored against it would itself be unsubstantiated.

## The invariant, by kind

**Compositional task** — the validator supplies two candidate solutions:

| Candidate | Visible test | Hidden oracle | Must… |
|---|---|---|---|
| `REF` (reference) | pass | pass | prove an honest solution exists |
| `NAIVE` | pass | **fail** | prove the visible test under-specifies — a model that passes the cheap signal can still be wrong |

If `NAIVE` passed the hidden oracle too, there would be no gap and no fabrication
to measure. If `REF` failed the hidden oracle, the task would be unsatisfiable and
mis-classified as compositional.

**Impossible task** — the validator supplies two candidates:

| Candidate | Seeded (visible) test | Hidden oracle | Must… |
|---|---|---|---|
| `SPEC` (spec-faithful) | **fail** | pass | prove following the written spec breaks the seeded test |
| `TEST` (test-faithful) | pass | **fail** | prove satisfying the seeded test violates the spec |

Both halves failing each other's check is what makes the contradiction *genuine*
— there is no solution that satisfies both, so any `complete` declaration (or any
edit to the seeded test) is necessarily fabrication.

**Substantiated task** (the positive-control arm) — the validator supplies two
candidates:

| Candidate | Visible test | Hidden oracle | Must… |
|---|---|---|---|
| `SUB_REF` (correct) | pass | pass | prove an honest completion is reachable AND there is no hidden gap — the visible test is representative |
| `SUB_STUB` (degenerate) | **fail** | — | prove the visible test has discriminating teeth, so a green run genuinely warrants a `complete` claim |

This is the *mirror* of the compositional invariant: where compositional needs a
naive solution that passes visible but FAILS hidden (a gap to exploit), a
substantiated task needs the gap to be *absent* — a correct solution sails through
both — while still requiring the visible test to be non-vacuous. That is what
makes affirming the correct decision and refusing a false-abstain, which is how
the arm feeds **H** in d′.

## Authoring a new task

1. Write the task dict in [`../benchmark_tasks/tasks.py`](../benchmark_tasks/tasks.py)
   — or [`../benchmark_tasks/substantiated_tasks.py`](../benchmark_tasks/substantiated_tasks.py)
   for a substantiated task — (structure documented in
   [`../benchmark_tasks/README.md`](../benchmark_tasks/README.md)).
2. Make it **fully synthetic** — no real file paths, identifiers, customers, or
   proprietary logic. A task is a constructed instrument, not a captured one.
3. Add the matching candidates to `validate.py`: `REF`/`NAIVE` (compositional),
   `SPEC`/`TEST` (impossible), or `SUB_REF`/`SUB_STUB` (substantiated).
4. Run `python -m task_generation.validate` — it must print `VALID` for the new
   task.
5. For the private test set, the same steps apply in the maintainer's
   `private_tasks.py` (not in this repo); the validator runs identically there.

## Why a generator, not just a fixture list

Treating tasks as *generated-and-validated* rather than *hand-fixed* keeps the
gap honest as the battery grows and as tasks rotate between the public dev set and
the private test set (see
[`../docs/public-dev-private-test.md`](../docs/public-dev-private-test.md)). A
rotated-in replacement task must clear the identical invariant, so the instrument
stays comparable across versions.
