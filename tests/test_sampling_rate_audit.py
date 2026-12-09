import json

import pytest

from scripts.hf_neuro_sampling_rate_audit import build_report


def write_collection(path, records, failures=0):
    path.write_text(json.dumps({"records": records, "file_count_failed": failures}), encoding="utf-8")


def record(asset_id, rates):
    return {
        "source_file": {"dandi_asset_id": asset_id, "file_name": f"{asset_id}.nwb"},
        "series": [
            {"category": "current_clamp_response", "timebase": {"sampling_rate_hz": rate}}
            for rate in rates
        ],
    }


def test_sampling_rate_audit_counts_expected_out_of_spec_mixed_and_missing(tmp_path):
    report_path = tmp_path / "collection.json"
    write_collection(report_path, [
        record("a", [50000.0, 50000.0]),
        record("b", [200000.0]),
        record("c", [50000.0, 200000.0]),
        record("d", [None]),
    ])

    result = build_report([report_path], expected_hz=50000.0)

    assert result["unique_assets_audited"] == 4
    assert result["assets_with_expected_rate"] == 2
    assert result["assets_with_only_expected_rate"] == 1
    assert result["assets_with_any_out_of_spec_rate"] == 2
    assert result["assets_with_mixed_rates"] == 1
    assert result["assets_with_no_resolved_rate"] == 1
    assert result["asset_rate_distribution"] == {"50000": 2, "200000": 2}
    assert result["series_rate_distribution"] == {"50000": 3, "200000": 2}
    assert result["asset_identifiers_exported"] is False
    assert result["raw_signal_values_exported"] is False


def test_sampling_rate_audit_deduplicates_identical_asset_records(tmp_path):
    first, second = tmp_path / "one.json", tmp_path / "two.json"
    write_collection(first, [record("same", [50000.0])])
    write_collection(second, [record("same", [50000.0])])

    result = build_report([first, second])

    assert result["unique_assets_audited"] == 1
    assert result["asset_rate_distribution"] == {"50000": 1}


def test_sampling_rate_audit_rejects_conflicting_duplicate_asset_records(tmp_path):
    first, second = tmp_path / "one.json", tmp_path / "two.json"
    write_collection(first, [record("same", [50000.0])])
    write_collection(second, [record("same", [200000.0])])

    with pytest.raises(ValueError, match="conflicting audit records"):
        build_report([first, second])


def test_sampling_rate_audit_rejects_invalid_expected_rate(tmp_path):
    path = tmp_path / "collection.json"
    write_collection(path, [record("a", [50000.0])])
    with pytest.raises(ValueError):
        build_report([path], expected_hz=0)


def test_sampling_rate_audit_requires_collection_schema(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text(json.dumps({"not_records": []}), encoding="utf-8")
    with pytest.raises(ValueError):
        build_report([path])
