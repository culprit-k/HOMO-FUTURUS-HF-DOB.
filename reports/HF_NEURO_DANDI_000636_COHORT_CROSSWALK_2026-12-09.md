# HF-NEURO — DANDI:000636 full-manifest crosswalk audit

**Audit date:** 2026-12-09  
**Milestone:** HF-DOB 0.4c — dataset and identity crosswalk audit  
**Status:** provisional crosswalk completed; cohort count reconciliation remains open  
**Dandiset version:** `0.241120.0510` — marked DRAFT

## Executive result

The version-pinned DANDI API returned all 706 assets in this version. All 706 paths were NWB files with a session token. A filename-derived session token was matched against the Allen Institute companion table's `nwb_id` field.

| Measure | Audit result |
|---|---:|
| DANDI assets | 706 |
| Assets with a unique specimen/donor crosswalk | 690 |
| Assets without an Allen `nwb_id` match | 16 |
| Duplicate metadata row groups safely collapsed | 1 |
| Remaining ambiguous specimen/donor mappings | 0 |
| Unique specimen IDs in matched set | 690 |
| Unique donor IDs in matched set | 102 |
| Subject folders observed | 109 |
| Subject folders with a matched asset | 102 |
| Matched cells marked `Has_ephys=TRUE` | 684 |
| Matched cells marked `Has_ephys=FALSE` | 6 |
| Matched cells with a reference ephys feature row | 684 |

The full manifest output is a **provisional path-based crosswalk**, not a cohort-validated biological manifest. Only four raw NWB files were directly opened with PyNWB: two unique matches, one unmatched asset, and one duplicate-row case. All four confirmed that the `ses-` token in the DANDI path equals the actual NWB `session_id`.

## Source-count discrepancy

The archive's displayed DANDI summary reports 616 cells and 109 subjects. The Allen companion metadata CSV contains 779 rows, 778 unique specimen IDs, 152 unique donor IDs and 734 unique `nwb_id` values. Its electrophysiology feature table contains 704 rows, 704 unique specimens and 93 feature columns. The published Science article reports analysis of 778 human neurons.

These are not directly interchangeable counts: archive-level cell count, manuscript sample count, metadata specimens, electrophysiology-eligible cells and DANDI asset/session counts may have different inclusion criteria. The present crosswalk maps 690 DANDI assets to 690 specimen IDs and 102 donors, which differs from both the DANDI archive summary and the manuscript/companion metadata totals. The difference is not explained by the current evidence and must not be forced to reconcile.

Sources:
- DANDI:000636 archive page: https://dandiarchive.org/dandiset/000636
- Lee et al., *Science* (2023), “Signature morphoelectric properties of diverse GABAergic interneurons in the human neocortex”: https://doi.org/10.1126/science.adf6484
- Allen Institute Patch-seq repository: https://github.com/AllenInstitute/human_patchseq_gaba

## Edge-case inspection

Four real NWB files were parsed with PyNWB:
1. Two ordinary matched assets: each NWB `session_id` matched one Allen `nwb_id` row, each resolving to one specimen and one donor.
2. One asset initially classified as unmatched: its DANDI filename session token exactly equalled the NWB `session_id`, but no Allen metadata row had that `nwb_id`. This is a genuine companion-metadata coverage gap for that asset.
3. One asset initially classified as ambiguous: two Allen metadata rows shared the same `nwb_id`, but both rows agreed on exactly one specimen ID and one donor ID. The crosswalk now safely collapses this duplicate metadata row group rather than treating it as two cells.

The inspected files did not expose populated `electrode.cell_id` values. Cell identity is therefore resolved through the external session-to-`nwb_id`-to-specimen mapping, not through the NWB electrode field.

## Companion metadata and licence boundary

The workflow uses these files from AllenInstitute/human_patchseq_gaba at pinned commit `5eb357a1cea246c7c847b5608a8fc7e87ea95b58`:
- `data/LeeDalley_manuscript_metadata_v2.csv`
- `data/LeeDalley_ephys_fx.csv`

For the two pilot assets, the exact join was `NWBFile.session_id → Allen nwb_id`; each mapped to one specimen/donor row with `Has_ephys=TRUE` and one reference feature-table row. The full manifest uses the same path-session token join, with four raw-file checks supporting that rule.

The Allen repository's licence is an Allen Institute Software License with a non-commercial restriction. This is distinct from the DANDI archive's CC-BY-4.0/OpenAccess terms. The raw CSVs and original donor/specimen identifiers are not committed or included in artifacts. The committed two-asset manifest uses sample-local pseudonyms. Obtain permission before commercial reuse.

## What is and is not complete

**Completed**
- Exact version-pinned DANDI asset manifest retrieval and pagination validation.
- Reusable crosswalk script with tests for unique matches, missing matches, duplicate rows, and pseudonymisation.
- Two-asset pilot with full NWB parsing and signal QC.
- Two additional edge-case NWB inspections.
- Pseudonymised two-asset specimen/donor manifest.
- Full 706-asset provisional crosswalk artifact.

**Still open**
- 16 DANDI assets have no Allen `nwb_id` row; they span 9 subject folders, 7 of which have no matched asset and 2 of which have both matched and unmatched assets.
- 7 of the 109 DANDI subject folders do not map to a donor in the Allen metadata.
- The 690 mapped specimen count does not reconcile with DANDI's 616-cell summary or the paper's 778-neuron sample.
- DANDI version is DRAFT.
- The four raw NWB checks do not validate the session-token rule for every asset.
- No full-cohort manual QC, protocol harmonisation, feature extraction, model fitting, or donor-held-out benchmark has been performed.

## Next research gate

1. Ask the DANDI/Allen data maintainers or inspect version history to explain the 616-cell/109-subject archive summary versus the 690 matched asset specimens and 778-cell manuscript/metadata cohort.
2. Resolve the 16 unmatched assets and 7 subject folders without a donor crosswalk.
3. Validate additional raw NWB files across matched, unmatched and duplicate groups.
4. Confirm whether multiple sessions/files can represent one cell and freeze the mapping rule.
5. Promote a full cohort manifest only after source counts and identity mappings are reconciled.
6. Define protocol-specific manual QC and donor-grouped train/test splits before any human-neuron model fitting.

## Reproducibility

- Full crosswalk and edge-case workflow: https://github.com/culprit-k/HOMO-FUTURUS-HF-DOB./actions/runs/48238151737
- Complete software tests: https://github.com/culprit-k/HOMO-FUTURUS-HF-DOB./actions/runs/48238151661
- Crosswalk implementation: [hf_neuro_dandi_crosswalk.py](../scripts/hf_neuro_dandi_crosswalk.py)
- Crosswalk tests: [test_dandi_crosswalk.py](../tests/test_dandi_crosswalk.py)
- Two-asset cell/donor manifest: [CSV](../data/provenance/hf_neuro_dandi_cell_donor_manifest.csv)
