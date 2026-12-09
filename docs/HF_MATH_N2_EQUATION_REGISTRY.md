# HF-MATH N2 — Scientific equation and model registry

## Purpose

Separate equation metadata from executable numerical solvers, parameter calibration and empirical validation. A symbolic expression is descriptive metadata only; this registry never evaluates arbitrary strings.

## Equation specification

Each record declares:
- Stable equation identifier, name, symbolic form and description.
- Scientific domains.
- State variables and parameter symbols with explicit registered units.
- Assumptions and validity-domain statements.
- Compatible solver identifiers.
- Evidence class and provenance where required.

Measured, literature-derived and calibrated entries must carry provenance. Unit symbols are checked against the shared explicit unit registry.

## Initial reference entry

The initial seed is a first-order decay benchmark:

`dA/dt = -k A`

It is a simple analytic test problem for the unit-aware RK4 integrator, not a claim about a particular biochemical or physiological process. The seed records amount (A) in mol, rate parameter (k) in s⁻¹, deterministic continuous dynamics and the compatible RK4/analytic solvers.

## API

`GET /api/universe/equations` returns the curated registry metadata in JSON.

## Boundaries

The registry is not an equation-discovery engine or a universal catalogue of physical laws. Adding a record does not implement its solver, establish parameter values, or validate the equation in a biological or physical context. Domain-specific models need sourced parameters, explicit boundary conditions, validity ranges, numerical benchmarks and independent review.
