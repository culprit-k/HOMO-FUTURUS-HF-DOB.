#!/usr/bin/env python3
"""Build a pseudonymised DANDI-to-Allen Patch-seq asset/cell/donor crosswalk.

The result is a provisional archive-manifest join; validate additional raw NWB
assets before promoting the cohort mapping to a benchmark dataset manifest.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any


SESSION_RE = re.compile(r"(?:^|[_/])ses-([A-Za-z0-9.-]+)")
SUBJECT_RE = re.compile(r"(?:^|/)sub-([^/]+)")


def _read_csv(path: str | Path) -> list[dict[str, str]]:
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def _assets(payload: Any) -> list[dict[str, Any]]:
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in ("results", "assets"):
            value = payload.get(key)
            if isinstance(value, list):
                return value
    raise ValueError("DANDI manifest must be an asset list or contain a results/assets list")


def _identifier_maps(
    metadata_rows: list[dict[str, str]],
    ephys_rows: list[dict[str, str]],
) -> tuple[dict[str, list[dict[str, str]]], set[str]]:
    by_nwb_id: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in metadata_rows:
        nwb_id = (row.get("nwb_id") or "").strip()
        if nwb_id:
            by_nwb_id[nwb_id].append(row)
    ephys_specimens = {
        (row.get("specimen_id") or "").strip()
        for row in ephys_rows
        if (row.get("specimen_id") or "").strip()
    }
    return by_nwb_id, ephys_specimens


def build_crosswalk(
    dandi_payload: Any,
    metadata_rows: list[dict[str, str]],
    ephys_rows: list[dict[str, str]],
    *,
    dandiset_id: str,
    version: str,
) -> dict[str, Any]:
    assets = _assets(dandi_payload)
    by_nwb_id, ephys_specimens = _identifier_maps(metadata_rows, ephys_rows)

    provisional: list[dict[str, Any]] = []
    for asset in assets:
        path = str(asset.get("path") or "")
        asset_id = str(asset.get("asset_id") or asset.get("identifier") or asset.get("id") or "")
        is_nwb = path.lower().endswith((".nwb", ".nwb.gz"))
        session_match = SESSION_RE.search(path)
        subject_match = SUBJECT_RE.search(path)
        session_id = session_match.group(1) if session_match else ""
        subject_token = subject_match.group(1) if subject_match else ""

        rows = by_nwb_id.get(session_id, []) if is_nwb and session_id else []
        if not is_nwb:
            status = "not_nwb"
        elif not session_id:
            status = "missing_session_token"
        elif not rows:
            status = "no_nwb_id_match"
        elif len(rows) > 1:
            specimen_donor_pairs = {
                ((row.get("specimen_id_x") or "").strip(), (row.get("Donor") or "").strip())
                for row in rows
            }
            if len(specimen_donor_pairs) == 1 and all(specimen_donor_pairs.pop()):
                status = "matched_duplicate_metadata_rows_collapsed"
            else:
                status = "ambiguous_nwb_id_match"
        else:
            row = rows[0]
            if not (row.get("specimen_id_x") or "").strip() or not (row.get("Donor") or "").strip():
                status = "matched_incomplete_metadata"
            else:
                status = "matched"

        row = rows[0] if rows and status in ("matched", "matched_duplicate_metadata_rows_collapsed") else {}
        specimen_id = (row.get("specimen_id_x") or "").strip()
        donor_id = (row.get("Donor") or "").strip()
        provisional.append({
            "asset_id": asset_id,
            "path": path,
            "size_bytes": asset.get("size"),
            "is_nwb": is_nwb,
            "session_id": session_id,
            "subject_token": subject_token,
            "match_status": status,
            "metadata_rows_matched": len(rows),
            "specimen_id": specimen_id if status in ("matched", "matched_duplicate_metadata_rows_collapsed") else "",
            "donor_id": donor_id if status in ("matched", "matched_duplicate_metadata_rows_collapsed") else "",
            "has_ephys": (row.get("Has_ephys") or "").strip().lower() == "true" if status in ("matched", "matched_duplicate_metadata_rows_collapsed") else None,
            "transcriptomic_annotation_available": bool((row.get("Transcriptomic_type ") or "").strip()) if status in ("matched", "matched_duplicate_metadata_rows_collapsed") else False,
            "ephys_feature_row_match": specimen_id in ephys_specimens if status in ("matched", "matched_duplicate_metadata_rows_collapsed") else False,
        })

    subject_values = sorted({row["subject_token"] for row in provisional if row["subject_token"]})
    matched_subject_values = sorted({
        row["subject_token"] for row in provisional
        if row["match_status"] in ("matched", "matched_duplicate_metadata_rows_collapsed") and row["subject_token"]
    })
    cell_values = sorted({row["specimen_id"] for row in provisional if row["specimen_id"]})
    donor_values = sorted({row["donor_id"] for row in provisional if row["donor_id"]})
    subject_labels = {value: f"participant_{index + 1:04d}" for index, value in enumerate(subject_values)}
    cell_labels = {value: f"cell_{index + 1:04d}" for index, value in enumerate(cell_values)}
    donor_labels = {value: f"donor_{index + 1:04d}" for index, value in enumerate(donor_values)}

    asset_records = []
    cell_accumulator: dict[str, dict[str, Any]] = {}
    for row in provisional:
        matched = row["match_status"] in ("matched", "matched_duplicate_metadata_rows_collapsed")
        cell_label = cell_labels.get(row["specimen_id"], "") if matched else ""
        donor_label = donor_labels.get(row["donor_id"], "") if matched else ""
        subject_label = subject_labels.get(row["subject_token"], "") if row["subject_token"] else ""
        asset_records.append({
            "asset_id": row["asset_id"],
            "size_bytes": row["size_bytes"],
            "asset_type": "nwb" if row["is_nwb"] else "other",
            "subject_group": subject_label,
            "cell_group": cell_label,
            "donor_group": donor_label,
            "crosswalk_status": row["match_status"],
            "metadata_rows_matched": row["metadata_rows_matched"],
            "has_ephys": row["has_ephys"],
            "transcriptomic_annotation_available": row["transcriptomic_annotation_available"],
            "ephys_feature_row_match": row["ephys_feature_row_match"],
        })
        if matched:
            item = cell_accumulator.setdefault(row["specimen_id"], {
                "cell_group": cell_label,
                "donor_group": donor_label,
                "subject_groups": set(),
                "asset_count": 0,
                "session_count": set(),
                "has_ephys": bool(row["has_ephys"]),
                "transcriptomic_annotation_available": bool(row["transcriptomic_annotation_available"]),
                "ephys_feature_row_match": bool(row["ephys_feature_row_match"]),
            })
            if subject_label:
                item["subject_groups"].add(subject_label)
            item["asset_count"] += 1
            if row["session_id"]:
                item["session_count"].add(row["session_id"])

    cell_records = []
    for specimen_id, item in sorted(cell_accumulator.items(), key=lambda pair: pair[1]["cell_group"]):
        cell_records.append({
            "cell_group": item["cell_group"],
            "donor_group": item["donor_group"],
            "subject_groups": sorted(item["subject_groups"]),
            "asset_count": item["asset_count"],
            "session_count": len(item["session_count"]),
            "has_ephys": item["has_ephys"],
            "transcriptomic_annotation_available": item["transcriptomic_annotation_available"],
            "ephys_feature_row_match": item["ephys_feature_row_match"],
        })

    nwb_rows = [row for row in provisional if row["is_nwb"]]
    matched_nwb_rows = [
        row for row in nwb_rows
        if row["match_status"] in ("matched", "matched_duplicate_metadata_rows_collapsed")
    ]
    status_counts: dict[str, int] = defaultdict(int)
    for row in nwb_rows:
        status_counts[row["match_status"]] += 1
    has_ephys_true_specimens = {
        row["specimen_id"] for row in matched_nwb_rows if row["has_ephys"] is True
    }
    has_ephys_false_specimens = {
        row["specimen_id"] for row in matched_nwb_rows if row["has_ephys"] is False
    }
    has_ephys_true_donors = {
        row["donor_id"] for row in matched_nwb_rows if row["has_ephys"] is True
    }
    has_ephys_false_donors = {
        row["donor_id"] for row in matched_nwb_rows if row["has_ephys"] is False
    }
    has_ephys_true_subjects = {
        row["subject_token"] for row in matched_nwb_rows if row["has_ephys"] is True and row["subject_token"]
    }

    metadata_specimens = {
        (row.get("specimen_id_x") or "").strip()
        for row in metadata_rows
        if (row.get("specimen_id_x") or "").strip()
    }
    metadata_donors = {
        (row.get("Donor") or "").strip()
        for row in metadata_rows
        if (row.get("Donor") or "").strip()
    }
    metadata_nwb_ids = {
        (row.get("nwb_id") or "").strip()
        for row in metadata_rows
        if (row.get("nwb_id") or "").strip()
    }
    feature_columns = max((len(row) for row in ephys_rows), default=0) - 1
    ephys_feature_specimens = {
        (row.get("specimen_id") or "").strip()
        for row in ephys_rows
        if (row.get("specimen_id") or "").strip()
    }
    metadata_has_ephys_rows = [
        row for row in metadata_rows
        if (row.get("Has_ephys") or "").strip().lower() == "true"
    ]
    summary = {
        "schema_version": "hf_neuro_dandi_crosswalk_0.1",
        "dandiset_id": dandiset_id,
        "version": version,
        "asset_count_total": len(assets),
        "nwb_asset_count": len(nwb_rows),
        "nwb_assets_with_session_token": sum(bool(row["session_id"]) for row in nwb_rows),
        "nwb_assets_matched": status_counts.get("matched", 0) + status_counts.get("matched_duplicate_metadata_rows_collapsed", 0),
        "nwb_assets_duplicate_metadata_rows_collapsed": status_counts.get("matched_duplicate_metadata_rows_collapsed", 0),
        "nwb_assets_unmatched": sum(
            count for status, count in status_counts.items()
            if status in ("missing_session_token", "no_nwb_id_match")
        ),
        "nwb_assets_ambiguous": status_counts.get("ambiguous_nwb_id_match", 0),
        "nwb_assets_with_incomplete_metadata": status_counts.get("matched_incomplete_metadata", 0),
        "matched_assets_has_ephys_true": sum(row["has_ephys"] is True for row in matched_nwb_rows),
        "matched_assets_has_ephys_false": sum(row["has_ephys"] is False for row in matched_nwb_rows),
        "unique_cells_has_ephys_true": len(has_ephys_true_specimens),
        "unique_cells_has_ephys_false": len(has_ephys_false_specimens),
        "unique_donors_has_ephys_true": len(has_ephys_true_donors),
        "unique_donors_has_ephys_false": len(has_ephys_false_donors),
        "unique_subject_folders_has_ephys_true": len(has_ephys_true_subjects),
        "unique_subject_folders_observed": len(subject_values),
        "unique_subject_folders_matched": len(matched_subject_values),
        "unique_cell_specimens_matched": len(cell_values),
        "unique_donors_matched": len(donor_values),
        "matched_cells_with_ephys_feature_row": sum(bool(row["ephys_feature_row_match"]) for row in cell_records),
        "metadata_table_rows": len(metadata_rows),
        "metadata_unique_specimens": len(metadata_specimens),
        "metadata_unique_donors": len(metadata_donors),
        "metadata_unique_nwb_ids": len(metadata_nwb_ids),
        "metadata_rows_with_has_ephys_true": len(metadata_has_ephys_rows),
        "ephys_feature_table_rows": len(ephys_rows),
        "ephys_feature_unique_specimens": len(ephys_feature_specimens),
        "ephys_feature_columns": feature_columns,
        "raw_identifiers_exported": False,
        "source_license_note": "Allen Institute Software License with non-commercial restriction; original metadata is not redistributed.",
        "interpretation_limit": "Manifest crosswalk based on the session token in the version-pinned DANDI asset path matching Allen nwb_id. Two NWB files were independently parsed to verify that NWBFile.session_id equals this token. Expand validation across assets before treating this as a complete cohort manifest."
    }
    return {"summary": summary, "asset_records": asset_records, "cell_records": cell_records}


def write_outputs(result: dict[str, Any], output_dir: str | Path) -> None:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(
        json.dumps(result["summary"], indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    for key, filename in (
        ("asset_records", "asset_manifest.csv"),
        ("cell_records", "cell_donor_manifest.csv"),
    ):
        rows = result[key]
        if not rows:
            (out / filename).write_text("", encoding="utf-8")
            continue
        with (out / filename).open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            for row in rows:
                clean = {
                    key: ";".join(value) if isinstance(value, (set, list, tuple)) else value
                    for key, value in row.items()
                }
                writer.writerow(clean)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dandi-manifest", required=True)
    parser.add_argument("--allen-metadata", required=True)
    parser.add_argument("--allen-ephys", required=True)
    parser.add_argument("--dandiset-id", default="000636")
    parser.add_argument("--version", required=True)
    parser.add_argument("--archive-reported-assets", type=int, default=None)
    parser.add_argument("--archive-reported-cells", type=int, default=None)
    parser.add_argument("--archive-reported-subjects", type=int, default=None)
    parser.add_argument("--output-dir", default="reports/dandi-crosswalk")
    args = parser.parse_args()

    payload = json.loads(Path(args.dandi_manifest).read_text(encoding="utf-8"))
    metadata_rows = _read_csv(args.allen_metadata)
    ephys_rows = _read_csv(args.allen_ephys)
    result = build_crosswalk(
        payload,
        metadata_rows,
        ephys_rows,
        dandiset_id=args.dandiset_id,
        version=args.version,
    )
    result["summary"]["archive_reported_counts"] = {
        "assets": args.archive_reported_assets,
        "cells": args.archive_reported_cells,
        "subjects": args.archive_reported_subjects,
    }
    if args.archive_reported_assets is not None:
        result["summary"]["asset_count_difference_vs_archive"] = (
            result["summary"]["asset_count_total"] - args.archive_reported_assets
        )
    if args.archive_reported_cells is not None:
        result["summary"]["cell_count_difference_vs_archive"] = (
            result["summary"]["unique_cell_specimens_matched"] - args.archive_reported_cells
        )
    if args.archive_reported_subjects is not None:
        result["summary"]["subject_count_difference_vs_archive"] = (
            result["summary"]["unique_subject_folders_matched"] - args.archive_reported_subjects
        )
    write_outputs(result, args.output_dir)
    print(json.dumps(result["summary"], indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
