"""Provenance-first metadata and bounded signal QC for NWB intracellular ephys."""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import asdict, dataclass
import hashlib
import math
from pathlib import Path
from typing import Any, Callable, Iterator

import numpy as np


@dataclass(frozen=True)
class DandisetProvenance:
    dandiset_id: str
    version: str
    version_doi: str
    license: str = "not_recorded"
    access_information: str = "not_recorded"

    def validate(self) -> None:
        if not self.dandiset_id.strip() or not self.version.strip():
            raise ValueError("Dandiset ID and version are required")
        if not self.version_doi.startswith("https://doi.org/"):
            raise ValueError("version_doi must be a DOI URL")


@dataclass(frozen=True)
class NWBAuditConfig:
    scan_signal_data: bool = False
    max_sample_points: int = 10000

    def validate(self) -> None:
        if not 100 <= self.max_sample_points <= 100000:
            raise ValueError("max_sample_points must be between 100 and 100000")


@contextmanager
def _pynwb_opener(path: Path) -> Iterator[Any]:
    try:
        from pynwb import NWBHDF5IO
    except ImportError as exc:
        raise RuntimeError(
            "PyNWB is required. Install requirements-neurodata.txt."
        ) from exc
    with NWBHDF5IO(str(path), mode="r", load_namespaces=True) as io:
        yield io.read()


def _text(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, bytes):
        value = value.decode("utf-8", errors="replace")
    result = str(value).strip()
    return result or None


def _values(container: Any) -> list[Any]:
    method = getattr(container, "values", None)
    if not callable(method):
        return []
    try:
        return list(method())
    except (TypeError, ValueError):
        return []


def _series_type(series: Any) -> str:
    return _text(getattr(series, "neurodata_type", None)) or type(series).__name__


def _category(series: Any) -> str | None:
    kind = f"{_series_type(series)} {type(series).__name__}".lower()
    for marker, category in (
        ("currentclampstimulusseries", "current_clamp_stimulus"),
        ("currentclampseries", "current_clamp_response"),
        ("voltageclampstimulusseries", "voltage_clamp_stimulus"),
        ("voltageclampseries", "voltage_clamp_response"),
    ):
        if marker in kind:
            return category
    if "patchclampseries" in kind:
        return "unclassified_patch_clamp"
    return None


def _timebase(series: Any, sample_count: int) -> dict[str, Any]:
    rate = getattr(series, "rate", None)
    start = getattr(series, "starting_time", None)
    timestamps = getattr(series, "timestamps", None)
    sampling_rate = duration = None
    source = None
    try:
        if rate is not None and math.isfinite(float(rate)) and float(rate) > 0:
            sampling_rate = float(rate)
            duration = max(0, sample_count - 1) / sampling_rate if sample_count else None
            source = "starting_time_and_rate"
        elif timestamps is not None:
            ts = np.asarray(timestamps[:min(sample_count, 1000)], dtype=float)
            ts = ts[np.isfinite(ts)]
            if ts.size >= 2:
                positive = np.diff(ts)
                positive = positive[positive > 0]
                if positive.size:
                    sampling_rate = float(1.0 / np.median(positive))
                duration = float(ts[-1] - ts[0])
                source = "explicit_timestamps"
    except (TypeError, ValueError, OverflowError, IndexError):
        pass
    try:
        start_value = float(start) if start is not None else None
        if start_value is not None and not math.isfinite(start_value):
            start_value = None
    except (TypeError, ValueError):
        start_value = None
    return {
        "sampling_rate_hz": sampling_rate,
        "duration_s": duration,
        "starting_time_s": start_value,
        "timebase_source": source,
    }


def _electrode(series: Any) -> dict[str, Any] | None:
    electrode = getattr(series, "electrode", None)
    if electrode is None:
        return None
    fields = (
        "name", "description", "location", "cell_id", "seal", "slice",
        "resistance", "initial_access_resistance", "filtering",
    )
    result = {field: _text(getattr(electrode, field, None)) for field in fields}
    return {key: value for key, value in result.items() if value is not None}


