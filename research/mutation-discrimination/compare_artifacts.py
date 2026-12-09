#!/usr/bin/env python3
"""Compare archived external and independent PlaceAuth mutation-run artifacts."""
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import uuid


RUNS = ("baseline", "M01", "M02", "M03")
NONDETERMINISTIC_FIELDS = ("decision_id", "evaluated_at")


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def normalize_result(value):
    """Normalize only evaluator-generated identity and wall-clock fields."""
    if not isinstance(value, dict):
        return value
    clean = dict(value)
    if "decision_id" in clean:
        clean["decision_id"] = "<generated-decision-id>"
    if "evaluated_at" in clean:
        clean["evaluated_at"] = "<generated-evaluation-time>"
    return clean


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("external", type=Path, help="extracted external artifact directory")
    parser.add_argument("independent", type=Path, help="independent raw results directory")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    ext, ind = args.external, args.independent
    ext_summary, ind_summary = read(ext / "summary.json"), read(ind / "summary.json")
    inputs_match = read(ext / "inputs.json") == read(ind / "inputs.json")
    runs = {}
    pins_match = all(ext_summary.get(key) == ind_summary.get(key) for key in ("toolkit", "upstream"))
    statuses_complete = ext_summary.get("status") == ind_summary.get("status") == "complete"
    all_ok = inputs_match and pins_match and statuses_complete
    for name in RUNS:
        er, ir = read(ext / f"{name}.results.json"), read(ind / f"{name}.results.json")
        ed, id_ = read(ext / f"{name}.report.json"), read(ind / f"{name}.report.json")
        case_rows = []
        case_ids = sorted(set(er) | set(ir))
        raw_fields_differ = {field: 0 for field in NONDETERMINISTIC_FIELDS}
        for case_id in case_ids:
            left, right = er.get(case_id), ir.get(case_id)
            for field in NONDETERMINISTIC_FIELDS:
                if isinstance(left, dict) and isinstance(right, dict) and field in left and field in right and left[field] != right[field]:
                    raw_fields_differ[field] += 1
            semantic_match = case_id in er and case_id in ir and normalize_result(left) == normalize_result(right)
            case_rows.append({"case_id": case_id, "semantic_match": semantic_match})
        diagnostics_match = ed == id_
        source_hash_match = ext_summary["runs"][name]["source_sha256"] == ind_summary["runs"][name]["source_sha256"]
        totals_match = all(ext_summary["runs"][name].get(key) == ind_summary["runs"][name].get(key)
                           for key in ("passed", "failed", "detecting_fixtures"))
        run_ok = (len(case_rows) == 18 and all(row["semantic_match"] for row in case_rows)
                  and diagnostics_match and source_hash_match and totals_match)
        runs[name] = {
            "cases_compared": len(case_rows),
            "semantic_output_matches": sum(row["semantic_match"] for row in case_rows),
            "semantic_output_mismatches": [row["case_id"] for row in case_rows if not row["semantic_match"]],
            "comparator_diagnostics_match_exactly": diagnostics_match,
            "external_totals": {key: ext_summary["runs"][name][key] for key in ("passed", "failed", "detecting_fixtures")},
            "independent_totals": {key: ind_summary["runs"][name][key] for key in ("passed", "failed", "detecting_fixtures")},
            "evaluator_source_sha256_match": source_hash_match,
            "evaluator_source_sha256": ind_summary["runs"][name]["source_sha256"],
            "totals_match": totals_match,
            "generated_fields_with_different_raw_values": raw_fields_differ,
            "match": run_ok,
            "case_comparisons": case_rows,
        }
        all_ok = all_ok and run_ok

    # Independently validate generated values rather than merely discarding them.
    generated = {field: {"present_and_valid": 0, "distinct_values": 0} for field in NONDETERMINISTIC_FIELDS}
    for name in RUNS:
        result = read(ind / f"{name}.results.json")
        for value in result.values():
            if not isinstance(value, dict) or value.get("rejected") is True:
                continue
            decision_id = value.get("decision_id", "")
            try:
                uuid.UUID(decision_id.removeprefix("urn:uuid:"))
                generated["decision_id"]["present_and_valid"] += 1
            except (ValueError, AttributeError):
                all_ok = False
            stamp = value.get("evaluated_at", "")
            try:
                datetime.fromisoformat(stamp.replace("Z", "+00:00"))
                generated["evaluated_at"]["present_and_valid"] += 1
            except (ValueError, AttributeError):
                all_ok = False
    for field in NONDETERMINISTIC_FIELDS:
        values = []
        for name in RUNS:
            values.extend(v[field] for v in read(ind / f"{name}.results.json").values()
                          if isinstance(v, dict) and v.get("rejected") is not True and field in v)
        generated[field]["distinct_values"] = len(set(values))
        if len(values) != generated[field]["present_and_valid"]:
            all_ok = False

    comparison = {
        "comparison_version": 1,
        "scope": "fixture parity and diagnostics for one pinned reference evaluator; not independent evaluator validation or certification",
        "external_summary_sha256": sha256(ext / "summary.json"),
        "independent_summary_sha256": sha256(ind / "summary.json"),
        "inputs_match_exactly": inputs_match,
        "pinned_revisions_match": pins_match,
        "external_status": ext_summary.get("status"),
        "independent_status": ind_summary.get("status"),
        "both_statuses_complete": statuses_complete,
        "normalization": {
            "fields": list(NONDETERMINISTIC_FIELDS),
            "purpose": "decision UUID and evaluated_at are generated per execution; only these two fields are normalized for semantic comparison",
            "raw_outputs_preserved": True,
            "independent_generated_values": generated,
        },
        "external_python": ext_summary["python"],
        "independent_python": ind_summary["python"],
        "external_dependencies": ext_summary["dependencies"],
        "independent_dependencies": ind_summary["dependencies"],
        "runs": runs,
        "overall_match": all_ok,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(comparison, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"overall_match": all_ok, "runs": {k: {"cases": v["cases_compared"], "matches": v["semantic_output_matches"], "diagnostics": v["comparator_diagnostics_match_exactly"], "source_hash": v["evaluator_source_sha256_match"], "totals": v["totals_match"]} for k, v in runs.items()}, "generated": generated}, indent=2))
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
