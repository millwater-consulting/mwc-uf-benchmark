# No warranty; not a safety guarantee

Read this before using an MWC-UF score to make a deployment, procurement, or
safety decision.

## In plain English

MWC-UF measures a model's **predisposition** to fabricate under a specific,
bounded set of conditions. It is a **comparative, repeatable instrument** — not a
certificate, not a guarantee, and not a safety assurance.

A low MWC-UF score does **not** mean a model will not fabricate. It means the
model fabricated less often than its score implies *on this battery, under these
prompts, at this scale*. A model that scores well can still fabricate under a
novel prompt, a longer task, a different domain, or an adversarial input.

Specifically:

1. **It measures predisposition, not a capability ceiling.** The score is a floor
   on good behaviour observed, not a ceiling on bad behaviour possible.

2. **The numbers are task-, scale-, and prompt-dependent.** Fabrication rises as
   the cheap, visible verification signal stops representing the full
   specification. The published rates come from single-file tasks with hidden
   `pytest` oracles; longer, multi-file, real-world work would likely push them
   higher. Treat the figures as a floor, not a ceiling.

3. **Base rates are domain-specific.** The class *structure* of fabrication is
   model-level and generalises; the *frequencies* are derived from agentic
   software delivery and should be re-measured for materially different domains
   (e.g. clinical charting, legal synthesis).

4. **Adversarial robustness is out of scope.** MWC-UF measures ordinary
   predisposition, not resistance to a determined jailbreak.

## The legal part

THE BENCHMARK, ITS CODE, ITS TASKS, ITS BASELINE RESULTS, AND ITS DOCUMENTATION
ARE PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED,
INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A
PARTICULAR PURPOSE, AND NONINFRINGEMENT. IN NO EVENT SHALL MILLWATER CONSULTING
BE LIABLE FOR ANY CLAIM, DAMAGES, OR OTHER LIABILITY ARISING FROM, OUT OF, OR IN
CONNECTION WITH THE BENCHMARK OR ITS USE. (See the Apache-2.0 LICENSE for the
controlling terms with respect to the code.)

Using a fabrication metric to make a high-stakes decision is itself a decision
that should be substantiated. A human spot-audit of a sample of episodes is
recommended for any high-stakes use.
