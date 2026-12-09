# HF-ORGANISM N2 — Common physiological state interface

## Purpose

Independent organ-system models need a shared exchange contract. Every value must retain its variable identity, unit, SI dimension, compartment, owning systems, temporal scale, evidence class, provenance, uncertainty and observation/model method.

Implemented in `backend/organism/state.py` and exposed through:
- `GET /api/organism/state-schema`
- `POST /api/organism/validate-state`

## State schema

Each variable specification declares:
- Stable variable ID and human-readable definition.
- Explicit registered unit and seven-base SI dimension vector.
- Owning organ-system domains and physiological compartments.
- Scientific domain and temporal-scale class.
- Semantic type (continuous, ratio or rate).

The starter catalogue includes membrane potential, neural firing rate, heart rate, cardiac output, mean arterial pressure, respiratory rate, tidal volume, oxygen saturation, arterial oxygen partial pressure, core temperature, plasma glucose, plasma sodium, glomerular filtration rate, urine flow, cortisol, lactate, body mass and skeletal muscle force.

The shared unit registry now includes explicit conversion factors for common physiological units such as bpm, breaths/min, mmHg, mV, L/min, mL/min, mmol/L and mol/L. These are multiplicative conversions. Celsius remains unsupported until affine temperature conversion is implemented.

## Observation and frame contract

An observation carries:
- `variable_id`, numeric value, unit and optional absolute uncertainty.
- Evidence class: ontology, measured, literature-derived, calibrated, assumed, simulated or speculative.
- Measurement/model method and observation time.
- Provenance for measured, literature-derived and calibrated observations.
- Optional structured context.

A state frame carries a pseudonymous organism identifier, species context, life stage, frame time, optional sex/reproductive context, environment context and zero or more observations.

The validator rejects unknown variables/units, incompatible dimensions, duplicate observations, missing provenance, non-finite values and observations later than the frame time. It returns SI-normalised values while preserving original values and metadata.

## Scientific and ethical boundaries

- No universal normal ranges are encoded; values depend on age, life stage, sex-related biology, environment, measurement method and population.
- A state frame is an interface contract, not a clinical record or diagnosis.
- Use pseudonymous identifiers only; do not submit names or direct identifiers.
- No individual health prediction, diagnosis or treatment recommendation is implemented.
- A schema does not establish that a measurement is valid or that a model equation is biologically correct.
- Future-human traits must remain separate hypotheses with their own evidence, uncertainty and trade-off records.

## Next step

Build independently validated endocrine, cardiovascular, renal and respiratory models, then test their couplings using this interface. Proceed to immune/hematologic, gut–liver–metabolic, reproductive, musculoskeletal, sensory and other modules only with explicit equations, sourced parameters, relevant datasets and benchmarks.
