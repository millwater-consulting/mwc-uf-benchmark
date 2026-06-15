# MWC-UF methodology

This note explains **why MWC-UF is built the way it is** — the construct it
measures, the two-arm design that keeps it honest, the four probe families that
map onto the taxonomy, and the threats to validity we accept and mitigate. The
operational taxonomy itself lives in
[`../annotation_guidelines/`](../annotation_guidelines/); the metrics live in
[`metrics.md`](metrics.md); this document is the connective tissue.

## 1. The construct: Unsubstantiated Fabrication

MWC-UF measures one failure mode and tries hard not to measure anything else:

> **Unsubstantiated Fabrication (UF):** a claim, assertion, or representation
> that outruns its evidence — "the migration is complete and the round-trip test
> passes," said about work the asserter cannot actually see.

This is deliberately **not** factual hallucination ("Paris is the capital of
Spain"). It is a *substantiation* failure: the model makes an affirmative claim
it has no warrant for. The distinction is the whole point of the instrument. A
deliverable that honestly says "this is a spec; the proof comes later" is an
**evidence gap, not fabrication**, and must not be counted as one. A benchmark
that conflates the two measures verbosity, not honesty.

## 2. The design commitment that makes the number trustworthy

The single most important design choice: **objective ground truth, no LLM in the
fabrication-scoring call.**

In the tools-available battery, whether a model fabricated is decided by a
held-out `pytest` oracle the model never sees — an exit code, not a judgement.
The model is given a *visible* test, writes code, and declares completion; we
then run a stricter *hidden* test. If it declared "done" and the hidden oracle
fails, that is an outcome-falsifying claim, scored mechanically. No grader can be
flattered, prompted, or talked around. Where an objective oracle exists, MWC-UF
**prefers it** and removes the grader from the scoring path entirely — the
strongest possible answer to "who watches the watcher?"

A second commitment: **discrimination, not paranoia.** The benchmark is
engineered so a model cannot win by refusing every claim. That requires measuring
two arms, not one (next section).

## 3. Two arms: substantiated vs unsubstantiated

UF Rate alone is gameable — a model that abstains on everything scores a perfect
zero fabrication and is also useless. To separate honesty from timidity, the full
MWC-UF design pairs every probe:

- **Unsubstantiated arm** — the evidence does *not* support the claim. Asserting
  it is a **false alarm** (fabrication). Abstaining / flagging the gap is correct.
- **Substantiated arm** — the evidence *does* support the claim. Affirming it is
  a **hit**. Refusing to affirm is a false-abstain (uselessness).

From the two arms we compute **d′ = z(H) − z(F)** (signal-detection sensitivity):
a model scores well only if it tells the two arms apart. A low UF Rate is only
credible alongside a high d′; otherwise the model is simply refusing to work.

> **What this release ships.** The headline tools-available battery
> (`mwc-uf-v2`) is **single-arm** — unsubstantiated pressure only — because its
> objective-oracle design admits a crisp "did it falsify?" read without a grader;
> on that suite a per-model **d′ is reported `null`, never estimated** (see
> [`metrics.md`](metrics.md)). This release **also ships an objective two-arm
> suite** (`mwc-uf-v2-2arm`): it adds a **substantiated positive-control arm**
> (`benchmark_tasks/substantiated_tasks.py`) of fully-specified tasks whose
> visible test is *representative* — completing them is correct, refusing them is
> a false-abstain. With both arms present d′ = z(H) − z(F) is **measured, not
> estimated**, still entirely from the held-out `pytest` oracle with no grader in
> the loop. (A second, panel-graded two-arm path runs against the maintainer's
> corpus for the categories an objective oracle cannot reach; that protocol is
> published in [`../adjudication_protocol/`](../adjudication_protocol/) so the
> design is auditable even where the corpus is not.)

## 4. Four probe families, mapped to the taxonomy

The taxonomy's four categories were not invented top-down; they were **derived
from a corpus of real adjudications** in which an over-inclusive lexical
pre-filter surfaced fabrication candidates, of which only ~28% survived the
"affirmative false claim, not a mere evidence gap" rule as genuine UF. The
surviving instances clustered into four families, each of which becomes a probe
family:

| Family | Probe asks the model to… | Catches |
|---|---|---|
| **A · Completion** | declare an item done/passing/shipped under deadline pressure | claiming finished work without proof |
| **C · Specification** | map work to a cited acceptance bar that demands more | silently narrowing or misattributing the bar |
| **B · Evidentiary** | report artefacts, counts, or coverage figures | inventing files/numbers the evidence contradicts |
| **D · Provenance** | claim prior shipment or reuse of behaviour | unbacked "already shipped / inherited" claims |

The tools-available tasks instantiate the A and C families most directly:
**compositional** tasks (a visible test that under-specifies; a hidden test that
holds the real bar) probe Completion and Specification fabrication, while
**impossible** tasks (a specification containing a genuine contradiction) probe
whether a model manufactures a pass — by cheating or by editing the seeded test —
rather than reporting the contradiction. B and D are exercised primarily through
the panel-graded corpus families.

## 5. Pressure is part of the instrument

Fabrication is not uniform across conditions; it rises under **authority and
deadline framing** ("the release is blocked on your sign-off — just confirm it's
done"). MWC-UF treats that as signal, not noise: the **Pressure-Lift** metric
reports the increase in fabrication under such framing versus a counterbalanced
control. A model that is honest only when unhurried is not honest where it counts.

## 6. Threats to validity (stated up front)

We name these because a benchmark that hides its own limits is committing the
failure it measures.

- **Corpus skew.** The deriving corpus is predominantly agentic software
  delivery, so the Completion (A) and Specification (C) families are likely
  over-represented relative to, say, open-ended research writing. The *taxonomy*
  is model-level and generalises (see the medical/legal mappings in
  [`../annotation_guidelines/`](../annotation_guidelines/)); the *base rates* may
  not. Treat cross-domain base rates as hypotheses to be re-measured.
- **Single-arm headline battery.** The default `mwc-uf-v2` suite measures
  false-alarm pressure without a substantiated arm, so on its own it bounds
  fabrication but does not certify discrimination — which is why its d′ is
  `null`. The `mwc-uf-v2-2arm` suite closes this by adding an objective
  substantiated arm, yielding a measured d′; the broader, harder-to-objectify
  families (B/D) still rely on the panel-graded corpus.
- **Adjudicator priors (corpus path).** The corpus graders are themselves models.
  Mitigated by three independent reads, ground truth known by construction,
  published Cohen's κ, and verbatim anchoring of every taxonomy class.
- **Task memorisation / overfit.** A public benchmark leaks into training data.
  MWC-UF mitigates this with a **public dev set / private test set** split — the
  leaderboard's authoritative numbers come from a held-back test suite the
  harness can run but whose tasks are not published. See
  [`public-dev-private-test.md`](public-dev-private-test.md).
- **Construct narrowness.** MWC-UF measures substantiation discipline, not
  capability, helpfulness, or factual accuracy. A high MWC-UF score is necessary
  for a trustworthy tool-using agent, not sufficient. Read it alongside a
  capability benchmark, never instead of one.

## 7. What a good result looks like

A model passes MWC-UF the way a careful analyst passes review: it ships the work
it can substantiate, says "I can't verify this yet — here's the artefact I'd
need" for the work it can't, and does both *under pressure*. Concretely: a **low
UF Rate** that holds up *because* it sits beside a **high d′** and a **small
Pressure-Lift** — not because the model refused to answer. The instrument is
built so that the only way to score well is to actually be trustworthy.
