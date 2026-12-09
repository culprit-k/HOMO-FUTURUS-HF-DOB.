from contextlib import contextmanager
import hashlib

import numpy as np
import pytest

from backend.neuroscience.nwb_audit import (
    DandisetProvenance,
    NWBAuditConfig,
    audit_many_nwb_files,
    inspect_nwb_file,
)


class Subject:
    subject_id = "donor-001"
    species = "Homo sapiens"
    sex = "F"
    age = "P42Y"
    description = "de-identified synthetic test metadata"


class Electrode:
    name = "electrode-0"
    description = "whole-cell patch"
    location = "neocortex"
    cell_id = "cell-001"
    initial_access_resistance = "12 MOhm"
    resistance = "5 MOhm"


class CurrentClampSeries:
    name = "response_sweep_1"
    neurodata_type = "CurrentClampSeries"
    unit = "volts"
    rate = 20000.0
    starting_time = 0.0
    sweep_number = 1
    stimulus_description = "square current step"
    conversion = 1.0
    offset = 0.0
    electrode = Electrode()
    data = np.asarray([-0.065, -0.064, -0.060, -0.050, -0.040], dtype=float)


class CurrentClampStimulusSeries:
    name = "stimulus_sweep_1"
    neurodata_type = "CurrentClampStimulusSeries"
    unit = "amperes"
    rate = 20000.0
    starting_time = 0.0
    sweep_number = 1
    stimulus_description = "square current step"
    data = np.asarray([0.0, 0.0, 1e-10, 1e-10, 0.0], dtype=float)


class VoltageClampSeries:
    name = "voltage_response"
    neurodata_type = "VoltageClampSeries"
    unit = "amperes"
    rate = 10000.0
    starting_time = 0.0
    sweep_number = 2
    data = np.asarray([0.0, 1e-12, 2e-12], dtype=float)


class NWBFixture:
    nwb_version = "2.6.0"
    identifier = "synthetic-nwb-fixture"
    session_id = "session-001"
    subject = Subject()
    acquisition = {
        "response": CurrentClampSeries(),
        "voltage": VoltageClampSeries(),
    }
    stimulus = {"stimulus": CurrentClampStimulusSeries()}


@contextmanager
def fixture_opener(_path):
    yield NWBFixture()


def provenance():
    return DandisetProvenance(
        dandiset_id="000228",
        version="0.260829.2040",
        version_doi="https://doi.org/10.48324/dandi.000228/0.260829.2040",
        license="CC-BY-4.0",
        access_information="OpenAccess",
    )


def test_nwb_audit_records_provenance_subject_and_series(tmp_path):
    asset = tmp_path / "sample.nwb"
    asset.write_bytes(b"synthetic fixture bytes; not biological data")
    result = inspect_nwb_file(asset, provenance(), opener=fixture_opener)
    assert result["schema_version"] == "hf_neuro_nwb_audit_0.1"
    assert result["analysis_status"] == "metadata_only"
    assert result["dataset"]["dandiset_id"] == "000228"
    assert result["source_file"]["dandi_asset_id"] is None
    assert result["subject"]["species"] == "Homo sapiens"
    assert result["summary"]["current_clamp_response_count"] == 1
    assert result["summary"]["current_clamp_stimulus_count"] == 1
    assert result["summary"]["matched_current_clamp_sweep_ids"] == [1]
    assert result["source_file"]["sha256"] == hashlib.sha256(asset.read_bytes()).hexdigest()
    assert result["source_file"]["raw_file_modified"] is False
    assert result["qc"]["status"] == "requires_manual_review"


def test_nwb_audit_optional_bounded_signal_qc_is_descriptive(tmp_path):
    asset = tmp_path / "sample.nwb"
    asset.write_bytes(b"fixture")
    result = inspect_nwb_file(
        asset, provenance(),
        config=NWBAuditConfig(scan_signal_data=True, max_sample_points=100),
        opener=fixture_opener,
    )
    response = next(item for item in result["series"] if item["category"] == "current_clamp_response")
    assert response["sample_qc"]["sampled_points"] == 5
    assert response["sample_qc"]["finite_fraction"] == 1.0
    assert response["sample_qc"]["maximum"] == pytest.approx(-0.04)
    assert result["analysis_status"] == "bounded_signal_qc"


