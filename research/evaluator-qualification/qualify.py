"""Recheck two result sets against the unmodified pinned toolkit contract."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import toolkit

TOOLKIT_REVISION = "6bf6a3b2126e9796a7848fb4d22dd3e9d3e2acfc"
SUITE_DIGEST = "9cbace8695aa90d5272dce481a32eebe181a660b6da174404780dcc6a77323f0"

def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"Duplicate JSON key: {key}")
        obj[key] = value
    return obj


def load(path):
    raw = Path(path).read_bytes()
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_object), hashlib.sha256(raw).hexdigest()


def qualify(inputs, first, second, implementation):
    version, cases = toolkit.cases()
    digest = toolkit.digest_cases(cases)
    if version != "0.1.0" or digest != SUITE_DIGEST or len(cases) != 18:
        raise ValueError("Toolkit case contract differs from pinned suite")
    bundle, input_hash = load(inputs)
    expected = {"suite_version": version, "upstream_commit": toolkit.UPSTREAM,
                "suite_sha256": digest, "cases": [{k: v for k, v in c.items() if k != "expected"} for c in cases]}
    if bundle != expected:
        raise ValueError("Input bundle differs from pinned toolkit export")
    if Path(first).resolve() == Path(second).resolve():
        raise ValueError("Provide two separate result files")
    runs = []
    for path in (first, second):
        responses, result_hash = load(path)
        rows = toolkit.compare(cases, responses)
        passed = sum(row["status"] == "pass" for row in rows)
        runs.append({"results_sha256": result_hash, "total": len(rows), "passed": passed,
                     "failed": len(rows)-passed, "results": rows})
    passed = all(r["failed"] == 0 for r in runs)
    return {"implementation": implementation, "toolkit_contract_revision": TOOLKIT_REVISION,
            "suite_version": version, "upstream_commit": toolkit.UPSTREAM,
            "suite_sha256": digest, "input_sha256": input_hash, "runs": runs,
            "technical_subset_pass": passed, "independence_verified": False,
            "execution_independence_verified": False, "review_status": "pending",
            "scope": "two result sets; offline pinned evaluator subset; not certification"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs"); parser.add_argument("first"); parser.add_argument("second")
    parser.add_argument("--implementation", required=True); parser.add_argument("--report", required=True)
    args = parser.parse_args()
    try:
        report = qualify(args.inputs, args.first, args.second, args.implementation)
        with Path(args.report).open("x", encoding="utf-8") as output:
            json.dump(report, output, indent=2)
            output.write("\n")
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.exit(2, f"Qualification input error: {exc}\n")
    return 0 if report["technical_subset_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
