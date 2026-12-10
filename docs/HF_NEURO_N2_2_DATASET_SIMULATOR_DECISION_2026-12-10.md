# HF-NEURO N2.2 — dataset and simulator decision update

**Audit date:** 2026-12-10  
**Decision:** documentation-only milestone. Do not fit a human-cell model or add a simulator dependency.

## Dataset audit update

### DANDI:000023 — Patch-seq recordings from human cortex (June 2020)

- Archive: https://dandiarchive.org/dandiset/000023
- Version DOI: https://doi.org/10.48324/dandi.000023/0.210914.1900
- Archive snapshot: 318 files; 12.4 GB; 56 subjects; version 0.210914.1900.
- Metadata: Human; whole-cell Patch-seq; human neocortex; layer 2/3 keyword; NWB; DANDI OpenAccess; SPDX CC-BY-4.0.
- Protocol: https://www.protocols.io/view/patch-seq-recording-and-extraction-bepyjdpw
- Suitability: strong alternative pilot and possible replication cohort because the archive explicitly describes whole-cell Patch-seq from human neocortex.
- Release caveat: archive currently marks the version DRAFT, not a published stable release. Open access and CC-BY-4.0 do not replace review of the source paper, consent/ethics statements, attribution requirements and proposed secondary-use scope.
- Not established: current-clamp asset count, unique eligible cells after QC, stimulus coverage, donor overlap with DANDI:000636/000228/000337, temperature, access resistance, recording-quality metadata and donor-grouped split feasibility.
- Decision: high-priority candidate; not an independent external validation cohort until donor overlap and protocol compatibility are checked.

### DANDI:000636 — Human interneuron Patch-seq

- Archive: https://dandiarchive.org/dandiset/000636
- Version DOI: https://doi.org/10.48324/dandi.000636/0.241120.0510
- The existing two-asset PyNWB pilot and 706-asset provisional crosswalk remain useful technical evidence, but the version is DRAFT and cohort reconciliation remains unresolved.
- Keep the 690-asset specimen crosswalk, 16 unmatched assets, 102 mapped donors, 109 subject folders, archive summary of 616 cells, and manuscript/companion metadata totals as distinct quantities. Do not collapse them into one asserted cohort size.
- The two-file pilot has a verified session_id-to-Allen-nwb_id mapping, but it is not full-cohort protocol validation or cell-level QC.
- Allen companion metadata is under a separate Allen Institute Software License with a non-commercial restriction, distinct from the DANDI CC-BY-4.0 data licence.

### DANDI:000228 and DANDI:000337

- https://dandiarchive.org/dandiset/000228
- https://dandiarchive.org/dandiset/000337
- Retain as secondary Patch-seq candidates from the existing audit. Recheck exact versions, release state, donor overlap, QC-eligible cells, protocol coverage and asset-specific terms before pooling or external validation.

### DANDI:001855

- https://dandiarchive.org/dandiset/001855
- Retain as supplementary only. Existing audit records five subjects and missing anatomical information; not suitable as a stand-alone donor-generalisation cohort.

### DANDI:000108 — excluded from electrophysiology benchmark

- Archive: https://dandiarchive.org/dandiset/000108
- Current metadata describes light-sheet imaging of human brain tissue, BIDS/OME-NGFF, 147 samples and five subjects; DRAFT, OpenAccess and CC-BY-4.0.
- This is imaging, not intracellular electrophysiology or NWB patch-clamp data. Do not count it as an electrophysiology cohort. It may be relevant to a separately specified anatomical/imaging workstream.

### Cohort selection

DANDI:000023 is a strong alternative primary pilot because the archive explicitly describes whole-cell Patch-seq from human neocortex and reports 56 subjects. DANDI:000636 remains the richer technical pilot because actual NWB files and a broad manifest crosswalk have already been inspected. Neither is cleared for benchmark fitting: both reviewed version records are DRAFT and both require source-document review, donor-level reconciliation and protocol-specific QC. Next action is a controlled comparison of exact pinned versions, not choosing solely by archive subject count.

## Simulator options and decision

| Simulator | Appropriate role | Upstream software licence | Decision |
|---|---|---|---|
| NEURON | Detailed single-cell and multicompartment conductance models; Python/HOC; morphology/mechanism models | BSD-3-Clause (verify exact pinned release and bundled mechanisms) | Preferred detailed-cell candidate, not yet integrated; human mechanisms and parameter provenance are prerequisites. |
| Arbor | Detailed multicompartment cells and scalable networks; performance-portable CPU/GPU/HPC | BSD-3-Clause | Later alternative if measured scale/performance needs justify integration. |
| Brian2 | Python-first reduced spiking models and network experiments | CeCILL-2.1 | Suitable for later circuit work; not first choice for morphology-aware patch-clamp cell fitting. |
| Existing in-repository Hodgkin–Huxley | Numerical reference example | Project code | Retain as canonical squid-axon reference only; never score as human or transfer its parameters. |

Primary software references:
- NEURON documentation/source: https://www.neuronsimulator.org/en/latest/ ; https://github.com/neuronsimulator/nrn
- Arbor documentation/source: https://docs.arbor-sim.org/ ; https://github.com/arbor-sim/arbor
- Brian2 documentation/licence: https://brian2.readthedocs.io/ ; https://github.com/brian-team/brian2/blob/master/LICENSE
- NWB specification: https://nwb-schema.readthedocs.io/en/stable/format_description.html
- DANDI cellular electrophysiology standard: https://docs.dandiarchive.org/getting-started/data-standards/
- Allen human Patch-seq processing/data access: https://ipfx.readthedocs.io/en/latest/download_data.html

