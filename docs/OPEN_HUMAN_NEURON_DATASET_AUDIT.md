# HF-NEURO N2 — Open Human Neuronal Electrophysiology Dataset Audit

**Audit date:** 2026-12-09  
**Status:** desk audit plus a successful single-asset NWB parsing pilot. Two raw assets from DANDI:000636 were downloaded in an ephemeral GitHub Actions runner, inspected with PyNWB, checksummed, and removed after a de-identified aggregate report was produced. The Dandiset version remains DRAFT; this is a technical parsing pilot, not cohort validation.  
**Decision:** proceed to a controlled metadata-and-file audit, not yet to model fitting or a human-neuron validation claim.

## Scope and inclusion rules

The target is cellular electrophysiology from human neuronal tissue, especially whole-cell patch-clamp recordings with traceable stimulus/response series. A dataset is only eligible for quantitative benchmarking after the exact Dandiset version, asset manifest, NWB contents, recording protocol, donor/cell metadata, ethics/consent statements, and reuse conditions have been checked. Public access and a CC-BY licence do not by themselves establish that every proposed analysis is appropriate or that all needed covariates are present.

Archive counts below are the DANDI landing-page metadata observed on the audit date. They are not counts independently recomputed from NWB assets. DANDI versions are marked **DRAFT** in the metadata snapshot; re-check version status and DOI before analysis.

## Candidate datasets

### 1. DANDI:000636 — Human interneuron patch-seq electrophysiology

- Landing page: https://dandiarchive.org/dandiset/000636
- Version DOI shown: https://doi.org/10.48324/dandi.000636/0.241120.0510
- Snapshot: 706 files; 24.5 GB; 616 cells; 109 human subjects; version 0.241120.0510 (DRAFT in archive metadata).
- Modality: human neocortical interneuron Patch-seq; current-clamp and voltage-clamp; NWB.
- Access/licence shown: DANDI OpenAccess; SPDX CC-BY-4.0.
- Suitability: **leading pilot and primary-cohort candidate** because the archive describes human neocortical interneurons and reports a larger cell/subject inventory than the other candidates reviewed.
- Pilot asset 1: 32,647,457 bytes; asset UUID `b295a1cf-4148-417b-a8cf-76c09750d0d5`; SHA-256 `a817612a35b0809a31dace85829b8337a688f2f8e9898c952a164647c672bb6d`.
- Pilot asset 2: 29,321,423 bytes; asset UUID `7ca4662e-7916-4445-9b8d-486c40ed8f6a`; SHA-256 `8e9a5e8af26b4d0e2c02e55fc8f70c296838b1769047e399d551e4de96093a7f`.
- Actual NWB format version: 2.3.0.
- PyNWB inventory: 122 series — 51 current-clamp responses, 51 current-clamp stimuli, 10 voltage-clamp responses and 10 voltage-clamp stimuli.
- Recording organisation: the modern `intracellular_recordings`, simultaneous, sequential, repetition and experimental-condition tables are absent in this file. A legacy/deprecated NWB `SweepTable` is present with 122 rows and 61 unique sweep groups. Using the table's series references (not just equal numeric labels), the parser confirms 51 current-clamp response/stimulus pairs (sweeps 4–54) and 10 voltage-clamp response/stimulus pairs (sweeps 0–3 and 55–60). Each paired group contains two series. The table-derived current-clamp pairs exactly match the series sweep-number cross-check; no mismatch flags were raised.
- Unit scaling: the QC implementation applies `physical_value = stored_data × conversion + offset`. Current-clamp responses were declared in volts with conversion approximately 0.001; current-clamp stimuli were declared in amperes with conversion approximately 1e-12. Voltage-clamp responses used approximately 1e-12; voltage-clamp stimuli approximately 0.001. These factors were read from NWB metadata, not inferred from signal magnitude.
- Bounded signal QC sampled 1,131,990 values across the 122 series (strided, at most 10,000 points per series). Every sampled value was finite. Across the sampled current-clamp response traces, the observed range was approximately −88.2 to +31.3 mV; sampled injected-current range approximately −200 to +400 pA. These are extrema of bounded strided samples, not full-resolution extrema or QC acceptance ranges.
- Two-asset sample summary: 226 series; 113 unique sweep groups; 96 current-clamp pairs; 17 voltage-clamp pairs; 2 distinct archive-provided subject IDs. Both files use the legacy SweepTable; modern ICEphys tables were absent. Although `electrode.cell_id` is absent, both NWB `session_id` values exactly matched one `nwb_id` row in the Allen Institute companion metadata, resolving 2 specimen/cell groups and 2 donor groups. Each match has `Has_ephys=TRUE` and one matching feature-table row (93 columns, 90 non-empty values). Original identifiers are not exported; sample-local pseudonyms are used.
- Limitations/gaps: DANDI version is DRAFT; archive summary counts are not independently reconstructed cohort counts. Two assets do not establish total usable cells, protocol compatibility across the cohort, donor independence, anatomical layer/cell subtype, access-resistance distributions, or quality eligibility. Both files remain marked `requires_manual_review`. Consent/ethics and permitted secondary-use scope still require source-document review.

