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
- Status: software implemented and CI-tested; no real DANDI NWB asset has yet been processed.

### 0.4c — Empirical asset inspection (next)
- Re-check exact DANDI version status, terms and permitted reuse.
- Download a limited representative asset and validate PyNWB parsing against its intracellular-recordings tables.
- Create asset-level QC and donor/cell manifests; resolve donor overlap and metadata gaps.
- Set protocol-specific QC thresholds before feature extraction.

### 0.4d — Human neuronal benchmark (blocked until 0.4c)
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
