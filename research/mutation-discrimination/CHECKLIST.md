# Mutation-discrimination reproduction checklist

This checklist records the completed independent reproduction and the next research gates. Checkboxes are persistent so future work can continue without treating this bounded result as a general conformance claim.

## Reproduction record

- [x] Archive external workflow run metadata, artifact metadata, raw ZIP, extracted contents, workflow, and decoded execution log.
- [x] Verify raw artifact ZIP SHA-256 against GitHub's published artifact digest.
- [x] Clone and verify the three requested source revisions.
- [x] Review the runner, adapter, comparator, and SPP reference evaluator before execution.
- [x] Create isolated Python 3.11 virtual environment and install the workflow-pinned dependencies.
- [x] Run all 72 baseline and mutation fixture evaluations against clean pinned toolkit and SPP checkouts.
- [x] Compare every case result, comparator diagnostic, total, detection list, and evaluator source hash.
- [x] Preserve raw external and independent outputs; document normalization of generated decision IDs and timestamps.
- [x] Write formal report, per-case machine-readable comparison, environment record, and integrity manifest.
- [x] Keep the execution checkout separate from this repository contribution checkout.
- [x] Make no changes to existing fixtures, schemas, or normative SPP 0.1 semantics.
- [x] Publish `research/mutation-discrimination` and open draft PR #2 for maintainer review.
- [x] Post the technical reproduction update to coordination issue #1 with the draft PR link.

## Follow-on research gates

- [ ] Propose new fixtures only with traceable normative SPP 0.1 rationale and maintainer review.
- [ ] Implement a second evaluator independently from the normative specification, without importing the reference evaluator.
- [ ] Run differential comparison of both evaluators against the unchanged fixture suite; document semantic disagreements.
- [ ] Add reviewed mutation families and report fixture-level discrimination for each mutant.
- [ ] Add reproducible property-based hierarchy and matching tests; preserve minimized counterexamples as separately reviewed proposals.
- [ ] Independently assess trust, provenance, expiry, and revocation paths as a separate assurance workstream.
