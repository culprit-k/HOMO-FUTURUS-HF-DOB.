# HF-DOB 0.2 — Cardiovascular subsystem

## Purpose and status

This module provides a transparent, steady-state lumped-parameter hemodynamic snapshot. It is an educational and research-software prototype intended to make assumptions inspectable and testable. It is **not** a validated cardiovascular digital twin, a patient-specific model, a diagnostic device, or a treatment tool.

## State inputs and units

| Variable | Unit | Default | Meaning |
|---|---:|---:|---|
| Heart rate (HR) | beats/min | 70 | User-specified heart rate |
| Stroke volume (SV) | mL/beat | 70 | User-specified ventricular ejection volume |
| Systemic vascular resistance (SVR) | mmHg·min/L | 18 | Lumped systemic resistance (Wood units) |
| Central venous pressure (CVP) | mmHg | 5 | Downstream pressure approximation |
| Arterial compliance | mL/mmHg | 1.5 | Lumped arterial compliance |

## Equations

1. Cardiac output:

   `CO [L/min] = HR [beats/min] × SV [mL/beat] / 1000`

2. Mean arterial pressure, using the steady-flow pressure–flow relationship:

   `MAP [mmHg] = CVP [mmHg] + CO [L/min] × SVR [mmHg·min/L]`

3. Approximate pulse pressure:

   `PP [mmHg] ≈ SV [mL] / arterial compliance [mL/mmHg]`

4. Approximate systolic and diastolic pressures using the conventional resting-cycle approximation:

   `SBP ≈ MAP + 2/3 × PP`

   `DBP ≈ MAP − 1/3 × PP`

The pulse-pressure and SBP/DBP equations are deliberately simplified approximations. They do not reconstruct a pressure waveform and are sensitive to heart rate, arterial wave reflections, ejection time, vascular properties and other omitted factors.

## Default example

For HR = 70 beats/min, SV = 70 mL/beat, SVR = 18 mmHg·min/L, CVP = 5 mmHg and compliance = 1.5 mL/mmHg:

- CO = 4.9 L/min
- MAP = 93.2 mmHg
- PP ≈ 46.7 mmHg
- estimated SBP ≈ 124.3 mmHg
- estimated DBP ≈ 77.6 mmHg

These are outputs from the chosen example parameters, not a prediction about any individual.

## What is not modelled

- Autonomic/baroreflex control and time-varying feedback
- Frank–Starling response, preload, afterload and contractility as interacting states
- Ventricular pressure-volume loops and electrical conduction
- Pulmonary circulation and right-left ventricular coupling
- Regional organ perfusion, microcirculation and oxygen delivery
- Blood viscosity, vessel geometry and nonlinear vascular mechanics
- Beat-to-beat dynamics, exercise transitions or pharmacological responses

The model does not infer HR, SV or SVR from genotype, anatomy, environment or medication. They are explicit inputs.

## Verification and validation status

Unit tests check arithmetic, directionality under selected controlled perturbations, input bounds and reproducibility of the implementation. Passing these tests verifies code behaviour against the implemented equations; it does **not** establish physiological validity.

Before research-grade use, the module needs:
1. Independent implementation review and dimensional-analysis review.
2. Comparison against a documented reference implementation or published benchmark cases.
3. Sensitivity and uncertainty analysis over parameter ranges.
4. Validation against independent, appropriately consented and governed physiological datasets.
5. Versioned calibration protocol, dataset provenance, and external replication.

## References

- DeMers D, Wachs D. *Physiology, Mean Arterial Pressure*. StatPearls. NCBI Bookshelf. https://www.ncbi.nlm.nih.gov/books/NBK538226/
- Pollock JD et al. *Physiology, Cardiovascular Hemodynamics*. StatPearls. NCBI Bookshelf. https://www.ncbi.nlm.nih.gov/books/NBK470310/
- OpenStax. *Anatomy and Physiology 2e: Blood Flow, Blood Pressure, and Resistance*. https://openstax.org/books/anatomy-and-physiology-2e/pages/20-2-blood-flow-blood-pressure-and-resistance
- Westerhof N, Lankhaar JW, Westerhof BE. The arterial Windkessel. *Medical & Biological Engineering & Computing*. 2009;47:131–141. https://doi.org/10.1007/s11517-008-0359-2