### 2. DANDI:000228 — 20220330_AIBS_Patchseq_human

- Landing page: https://dandiarchive.org/dandiset/000228
- Version DOI shown: https://doi.org/10.48324/dandi.000228/0.260829.2040
- Snapshot: 91 files; 5.8 GB; 32 human subjects; version 0.260829.2040 (DRAFT in archive metadata).
- Modality: Patch-seq; current-clamp and voltage-clamp series; NWB.
- Archive metadata: human; Patch-seq; keywords include neocortical; U01 Lein PatchSeq upload March 2022.
- Access/licence shown: DANDI OpenAccess; SPDX CC-BY-4.0.
- Suitability: **secondary cohort / replication candidate**, because the archive metadata reports the largest subject count among the reviewed candidates and both current- and voltage-clamp recordings.
- Limitations/gaps: archive metadata does not establish the number of usable cells, sweeps, protocols, or quality-controlled current-clamp traces. The anatomical metadata is incomplete on the landing page; do not assume a precise cortical layer or cell class from the project name. Donor-level covariates, tissue context, temperature, series resistance, recording quality, consent/ethics documentation, and asset-level attribution still require inspection.

### 3. DANDI:000337 — 20220917_AIBS_Patchseq_human

- Landing page: https://dandiarchive.org/dandiset/000337
- Version DOI shown: https://doi.org/10.48324/dandi.000337/0.260917.2218
- Snapshot: 21 files; 1.5 GB; 12 human subjects; version 0.260917.2218 (DRAFT in archive metadata).
- Modality: Patch-seq from human neocortical neurons; current-clamp and voltage-clamp; NWB.
- Access/licence shown: DANDI OpenAccess; SPDX CC-BY-4.0.
- Suitability: **high-priority secondary cohort / replication candidate**, with an explicit neocortical description.
- Limitations/gaps: smaller subject count and file count; usable-cell count and recording-protocol comparability are not established from the landing page. Must inspect donor overlap with other Patch-seq uploads before treating it as independent replication.

### 4. DANDI:001855 — 20260623_AIBS_Patchseq_BICAN_human

- Landing page: https://dandiarchive.org/dandiset/001855
- Version DOI shown: https://doi.org/10.48324/dandi.001855/0.260713.1811
- Snapshot: 50 files; 3.2 GB; 5 human subjects; version 0.260713.1811 (DRAFT in archive metadata).
- Modality: Patch-seq; current-clamp and voltage-clamp; NWB; BICAN upload.
- Access/licence shown: DANDI OpenAccess; SPDX CC-BY-4.0.
- Suitability: **supplementary cohort only** until provenance and metadata are checked.
- Limitations/gaps: only five subjects in the metadata snapshot; DANDI explicitly reports no anatomical information. Do not pool as a homogeneous cortical cohort without resolving brain region and protocol metadata. It is too small to support a stand-alone subject-level generalisation claim.

### 4. Allen Institute Cell Types Database

- Landing page: https://celltypes.brain-map.org/
- SDK documentation: https://allensdk.readthedocs.io/en/latest/cell_types.html
- Resource description: human and mouse single-cell electrophysiology, morphology and transcriptomic data; the SDK supports downloading NWB recordings and morphology.
- Suitability: **valuable supplementary source** for checking feature definitions, electrophysiology processing and multimodal context.
- Limitations/gaps: the reviewed landing-page/SDK material does not provide a single frozen, human-only cohort manifest or a dataset-wide reuse licence for the precise subset. Before use, identify exact human experiment IDs, donor overlap, metadata completeness and applicable terms. Do not assume that all records in this mixed human/mouse resource are eligible.

## Simulator audit

| Simulator | Best role in HF-NEURO | Software licence / access | Important limitation |
|---|---|---|---|
| NEURON | Preferred first detailed-cell engine for morphology-aware, conductance-based single-cell models; Python and HOC interfaces | Open source; upstream project metadata identifies BSD-3-Clause. https://www.neuronsimulator.org/ and https://github.com/neuronsimulator/nrn | It is a simulator, not a source of human parameters. Human morphology/channel mechanisms and fitted parameters must be independently sourced. |
| Arbor | Alternative for morphologically detailed multicompartment cells and high-performance networks | BSD-3-Clause in upstream repository. https://docs.arbor-sim.org/ and https://github.com/arbor-sim/arbor | Higher setup/implementation overhead for a first single-cell benchmark; do not add until a concrete performance or network requirement exists. |
| Brian2 | Lightweight Python-first reduced spiking/network baselines and later circuit experiments | CeCILL-2.1. https://brian2.readthedocs.io/ and https://github.com/brian-team/brian2 | Primarily a clock-driven spiking-network framework; not the default choice for detailed morphology reconstruction from patch-clamp data. |

