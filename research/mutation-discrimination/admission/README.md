# Bounded evidence admission — independent Foundation verification

Verification date: 2026-12-05. Contributor: Noah Ellis ([original revision](https://github.com/hippoley/SpatialRuntime/commit/bbbcc630f2f091a66cea2523619649f0bc962bd5)). The two Python files are imported without modification; their commit preserves his author identity. The Foundation independently reviewed and executed the controls below.

## Scope and review

The admission module is a separate structural preflight for the four archived result sets. It checks declared toolkit/upstream pins, completion status, exactly the fixed case IDs in each run, explicit rejection shape, duplicate JSON keys, UUID parseability and per-run uniqueness, and timezone-bearing timestamps. The probe makes temporary copies for each control; neither original evidence nor the agreement comparator is modified. Reviewed both source files before execution. They use only Python's standard library and local filesystem access; no network or subprocess calls appear in either module.

The module deliberately does **not** establish artifact authenticity, verify actual revision identity or source hashes against the declared summary, check all semantic output fields, adjudicate comparator agreement, or establish normative SPP conformance. UUID parsing does not require a particular UUID version or canonical URN representation; timestamps are not checked for freshness. Duplicate UUID checks are per run, not across runs. The first malformed file can end the scan, rather than exhaustively collecting every error. Metadata comparison is descriptive, not an admission gate; absent platform metadata is unknown. These boundaries are appropriate for a bounded research-stage preflight, not a general-purpose evidence trust policy.

## Pinned inputs and source integrity

- Target PR #2 head: `0e788a448fd956e3d2ba48c40896b8393029a652`.
- Original toolkit fixture contract: `6bf6a3b2126e9796a7848fb4d22dd3e9d3e2acfc`.
- Reference upstream: `4eb3aa9687211ba59921940d4a2ea097b6ff92b6`.
- Contributor source: `bbbcc630f2f091a66cea2523619649f0bc962bd5`.
- `admit_evidence.py` SHA-256: `ce690762aad078fdc5ed219feadfbe3734d23f787be1ed785d2544c3440a21b1`.
- `probe_admission.py` SHA-256: `44bba95629bbc47c2021b077bc1be6be15d2eba1f69d33e7165afb6347d6370a`.
- `fixtures/cases.json` SHA-256: `61574ab4005b3618f1c1e1d56cca78d9bc264309b8ab46afb7b52b6d54cd9c9b`.

The fixture contract was obtained directly from the original Git object. The ordered case IDs exactly match the module's 18 expected IDs; the four explicitly rejected cases exactly match its rejection set. See [fixture-contract.json](fixture-contract.json).

## Pre-existing archive discrepancy

Before any control execution, the detached target checkout failed its historical raw-byte manifest for 16 of 34 entries. The original local working archive passed all 34 entries. Further byte-level checks established that **all 16 discrepancies are exact CRLF-to-LF conversions**, with no other byte differences; the remaining 18 entries were byte-identical. This includes the raw ZIP and externally extracted result files, which matched their manifest. The original manifest and all original files remain untouched. See [archive-integrity.json](archive-integrity.json) for declared, pinned and original hashes of every entry.

To separate this historical transport discrepancy from admission behavior, the Foundation ran every control twice: against a detached checkout of the exact PR head, and against a separate copy of the original working archive that matches the historical manifest. Both sets of output were byte-identical. The old raw-byte manifest discrepancy is **not** remedied by structural admission; future archive custody work should preserve exact bytes in Git or explicitly distinguish original-byte and transport-normalized manifests. This verification does not claim the pinned checkout passes the original manifest.

**Subsequent custody addendum:** the [historical-byte and Git-checkout integrity addendum](../integrity/README.md) preserves the original bytes separately and supplies a Git-checkout manifest. Its [verification record](../integrity/VERIFICATION.md) reports 34/34 historical entries, 35/35 Git-checkout entries, and the exact 18-identical / 16-CRLF-to-LF mapping. The historical limitation above describes the earlier checkout, not an unresolved custody discrepancy in the later preservation package. These checks remain distinct from structural admission, agreement, artifact authenticity and normative conformance.

## Independent execution

Environment: Python 3.11.9 (MSC v.1938 64-bit AMD64), Windows-10-10.0.26300-SP0, AMD64, isolated existing reproduction virtual environment; no additional dependencies were installed. Installed versions: attrs 24.2.0, jsonschema 4.23.0, jsonschema-specifications 2024.10.1, PyYAML 6.0.2, referencing 0.35.1, rpds-py 0.20.1. The admission code itself uses no third-party packages.

The two detached checkouts were clean. The probe was executed using the pinned contributor source with `PYTHONDONTWRITEBYTECODE=1`, passing each isolated archive directory as its argument. Both commands exited 0. The original archive was not mutated.

| Control | Actual | Diagnostic |
|---|---|---|
| C00 unchanged evidence | Admitted | No admission errors |
| C01 changed declared toolkit revision | Rejected | revision mismatch: toolkit (both archives) |
| C02 substituted fixture identity | Rejected | baseline: case identity mismatch (both archives) |
| C03 duplicate generated UUID | Rejected | baseline/nearest-deny: duplicate UUID |
| C04 malformed generated UUID | Rejected | baseline/inheritance: invalid generated field |
| C05 timezone-free timestamp | Rejected | baseline/inheritance: invalid generated field |
| C06 changed dependency declaration | Admitted | dependencies match=false, separate from admission |
| C07 duplicate JSON key | Rejected | invalid evidence: ValueError |
| C08 unexpected rejection | Rejected | baseline/nearest-deny: unexpected rejection |
| C09 missing explicit rejection | Rejected | baseline/unknown-space: expected explicit rejection |

Each of the ten observed outcomes matched its expected admission disposition in both runs. Raw machine-readable results, including individual archive diagnostics: [pinned-controls.json](pinned-controls.json) and [original-controls.json](original-controls.json).

Baseline Python metadata differs (external 3.11.18 / independent 3.11.9); declared dependency versions match. C06 changes only the independent declaration of jsonschema to 0.0.0; it does not install that version and is not a dependency execution test. Admission remains true and dependency metadata match becomes false. Both archives lack platform metadata; `external`, `independent` and `match` remain JSON null, not inferred from the current host. The host description above describes this control execution only.

## Reproduction

From an isolated clone of this research branch, use Python 3.11:

```sh
python research/mutation-discrimination/admission/probe_admission.py research/mutation-discrimination
```

For the exact original verification, check out the target and contributor revisions independently in separate directories, and pass the target's research archive path to the contributor's probe. The original-byte repeat requires an independently preserved original archive matching the historical manifest; a fresh checkout alone is insufficient. Check the exit status and compare all ten records with the raw output files. The separate `SHA256SUMS.txt` in this directory covers the admission verification artifacts, including this README. Verify it separately from the historical/Git-checkout integrity verifier; from the repository root in a shell with `sha256sum` (including Git Bash):

```sh
(cd research/mutation-discrimination/admission && sha256sum -c SHA256SUMS.txt)
```

All seven entries must pass. This is a read-only byte-integrity check, not an execution or authenticity claim. The pre-review manifest and README are preserved at PR head `6306d6ce2229591f15ec15d914bd328da170944b`; the current manifest changes only this README's digest to account for the documentation update. The other six digests and artifacts remain unchanged.

## Integration decision

Accept the contribution as a bounded, separate research admission preflight, with the limitations and archive discrepancy above. Do not substitute admission for the existing agreement comparator or the archived 72-case evaluator experiment. No evaluator semantics, normative fixtures, comparator or original evidence changed. This verification executed admission controls, not a new evaluator run, and does not establish broader production readiness or certification.