def _sample_qc(
    data: Any, max_points: int, conversion: float = 1.0, offset: float = 0.0
) -> dict[str, Any]:
    """Summarise bounded samples after applying NWB conversion and offset."""
    if not math.isfinite(conversion) or not math.isfinite(offset):
        raise ValueError("NWB conversion and offset must be finite")
    shape = getattr(data, "shape", None)
    if shape is None:
        shape = np.asarray(data).shape
    sample_count = int(shape[0]) if len(shape) else 0
    stride = max(1, int(math.ceil(sample_count / max_points)))
    sample = np.asarray(data[::stride], dtype=float).reshape(-1)
    sample = sample[:max_points]
    # NWB TimeSeries physical values are raw data * conversion + offset.
    sample = sample * conversion + offset
    finite = sample[np.isfinite(sample)]
    if finite.size == 0:
        return {
            "sampled_points": int(sample.size),
            "finite_fraction": 0.0 if sample.size else None,
            "minimum": None, "maximum": None, "mean": None,
            "standard_deviation": None, "fraction_equal_to_first": None,
        }
    first = finite[0]
    tolerance = max(1e-12, abs(float(first)) * 1e-9)
    return {
        "sampled_points": int(sample.size),
        "finite_fraction": float(finite.size / sample.size) if sample.size else None,
        "minimum": float(np.min(finite)),
        "maximum": float(np.max(finite)),
        "mean": float(np.mean(finite)),
        "standard_deviation": float(np.std(finite)),
        "fraction_equal_to_first": float(np.mean(np.abs(finite - first) <= tolerance)),
        "values_are_nwb_converted": True,
        "applied_conversion": float(conversion),
        "applied_offset": float(offset),
    }


def _identifier(value: Any) -> int | float | str | None:
    if value is None:
        return None
    if isinstance(value, (int, np.integer)):
        return int(value)
    if isinstance(value, (float, np.floating)):
        number = float(value)
        return number if math.isfinite(number) else None
    return _text(value)


def _series_record(series: Any, role: str, config: NWBAuditConfig) -> dict[str, Any] | None:
    category = _category(series)
    if category is None:
        return None
    data = getattr(series, "data", None)
    shape = getattr(data, "shape", None) if data is not None else None
    if shape is None and data is not None:
        shape = np.asarray(data).shape
    shape = tuple(int(value) for value in shape) if shape is not None else ()
    record = {
        "name": _text(getattr(series, "name", None)),
        "category": category,
        "neurodata_type": _series_type(series),
        "unit": _text(getattr(series, "unit", None)),
        "sweep_number": _identifier(getattr(series, "sweep_number", None)),
        "stimulus_description": _text(getattr(series, "stimulus_description", None)),
        "data_shape": list(shape),
        "sample_count": shape[0] if shape else 0,
        "timebase": _timebase(series, shape[0] if shape else 0),
        "electrode": _electrode(series),
        "container": role,
    }
    for field in ("conversion", "offset", "gain"):
        value = getattr(series, field, None)
        try:
            value = float(value) if value is not None else None
            if value is not None and not math.isfinite(value):
                value = None
        except (TypeError, ValueError):
            value = None
        if value is not None:
            record[field] = value
    if config.scan_signal_data and data is not None:
        conversion = float(getattr(series, "conversion", 1.0) or 1.0)
        offset = float(getattr(series, "offset", 0.0) or 0.0)
        record["sample_qc"] = _sample_qc(
            data, config.max_sample_points, conversion=conversion, offset=offset
        )
    return record


def _nwb_file_version(path: Path, fallback: Any = None) -> str | None:
    """Read the NWB root nwb_version attribute when available."""
    try:
        import h5py
        with h5py.File(path, "r") as handle:
            value = handle.attrs.get("nwb_version")
        if isinstance(value, bytes):
            value = value.decode("utf-8", errors="replace")
        if value is not None:
            return _text(value)
    except (ImportError, OSError, ValueError, TypeError):
        pass
    return _text(fallback)



