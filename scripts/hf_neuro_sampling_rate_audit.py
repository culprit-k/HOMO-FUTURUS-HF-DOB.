#!/usr/bin/env python3
"""Summarise NWB sampling-rate deviations from a stated protocol reference.

Input files are JSON collection reports emitted by hf_neuro_nwb_audit.py.
The report is descriptive: rate deviations are review flags, never exclusions.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path
from typing import Any


def _rate_key(value: Any) -> str | None:
    try:
        rate = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    if not math.isfinite(rate) or rate <= 0:
        return None
    return format(rate, ".12g")


def build_report(paths: list[str | Path], expected_hz: float = 50000.0) -> dict[str, Any]:
    """Aggregate rates per NWB asset without retaining identifiers or raw data."""
    if not math.isfinite(expected_hz) or expected_hz <= 0:
        raise ValueError("expected_hz must be a finite positive number")

    files: dict[str, dict[str, Any]] = {}
    input_failures = 0
    for path in paths:
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(payload, dict) or not isinstance(payload.get("records"), list):
            raise ValueError(f"{path}: expected a collection JSON object with a records array")
        input_failures += int(payload.get("file_count_failed", 0) or 0)
        for record in payload["records"]:
            if not isinstance(record, dict):
                continue
            source = record.get("source_file") or {}
            identity = source.get("dandi_asset_id") or source.get("sha256") or source.get("file_name")
            if not identity:
                raise ValueError(f"{path}: a record has no asset ID, checksum, or file name")
            rates: set[str] = set()
            series_count = 0
            unresolved_count = 0
            by_category: dict[str, Counter[str]] = {}
            for series in record.get("series", []):
                if not isinstance(series, dict):
                    continue
                series_count += 1
                category = str(series.get("category") or "unclassified")
                rate = _rate_key((series.get("timebase") or {}).get("sampling_rate_hz"))
                if rate is None:
                    unresolved_count += 1
                    continue
                rates.add(rate)
                by_category.setdefault(category, Counter())[rate] += 1
            item = {
                "rates": rates,
                "series_count": series_count,
                "unresolved_count": unresolved_count,
                "by_category": by_category,
            }
            key = str(identity)
            if key in files:
                previous = files[key]
                if (
                    previous["rates"] != item["rates"]
                    or previous["series_count"] != item["series_count"]
                    or previous["unresolved_count"] != item["unresolved_count"]
                    or previous["by_category"] != item["by_category"]
                ):
                    raise ValueError(f"conflicting audit records for the same asset: {key}")
                continue
            files[key] = item

    rate_file_counts: Counter[str] = Counter()
    rate_series_counts: Counter[str] = Counter()
    category_rate_counts: dict[str, Counter[str]] = {}
    mixed_rate_files = 0
    unresolved_rate_files = 0
    out_of_spec_files = 0
    files_with_any_rate = 0
    files_with_expected_rate = 0
    files_with_only_expected_rate = 0
    total_series = 0
    unresolved_series = 0

    expected_key = _rate_key(expected_hz)
    assert expected_key is not None
    for item in files.values():
        rates = item["rates"]
        total_series += item["series_count"]
        unresolved_series += item["unresolved_count"]
        if rates:
            files_with_any_rate += 1
            for rate in rates:
                rate_file_counts[rate] += 1
            if expected_key in rates:
                files_with_expected_rate += 1
            if rates == {expected_key}:
                files_with_only_expected_rate += 1
            if len(rates) > 1:
                mixed_rate_files += 1
            if any(
                not math.isclose(float(rate), expected_hz, rel_tol=1e-9, abs_tol=1e-6)
                for rate in rates
            ):
                out_of_spec_files += 1
        else:
            unresolved_rate_files += 1
        for category, counts in item["by_category"].items():
            category_rate_counts.setdefault(category, Counter()).update(counts)
        for counts in item["by_category"].values():
            rate_series_counts.update(counts)

    return {
        "schema_version": "hf_neuro_sampling_rate_audit_0.1",
        "expected_sampling_rate_hz": expected_hz,
        "unique_assets_audited": len(files),
        "input_file_failures": input_failures,
        "series_count": total_series,
        "series_without_resolved_rate": unresolved_series,
        "assets_with_any_resolved_rate": files_with_any_rate,
        "assets_with_expected_rate": files_with_expected_rate,
        "assets_with_only_expected_rate": files_with_only_expected_rate,
        "assets_with_any_out_of_spec_rate": out_of_spec_files,
        "assets_with_mixed_rates": mixed_rate_files,
        "assets_with_no_resolved_rate": unresolved_rate_files,
        "asset_rate_distribution": dict(
            sorted(rate_file_counts.items(), key=lambda pair: float(pair[0]))
        ),
        "series_rate_distribution": dict(
            sorted(rate_series_counts.items(), key=lambda pair: float(pair[0]))
        ),
        "category_rate_distribution": {
            category: dict(sorted(counts.items(), key=lambda pair: float(pair[0])))
            for category, counts in sorted(category_rate_counts.items())
        },
        "interpretation": (
            "Rates differing from the stated protocol reference, mixed-rate assets, and unresolved rates "
            "require source/protocol review. They are not automatic exclusions or proof of recording error."
        ),
        "asset_identifiers_exported": False,
        "subject_identifiers_exported": False,
        "raw_signal_values_exported": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", nargs="+", help="NWB audit collection JSON reports")
    parser.add_argument("--expected-hz", type=float, default=50000.0)
    parser.add_argument("--output", default="hf_neuro_sampling_rate_audit.json")
    args = parser.parse_args()
    try:
        report = build_report(args.reports, expected_hz=args.expected_hz)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        parser.error(str(exc))
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "unique_assets_audited": report["unique_assets_audited"],
        "assets_with_any_out_of_spec_rate": report["assets_with_any_out_of_spec_rate"],
        "assets_with_mixed_rates": report["assets_with_mixed_rates"],
        "assets_with_no_resolved_rate": report["assets_with_no_resolved_rate"],
        "output": str(output),
    }, indent=2))
    return 0 if report["input_file_failures"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
