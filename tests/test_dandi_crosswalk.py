from scripts.hf_neuro_dandi_crosswalk import build_crosswalk, write_outputs


def _metadata(nwb_id, specimen, donor, has_ephys="TRUE", transcript="type-A"):
    return {
        "nwb_id": str(nwb_id),
        "specimen_id_x": str(specimen),
        "Donor": donor,
        "Has_ephys": has_ephys,
        "Transcriptomic_type ": transcript,
    }


def test_dandi_crosswalk_groups_sessions_into_cells_and_donors():
    assets = [
        {"asset_id": "asset-1", "path": "sub-01/sub-01_ses-101_icephys.nwb", "size": 100},
        {"asset_id": "asset-2", "path": "sub-01/sub-01_ses-102_icephys.nwb", "size": 100},
        {"asset_id": "asset-3", "path": "sub-02/sub-02_ses-103_icephys.nwb", "size": 100},
        {"asset_id": "other", "path": "sub-02/metadata.json", "size": 10},
        {"asset_id": "missing-session", "path": "sub-03/sub-03_icephys.nwb", "size": 100},
    ]
    metadata = [
        _metadata(101, 501, "donor-A"),
        _metadata(102, 501, "donor-A"),
        _metadata(103, 502, "donor-B"),
    ]
    ephys = [{"specimen_id": "501", "feature_1": "0.1"}, {"specimen_id": "502", "feature_1": "0.2"}]

    result = build_crosswalk(assets, metadata, ephys, dandiset_id="000636", version="test")
    summary = result["summary"]

    assert summary["asset_count_total"] == 5
    assert summary["nwb_asset_count"] == 4
    assert summary["nwb_assets_matched"] == 3
    assert summary["nwb_assets_unmatched"] == 1
    assert summary["unique_subject_folders_matched"] == 2
    assert summary["unique_cell_specimens_matched"] == 2
    assert summary["unique_donors_matched"] == 2
    assert summary["matched_cells_with_ephys_feature_row"] == 2
    assert summary["matched_assets_has_ephys_true"] == 3
    assert summary["matched_assets_has_ephys_false"] == 0
    assert summary["unique_cells_has_ephys_true"] == 2

    first, second, third = result["asset_records"][:3]
    assert first["cell_group"] == second["cell_group"]
    assert first["donor_group"] == second["donor_group"]
    assert first["cell_group"] != third["cell_group"]
    assert first["subject_group"] == second["subject_group"]
    assert first["subject_group"] != third["subject_group"]
    first_cell = next(row for row in result["cell_records"] if row["cell_group"] == first["cell_group"])
    assert first_cell["asset_count"] == 2
    assert first_cell["session_count"] == 2


def test_dandi_crosswalk_flags_ambiguous_nwb_id_without_assigning_cell():
    assets = [{"asset_id": "asset-1", "path": "sub-01/sub-01_ses-101_icephys.nwb", "size": 100}]
    metadata = [
        _metadata(101, 501, "donor-A"),
        _metadata(101, 502, "donor-B"),
    ]
    result = build_crosswalk(assets, metadata, [], dandiset_id="000636", version="test")
    assert result["summary"]["nwb_assets_ambiguous"] == 1
    assert result["summary"]["unique_cell_specimens_matched"] == 0
    assert result["asset_records"][0]["crosswalk_status"] == "ambiguous_nwb_id_match"
    assert result["asset_records"][0]["cell_group"] == ""


def test_dandi_crosswalk_does_not_export_original_identifiers(tmp_path):
    assets = [{"asset_id": "asset-1", "path": "sub-private/sub-private_ses-101_icephys.nwb", "size": 100}]
    metadata = [_metadata(101, "specimen-private", "donor-private")]
    ephys = [{"specimen_id": "specimen-private", "feature_1": "0.1"}]
    result = build_crosswalk(assets, metadata, ephys, dandiset_id="000636", version="test")

    assert result["summary"]["raw_identifiers_exported"] is False
    output = tmp_path / "crosswalk"
    write_outputs(result, output)
    text = (output / "asset_manifest.csv").read_text() + (output / "cell_donor_manifest.csv").read_text()
    assert "specimen-private" not in text
    assert "donor-private" not in text
    assert "sub-private" not in text
    assert "cell_0001" in text
    assert "donor_0001" in text


def test_dandi_crosswalk_handles_missing_session_and_non_nwb_assets():
    assets = [
        {"asset_id": "no-session", "path": "sub-01/no_session.nwb", "size": 10},
        {"asset_id": "not-nwb", "path": "sub-01/metadata.json", "size": 10},
    ]
    result = build_crosswalk(assets, [], [], dandiset_id="000636", version="test")
    statuses = {row["asset_id"]: row["crosswalk_status"] for row in result["asset_records"]}
    assert statuses["no-session"] == "missing_session_token"
    assert statuses["not-nwb"] == "not_nwb"


def test_dandi_crosswalk_collapses_duplicate_rows_for_same_cell_and_donor():
    assets = [{"asset_id": "asset-1", "path": "sub-01/sub-01_ses-101_icephys.nwb", "size": 100}]
    metadata = [
        _metadata(101, 501, "donor-A", transcript="type-A"),
        _metadata(101, 501, "donor-A", transcript="type-A"),
    ]
    result = build_crosswalk(assets, metadata, [], dandiset_id="000636", version="test")
    assert result["summary"]["nwb_assets_matched"] == 1
    assert result["summary"]["nwb_assets_duplicate_metadata_rows_collapsed"] == 1
    assert result["summary"]["nwb_assets_ambiguous"] == 0
    assert result["summary"]["unique_cell_specimens_matched"] == 1
    assert result["summary"]["matched_assets_has_ephys_true"] == 1
    assert result["summary"]["unique_cells_has_ephys_true"] == 1
    assert result["asset_records"][0]["crosswalk_status"] == "matched_duplicate_metadata_rows_collapsed"
    assert result["asset_records"][0]["metadata_rows_matched"] == 2
