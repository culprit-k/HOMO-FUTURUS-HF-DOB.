#!/usr/bin/env python3
"""Command-line inventory and bounded QC for locally downloaded NWB assets."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import sys

# Make direct execution (python scripts/hf_neuro_nwb_audit.py) work from any cwd.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.neuroscience.nwb_audit import (
    DandisetProvenance,
    NWBAuditConfig,
    audit_many_nwb_files,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", help="NWB files to inspect; pass explicit paths")
    parser.add_argument("--dandiset-id", required=True)
    parser.add_argument("--version", required=True, help="Exact DANDI version, not latest")
    parser.add_argument("--version-doi", required=True, help="Version DOI URL")
    parser.add_argument("--license", default="not_recorded")
    parser.add_argument("--access-information", default="not_recorded")
    parser.add_argument(
        "--asset-id", action="append", dest="asset_ids",
        help="DANDI asset UUID for each path, in path order; repeat once per path",
    )
    parser.add_argument("--scan-signal-data", action="store_true")
    parser.add_argument("--max-sample-points", type=int, default=10000)
    parser.add_argument("--output", default="hf_neuro_nwb_audit.json")
    parser.add_argument("--csv-output", default="hf_neuro_nwb_audit.csv")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    provenance = DandisetProvenance(
        dandiset_id=args.dandiset_id,
        version=args.version,
        version_doi=args.version_doi,
        license=args.license,
        access_information=args.access_information,
    )
    config = NWBAuditConfig(
        scan_signal_data=args.scan_signal_data,
        max_sample_points=args.max_sample_points,
    )
    try:
        result = audit_many_nwb_files(
            args.paths, provenance, config, asset_ids=args.asset_ids
        )
    except (ValueError, RuntimeError) as exc:
        print(f"Audit configuration error: {exc}", file=sys.stderr)
        return 2

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    csv_output = Path(args.csv_output)
    csv_output.parent.mkdir(parents=True, exist_ok=True)
    columns = [
        "file_name", "dandi_asset_id", "sha256", "subject_id", "species",
        "response_count", "stimulus_count", "matched_sweep_count", "qc_status", "qc_flags",
    ]
    with csv_output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for record in result["records"]:
            writer.writerow({
                "file_name": record["source_file"]["file_name"],
                "dandi_asset_id": record["source_file"].get("dandi_asset_id") or "",
                "sha256": record["source_file"]["sha256"],
                "subject_id": record["subject"].get("subject_id", ""),
                "species": record["subject"].get("species", ""),
                "response_count": record["summary"]["current_clamp_response_count"],
                "stimulus_count": record["summary"]["current_clamp_stimulus_count"],
                "matched_sweep_count": len(record["summary"]["matched_current_clamp_sweep_ids"]),
                "qc_status": record["qc"]["status"],
                "qc_flags": ";".join(record["qc"]["flags"]),
            })

    print(json.dumps({
        "file_count_requested": result["file_count_requested"],
        "file_count_inspected": result["file_count_inspected"],
        "file_count_failed": result["file_count_failed"],
        "json_output": str(output),
        "csv_output": str(csv_output),
    }, indent=2))
    return 0 if result["file_count_failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
