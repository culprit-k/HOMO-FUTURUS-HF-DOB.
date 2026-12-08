# Reproducibility Standard

Every result must identify Git commit/release, dependencies, operating system and hardware, model/version, parameter hash, dataset accession/version/licence, preprocessing, random seeds, solver/time-step/tolerance, experiment configuration, output location, metric definitions and evaluation split.

Keep raw data separate from code. Do not commit private, identifiable or restricted data. Use versioned scripts and data dictionaries. Immutable releases should accompany published analyses. Deterministic runs should reproduce within documented tolerances; stochastic runs should be repeated across seeds and report variability.