**Recommendation:** retain the current transparent Hodgkin–Huxley module as a canonical numerical reference only. For the first human-cell benchmark, start with a simple passive membrane / reduced spiking baseline implemented in the project's own testable Python code, then use NEURON for a detailed model only when morphology, channel mechanisms and parameter sources are available. Do not copy squid giant-axon parameters into human cells. Pin simulator versions and preserve their licences if/when integrated.

## Access, licence and human-data safeguards

- DANDI pages currently show OpenAccess and CC-BY-4.0 for the three listed Dandisets. Re-check the exact version page, citation requirements and any asset-specific terms at download time; retain attribution and the version DOI.
- The public metadata reviewed here does not by itself establish the full consent, ethics approval, donor restrictions or permitted secondary-use scope. Locate the dataset publication, protocol and ethics statements before analysis; if unclear, contact dataset maintainers and do not proceed with restricted records.
- Use only de-identified, archive-provided subject identifiers. Do not attempt re-identification or link donors to external identities.
- Keep source NWB files immutable; record checksums, Dandiset version, asset IDs, download date, software versions and processing parameters.
- Do not upload raw human-derived data to third-party services unless the dataset terms and institutional policy explicitly permit it.

## Decision and blockers

**Proceed:** use DANDI:000636 for the pilot and proposed primary cohort, subject to publication of a stable version and full QC. Compare DANDI:000228 and DANDI:000337 as secondary cohorts after donor overlap and protocol comparability checks. Keep DANDI:001855 supplementary until region/protocol gaps are resolved.

**Blocked:** model fitting, parameter claims, train/test split construction and human-cell validation remain blocked until raw assets and donor/cell metadata are inspected, ethics/consent and version-specific terms are verified, and usable current-clamp protocols are enumerated. No raw dataset was downloaded or analysed during this desk audit.

## Source register

- DANDI:000636 — https://dandiarchive.org/dandiset/000636
- DANDI:000228 — https://dandiarchive.org/dandiset/000228
- DANDI:000337 — https://dandiarchive.org/dandiset/000337
- DANDI:001855 — https://dandiarchive.org/dandiset/001855
- Allen Cell Types — https://celltypes.brain-map.org/
- AllenSDK cell types documentation — https://allensdk.readthedocs.io/en/latest/cell_types.html
- NEURON — https://www.neuronsimulator.org/ ; https://github.com/neuronsimulator/nrn
- Arbor — https://docs.arbor-sim.org/ ; https://github.com/arbor-sim/arbor
- Brian2 — https://brian2.readthedocs.io/ ; https://github.com/brian-team/brian2


## Versioned pilot outputs

- [DANDI:000636 single-asset pilot report](../reports/HF_NEURO_DANDI_000636_PILOT_2026-12-09.md)
- [Asset provenance manifest (CSV)](../data/provenance/hf_neuro_dandi_asset_manifest.csv)


- [Two-asset pilot report](../reports/HF_NEURO_DANDI_000636_MULTI_ASSET_PILOT_2026-12-09.md)


## Companion cell metadata source

The official [Allen Institute human_patchseq_gaba repository](https://github.com/AllenInstitute/human_patchseq_gaba) contains `LeeDalley_manuscript_metadata_v2.csv`, with `specimen_id_x`, `cell_name`, `Donor`, transcriptomic annotation and `nwb_id` fields, plus the associated electrophysiology feature table. The CSV is pinned in the audit workflow at commit `5eb357a1cea246c7c847b5608a8fc7e87ea95b58`. Its repository LICENSE is an Allen Institute Software License with a non-commercial restriction; this is separate from the DANDI CC-BY-4.0 licence. The CSV is not rehosted. The automated crosswalk compares NWB file/session/subject identifiers and filenames to candidate metadata keys and reports only aggregate match counts. See [NWB workflow](HF_NEURO_NWB_INGESTION_QC.md) for the exact method and licence boundary.

- [Pseudonymised cell/donor manifest](../data/provenance/hf_neuro_dandi_cell_donor_manifest.csv)


## Full manifest crosswalk status

The version-pinned DANDI manifest contains 706 NWB assets. The provisional filename-session-token → Allen `nwb_id` join maps 690 assets to 690 specimen IDs and 102 donors; 16 assets have no matching Allen row. One duplicate `nwb_id` group was safely collapsed because its two rows agree on one specimen and one donor. The full result does not reconcile with the archive summary (616 cells, 109 subjects), and the 778-neuron Science paper/Allen metadata scope differs. Do not treat the 690-row crosswalk as a validated cohort manifest.

- [Full cohort crosswalk audit report](../reports/HF_NEURO_DANDI_000636_COHORT_CROSSWALK_2026-12-09.md)
