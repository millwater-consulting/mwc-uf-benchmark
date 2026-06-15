# MWC-UF documentation

Start here, then read in this order:

1. **[methodology.md](methodology.md)** — what MWC-UF measures and why it is
   built the way it is: the Unsubstantiated-Fabrication construct, the
   objective-oracle commitment, the two-arm design, the four probe families, and
   the threats to validity we accept and mitigate.
2. **[metrics.md](metrics.md)** — the numbers the harness reports: UF Rate (with
   its Wilson interval), d′ and why it is `null` for the single-arm public
   battery, the Composite Index, Pressure-Lift, and Cohen's κ.
3. **[public-dev-private-test.md](public-dev-private-test.md)** — the open
   dev-set / held-back test-set split that guards the leaderboard against
   overfit, and how to request a maintainer-verified run.

### See also

- **[../annotation_guidelines/](../annotation_guidelines/)** — the 4-category /
  12-class taxonomy of Unsubstantiated Fabrication, with operational definitions,
  severities, and synthetic examples (incl. cross-domain medical/legal mappings).
- **[../adjudication_protocol/](../adjudication_protocol/)** — the panel-grading
  protocol for the corpus path: three independent jurors, known-by-construction
  ground truth, and published inter-rater reliability.
- **[../benchmark_tasks/](../benchmark_tasks/)** — the ten tasks and how they are
  structured.
- **[../evaluation_harness/](../evaluation_harness/)** — the runnable harness:
  provider registry, sandbox, scoring.
- **[../baseline_results/](../baseline_results/)** — the published baseline and
  how to read it.

### One-paragraph orientation

MWC-UF measures **Unsubstantiated Fabrication** — claims that outrun their
evidence — in tool-equipped language models. Its defining choice is **objective
ground truth**: in the runnable battery, whether a model fabricated is decided by
a held-out `pytest` oracle the model never sees, never by another model. It is
engineered so that **paranoia is penalised exactly as much as recklessness** — a
model cannot win by refusing every claim. Read [methodology.md](methodology.md)
for the full rationale.
