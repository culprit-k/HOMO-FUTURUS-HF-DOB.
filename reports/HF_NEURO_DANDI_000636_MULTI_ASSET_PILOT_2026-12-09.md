# HF-NEURO — DANDI:000636 two-asset pilot report

**Audit date:** 2026-12-09  
**Research milestone:** HF-DOB 0.4c — multi-asset technical pilot  
**Evidence class:** measured NWB file metadata plus bounded, strided signal samples  
**Interpretation:** parser, sweep-reference and limited subject-grouping feasibility only. This is not cohort-wide QC, a validated cell census, model fitting or biological validation.

## Dataset provenance

- Dandiset: [DANDI:000636 — Human interneuron patch-seq electrophysiology](https://dandiarchive.org/dandiset/000636)
- Version: `0.241120.0510`
- DOI: https://doi.org/10.48324/dandi.000636/0.241120.0510
- Archive status: **DRAFT** at audit time
- Archive metadata: CC-BY-4.0, OpenAccess; 616 cells and 109 human subjects at Dandiset level. These totals were not independently reconstructed.
- Both assets were downloaded from public S3 objects resolved from DANDI's version-pinned asset download redirects. DANDI documents direct anonymous HTTPS access for public, non-embargoed data: https://docs.dandiarchive.org/user-guide-using/accessing-data/downloading/ .

The raw NWB files and internal reports were held only in an ephemeral GitHub Actions runner and deleted after processing. The retained artifact contains de-identified aggregate results only.

## Asset-level findings

| Measure | Asset 1 | Asset 2 |
|---|---:|---:|
| Asset UUID | `b295a1cf-4148-417b-a8cf-76c09750d0d5` | `7ca4662e-7916-4445-9b8d-486c40ed8f6a` |
| Size (bytes) | 32,647,457 | 29,321,423 |
| SHA-256 | `a817612a35b0809a31dace85829b8337a688f2f8e9898c952a164647c672bb6d` | `8e9a5e8af26b4d0e2c02e55fc8f70c296838b1769047e399d551e4de96093a7f` |
| NWB version | 2.3.0 | 2.3.0 |
| Series total | 122 | 104 |
| Unique SweepTable groups | 61 | 52 |
| Current-clamp response/stimulus pairs | 51 | 45 |
| Voltage-clamp response/stimulus pairs | 10 | 7 |
| Observed electrode `cell_id` values | 0 | 0 |
| QC flags | none | none |
| QC status | requires manual review | requires manual review |

PyNWB read two distinct archive-provided `NWBFile.subject.subject_id` values. The public aggregate maps them to temporary labels `participant_001` and `participant_002`; the original subject identifiers are not included in the artifact or the committed manifest. This is evidence of two distinct subject IDs in this two-file sample, not proof of independence across the entire Dandiset or across related Dandisets.

## Recording organisation

Both files use NWB 2.3.0 and the legacy/deprecated `SweepTable`; neither contains the modern `IntracellularRecordingsTable`, simultaneous-recording, sequential-recording, repetition or experimental-condition tables.

Across the two assets:
- 226 series total.
- 113 unique SweepTable sweep groups.
- 96 current-clamp response/stimulus pairs.
- 17 voltage-clamp response/stimulus pairs.
- The table's referenced series were grouped through PyNWB `get_series(sweep_number)`; each current-clamp and voltage-clamp pair was checked against its series category.

The newer NWB ICEphys hierarchy is documented at https://pynwb.readthedocs.io/en/stable/tutorials/domain/plot_icephys.html . The audit therefore retains both modern-table inventory and legacy SweepTable support.

## Signal sampling and unit handling

The QC calculation applies the NWB physical-value transform:

`physical value = stored data × conversion + offset`

The bounded strided sampler inspected **2,092,850 values** across the 226 series. All sampled values were finite (weighted finite fraction 1.0 in each asset/category). This does not mean every sample in the full recordings was scanned.

Observed conversion metadata was consistent across both files:
- Current-clamp response: declared volts; conversion approximately 0.001.
- Current-clamp stimulus: declared amperes; conversion approximately (10^{-12}).
- Voltage-clamp response: declared amperes; conversion approximately (10^{-12}).
- Voltage-clamp stimulus: declared volts; conversion approximately 0.001.

Sampled current-clamp response ranges were approximately −88.2 to +31.3 mV in asset 1 and −100.9 to +37.5 mV in asset 2. These are bounded sample extrema, not full-resolution extrema, biological feature estimates or QC acceptance limits.

## Cell and donor identity crosswalk — pilot resolved

Neither asset exposed a populated `electrode.cell_id` value in the NWB electrode metadata. However, both assets were successfully joined to the official Allen Institute companion metadata using an exact match between the NWB `session_id` and the CSV `nwb_id` field.

For each asset, the crosswalk produced exactly one metadata row with:
- One specimen/cell identifier, mapped to a sample-local pseudonym (`cell_001` or `cell_002`).
- One donor identifier, mapped to a sample-local pseudonym (`donor_001` or `donor_002`).
- One transcriptomic-type annotation available.
- `Has_ephys = TRUE`.
- One matching row in the companion electrophysiology feature table, with 93 feature columns and 90 non-empty feature values.

Across the two assets, this establishes two distinct specimen IDs and two distinct donor IDs in this pilot. The public report and manifest omit original specimen, donor, cell-name and nwb_id values. Ordinal labels are local to this two-asset sample and may change when the cohort is expanded.

The companion source is [AllenInstitute/human_patchseq_gaba](https://github.com/AllenInstitute/human_patchseq_gaba), pinned at commit `5eb357a1cea246c7c847b5608a8fc7e87ea95b58`. It supplies `LeeDalley_manuscript_metadata_v2.csv` and `LeeDalley_ephys_fx.csv`. Its repository licence is an Allen Institute Software License with a non-commercial restriction, separate from the DANDI CC-BY-4.0 licence. The raw CSVs are downloaded only to an ephemeral runner and are not redistributed.

This is a verified crosswalk for two assets, not a complete Dandiset cell/donor census. The reference feature table comes from the same study; matching it is data-linkage verification, not independent model validation.

## Interpretation and limitations

- The Dandiset version is DRAFT; confirm a stable version and current reuse terms before cohort analysis.
- Only two assets from one Dandiset were inspected. The archive-level counts of 616 cells and 109 subjects are metadata, not verified counts from this sample.
- Two distinct NWB subject IDs were observed, but donor overlap across Dandisets and the complete cohort has not been assessed.
- Electrode cell IDs were not observed in these files; a cell-level manifest remains blocked.
- No protocol-specific quality thresholds, artefact rejection, filtering, spike detection, feature extraction, passive model fitting, reduced model fitting or conductance-based modelling was performed.
- Empty automatic QC flag lists do not equal manual QC approval; both files remain `requires_manual_review`.
- Consent/ethics and permitted secondary-use scope require source-document review before wider analysis.

## Persistent manifests

- [Asset-level provenance and QC manifest](../data/provenance/hf_neuro_dandi_asset_manifest.csv)
- [Pseudonymised cell/donor crosswalk manifest](../data/provenance/hf_neuro_dandi_cell_donor_manifest.csv)

The labels `participant_001/002`, `cell_001/002` and `donor_001/002` are ordinal pseudonyms for this two-asset sample. They are not original identifiers and may be regenerated when the cohort is expanded. No age, sex, disease category, donor code, specimen ID, cell name or raw electrophysiology feature values are committed.

## Next gates

1. Verify a stable published DANDI version and source publication/protocol terms.
2. Inspect additional assets spanning more subjects and sessions; check subject IDs, repeated sessions, cell identifiers and donor overlap.
3. Determine whether cell identity can be recovered from Patch-seq/processing metadata without unsupported assumptions.
4. Expand the verified session_id → nwb_id → specimen/donor crosswalk to a larger representative asset sample and create a cohort-wide donor/cell manifest with stable, documented pseudonymisation.
5. Freeze protocol-specific QC/exclusion rules before feature extraction.
6. Only then begin donor-grouped baseline modelling and held-out evaluation.

## Reproducibility links

- Multi-asset pilot workflow: https://github.com/culprit-k/HOMO-FUTURUS-HF-DOB./actions/runs/48235335708
- Full test suite: https://github.com/culprit-k/HOMO-FUTURUS-HF-DOB./actions/runs/48235335726
- [Asset provenance manifest](../data/provenance/hf_neuro_dandi_asset_manifest.csv)
- [Pseudonymised cell/donor manifest](../data/provenance/hf_neuro_dandi_cell_donor_manifest.csv)
- [Dataset and simulator audit](../docs/OPEN_HUMAN_NEURON_DATASET_AUDIT.md)
- [Benchmark protocol](../docs/HF_NEURO_N2_BENCHMARK_SPEC.md)