def _icephys_table_summary(nwbfile: Any) -> dict[str, Any]:
    """Summarise NWB intracellular-recording hierarchy without exporting row values."""
    names = (
        "sweep_table",
        "intracellular_recordings",
        "icephys_simultaneous_recordings",
        "icephys_sequential_recordings",
        "icephys_repetitions",
        "icephys_experimental_conditions",
    )
    result: dict[str, Any] = {}
    for name in names:
        table = getattr(nwbfile, name, None)
        if table is None:
            result[name] = {"present": False, "row_count": 0}
            continue
        columns = getattr(table, "colnames", ())
        entry: dict[str, Any] = {
            "present": True,
            "row_count": int(len(table)),
            "column_names": [str(column) for column in columns],
        }
        for category in ("electrodes", "stimuli", "responses"):
            subtable = getattr(table, category, None)
            if subtable is not None:
                entry[f"{category}_row_count"] = int(len(subtable))
                entry[f"{category}_column_names"] = [
                    str(column) for column in getattr(subtable, "colnames", ())
                ]
        if name == "sweep_table":
            try:
                sweep_values = table["sweep_number"][:]
                sweep_numbers = sorted({int(value) for value in sweep_values})
                grouped = []
                for sweep_number in sweep_numbers:
                    members = list(table.get_series(sweep_number))
                    categories = [_category(member) for member in members]
                    grouped.append({
                        "sweep_number": sweep_number,
                        "series_count": len(members),
                        "categories": categories,
                    })
                entry["unique_sweep_count"] = len(grouped)
                entry["sweep_groups"] = grouped
                entry["current_clamp_paired_sweep_numbers"] = [
                    group["sweep_number"] for group in grouped
                    if "current_clamp_response" in group["categories"]
                    and "current_clamp_stimulus" in group["categories"]
                ]
                entry["voltage_clamp_paired_sweep_numbers"] = [
                    group["sweep_number"] for group in grouped
                    if "voltage_clamp_response" in group["categories"]
                    and "voltage_clamp_stimulus" in group["categories"]
                ]
            except (AttributeError, KeyError, TypeError, ValueError, RuntimeError) as exc:
                entry["sweep_group_inspection_error"] = type(exc).__name__
        if name == "intracellular_recordings":
            try:
                frame = table.to_dataframe(
                    electrode_refs_as_objectids=True,
                    stimulus_refs_as_objectids=True,
                    response_refs_as_objectids=True,
                )
                entry["dataframe_row_count"] = int(len(frame))
                entry["dataframe_column_labels"] = [str(column) for column in frame.columns]
            except (AttributeError, TypeError, ValueError, RuntimeError) as exc:
                entry["dataframe_inspection_error"] = type(exc).__name__
        result[name] = entry
    return result



def _field_names(obj: Any) -> list[str]:
    fields = getattr(obj, "fields", {})
    keys = getattr(fields, "keys", None)
    if not callable(keys):
        return []
    try:
        return sorted(str(key) for key in keys())
    except (TypeError, ValueError):
        return []


def _metadata_inventory(nwbfile: Any) -> dict[str, Any]:
    """Inventory metadata containers and candidate ID field names, never field values."""
    processing_inventory = []
    processing = getattr(nwbfile, "processing", None)
    items = getattr(processing, "items", None)
    if callable(items):
        try:
            for module_name, module in items():
                interfaces = []
                data_interfaces = getattr(module, "data_interfaces", None)
                interface_items = getattr(data_interfaces, "items", None)
                if callable(interface_items):
                    for interface_name, interface in interface_items():
                        interfaces.append({
                            "name": str(interface_name),
                            "type": type(interface).__name__,
                            "neurodata_type": _text(getattr(interface, "neurodata_type", None)),
                            "field_names": _field_names(interface),
                            "column_names": [
                                str(value) for value in getattr(interface, "colnames", ())
                            ],
                        })
                processing_inventory.append({
                    "name": str(module_name),
                    "type": type(module).__name__,
                    "field_names": _field_names(module),
                    "interfaces": interfaces,
                })
        except (TypeError, ValueError):
            pass

    lab_metadata_inventory = []
    lab_metadata = getattr(nwbfile, "lab_meta_data", None)
    lab_items = getattr(lab_metadata, "items", None)
    if callable(lab_items):
        try:
            for name, item in lab_items():
                lab_metadata_inventory.append({
                    "name": str(name),
                    "type": type(item).__name__,
                    "field_names": _field_names(item),
                })
        except (TypeError, ValueError):
            pass

    scratch_names = []
    scratch = getattr(nwbfile, "scratch", None)
    scratch_items = getattr(scratch, "items", None)
    if callable(scratch_items):
        try:
            scratch_names = sorted(str(name) for name, _value in scratch_items())
        except (TypeError, ValueError):
            pass

    top_fields = _field_names(nwbfile)
    candidate_fields = set(top_fields)
    for module in processing_inventory:
        candidate_fields.update(module["field_names"])
        for interface in module["interfaces"]:
            candidate_fields.update(interface["field_names"])
            candidate_fields.update(interface["column_names"])
    for item in lab_metadata_inventory:
        candidate_fields.update(item["field_names"])
    candidate_fields.update(scratch_names)
    identifier_terms = ("cell", "specimen", "donor", "subject", "sample", "patch", "transcript")
    candidate_identifier_fields = sorted(
        name for name in candidate_fields
        if any(term in name.lower() for term in identifier_terms)
    )
    return {
        "nwbfile_field_names": top_fields,
        "processing_modules": processing_inventory,
        "lab_meta_data": lab_metadata_inventory,
        "scratch_names": scratch_names,
        "candidate_identifier_field_names": candidate_identifier_fields,
        "field_values_exported": False,
    }


