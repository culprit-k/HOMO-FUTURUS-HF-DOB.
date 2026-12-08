# HF-DOB validation and quality plan

## Validation layers

1. **Software correctness:** type/range checks, deterministic tests, API contract tests, continuous integration.
2. **Mathematical correctness:** dimensional analysis, equation review, limiting cases and numerical stability.
3. **Physiological plausibility:** compare outputs with authoritative reference cases and ranges, without treating broad population ranges as individual diagnostic cut-offs.
4. **External validation:** test against independent data not used for parameter selection or calibration.
5. **Uncertainty:** propagate input uncertainty; report sensitivity and parameter identifiability.
6. **Reproducibility:** lock dependencies, record model/data versions, seeds, configuration and run metadata.

## HF-DOB 0.2 acceptance gates

- [x] Equations and units documented.
- [x] Inputs range-checked.
- [x] Core outputs tested.
- [x] Directionality checks included for selected perturbations.
- [ ] Independent physiology benchmark completed.
- [ ] External dataset validation completed.
- [ ] Parameter uncertainty analysis completed.
- [ ] Independent code and model review completed.

The unchecked gates are intentionally not claimed as complete.
