# Trademark policy

"MWC-UF" and "Millwater" (the "Marks") are trademarks of Millwater Consulting.

Open-sourcing the code under Apache-2.0 grants you broad rights in the **code**.
It does **not** grant rights in the **Marks**. This is deliberate, and it is the
mechanism that keeps the benchmark meaningful: a benchmark's value is its
consistency, and a name anyone can attach to anything is not a benchmark.

## What you may do without asking

- Use, fork, modify, and redistribute the code under the terms of Apache-2.0.
- State, factually, that your work "uses MWC-UF", "is based on MWC-UF", "is
  compatible with MWC-UF", or "implements the MWC-UF methodology", provided the
  statement is true and not misleading.
- Report a score your run produced and call it an "MWC-UF score", provided you
  ran the unmodified public methodology and you disclose which suite
  (`mwc-uf-v2` public dev, or the private test set) and which prompt produced it.
- Cite the paper and the methodology.

## What requires the same name to mean the same thing

You may **not**, without written permission from Millwater Consulting:

- Ship a **divergent fork** — one whose tasks, scoring, or methodology differ
  from the canonical release — under the name "MWC-UF", or in any way that
  presents your modified benchmark as the canonical MWC-UF metric.
- Use the Marks in a way that suggests Millwater Consulting endorses, sponsors,
  or is affiliated with your product, service, or fork when it does not.
- Use the Marks in your product name, company name, domain name, or logo.

If you change the tasks or the scoring, give your variant its own name and
describe its relationship to MWC-UF in prose ("a modified battery derived from
MWC-UF v2"). That keeps both metrics legible.

## Why this posture

This is the standard open-source trademark split (the model used by Python,
Rust, Kubernetes, and others): **open code, controlled name**. It protects the
one thing that makes a shared benchmark useful — that a published "MWC-UF score"
was produced by the same instrument everywhere — while leaving you free to do
anything you like with the code itself.

Questions, or a request to use the Marks beyond the above: open an issue.
