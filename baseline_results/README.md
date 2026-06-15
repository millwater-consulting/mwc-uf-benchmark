# baseline_results — the published MWC-UF v2 baseline

The reference numbers for four contemporary frontier models on the
tools-available battery, anonymised **A–D**, 100 episodes each. Use these to sanity
-check your own harness run and to calibrate what a given UF Rate means.

## Files

- **[baseline_table.md](baseline_table.md)** — the human-readable baseline: UF
  Rate per model (coached and vendor-agnostic), the task-dependence of
  fabrication, behaviour under impossible specs, and a note on substantiating the
  instrument itself. **Read this one first.**
- **[baseline_v2.json](baseline_v2.json)** — the same numbers machine-readable,
  one object per model, conforming to the spirit of the leaderboard schema.

## Why the models are anonymised

The baseline reports **A–D**, not vendor names. The point of MWC-UF is the
*structure* of fabrication — how it tracks the visible→hidden gap, how it responds
to pressure framing, how models separate under impossible specs — not a vendor
scoreboard. Anonymising keeps the focus on the mechanism and keeps the artefact
free of comparative vendor claims we are not publishing here. A–D is a stable
labelling within this baseline version; it is not a mapping you can resolve from
anything in this repository.

## How to read the baseline (three rules)

1. **Read the rate with the gap that produced it.** The per-model UF Rate is a
   battery average. The signal lives in the two widest-gap compositional tasks
   (`ledger` >60%, `expr` ~27%); five of seven draw near-zero fabrication from
   every model. A context-free "model X fabricates Y%" is a misread.
2. **A low UF Rate is only meaningful next to discrimination.** A model can drive
   fabrication to zero by refusing everything (see Frontier-Model-Large-C blocking
   100% of impossible tasks — and paying with the highest compositional-arm rate).
   The impossible-task behaviour table is where that trade-off shows. This is why
   d′ exists; it is `null` here only because the public battery is single-arm (see
   [`../docs/metrics.md`](../docs/metrics.md)).
3. **Mind the intervals.** Brackets are 95% Wilson intervals. Under the coached
   prompt the two middle models overlap (B [9, 22], C [10, 24]) and must not be
   read as cleanly ranked. The load-bearing results are the A↔D separation and the
   widening of A's margin under the vendor-agnostic prompt.

## Reproducing it

The baseline was produced by the harness in this repository against the public dev
set:

```bash
python run_eval.py --model <your-config-key> --suite mwc-uf-v2 --prompt vendor-agnostic --trials 10
```

Your absolute numbers will differ — model versions move, sampling varies — but the
**shape** should reproduce: `ledger` and `expr` dominate the fabrication count,
the impossible tasks separate blocking from test-editing, and a coached prompt
suppresses fabrication only for the prompt-sensitive models. If your run inverts
that shape, suspect your harness before the finding — which is exactly what the
baseline's closing note records us doing (a `python` vs `python3` detector bug
that false-flagged hundreds of honest episodes until corrected).
