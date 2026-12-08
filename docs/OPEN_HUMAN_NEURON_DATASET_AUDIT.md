# HF-NEURO N2 — Open Human Neuronal Electrophysiology Dataset Audit

**Audit date:** 2026-12-09  
**Status:** desk audit of public archive metadata and official project documentation; raw NWB assets have not been downloaded or inspected.  
**Decision:** proceed to a controlled metadata-and-file audit, not yet to model fitting or a human-neuron validation claim.

## Scope and inclusion rules

The target is cellular electrophysiology from human neuronal tissue, especially whole-cell patch-clamp recordings with traceable stimulus/response series. A dataset is only eligible for quantitative benchmarking after the exact Dandiset version, asset manifest, NWB contents, recording protocol, donor/cell metadata, ethics/consent statements, and reuse conditions have been checked. Public access and a CC-BY licence do not by themselves establish that every proposed analysis is appropriate or that all needed covariates are present.

Archive counts below are the DANDI landing-page metadata observed on the audit date. They are not counts independently recomputed from NWB assets. DANDI versions are marked **DRAFT** in the metadata snapshot; re-check version status and DOI before analysis.

## Candidate datasets

### 1. DANDI:000228 — 20220330_AIBS_Patchseq_human

- Landing page: https://dandiarchive.org/dandiset/000228
- Version DOI shown: https://doi.org/10.48324/dandi.000228/0.260829.2040
- Snapshot: 91 files; 5.8 GB; 32 human subjects; version 0.260829.2040 (DRAFT in archive metadata).
- Modality: Patch-seq; current-clamp and voltage-clamp series; NWB.
- Archive metadata: human; Patch-seq; keywords include neocortical; U01 Lein PatchSeq upload March 2022.
- Access/licence shown: DANDI OpenAccess; SPDX CC-BY-4.0.
- Suitability: **first candidate for the primary pilot**, because the archive metadata reports the largest subject count among the reviewed candidates and both current- and voltage-clamp recordings.
- Limitations/gaps: archive metadata does not establish the number of usable cells, sweeps, protocols, or quality-controlled current-clamp traces. The anatomical metadata is incomplete on the landing page; do not assume a precise cortical layer or cell class from the project name. Donor-level covariates, tissue context, temperature, series resistance, recording quality, consent/ethics documentation, and asset-level attribution still require inspection.

### 2. DANDI:000337 — 20220917_AIBS_Patchseq_human

- Landing page: https://dandiarchive.org/dandiset/000337
- Version DOI shown: https://doi.org/10.48324/dandi.000337/0.260917.2218
- Snapshot: 21 files; 1.5 GB; 12 human subjects; version 0.260917.2218 (DRAFT in archive metadata).
- Modality: Patch-seq from human neocortical neurons; current-clamp and voltage-clamp; NWB.
- Access/licence shown: DANDI OpenAccess; SPDX CC-BY-4.0.
- Suitability: **high-priority secondary cohort / replication candidate**, with an explicit neocortical description.
- Limitations/gaps: smaller subject count and file count; usable-cell count and recording-protocol comparability are not established from the landing page. Must inspect donor overlap with other Patch-seq uploads before treating it as independent replication.

### 3. DANDI:001855 — 20260623_AIBS_Patchseq_BICAN_human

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

**Proceed:** metadata inventory and controlled NWB inspection for DANDI:000228 first, then compare DANDI:000337. Keep DANDI:001855 supplementary until region/protocol gaps are resolved.

**Blocked:** model fitting, parameter claims, train/test split construction and human-cell validation remain blocked until raw assets and donor/cell metadata are inspected, ethics/consent and version-specific terms are verified, and usable current-clamp protocols are enumerated. No raw dataset was downloaded or analysed during this desk audit.

## Source register

- DANDI:000228 — https://dandiarchive.org/dandiset/000228
- DANDI:000337 — https://dandiarchive.org/dandiset/000337
- DANDI:001855 — https://dandiarchive.org/dandiset/001855
- Allen Cell Types — https://celltypes.brain-map.org/
- AllenSDK cell types documentation — https://allensdk.readthedocs.io/en/latest/cell_types.html
- NEURON — https://www.neuronsimulator.org/ ; https://github.com/neuronsimulator/nrn
- Arbor — https://docs.arbor-sim.org/ ; https://github.com/arbor-sim/arbor
- Brian2 — https://brian2.readthedocs.io/ ; https://github.com/brian-team/brian2
