# HF-MATH N1 — Unit-aware numerical ODE engine

## Purpose

Provide reusable numerical infrastructure for domain-specific dynamical systems. The solver must not erase units or silently accept dimensionally inconsistent derivatives.

## Contract

- Initial state variables are typed `Quantity` values.
- Each state variable has a unique name.
- Initial values are converted to SI base units before integration.
- The right-hand side receives time in seconds and a tuple of SI-normalised state values.
- The right-hand side returns one typed derivative quantity per state variable.
- Each derivative must have dimensions equal to the state dimension divided by time.
- Derivative values are converted to SI before use by the integrator.
- The solver is fixed-step classical fourth-order Runge–Kutta (RK4).
- Output includes the time grid, SI state trajectory, dimensions, solver metadata and numerical limitations.

## API in Python

`backend/universe/ode.py` exposes:
- `StateVariable(name, initial)`
- `integrate_rk4(variables, rhs, duration_s=..., dt_s=..., sample_every=...)`

No expression strings are evaluated. Equations are supplied as trusted Python callables by domain-specific model code.

## Validation

The automated tests compare a first-order exponential decay problem with its analytic solution, check convergence when the step is halved, and reject dimensionally incorrect derivatives, wrong output vector lengths, invalid time grids and non-finite derivatives.

## Limitations

This is a fixed-step, non-adaptive solver. It does not detect stiffness, estimate local truncation error, select physical boundary conditions, enforce conservation laws, infer parameters, or validate the scientific model. It is not a universal equation engine. Each use in neural, chemical, thermodynamic, cardiovascular or other physical models needs its own equations, parameter provenance, validity domain and independent benchmark.