def _subject(nwbfile: Any) -> dict[str, Any]:
    subject = getattr(nwbfile, "subject", None)
    if subject is None:
        return {}
    fields = ("subject_id", "species", "sex", "age", "description", "genotype", "strain")
    result = {field: _text(getattr(subject, field, None)) for field in fields}
    return {key: value for key, value in result.items() if value is not None}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def inspect_nwb_file(
    path: str | Path,
    provenance: DandisetProvenance,
    config: NWBAuditConfig | None = None,
    opener: Callable[[Path], Any] | None = None,
    asset_id: str | None = None,
) -> dict[str, Any]:
    """Inspect one NWB asset. The opener seam enables synthetic unit tests."""
    provenance.validate()
    config = config or NWBAuditConfig()
    config.validate()
    source = Path(path)
    if not source.is_file():
        raise FileNotFoundError(source)
    with (opener or _pynwb_opener)(source) as nwbfile:
        subject = _subject(nwbfile)
        series = []
        for role in ("acquisition", "stimulus"):
            for item in _values(getattr(nwbfile, role, None)):
                record = _series_record(item, role, config)
                if record is not None:
                    series.append(record)
        nwb_version = _nwb_file_version(source, getattr(nwbfile, "nwb_version", None))
        identifier = _text(getattr(nwbfile, "identifier", None))
        session_id = _text(getattr(nwbfile, "session_id", None))
        icephys_tables = _icephys_table_summary(nwbfile)
        metadata_inventory = _metadata_inventory(nwbfile)

    response_sweeps = {
        item["sweep_number"] for item in series
        if item["category"] == "current_clamp_response" and item["sweep_number"] is not None
    }
    stimulus_sweeps = {
        item["sweep_number"] for item in series
        if item["category"] == "current_clamp_stimulus" and item["sweep_number"] is not None
    }
    response_count = sum(item["category"] == "current_clamp_response" for item in series)
    stimulus_count = sum(item["category"] == "current_clamp_stimulus" for item in series)
    flags = []
    if not subject.get("subject_id"):
        flags.append("MISSING_SUBJECT_ID")
    species = (subject.get("species") or "").lower()
    if "homo sapiens" not in species and "human" not in species:
        flags.append("SUBJECT_SPECIES_NOT_EXPLICITLY_HUMAN")
    if not response_count:
        flags.append("NO_CURRENT_CLAMP_RESPONSE")
    if not stimulus_count:
        flags.append("NO_CURRENT_CLAMP_STIMULUS")
    matched = sorted(response_sweeps.intersection(stimulus_sweeps))
    if response_count and stimulus_count and not matched:
        flags.append("NO_MATCHED_CURRENT_CLAMP_SWEEP_IDS")
    responses = [item for item in series if item["category"] == "current_clamp_response"]
    if responses and any(not item.get("unit") for item in responses):
        flags.append("CURRENT_CLAMP_RESPONSE_UNIT_MISSING")
    if responses and any(item["timebase"]["sampling_rate_hz"] is None for item in responses):
        flags.append("CURRENT_CLAMP_RESPONSE_TIMEBASE_UNRESOLVED")

    sweep_table = icephys_tables.get("sweep_table", {})
    table_current_pairs = sweep_table.get("current_clamp_paired_sweep_numbers")
    table_voltage_pairs = sweep_table.get("voltage_clamp_paired_sweep_numbers")
    if table_current_pairs is not None and response_count and stimulus_count:
        if sorted(table_current_pairs) != matched:
            flags.append("SWEEP_TABLE_AND_SERIES_SWEEP_NUMBERS_DISAGREE")

    return {
        "schema_version": "hf_neuro_nwb_audit_0.1",
        "analysis_status": "bounded_signal_qc" if config.scan_signal_data else "metadata_only",
        "evidence_class": "measured_source_file_metadata_and_signal_samples" if config.scan_signal_data else "measured_source_file_metadata_only",
        "dataset": asdict(provenance),
        "source_file": {
            "dandi_asset_id": asset_id,
            "file_name": source.name,
            "size_bytes": source.stat().st_size,
            "sha256": _sha256(source),
            "raw_file_modified": False,
        },
        "nwb": {"version": nwb_version, "identifier": identifier, "session_id": session_id},
        "subject": subject,
        "icephys_tables": icephys_tables,
        "metadata_inventory": metadata_inventory,
        "series": series,
        "summary": {
            "intracellular_series_count": len(series),
            "current_clamp_response_count": response_count,
            "current_clamp_stimulus_count": stimulus_count,
            "voltage_clamp_response_count": sum(item["category"] == "voltage_clamp_response" for item in series),
            "voltage_clamp_stimulus_count": sum(item["category"] == "voltage_clamp_stimulus" for item in series),
            "matched_current_clamp_sweep_ids": matched,
            "sweep_table_current_clamp_paired_sweep_ids": table_current_pairs,
            "sweep_table_voltage_clamp_paired_sweep_ids": table_voltage_pairs,
        },
        "qc": {"flags": flags, "status": "requires_manual_review", "not_an_eligibility_or_exclusion_decision": True},
        "limitations": [
            "Metadata and optional bounded samples are inventoried; this tool does not fit neuronal models.",
            "QC flags are screening prompts, not validated electrophysiology exclusion criteria.",
            "No donor de-identification, consent determination, cell-type assignment or anatomical inference is performed.",
            "Explicit timestamps are summarised from a bounded prefix; inspect the complete timebase before analysis.",
            "Bounded signal summaries are not a substitute for full-resolution QC.",
        ],
    }