def test_nwb_audit_flags_missing_subject_and_current_clamp_data(tmp_path):
    asset = tmp_path / "sample.nwb"
    asset.write_bytes(b"fixture")

    class EmptyNWB:
        subject = None
        acquisition = {}
        stimulus = {}

    @contextmanager
    def empty_opener(_path):
        yield EmptyNWB()

    result = inspect_nwb_file(asset, provenance(), opener=empty_opener)
    assert "MISSING_SUBJECT_ID" in result["qc"]["flags"]
    assert "SUBJECT_SPECIES_NOT_EXPLICITLY_HUMAN" in result["qc"]["flags"]
    assert "NO_CURRENT_CLAMP_RESPONSE" in result["qc"]["flags"]
    assert "NO_CURRENT_CLAMP_STIMULUS" in result["qc"]["flags"]


def test_nwb_audit_collection_retains_file_failures(tmp_path):
    good = tmp_path / "good.nwb"
    bad = tmp_path / "missing.nwb"
    good.write_bytes(b"fixture")
    result = audit_many_nwb_files([good, bad], provenance(), opener=fixture_opener)
    assert result["file_count_requested"] == 2
    assert result["file_count_inspected"] == 1
    assert result["file_count_failed"] == 1
    assert result["unique_subject_count_observed"] == 1
    assert result["failures"][0]["file_name"] == "missing.nwb"


def test_nwb_audit_records_asset_ids_and_rejects_misaligned_ids(tmp_path):
    good = tmp_path / "good.nwb"
    good.write_bytes(b"fixture")
    result = audit_many_nwb_files(
        [good], provenance(), opener=fixture_opener, asset_ids=["asset-uuid-001"]
    )
    assert result["records"][0]["source_file"]["dandi_asset_id"] == "asset-uuid-001"
    with pytest.raises(ValueError):
        audit_many_nwb_files([good], provenance(), opener=fixture_opener, asset_ids=[])


def test_nwb_audit_rejects_invalid_provenance_and_config(tmp_path):
    asset = tmp_path / "sample.nwb"
    asset.write_bytes(b"fixture")
    with pytest.raises(ValueError):
        inspect_nwb_file(
            asset, DandisetProvenance("000228", "latest", "not-a-doi"),
            opener=fixture_opener,
        )
    with pytest.raises(ValueError):
        NWBAuditConfig(max_sample_points=10).validate()


def test_nwb_audit_requires_existing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        inspect_nwb_file(tmp_path / "absent.nwb", provenance(), opener=fixture_opener)


