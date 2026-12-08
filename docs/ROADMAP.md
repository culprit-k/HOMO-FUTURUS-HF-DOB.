# HOMO FUTURUS / HF-DOB Roadmap

## 0.1 — Initial scaffold
- Reference-organism profile scaffold.
- Abstract single-allele population simulation.
- Web and desktop entry points.

## 0.2 — Cardiovascular foundation
- Transparent steady-state cardiovascular approximation.
- Explicit equations, units, input ranges, limitations and automated tests.

## 0.3 — Multidisciplinary architecture and brain-first foundation
- Programme charter and multiscale interface principles.
- HF-NEURO classical Hodgkin–Huxley reference module.
- HF-CHEM generic deterministic mass-action engine.
- HF-THERMO lumped energy-balance primitive.
- HF-CORE provenance metadata and research documentation.
- Neural, chemical and thermodynamic API endpoints.
- Research workstreams, AI strategy, review protocol and hypothesis register.

## 0.4 — Evidence-backed human neuroscience (active research milestone)
- Desk-audit open human electrophysiology resources, dataset access terms and simulator options: [dataset and simulator audit](OPEN_HUMAN_NEURON_DATASET_AUDIT.md).
- Freeze the donor-grouped human-neuron benchmark protocol before fitting: [HF-NEURO N2 benchmark specification](HF_NEURO_N2_BENCHMARK_SPEC.md).
- Inspect exact DANDI versions, NWB assets, protocols, donor/cell metadata, QC fields and ethics/consent documentation.
- Implement ingestion and feature extraction only after the actual files and metadata are available; test parsing with synthetic fixtures separately from human observations.
- Compare passive/reduced baselines first; use detailed NEURON models only when morphology and channel parameters are sourced.
- Add synaptic models and plasticity after verification.
- Reproduce small neural circuits with reproducible reference behaviours.
- Add modality-specific measurement models for EEG, MEG, fMRI or intracranial data only with suitable assumptions.

## 0.5 — Whole-body physiology and multiscale coupling
- Respiratory, renal, endocrine, immune, digestive and metabolic subsystems.
- Neural-autonomic, neuroendocrine and brain–body couplings.
- Explicit time-scale management and conservation checks.

## 0.6 — Genetics, molecular systems and AI
- Curated molecular reaction and gene-regulatory models.
- Genotype and expression provenance; cautious links to cellular phenotypes.
- Hybrid AI benchmarks against mechanistic and statistical baselines.

## 0.7 — Spatial and multidimensional simulation
- Geometry-aware tissue/organ models where equations and data support them.
- Multiphysics, reaction-diffusion and biomechanics.

## 0.8 — Population and evolutionary scenarios
- Multiple simulated individuals and populations.
- Mutation, recombination, drift, selection, migration, demographic history and environmental assumptions.
- Uncertainty-aware conditional scenarios.

## 1.0 — Integrated research environment
Release only after subsystem-specific benchmarks, independent validation, reproducible provenance, software-quality checks, expert review and clear intended-use limitations.

The roadmap is a research sequence, not a guarantee of completion dates or results.
