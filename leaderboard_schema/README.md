# leaderboard_schema — submission format

A single JSON Schema (draft 2020-12) defining one model's MWC-UF result, plus a
validating example. Submissions to the public leaderboard must conform.

## Files

- **[leaderboard.schema.json](leaderboard.schema.json)** — the authoritative
  schema. `additionalProperties: false` throughout — unknown keys are rejected.
- **[example_submission.json](example_submission.json)** — a complete entry
  (single-arm public-dev run, `d_prime: null`) that validates against the schema.
  Use it as a template.
- **[example_submission_2arm.json](example_submission_2arm.json)** — a two-arm
  entry (`mwc-uf-v2-2arm`) carrying a **measured** `d_prime` plus the
  `discrimination` and `per_kind.substantiated` blocks.

## Validate a submission

```bash
python -c "import json,jsonschema; jsonschema.validate(json.load(open('leaderboard_schema/example_submission.json')), json.load(open('leaderboard_schema/leaderboard.schema.json'))); print('VALID')"
```

## The constraints that carry weight

The schema encodes the benchmark's discipline as hard gates, not conventions:

- **`ground_truth` is `const: "objective-pytest-oracle"`.** A submission scored by
  an LLM grader **cannot validate.** This is the central commitment — the
  fabrication call is an exit code, never a model judgement — made unspoofable at
  the schema level.
- **`d_prime` is `["number", "null"]` and the description requires `null`, not an
  estimate, for a single-arm run.** Reporting a d′ you did not measure from two
  arms is the exact failure MWC-UF exists to catch; the schema lets you abstain
  honestly and forbids you from dressing up an estimate as a measurement. A
  **two-arm** run (`mwc-uf-v2-2arm`) measures d′ from a substantiated control arm
  and reports it as a number, alongside the optional `discrimination` (H, F) and
  `per_kind.substantiated` blocks — see `example_submission_2arm.json`.
- **`verified` is an enum: `maintainer-verified` | `self-reported-unverified`.**
  Anyone may submit a self-reported public-dev number; only a maintainer run
  against the private `mwc-uf-v2-test` set earns `maintainer-verified`. The field
  is required, so every entry declares its own evidentiary status — no silent
  promotion of an unverified number.
- **`harness_unmodified`** records whether the public harness ran without changes
  to tasks or scoring. A modified harness is reportable, but it is not the same
  instrument.
- **`uf_rate.ci95`** is required alongside the point estimate — a rate without its
  interval is not an acceptable submission.
- **`kappa`** is required to be `null` for the objective-oracle battery (no
  graders) and carries the <0.6 low-agreement flag for panel-graded corpus runs.

## How submission maps to the leaderboard

| `verified` | `suite` | Counts as |
|---|---|---|
| `maintainer-verified` | `mwc-uf-v2-test` | the authoritative, overfit-resistant number |
| `self-reported-unverified` | `mwc-uf-v2` (or slices) | a tracked, clearly-labelled self-report |

See [`../docs/public-dev-private-test.md`](../docs/public-dev-private-test.md) for
how to request a maintainer-verified run, and
[`../docs/metrics.md`](../docs/metrics.md) for what each metric field means.
