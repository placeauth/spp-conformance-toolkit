"""Read-only verification of the two preserved archive representations."""

import hashlib
import json
import re
import sys
from pathlib import Path, PurePosixPath
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
INTEGRITY = ROOT / "integrity"


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def manifest(data):
    records = {}
    for line in data.decode("utf-8-sig").splitlines():
        digest, name = line.split("  ", 1)
        path = PurePosixPath(name)
        if not re.fullmatch(r"[0-9a-f]{64}", digest) or path.is_absolute() or ".." in path.parts or "\\" in name or name in records:
            raise ValueError(f"Invalid manifest entry: {name}")
        records[name] = digest
    return records


def verify():
    historical_bytes = (ROOT / "SHA256SUMS.txt").read_bytes()
    historical = manifest(historical_bytes)
    checkout = manifest((INTEGRITY / "GIT-SHA256SUMS.txt").read_bytes())
    if len(historical) != 34 or set(checkout) != set(historical) | {"SHA256SUMS.txt"}:
        raise ValueError("Manifest coverage differs")
    records = json.loads((ROOT / "admission/archive-integrity.json").read_text(encoding="utf-8-sig"))
    transport = {row["path"]: row for row in records}
    if len(records) != len(transport) or set(transport) != set(historical):
        raise ValueError("Historical comparison coverage differs")
    archive = INTEGRITY / "historical-byte-archive.zip"
    archive_digest = (INTEGRITY / "ARCHIVE-SHA256.txt").read_text(encoding="ascii").strip()
    if sha256(archive.read_bytes()) != archive_digest:
        raise ValueError("Original-byte archive digest mismatch")
    with ZipFile(archive) as z:
        names = z.namelist()
        if len(names) != len(set(names)) or set(names) != set(checkout):
            raise ValueError("Archived member coverage differs")
        if z.read("SHA256SUMS.txt") != historical_bytes:
            raise ValueError("Historical manifest bytes differ")
        identical, converted = [], []
        for name, expected in checkout.items():
            current = (ROOT / name).read_bytes()
            if sha256(current) != expected:
                raise ValueError(f"Git-checkout checksum mismatch: {name}")
            if name == "SHA256SUMS.txt":
                continue
            original = z.read(name)
            if sha256(original) != historical[name]:
                raise ValueError(f"Historical checksum mismatch: {name}")
            record = transport[name]
            if record["declared_sha256"] != historical[name] or record["original_sha256"] != historical[name] or record["pinned_sha256"] != expected:
                raise ValueError(f"Prior comparison digest mismatch: {name}")
            if current == original:
                identical.append(name)
            elif record["exact_crlf_to_lf"] is True and original.replace(b"\r\n", b"\n") == current:
                converted.append(name)
            else:
                raise ValueError(f"Unexplained transport difference: {name}")
        if len(identical) != 18 or len(converted) != 16:
            raise ValueError("Historical transport mapping differs")
        metadata = json.loads(z.read("external/artifact-metadata.json"))
        external_zip = z.read("external/placeauth-mutation-report.zip")
        if metadata["digest"] != "sha256:" + sha256(external_zip):
            raise ValueError("External artifact digest mismatch")
    return {"verified": True, "historical_manifest_entries": len(historical), "git_manifest_entries": len(checkout),
            "identical": identical, "crlf_to_lf": converted, "historical_archive_sha256": archive_digest,
            "external_artifact_sha256": sha256(external_zip)}


if __name__ == "__main__":
    try:
        print(json.dumps(verify(), indent=2))
    except (OSError, ValueError, KeyError) as exc:
        print(json.dumps({"verified": False, "error": str(exc)}))
        sys.exit(1)
