# Independent evaluator qualification framework (draft)

Foundation research proposal, 2026-12-05. This is a bounded qualification process for independently authored SPP 0.1 evaluators, not a certification program or a change to the protocol.

## Contract and scope

- Toolkit revision: `6bf6a3b2126e9796a7848fb4d22dd3e9d3e2acfc`.
- Normative upstream working draft and schemas: `4eb3aa9687211ba59921940d4a2ea097b6ff92b6`.
- Initial suite: 18 cases (14 decision responses, four explicit rejection markers). Use the pinned toolkit's unmodified fixture input and comparator. Expected values are public; this is not blind testing.
- Implementations may be in any language. They must not invoke, wrap, copy, or delegate evaluation to the Foundation reference evaluator if entering the independently authored track. Sharing published normative specifications and schemas is expected; disclose any reuse of evaluation logic.
- The adapter's `{"rejected":true}` representation is a test convention, not a normative wire-format response. Synthetic verified authorizations are supplied by the fixture, not verified by the test. No identity assurance, transport, enforcement, admission, physical safety, or production readiness is qualified.

## Workflow

1. Obtain the pinned toolkit and record the evaluator's repository, immutable revision, license or review access, author/maintainer, dependencies, build instructions, and declared implementation origin.
2. Export the toolkit input with `python toolkit.py export /path/to/work/inputs.json`. Use isolated evaluator checkouts and one documented environment. Do not modify the fixtures or reference them programmatically as an answer oracle.
3. Execute the evaluator adapter twice against that exact input, independently, preserving raw outputs, command lines, exit status, and runtime metadata. An archived reference baseline may exercise the procedure but is never evidence of independent authorship.
4. Check each execution with `python toolkit.py check /path/to/work/run-1.json --implementation "Name at revision" --report /path/to/work/report-1.json` (repeat for run 2). Preserve both machine-readable reports.
5. Run `python research/evaluator-qualification/qualify.py /path/to/work/inputs.json /path/to/work/run-1.json /path/to/work/run-2.json --implementation "Name at revision" --report /path/to/work/qualification.json`. This checks input identity and reruns the same comparator on both outputs; it does not inspect or execute the evaluator source.
6. Submit the declaration and raw artifacts listed in [submission checklist](SUBMISSION.md). A Foundation reviewer independently reruns the submitted commands in a fresh environment, verifies source provenance and hashes, then records discrepancies and disposition.

## Dispositions

| Result | Meaning |
|---|---|
| Technical subset pass | Both complete runs pass all 18 pinned cases; provenance review and independent rerun are still pending. |
| Requires review | A missing artifact, incomplete run, declared dependency difference, or discrepancy needs explanation. |
| Technical subset fail | One or more included cases failed; provide the exact diagnostics, do not suppress cases or replace outputs. |
| Independent subset reproduced | Foundation reviewer confirms independent authorship evidence, two repeatable valid results, and reproducible execution at pinned revisions. This remains limited to the tested subset. |

Optional output fields can reflect toolkit profile assumptions. Classify differences before interpreting them as normative nonconformance; preserve raw data and do not silently normalize values. Generated decision IDs, timestamps and explanatory prose may differ across runs when schema-valid; the existing comparator retains its checks for decision binding and per-run ID uniqueness. Technical checks do not establish the independence of authorship, and agreement with the reference evaluator does not establish universal SPP conformance.

## Follow-on work

Candidate fixture additions belong in a separate proposal with explicit specification clauses, boundary cases, positive and negative expectations, independent review, version bump and migration guidance. Prioritize hierarchy and precedence, selector types, wildcard and action-family boundaries, obligations and conditional grants, and invalid input handling. Do not change the existing suite or comparator in this research branch.
