# HF-NEURO N2 — NWB ingestion and quality-control workflow

**Implementation status:** first provenance-first NWB inventory/QC tool implemented and tested on synthetic fixtures. No empirical DANDI NWB asset has yet been downloaded or processed.

## What the tool does

The script scripts/hf_neuro_nwb_audit.py inspects locally downloaded NWB files using PyNWB and produces a JSON provenance record plus a CSV file-level summary. It inventories current-clamp response/stimulus and voltage-clamp response/stimulus series, sweep identifiers, units, timebase metadata, electrode metadata, sample dimensions and SHA-256 checksums. Optional bounded signal QC samples each trace at a configurable stride and reports descriptive finite-value/range/dispersion statistics.

It preserves raw files, never modifies signal data, records individual inspection failures, and marks each file as requires_manual_review. Flags are prompts for human review, not validated exclusion thresholds or an eligibility decision. Sample summaries are not substitutes for full-resolution QC.

## Installation

The main application does not require PyNWB. Install the optional dependency only for this workflow:

    pip install -r requirements-neurodata.txt

## Download one candidate asset

Use the DANDI Archive's official version-specific download mechanism. The archive page for DANDI:000228 currently marks version 0.260829.2040 as DRAFT, so check the current status, licence, data-use information and exact version before downloading.

The public versioned asset manifest lists this first candidate:

- Asset UUID: 3b989677-8749-4aaa-b32a-f6006b12a697
- Path: sub-H20-28-044/sub-H20-28-044_icephys.nwb
- Manifest size: 50,043,623 bytes (not independently checked against a downloaded file)

After installing the DANDI CLI (pip install dandi), use its documented single-asset download form:

    dandi download https://api.dandiarchive.org/api/dandisets/000228/versions/0.260829.2040/assets/3b989677-8749-4aaa-b32a-f6006b12a697/download/

Official download guidance: https://docs.dandiarchive.org/user-guide-using/accessing-data/downloading/ . Do not use draft or latest in a final research record; preserve the exact version URL and DOI.

## Run the audit

Pass the local file path, exact Dandiset version and DANDI asset UUID:

    python scripts/hf_neuro_nwb_audit.py path/to/sub-H20-28-044_icephys.nwb
      --dandiset-id 000228
      --version 0.260829.2040
      --version-doi https://doi.org/10.48324/dandi.000228/0.260829.2040
      --license CC-BY-4.0
      --access-information OpenAccess
      --asset-id 3b989677-8749-4aaa-b32a-f6006b12a697
      --output reports/dandi-000228-audit.json
      --csv-output reports/dandi-000228-audit.csv

To add bounded descriptive signal QC, append --scan-signal-data. The default is metadata-only. --max-sample-points bounds the number of sampled values per series; it does not control raw file size or guarantee that opening a large NWB file is lightweight.

For multiple files, pass one --asset-id per input path in the same order. The tool validates the count so a UUID cannot silently be assigned to the wrong file.

## Interpretation and limitations

- subject_id is copied from NWB metadata. The tool does not de-identify or re-identify donors.
- Missing subject identifier, species, unit, sweep number or timebase information is flagged; it is not imputed.
- Current-clamp responses and stimuli are paired by equal sweep_number where available. This is a first-pass association; complex NWB intracellular-recording tables may encode richer relationships and require a later adapter.
- Electrode fields are included when present, but access-resistance/QC thresholds are not imposed without dataset-specific protocol evidence.
- Optional signal statistics are bounded, strided and descriptive. There is no automatic artefact rejection, filtering, spike detection or electrophysiological feature extraction in this release.
- The unique subject count is the count of identifiers observed in supplied files, not proof that the assets cover the complete Dandiset or that different Dandisets contain independent subjects.
- A file marked requires_manual_review is not automatically eligible for modelling.

## Verification

Unit tests use synthetic in-memory NWB-like fixtures and fake file bytes. They test inventory behaviour, QC summaries, provenance and checksum handling only; those fixtures are not human observations. The complete existing test suite and new audit tests run in CI without requiring PyNWB or large human datasets.

Next steps after a permitted asset is locally available:

1. Run metadata-only audit and inspect raw NWB tables with PyNWB.
2. Confirm current-clamp series pairing, timebase and units against the file's intracellular-recordings tables.
3. Add a small, versioned asset manifest and manual QC annotations.
4. Review protocol-specific access-resistance, bridge-balance, baseline and stimulus criteria before setting thresholds.
5. Only then implement filtering, spike detection, feature extraction and donor-grouped fitting.

PyNWB documentation:
- https://pynwb.readthedocs.io/en/stable/tutorials/domain/plot_icephys.html
- https://pynwb.readthedocs.io/en/stable/pynwb.icephys.html


## Controlled one-asset pilot run

A GitHub Actions workflow, `.github/workflows/hf-neuro-pilot.yml`, performs a one-asset inspection of the version-pinned DANDI:000636 pilot. It downloads the asset into the ephemeral runner, runs metadata inventory plus bounded descriptive signal QC, removes the raw NWB file and internal report, and uploads only an aggregate report without subject identifiers or raw recordings. The archive version is marked DRAFT; this workflow is a technical parsing pilot, not approval for cohort modelling or a biological validation claim. Review the workflow artifact and run logs before interpreting results.

The pilot workflow uses the version-manifest-resolved public S3 blob URL because the DANDI API download redirect returned HTTP 403 to the automated runner during the first attempt. DANDI documents anonymous HTTPS access to non-embargoed public blobs; the workflow records the DANDI asset UUID and computes the downloaded file checksum so the bytes remain traceable to the manifest. This transport workaround does not change the licence or DRAFT-status caveat.

The audit now also inventories the NWB intracellular-recordings hierarchy (`intracellular_recordings`, simultaneous recordings, sequential recordings, repetitions and experimental conditions) without exporting table row values. For the intracellular-recordings table it records row count, column labels, subtable counts and a DataFrame shape/column summary. Signal QC applies the NWB TimeSeries physical-value transform `data × conversion + offset` before calculating descriptive summaries; the applied factors are retained in the report. This is required because raw stored values can be scaled relative to the declared SI unit.
