# Procedure verification (2026-12-05)

The Foundation ran the draft qualification utility against a fresh input export from the pinned 18-case toolkit and the two already-archived baseline result sets from draft research PR #2. The first was externally executed; the second was independently reproduced using the same pinned reference evaluator. This was a procedure control, not a new evaluator execution or independently authored implementation.

Actual: 18/18 and 18/18 cases passed, tool exit 0. The report records `independence_verified: false`, `execution_independence_verified: false`, and `review_status: pending`. See `control-report.json`. The original baseline outputs remain in PR #2 and were not edited.

Environment: Python 3.11.9, Windows AMD64, prior isolated reproduction environment with jsonschema 4.23.0, referencing 0.35.1 and PyYAML 6.0.2. The toolkit case contract digest is `9cbace8695aa90d5272dce481a32eebe181a660b6da174404780dcc6a77323f0`.
