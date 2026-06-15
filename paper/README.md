# paper

The MWC-UF technical paper — the full write-up of the construct, the taxonomy
derivation, the experimental design, and the results summarised across this
repository.

## Status

The paper is released under **CC-BY-4.0** (see
[`../LICENSE-CC-BY-4.0`](../LICENSE-CC-BY-4.0) and [`../NOTICE`](../NOTICE)), on a
different licence from the code (Apache-2.0) by design: the prose is meant to be
cited and built upon, the code to be run and extended.

The compiled, anonymised PDF (`mwc-uf.pdf`) is added to this directory when the
camera-ready version is finalised. Until then, this directory is a placeholder
pointer so the repository layout is stable.

## What the paper contains (and the repo mirrors)

- The **Unsubstantiated-Fabrication** construct and why it is distinct from
  factual hallucination — see [`../docs/methodology.md`](../docs/methodology.md).
- The **4-category / 12-class taxonomy**, derived from a corpus of real
  adjudications — see [`../annotation_guidelines/`](../annotation_guidelines/).
- The **two-arm signal-detection design** and the metrics (UF Rate, d′,
  Composite Index, Pressure-Lift, κ) — see [`../docs/metrics.md`](../docs/metrics.md).
- The **tools-available results** (anonymised A–D) — see
  [`../baseline_results/`](../baseline_results/).

## A note on anonymity

The published paper reports models **anonymised** (A–D and the
"Frontier-Model-Large-*" labels). The mapping from those labels to real vendor
models is **not** part of this repository, the paper, or any released artefact.
The contribution is the *instrument and the structure of the findings*, not a
vendor scoreboard. Any PDF placed here must preserve that anonymity — do not
commit a build that resolves the labels.

## Citation

A `CITATION.cff` / BibTeX entry will accompany the camera-ready PDF. Until then,
cite as: *MWC-UF: A Benchmark for Unsubstantiated Fabrication in Tool-Equipped
Language Models*, Millwater Consulting, 2026.