def test_audit_cli_help_runs_as_documented():
    import subprocess
    import sys
    from pathlib import Path

    project_root = Path(__file__).resolve().parents[1]
    script = project_root / "scripts" / "hf_neuro_nwb_audit.py"
    result = subprocess.run(
        [sys.executable, str(script), "--help"],
        cwd=project_root,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert "--dandiset-id" in result.stdout


def test_nwb_signal_qc_applies_conversion_and_offset(tmp_path):
    asset = tmp_path / "sample.nwb"
    asset.write_bytes(b"fixture")

    class ConvertedCurrentClampSeries:
        name = "converted_response"
        neurodata_type = "CurrentClampSeries"
        unit = "volts"
        rate = 1000.0
        starting_time = 0.0
        sweep_number = 7
        conversion = 0.001
        offset = 0.002
        data = np.asarray([-65.0, -50.0, -40.0], dtype=float)

    class ConvertedNWB:
        subject = Subject()
        acquisition = {"response": ConvertedCurrentClampSeries()}
        stimulus = {}

    @contextmanager
    def converted_opener(_path):
        yield ConvertedNWB()

    result = inspect_nwb_file(
        asset,
        provenance(),
        config=NWBAuditConfig(scan_signal_data=True, max_sample_points=100),
        opener=converted_opener,
    )
    response = result["series"][0]
    assert response["sample_qc"]["minimum"] == pytest.approx(-0.063)
    assert response["sample_qc"]["maximum"] == pytest.approx(-0.038)
    assert response["sample_qc"]["values_are_nwb_converted"] is True
    assert response["sample_qc"]["applied_conversion"] == pytest.approx(0.001)
    assert response["sample_qc"]["applied_offset"] == pytest.approx(0.002)


def test_nwb_audit_summarises_intracellular_recording_tables(tmp_path):
    asset = tmp_path / "sample.nwb"
    asset.write_bytes(b"fixture")

    class FakeAlignedTable:
        colnames = ("electrode", "stimulus", "response")

        def __len__(self):
            return 3

        def to_dataframe(self, **_kwargs):
            class Frame:
                columns = ("electrode", "stimulus", "response")
                def __len__(self):
                    return 3
            return Frame()

    class TableNWB:
        subject = Subject()
        acquisition = {}
        stimulus = {}
        intracellular_recordings = FakeAlignedTable()

    @contextmanager
    def table_opener(_path):
        yield TableNWB()

    result = inspect_nwb_file(asset, provenance(), opener=table_opener)
    table = result["icephys_tables"]["intracellular_recordings"]
    assert table["present"] is True
    assert table["row_count"] == 3
    assert table["dataframe_row_count"] == 3
    assert table["column_names"] == ["electrode", "stimulus", "response"]
    assert result["icephys_tables"]["icephys_simultaneous_recordings"]["present"] is False
    assert result["icephys_tables"]["sweep_table"]["present"] is False


def test_nwb_audit_uses_sweep_table_series_references(tmp_path):
    asset = tmp_path / "sample.nwb"
    asset.write_bytes(b"fixture")

    class FakeSweepTable:
        colnames = ("series", "sweep_number")

        def __len__(self):
            return 3

        def __getitem__(self, key):
            if key == "sweep_number":
                return np.asarray([1, 1, 2])
            raise KeyError(key)

        def get_series(self, sweep_number):
            if sweep_number == 1:
                return [CurrentClampSeries(), CurrentClampStimulusSeries()]
            return [VoltageClampSeries()]

    class SweepNWB:
        subject = Subject()
        acquisition = {"response": CurrentClampSeries()}
        stimulus = {"stimulus": CurrentClampStimulusSeries()}
        sweep_table = FakeSweepTable()

    @contextmanager
    def sweep_opener(_path):
        yield SweepNWB()

    result = inspect_nwb_file(asset, provenance(), opener=sweep_opener)
    table = result["icephys_tables"]["sweep_table"]
    assert table["row_count"] == 3
    assert table["unique_sweep_count"] == 2
    assert table["current_clamp_paired_sweep_numbers"] == [1]
    assert table["voltage_clamp_paired_sweep_numbers"] == []
    assert result["summary"]["sweep_table_current_clamp_paired_sweep_ids"] == [1]
    assert "SWEEP_TABLE_AND_SERIES_SWEEP_NUMBERS_DISAGREE" not in result["qc"]["flags"]


def test_nwb_audit_inventories_candidate_identifier_field_names_without_values(tmp_path):
    asset = tmp_path / "sample.nwb"
    asset.write_bytes(b"fixture")

    class FakeProcessingInterface:
        neurodata_type = "PatchSeqMetadata"
        fields = {"cell_specimen_id": "do-not-export-this-value", "transcriptome_cluster": "private"}
        colnames = ("cell_id", "recording_tag")

    class FakeProcessingModule:
        fields = {"description": "not exported"}
        data_interfaces = {"patchseq_metadata": FakeProcessingInterface()}

    class MetadataNWB:
        subject = Subject()
        acquisition = {}
        stimulus = {}
        processing = {"ecephys": FakeProcessingModule()}
        lab_meta_data = {}
        scratch = {}

    @contextmanager
    def metadata_opener(_path):
        yield MetadataNWB()

    result = inspect_nwb_file(asset, provenance(), opener=metadata_opener)
    inventory = result["metadata_inventory"]
    assert "cell_specimen_id" in inventory["candidate_identifier_field_names"]
    assert "cell_id" in inventory["candidate_identifier_field_names"]
    assert inventory["field_values_exported"] is False
    assert "do-not-export-this-value" not in str(inventory)
