# Clean-checkout verification record — 2026-12-05

Tested a detached clean checkout of `3af44d8c5af41c5bef73d341059e5c1998b4d31b` using Python 3.11.9 on Windows AMD64 with the pinned reproduction environment. The checkout remained clean after execution. All checks below exited successfully.

| Verification | Actual result |
|---|---|
| Historical archive member digests | 34/34, plus original manifest bytes |
| Git checkout manifest | 35/35 |
| Transport mapping | 18 identical, 16 exact CRLF-to-LF differences |
| Archived external ZIP digest | Matches archived GitHub artifact metadata |
| Admission controls on Git checkout | 10/10 expected dispositions, byte-identical to prior results |
| Admission controls on separately extracted original-byte archive | 10/10 expected dispositions, same JSON results |
| Existing agreement comparator on Git checkout | 72/72 semantic matches, all four source hashes, diagnostics and totals match |
| Existing agreement comparator on original-byte archive | Identical original comparison JSON and raw SHA-256 |

The joined comparison reports differ only in `independent_summary_sha256` because that field records the different known bytes of `independent/raw/summary.json`. No semantic discrepancy was observed. Neither comparison is a new evaluation of the 72 fixture cases.

## Recorded outputs

- `verification-results.json`: raw verifier output, SHA-256 `0b72a081b11dabcb725b5a6b70932ac15c0f9745f7e116aa3e27b967c3c74eab`.
- Admission output SHA-256 `d6b192177537ff888725327799ec0bb85abaf15c8abde70904e44013ff62b851` (same as `../admission/pinned-controls.json`; no duplicate needed).
- Git-checkout comparison output SHA-256 `d585042dbfd9a370d91f57f408633f661ddeb5601df00750205c9f93fbfc1303` (Windows output line endings).
- Historical comparison output SHA-256 `a46bb139528654c7bac2e772926d406c6503e1ca17aa746928a7abc859a47a1f` (same as the preserved original comparison).

The original evidence, historical manifest, admission evidence, agreement comparator, and normative fixtures were not changed. No independently authored evaluator or production trust validation is claimed.