No simulator was installed or added to dependencies. Pinning an engine before cohort and model class selection would add maintenance and licence obligations without improving evidence.

## Benchmark specification — operational freeze

The normative protocol remains [HF-NEURO N2 benchmark specification](HF_NEURO_N2_BENCHMARK_SPEC.md). This addendum freezes these constraints:

1. Record Dandiset ID, exact version DOI, archive status at access time, asset UUID, SHA-256, NWB version, download date and citation. Never use a moving draft alias in a reproducible run.
2. Review publication, protocol, consent/ethics statements and permitted secondary-use scope before analysis. Public download does not prove unrestricted research or commercial reuse.
3. Demonstrate an unambiguous cell-to-donor map from dataset-supported metadata. Keep all cells, sessions and sweeps from a donor in one fold. If identity is unavailable or ambiguous, stop population-level evaluation.
4. Link current-clamp stimulus/response pairs through NWB references or documented acquisition metadata. Keep voltage-clamp separate. Verify units, conversion, offset, sampling rate, temperature, stimulus waveform and recording QC fields; missing metadata remain missing.
5. Freeze machine-readable inclusion/exclusion manifest and protocol-specific QC thresholds before model test inspection. Bounded strided QC is triage, not full-resolution quality assurance.
6. Freeze algorithms/windows for baseline membrane potential, input resistance, membrane time constant, spike threshold/amplitude/half-width, after-hyperpolarisation, F-I curve and adaptation. Missing features remain missing with reasons.
7. Model ladder: B0 passive RC/descriptive baseline; B1 named reduced spiking model; B2 NEURON detailed-cell model only if morphology and conductance mechanisms/parameters have cell-type and source provenance. Keep squid HH out of human model ranking.
8. Use donor-grouped outer evaluation (leave-one-donor-out only if eligible donor count and per-donor coverage support it); nested donor-grouped tuning on training donors only. Do not use DANDI:000023 as external validation until donor overlap with the selected training cohort is ruled out.
9. Report per-cell and donor-aggregated MAE/RMSE in physical units, held-out waveform error, spike-count error, F-I curve error, predictive interval coverage/width, per-donor variation, failures and baseline comparisons. Do not invent numeric pass thresholds before QC-only review and preregistration.
10. Record code commit, Python/dependency versions, PyNWB/HDMF, simulator version, model config, seeds, preprocessing, split manifest, hardware, command and output hashes.
11. Interpret only as cellular electrophysiology reproduction/prediction. No memory, cognition, consciousness, whole-brain or clinical claims follow.

## Implementation decision

No new model or ingestion code is added in N2.2. Existing code already provides optional PyNWB inventory, provenance capture, legacy SweepTable traversal, modern ICEphys table inventory, NWB conversion/offset-aware bounded QC, pseudonymised crosswalk utilities and synthetic tests. The missing scientific inputs are a stable/version-cleared dataset, source-document reuse review, full donor/cell reconciliation, protocol-specific QC adjudication and a frozen eligible cohort.

Implementing a passive or conductance model now would require unsupported choices about cell identity, protocol and parameter provenance. The defensible action is to preserve existing tested tooling and document the stop condition.

## Blockers and next steps

**Blocked**
- Leading candidate versions DANDI:000023 and DANDI:000636 are currently DRAFT.
- Dataset-specific ethics/consent and permitted secondary-use scope have not been independently cleared.
- DANDI:000636 crosswalk does not reconcile with archive/manuscript counts; 16 assets lack Allen metadata matches.
- DANDI:000023 asset manifest, cell/donor crosswalk, protocol fields and donor overlap have not been audited.
- No protocol-specific manual QC manifest or donor-held-out split is frozen.
- No human-cell feature benchmark or fitted human neuron model exists.

**Next**
1. Compare complete version-pinned DANDI:000023 and DANDI:000636 manifests/metadata without downloading unnecessary raw human data.
2. Obtain maintainer clarification on DRAFT status and permitted reuse/ethics documentation.
3. Validate identity mapping and current-clamp protocol metadata on a stratified asset sample; then build a donor-grouped QC manifest.
4. Freeze inclusion rules and splits before feature extraction/model fitting.
5. Only then implement the smallest passive baseline and reproduce features independently; introduce NEURON only if a sourced detailed-cell model is justified.

## Source register

- DANDI:000023: https://dandiarchive.org/dandiset/000023 (accessed 2026-12-10)
- DANDI:000636: https://dandiarchive.org/dandiset/000636 (accessed 2026-12-10)
- DANDI:000228: https://dandiarchive.org/dandiset/000228
- DANDI:000337: https://dandiarchive.org/dandiset/000337
- DANDI:001855: https://dandiarchive.org/dandiset/001855
- DANDI:000108: https://dandiarchive.org/dandiset/000108 (imaging-only exclusion; accessed 2026-12-10)
- DANDI documentation: https://docs.dandiarchive.org/introduction/
- DANDI NWB/BIDS standards: https://docs.dandiarchive.org/getting-started/data-standards/
- Allen IPFX data access: https://ipfx.readthedocs.io/en/latest/download_data.html
- NEURON: https://www.neuronsimulator.org/en/latest/
- Arbor: https://docs.arbor-sim.org/
- Brian2: https://brian2.readthedocs.io/
- NWB format: https://nwb-schema.readthedocs.io/en/stable/format_description.html
