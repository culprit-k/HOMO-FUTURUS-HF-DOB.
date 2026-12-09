# HF-NEURO N2 — NWB ingestion and quality-control workflow

**Implementation status:** provenance-first NWB inventory/QC tool implemented, synthetic-tested and run against two real DANDI:000636 assets. This is a small technical parsing pilot only; no cohort-level QC or model fitting has been performed.

## What the tool does

The script scripts/hf_neuro_nwb_audit.py inspects locally downloaded NWB files using PyNWB and produces a JSON provenance record plus a CSV file-level summary. It inventories current-clamp response/stimulus and voltage-clamp response/stimulus series, sweep identifiers, units, timebase metadata, electrode metadata, sample dimensions and SHA-256 checksums. Optional bounded signal QC samples each trace at a configurable stride and reports descriptive finite-value/range/dispersion statistics.

It preserves raw files, never modifies signal data, records individual inspection failures, and marks each file as requires_manual_review. Flags are prompts for human review, not validated exclusion thresholds or an eligibility decision. Sample summaries are not substitutes for full-resolution QC.

## Installation

The main application does not require PyNWB. Install the optional dependency only for this workflow:

    pip install -r requirements-neurodata.txt

## Download the inspected pilot asset

The first inspected candidate is DANDI:000636, version `0.241120.0510` (DRAFT in the archive metadata). Asset details:

- Asset UUID: `b295a1cf-4148-417b-a8cf-76c09750d0d5`
- Path: `sub-1000181910/sub-1000181910_ses-1000781418_icephys.nwb`
- Size: 32,647,457 bytes
- SHA-256: `a817612a35b0809a31dace85829b8337a688f2f8e9898c952a164647c672bb6d`
- Version DOI: https://doi.org/10.48324/dandi.000636/0.241120.0510

The DANDI API download redirect returned HTTP 403 in the automated runner. The successful pilot therefore used the public S3 blob URL resolved from the versioned DANDI asset metadata. DANDI documents anonymous HTTPS access to public, non-embargoed blob objects: https://docs.dandiarchive.org/user-guide-using/accessing-data/downloading/ .

For a repeat download, use:

    curl --fail --location https://dandiarchive.s3.amazonaws.com/blobs/720/14c/72014cd8-8f33-4a02-9004-68d9a882765c --output pilot.nwb

Then run:

    python scripts/hf_neuro_nwb_audit.py pilot.nwb
      --dandiset-id 000636
      --version 0.241120.0510
      --version-doi https://doi.org/10.48324/dandi.000636/0.241120.0510
      --license CC-BY-4.0
      --access-information OpenAccess
      --asset-id b295a1cf-4148-417b-a8cf-76c09750d0d5
      --scan-signal-data
      --output reports/dandi-000636-pilot.json
      --csv-output reports/dandi-000636-pilot.csv

The archive version is DRAFT. Re-check release status, version DOI, licence and permitted reuse before any wider analysis. This pilot is not a substitute for the official DANDI download guidance or institutional review.

## Run the audit

For other files, pass the local path, exact Dandiset version and asset UUID. For multiple files, pass one `--asset-id` per input path in the same order. The tool validates the count so an asset UUID cannot silently be assigned to the wrong path.

## Interpretation and limitations

- subject_id is copied from NWB metadata. The tool does not de-identify or re-identify donors.
- Missing subject identifier, species, unit, sweep number or timebase information is flagged; it is not imputed.
- If the modern NWB ICEphys tables are present, their structure is inventoried without exporting row values. For legacy files, the parser inspects SweepTable series references using PyNWB `get_series(sweep_number)` and cross-checks its response/stimulus groups against the series sweep numbers. The inspected NWB 2.3.0 pilot uses this deprecated SweepTable, not the modern IntracellularRecordingsTable.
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

The audit inventories modern NWB ICEphys tables when present and also supports the deprecated SweepTable. For the inspected pilot, the modern tables were absent; the legacy SweepTable had 122 rows and 61 unique sweep groups. PyNWB reference traversal confirmed 51 current-clamp and 10 voltage-clamp stimulus/response pairs, agreeing with the series-level sweep-number cross-check. Bounded strided QC sampled 1,131,990 values across the series; all sampled values were finite. Signal QC applies the NWB TimeSeries physical-value transform `data × conversion + offset` before calculating descriptive summaries; the applied factors are retained in the report.


## Multi-asset pilot extension

