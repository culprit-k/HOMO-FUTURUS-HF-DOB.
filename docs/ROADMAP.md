# HOMO FUTURUS / HF-DOB Roadmap

## 0.1 — Initial scaffold
- Reference-organism profile scaffold.
- Abstract single-allele population simulation.
- Web and desktop entry points.

## 0.2 — Cardiovascular foundation
- Transparent steady-state cardiovascular approximation.
- Explicit equations, units, input ranges, limitations and automated tests.

## 0.3 — Multidisciplinary architecture and brain-first foundation
- Research charter and multiscale interface principles.
- HF-NEURO classical Hodgkin–Huxley squid giant-axon reference module.
- HF-CHEM generic deterministic mass-action engine.
- HF-THERMO lumped energy-balance primitive.
- HF-CORE provenance metadata and research documentation.
- Research laboratory UI, API, evidence policy and experiment protocols.

## 0.4 — Evidence-backed human neuroscience

### 0.4a — Dataset and simulator desk audit
- Audit public human electrophysiology cohorts, archive release states, access information and simulator options.
- Define the donor-grouped benchmark protocol before model fitting.

### 0.4b — NWB ingestion and first-pass QC software
- Implement optional PyNWB file inventory and provenance capture.
- Record DANDI version DOI, asset UUID, file checksum, subject metadata, NWB series, units, timebase and electrode fields.
- Add bounded descriptive signal QC, JSON/CSV reporting and synthetic-fixture tests.
- Status: software implemented, synthetic-tested and run against one real DANDI:000636 asset; supports legacy SweepTable and modern ICEphys table inventory.

### 0.4c — Empirical asset inspection (pilot completed; cohort audit next)
- Completed: downloaded and parsed two DANDI:000636 NWB 2.3.0 assets; recorded checksums and exact version provenance.
- Completed: verified legacy SweepTable references for 113 sweep groups (96 current-clamp and 17 voltage-clamp pairs); modern ICEphys tables were absent in both files.
- Completed: observed two distinct archive subject IDs; electrode.cell_id was absent, but exact NWB session_id → Allen nwb_id crosswalk mapped two specimen/cell groups and two donor groups. Each matched one Has_ephys=TRUE row and one electrophysiology feature-table row.
- Completed: applied NWB conversion/offset before bounded descriptive signal QC; 2,092,850 strided samples were finite. Raw assets and companion CSVs were removed from the ephemeral runner; only de-identified aggregate reports and pseudonymised manifests were retained.
- Completed: full 706-asset manifest retrieval and provisional crosswalk; 690 specimen IDs and 102 donors mapped, 16 assets unmatched, one duplicate row group safely collapsed. Four raw NWB files were parsed to validate session-token matching and edge cases.
- Open: archive count reconciliation (616 cells/109 subjects vs 690 mapped specimens/102 donors and the 778-neuron paper cohort), 16 unmatched assets, 7 subject folders without donor mapping, DRAFT version status and protocol-specific QC.
- Next: resolve the source-count and identity gaps with data maintainers, validate additional raw assets, then freeze cohort QC rules. The companion metadata has a separate non-commercial licence.
- Set protocol-specific QC thresholds before feature extraction.

### 0.4d — Human neuronal benchmark (blocked until cohort-level 0.4c gates pass)
- Implement passive and reduced baselines, then detailed human-cell models only where morphology and channel parameters are sourced.
- Use donor-level held-out evaluation, uncertainty, baseline comparisons and independent review.
- Add synapses and small circuits only after isolated model benchmarks.

## 0.5 — Whole-body physiology and multiscale coupling
- Respiratory, renal, endocrine, immune, digestive and metabolic subsystems.
- Neural-autonomic, neuroendocrine and brain–body couplings.
- Explicit time-scale management and conservation checks.

## 0.6 — Genetics, molecular systems and AI
- Curated molecular reaction and gene-regulatory models.
- Genotype and expression provenance; cautious links to cellular phenotypes.
- Hybrid AI benchmarks against mechanistic and statistical baselines.

## 0.7 — Spatial and multidimensional simulation
- Geometry-aware tissue/organ models where data and equations support them.
- Multiphysics, reaction-diffusion and biomechanics.

## 0.8 — Population and evolutionary scenarios
- Multiple simulated individuals and populations.
- Mutation, recombination, drift, selection, migration, demographic history and environmental assumptions.
- Uncertainty-aware conditional scenarios.

## 1.0 — Integrated research environment
Release only after subsystem-specific benchmarks, independent validation, reproducible provenance, software-quality checks, expert review and clear intended-use limitations.

The roadmap is a research sequence, not a guarantee of completion dates or results.


## HF-NEURO N2.1 update — 2026-12-09

- Cohort-count reconciliation is substantially resolved by the independent Encore Science full-file reproduction. The DANDI `numberOfCells=616` summary is identified as a metadata error; 706 one-cell NWB assets split into 690 Allen-linked and 16 unlabelled files. Of the 690 linked files, 684 are `Has_ephys=TRUE` and 6 are `Has_ephys=FALSE`. The 704 ephys-positive Allen rows include 14 without `nwb_id` and 6 whose `nwb_id` is absent from this DANDI version.
- The 109 DANDI subject folders are not interchangeable with donor IDs; the external QC-passing labelled subset contains 102 Allen donor IDs.
- The independent full-file audit reports 625 assets at 50 kHz only, 78 at 200 kHz only, one mixed 25/50 kHz, one mixed 50/200 kHz, and one unresolved. This is a protocol-review blocker, not an automatic exclusion rule.
- Added `reports/HF_NEURO_DANDI_000636_EXTERNAL_RECONCILIATION_2026-12-09.md`, plus an aggregate-only sampling-rate audit utility and five synthetic tests.
- Human-neuron model fitting remains blocked pending maintainer clarification, independent core-feature reproduction, manual QC, and donor-grouped split validation.
