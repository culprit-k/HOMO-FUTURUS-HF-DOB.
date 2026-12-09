# HF-ORGANISM N5.3 — Two-element Windkessel reference model

## Purpose and status

This component adds an analytically solvable arterial pressure waveform alongside the existing steady-state cardiovascular snapshot.

Implementation: `backend/cardiovascular_windkessel.py`  
API: `POST /api/cardiovascular/windkessel`

Scientific status: reduced-order analytic reference, not a validated full-circulation model.

## Model

The two-element Windkessel arterial compartment is represented by:

`C dP/dt = Qin(t) - (P - Pv)/R`

where:
- `P` is arterial compartment pressure (mmHg).
- `Pv` is central venous reference pressure (mmHg).
- `R` is systemic resistance (Wood units converted to mmHg·s/L).
- `C` is arterial compliance (mL/mmHg converted to L/mmHg).
- `Qin(t)` is prescribed inflow (L/s).

The inflow is approximated as a rectangular pulse during systolic ejection:
- `Qin = SV / Te` during ejection.
- `Qin = 0` during diastole.

For each segment, the first-order RC equation has an exact exponential solution. The starting pressure is solved analytically for periodic steady state, so the reported cycle begins and ends at the same pressure without an arbitrary warm-up simulation.

The cycle-mean pressure obeys:
`MAP = Pv + R × CO`

This provides a useful consistency check against the existing steady-state model. Pulse pressure and the waveform now arise from the RC dynamics rather than the prior direct stroke-volume/compliance approximation.

## Default synthetic fixture

At HR 70 bpm, SV 70 mL, SVR 18 Wood units, CVP 5 mmHg, compliance 1.5 mL/mmHg and ejection fraction 0.35:
- Cardiac output: 4.9 L/min.
- Mean arterial pressure: 93.2 mmHg.
- Model diastolic pressure: approximately 78.5114 mmHg.
- Model systolic pressure: approximately 108.6848 mmHg.
- Model pulse pressure: approximately 30.1734 mmHg.

These are deterministic outputs of the stated reduced-order assumptions, not a claim that the values are clinically accurate or representative.

## Assumptions and limitations

- Two-element resistance-compliance representation.
- One systemic arterial compartment.
- Prescribed rectangular ejection flow; the ventricle is not dynamically modelled.
- Constant R, C and venous reference pressure during the cycle.
- Periodic steady state only; no transient response from arbitrary initial conditions.
- No ventricular pressure-volume loop, valves, pulmonary circulation, regional beds, wave propagation, baroreflex, autonomic regulation, autoregulation or exercise controller.
- No individual calibration or clinical use.

## Verification

Tests verify the analytic periodic solution, exact cycle closure, requested waveform sample count, mean pressure consistency, compliance/pulse-pressure behaviour and invalid parameter rejection. API tests cover waveform output and input bounds.

## Evidence and model-selection context

Shi Y, Lawford P, Hose R. *Review of zero-D and 1-D models of blood flow in the cardiovascular system*. BioMedical Engineering OnLine. 2011;10:33. DOI: 10.1186/1475-925X-10-33.

This review describes the role and limitations of 0D lumped-parameter and 1D cardiovascular models, including resistance/compliance representations and their use in multiscale modelling. It supports selecting a reduced-order model class; it does not validate this specific implementation or its parameters.

This implementation is an original minimal reference equation, not a port of a specific published model. Any future reuse of published parameter sets or model code requires source and licence review.