def audit_many_nwb_files(
    paths: list[str | Path],
    provenance: DandisetProvenance,
    config: NWBAuditConfig | None = None,
    opener: Callable[[Path], Any] | None = None,
    asset_ids: list[str] | None = None,
) -> dict[str, Any]:
    """Audit a group of files and retain per-file failures in the output."""
    provenance.validate()
    config = config or NWBAuditConfig()
    config.validate()
    if asset_ids is not None and len(asset_ids) != len(paths):
        raise ValueError("asset_ids must contain exactly one ID per input path")
    records = []
    failures = []
    for index, path in enumerate(paths):
        try:
            asset_id = asset_ids[index] if asset_ids is not None else None
            records.append(inspect_nwb_file(path, provenance, config, opener, asset_id))
        except Exception as exc:
            failures.append({
                "file_name": Path(path).name,
                "error_type": type(exc).__name__,
                "message": str(exc),
            })
    subjects = [item["subject"].get("subject_id") for item in records]
    unique = sorted({item for item in subjects if item})
    return {
        "schema_version": "hf_neuro_nwb_audit_collection_0.1",
        "dataset": asdict(provenance),
        "file_count_requested": len(paths),
        "file_count_inspected": len(records),
        "file_count_failed": len(failures),
        "unique_subject_ids_observed": unique,
        "unique_subject_count_observed": len(unique),
        "records": records,
        "failures": failures,
        "warning": "Observed subject IDs are counts from inspected assets only, not cohort participant counts or independence evidence.",
    }
