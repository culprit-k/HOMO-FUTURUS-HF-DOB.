# HF-ORGANISM N5.2 — Respiratory gas-exchange reference component

## Status

Implemented as a small steady-state analytic reference component. It is not a dynamic respiratory simulator, clinical calculator or patient-monitoring tool.

Code:
- `backend/respiratory.py`
- `backend/schemas.py`
- `backend/organism/state.py`
- API: `POST /api/respiratory/gas-exchange-reference`

## Equations

### Alveolar ventilation relation

`PACO2 = 0.863 × VCO2 / VA`

The numerical constant is tied to the required unit convention:
- `VCO2`: mL/min at STPD.
- `VA`: L/min at BTPS.
- `PACO2`: mmHg.

The implementation rejects non-positive gas production or alveolar ventilation. Doubling alveolar ventilation at fixed CO2 production halves estimated alveolar CO2 pressure.

### Humidified inspired oxygen pressure

`PIO2 = FiO2 × (PB − PH2O)`

Inspired oxygen fraction, barometric pressure and water-vapour pressure are explicit inputs. This permits an altitude/ambient-pressure scenario to be represented without silently assuming sea level, although the remaining model assumptions still apply.

### Simplified alveolar gas equation

`PAO2 = PIO2 − PaCO2 / R`

Respiratory quotient `R` is an explicit input. If measured arterial CO2 pressure is supplied, it is used in this relation. Otherwise, the steady-state estimated alveolar CO2 pressure is used as an approximation to arterial CO2 pressure.

## Reference fixture

Default synthetic input:
- CO2 production: 200 mL/min STPD.
- Alveolar ventilation: 4.2 L/min BTPS.
- FiO2: 0.21.
- Barometric pressure: 760 mmHg.
- Water-vapour pressure: 47 mmHg.
- Respiratory quotient: 0.8.

Expected analytic outputs:
- Estimated PACO2: approximately 41.0952 mmHg.
- PIO2: 149.73 mmHg.
- Estimated PAO2: approximately 98.361 mmHg.

These are equation fixtures, not a normative human reference range or a measured patient profile.

## Assumptions and limitations

- Steady state; no time integration.
- Constant respiratory quotient.
- Alveolar ventilation and CO2 production use the stated BTPS/STPD conventions.
- Simplified alveolar gas equation without a high-FiO2 correction term.
- If arterial CO2 is not supplied, PACO2 is used as an approximation to PaCO2.
- No dead-space partition, airway mechanics, lung compliance, diffusion limitation, V/Q mismatch, shunt, haemoglobin dissociation, oxygen content, chemoreflex or neural control.
- Does not calculate the alveolar–arterial oxygen gradient because arterial oxygen pressure is not an input/output target here.
- Not validated for diagnosis, treatment, patient monitoring or clinical decisions.

## Shared organism state schema

Added unit-aware variables for minute ventilation, alveolar ventilation, metabolic CO2 production, arterial/alveolar CO2 pressure, alveolar oxygen pressure, inspired oxygen fraction and respiratory quotient. These are interface variables; their presence does not imply a dynamic lung model.

## Verification

Tests cover the analytic default fixture, inverse alveolar-ventilation relationship, use of measured PaCO2, invalid domains, non-finite inputs, negative calculated PAO2 and API behaviour.

## Evidence

- Wang MC, Corbridge TC, McCrimmon DR, Walter JM. *Teaching an intuitive derivation of the clinical alveolar equations: mass balance as a fundamental physiological principle*. Advances in Physiology Education. DOI: 10.1152/advan.00064.2019.
- Albanese A, Cheng L, Ursino M, Chbat NW. *An integrated mathematical model of the human cardiopulmonary system: model development*. American Journal of Physiology-Heart and Circulatory Physiology. DOI: 10.1152/ajpheart.00230.2014.

The first source supports deriving the alveolar ventilation and gas equations from mass balance. The second supports the broader need to model cardiovascular–respiratory interactions rather than treating each system as independent. Neither source alone validates this simplified implementation or its parameters for an individual.
