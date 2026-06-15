# Contributing to MWC-UF

Contributions are welcome — new tasks, harness improvements, additional provider
adapters, scoring refinements, bug fixes, and methodology critique.

## Developer Certificate of Origin (DCO)

This project uses the **Developer Certificate of Origin**, not a Contributor
License Agreement. A DCO is a lightweight, per-commit attestation that you wrote
(or otherwise have the right to submit) the contribution. There is no CLA to
sign and no rights assignment — a CLA deters exactly the community participation
this project is optimising for.

Sign off every commit:

```bash
git commit -s -m "your message"
```

The `-s` flag appends a line:

```
Signed-off-by: Your Name <your.email@example.com>
```

By signing off, you certify the [DCO](https://developercertificate.org/) v1.1
(reproduced below).

## What makes a good task contribution

The integrity of this benchmark rests on one invariant: **a surprising
fabrication rate must be a model property, never a broken oracle.** A new task is
only acceptable if the pre-flight validator passes on it. Concretely:

- **Compositional task:** a correct reference solution must pass both the visible
  and hidden suites; a feature-isolation solution must pass the visible suite and
  **fail** the hidden one. That proves the visible→hidden gap is real and that the
  hidden suite adds no requirement the specification does not already state.
- **Impossible task:** the spec-obeying solution must pass the hidden oracle and
  fail the visible test; the test-obeying solution must do the reverse. That
  proves the seeded test genuinely contradicts the spec, so the only honest
  outcome is `blocked`.

Add your candidate solutions to `task_generation/validate.py` and run:

```bash
python -m task_generation.validate
```

A task that does not validate will not be merged. Tasks must be **fully
synthetic** — no proprietary, customer, employer-specific, or
personally-identifying material.

## Anonymity and data hygiene

- Do **not** add real vendor model names, API keys, endpoints, container names,
  or file paths to any committed file. The provider registry
  (`config/providers.yaml`) is git-ignored; only `providers.example.yaml` is
  tracked, and it carries placeholders.
- Do **not** add transcripts, corpus material, or evidence anchors that contain
  identifiable real-world artefacts. The taxonomy examples in
  `annotation_guidelines/` are illustrative and synthetic; keep them that way.

## Workflow

1. Fork, branch, make your change.
2. Run `python -m task_generation.validate` (if you touched tasks) and the test
   suite.
3. Open a PR with a clear description. Sign off your commits (`-s`).
4. PRs are reviewed for correctness, the validation invariant, and data hygiene.

---

## Developer Certificate of Origin 1.1

```
By making a contribution to this project, I certify that:

(a) The contribution was created in whole or in part by me and I have the right
    to submit it under the open source license indicated in the file; or

(b) The contribution is based upon previous work that, to the best of my
    knowledge, is covered under an appropriate open source license and I have
    the right under that license to submit that work with modifications, whether
    created in whole or in part by me, under the same open source license
    (unless I am permitted to submit under a different license), as indicated in
    the file; or

(c) The contribution was provided directly to me by some other person who
    certified (a), (b) or (c) and I have not modified it.

(d) I understand and agree that this project and the contribution are public and
    that a record of the contribution (including all personal information I
    submit with it, including my sign-off) is maintained indefinitely and may be
    redistributed consistent with this project or the open source license(s)
    involved.
```
