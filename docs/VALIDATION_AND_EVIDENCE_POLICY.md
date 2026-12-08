# Validation and Evidence Policy

## Evidence labels
- **Measured:** observed data with method and provenance.
- **Literature parameter:** source-derived value with biological context.
- **Calibrated:** fitted parameter with data and protocol recorded.
- **Assumed:** selected value used to run a model.
- **Simulated:** model output, not an observation.
- **Speculative:** conditional scenario without known biological realisation.

## Required subsystem record
Research question; intended use; equations/algorithm; variables and units; parameter provenance and uncertainty; data provenance/licence/ethics; numerical tests; empirical benchmark; calibration and validation split; sensitivity analysis; limitations and prohibited interpretations.

## Validation ladder
A. Software and input correctness.
B. Numerical verification, convergence and conservation.
C. Reproduction of canonical published benchmarks.
D. Independent comparison with experimental observations.
E. External replication, domain-shift and prospective evaluation where ethical.

Passing A or B does not imply C, D or E. AI work also requires leakage controls, baseline models, preregistered metrics, uncertainty calibration and ablations. Claims must not exceed the highest completed validation level.