The automated pilot inspects two version-pinned DANDI:000636 assets. PyNWB observed two distinct archive subject IDs, but no populated electrode.cell_id values in either file; this does not establish the number of distinct cells. The workflow resolves each public S3 object URL from the DANDI asset download redirect, downloads the NWB files to an ephemeral runner, runs the same PyNWB audit, maps archive-provided subject IDs to temporary ordinal labels for the aggregate artifact, records only whether electrode cell IDs were observed (not their values), and deletes raw files and internal reports before uploading the summary. This is a small technical sample, not a cohort-wide donor/cell manifest. The version remains DRAFT. The two-asset run parsed 226 series across 113 SweepTable groups, with 96 current-clamp pairs and 17 voltage-clamp pairs; all 2,092,850 bounded strided sample values were finite.

The audit additionally inventories processing modules, lab metadata and scratch names, and records candidate identifier *field names* (for example fields containing `cell`, `specimen`, `donor`, `subject`, `patch` or `transcript`). It never exports those field values. This is a discovery aid only; a candidate field name must be traced to its source, semantics and stability before it can be used as a cell or donor identifier.


## Companion Patch-seq metadata crosswalk audit

The two-asset workflow now downloads the pinned Allen Institute companion file `data/LeeDalley_manuscript_metadata_v2.csv` from `AllenInstitute/human_patchseq_gaba` at commit `5eb357a1cea246c7c847b5608a8fc7e87ea95b58`. It compares only explicit candidate identifiers available in each NWB record (file identifier, session identifier, subject identifier and filename) against `nwb_id`, `specimen_id_x`, `cell_name`, `patched_cell_container` and `Donor` fields. The public artifact retains only match counts and aggregate counts of matched specimens, donors and transcriptomic types; it does not retain individual metadata rows or identifiers.

**Licensing distinction:** DANDI:000636 lists the NWB dataset as CC-BY-4.0/OpenAccess. The Allen Institute companion repository carries an Allen Institute Software License with a non-commercial restriction. The CSV is used transiently for this non-commercial research audit and is not copied into this repository or its artifacts. Do not assume the DANDI licence also applies to the companion metadata; obtain written permission before any commercial reuse or redistribution.

The crosswalk was verified: for both assets, the NWB `session_id` exactly matched one Allen `nwb_id` row. Each row mapped one `specimen_id_x` and one `Donor`; both had `Has_ephys=TRUE`. Each specimen also matched one row in `LeeDalley_ephys_fx.csv`, which has 93 feature columns and 90 non-empty values for each matched row. The report assigns ordinal cell/donor labels across this sample and omits original identifiers. This validates the two-asset join, but it does not validate a full-cohort mapping.

The companion crosswalk also checks the matched Allen specimen identifiers against `LeeDalley_ephys_fx.csv` from the same pinned repository commit. The workflow records only the number of matched feature rows, total feature columns and non-empty feature values; it does not export the feature values. A match indicates that a published reference-feature row exists for the specimen, not independent validation of a new feature extractor because both originate from the same study.

The full-manifest crosswalk identified 16 assets without an Allen `nwb_id` match and one asset with a duplicated `nwb_id` mapping. The workflow now downloads one unmatched and one ambiguous asset for direct PyNWB inspection, checking whether the filename session token equals the actual NWB `session_id` and whether the duplicate metadata rows represent multiple specimens in one session. These edge cases must be resolved before the full pseudonymised manifest is promoted from an audit artifact to a committed cohort manifest.


## Full-manifest reconciliation status

The version-pinned DANDI API returned 706 NWB assets. The path-session-token to Allen `nwb_id` crosswalk produced 690 matched assets (including one duplicate metadata row group collapsed because both rows agree on the same specimen and donor), 16 unmatched assets, and no remaining ambiguous specimen/donor mapping. The 16 unmatched assets span 9 subject folders; 7 of those folders have no matched asset and 2 have both matched and unmatched assets. A directly inspected unmatched file confirmed that its filename session token equals the actual NWB `session_id`, but no Allen `nwb_id` row exists. A directly inspected duplicate case confirmed two Allen rows but one unique specimen and one donor.

The matched set contains 690 specimen IDs, 102 donor IDs and 102 matched subject folders, versus the DANDI archive's displayed 616 cells and 109 subjects. The Allen companion metadata contains 778 unique specimen IDs and 152 donors; its electrophysiology feature table contains 704 unique specimens. The published Science article reports 778 human neurons in the study. These are different source scopes/inclusion counts and are not reconciled by the present audit. The DANDI version is DRAFT. The 690-row crosswalk remains a provisional audit artifact, not a validated cohort manifest; do not train or report a benchmark from it yet.
