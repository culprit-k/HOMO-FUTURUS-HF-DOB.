# HF-ORGANISM N3 — Cross-system physiological coupling contracts

## Purpose

The N1 system atlas identifies physiological domains and N2 defines shared state variables. N3 specifies how a value is transferred across a system boundary without implying that the receiving subsystem's dynamics are already modelled.

Implemented in `backend/organism/coupling.py` and exposed through `GET /api/organism/coupling-schema`.

## Contract fields

Each coupling declares:
- Source and target organ systems.
- Source and target physiological variable IDs.
- Transfer-mechanism identifier.
- Temporal policy: hold-last, linear interpolation or event-driven.
- Optional non-negative delay.
- Evidence class and provenance where required.

The registry verifies that systems exist, each system owns its declared variable, dimensions and registered units are compatible, delays are valid, and empirical/literature/calibrated claims include provenance.

## Reference interfaces

The initial seed includes:
- Autonomic heart-rate control (nervous → cardiovascular).
- Glucocorticoid feedback signalling (endocrine → nervous).
- Brainstem respiratory control (nervous → respiratory).
- Renal fluid/electrolyte homeostasis (renal → cardiovascular).
- Pressure-natriuresis feedback (cardiovascular → renal).
- Hepatic glucose/endocrine feedback.
- Lactate release and circulatory transport.
- Cutaneous heat exchange and thermoregulation.

These are interface metadata with ontology-level evidence status. They do not encode the full causal mechanism, quantitative transfer function, parameter values or physiological response.

## Feedback and time

Feedback edges are allowed and recorded explicitly. The registry does not silently break cycles or choose an integration order. Temporal policy labels document intended data handling; a scheduler, event queue, interpolation engine, delay differential solver and stability analysis are not implemented by this milestone.

## Scientific limits

A coupling edge is not proof of causality. Each mechanism needs a defined equation, source for parameters, validity domain, boundary conditions, uncertainty and independent benchmark. Integrated models must be tested for stability, sensitivity, time-step dependence and conservation where applicable.

## Next step

Build a minimal multi-rate scheduler and use synthetic analytic benchmarks before connecting independently validated endocrine, cardiovascular, renal and respiratory model components.
