# Historical archive and Git-checkout integrity

Foundation verification, 2026-12-05. This addendum resolves the evidence-custody discrepancy documented in `../admission/README.md` without editing the original archive, comparator, fixtures, or historical manifest.

Two representations are deliberately retained:

| Representation | Integrity record | Scope |
|---|---|---|
| Historical original bytes | `../SHA256SUMS.txt` | 34 original entries, including the external raw artifact ZIP |
| Git-tracked evidence | `GIT-SHA256SUMS.txt` | The same 34 paths plus the unchanged historical manifest itself |

`historical-byte-archive.zip` is a new preservation package containing the 34 files and the original manifest, sourced from the independently preserved local archive after verifying every historical digest. It is not the external GitHub Actions artifact; that original ZIP is included unchanged as a member. The preservation package has 35 members, no directory metadata, and fixed ZIP timestamps for deterministic packaging. `ARCHIVE-SHA256.txt` records its SHA-256.

The Git manifest was generated from the clean checkout of PR #2 head `9acc0af81815ec1f1973b26aba155bcd7dfc62a6`, whose historical files are unchanged from `0e788a448fd956e3d2ba48c40896b8393029a652`. The manifest records raw Git checkout bytes, not hashes obtained by normalizing arbitrary input. The 16 line-ending discrepancies are explicitly mapped in `../admission/archive-integrity.json`; all are exact CRLF-to-LF conversions, and 18 entries are identical.

## Verify from a clean clone

Run from the repository root with Python 3.11:

```sh
python research/mutation-discrimination/integrity/verify.py
python research/mutation-discrimination/admission/probe_admission.py research/mutation-discrimination
```

The verifier is read-only. It checks the two manifests' coverage, the preservation ZIP digest and member set, historical and Git-checkout hashes, the exact byte relation for each historical file, and the external ZIP hash against its archived GitHub artifact metadata. A mismatch fails verification; it does not rewrite evidence. The verifier does not cover the separate admission manifest. Check it independently from the repository root using a shell with `sha256sum` (including Git Bash):

```sh
(cd research/mutation-discrimination/admission && sha256sum -c SHA256SUMS.txt)
```

All seven admission entries must pass. The historical admission manifest at `6306d6ce2229591f15ec15d914bd328da170944b` is preserved in Git; only the admission README digest was updated for the subsequent documentation clarification, not the other six admission artifacts. The historical manifest alone is not expected to pass directly against the Git-checkout representation; it passes against the preserved ZIP contents.

Use a separate directory if the actual historical file bytes are needed. Do not extract over the repository. The preservation package does not establish provenance beyond the existing evidence record, does not certify authenticity by itself, and does not rerun the evaluator. Structural admission and semantic comparator agreement remain separate checks.
