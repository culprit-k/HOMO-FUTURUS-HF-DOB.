"""Unit-aware fixed-step ODE integration using classical RK4.

The solver is numerical infrastructure only. The caller supplies a curated
right-hand side with explicit derivative quantities; no expression strings
or dynamically evaluated equations are accepted.
"""
from collections.abc import Callable, Sequence
from dataclasses import dataclass
import math

from .ontology import Quantity, TIME
from .units import DEFAULT_UNITS, UnitRegistry


@dataclass(frozen=True)
class StateVariable:
    name: str
    initial: Quantity

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("state variable name cannot be empty")


RightHandSide = Callable[[float, tuple[float, ...]], Sequence[Quantity]]


def integrate_rk4(
    variables: Sequence[StateVariable],
    rhs: RightHandSide,
    *,
    duration_s: float,
    dt_s: float,
    sample_every: int = 1,
    units: UnitRegistry = DEFAULT_UNITS,
) -> dict[str, object]:
    """Integrate d(state)/dt = rhs(t, state), with SI-normalised state.

    The RHS receives time in seconds and state values in SI base units. It
    must return one Quantity per state variable, each with dimension
    state_dimension / time. Output trajectories are in SI base units.
    """
    variables = tuple(variables)
    if not variables:
        raise ValueError("at least one state variable is required")
    if len({v.name for v in variables}) != len(variables):
        raise ValueError("state variable names must be unique")
    if not callable(rhs):
        raise ValueError("rhs must be callable")
    if not math.isfinite(duration_s) or duration_s <= 0:
        raise ValueError("duration_s must be finite and positive")
    if not math.isfinite(dt_s) or dt_s <= 0:
        raise ValueError("dt_s must be finite and positive")
    if not isinstance(sample_every, int) or sample_every < 1:
        raise ValueError("sample_every must be a positive integer")
    ratio = duration_s / dt_s
    if abs(ratio - round(ratio)) > 1e-10 or ratio > 200000:
        raise ValueError("duration_s must be divisible by dt_s and use at most 200,000 steps")

    initial_si = tuple(units.to_si(v.initial).value for v in variables)
    expected_derivative_dimensions = tuple(v.initial.dimension / TIME for v in variables)

    def evaluate(t: float, y: tuple[float, ...]) -> tuple[float, ...]:
        if any(not math.isfinite(value) for value in y):
            raise ArithmeticError("state contains a non-finite value")
        derivatives = tuple(rhs(t, y))
        if len(derivatives) != len(variables):
            raise ValueError("RHS output length must match state variable count")
        values: list[float] = []
        for derivative, expected in zip(derivatives, expected_derivative_dimensions):
            if not derivative.dimension.compatible_with(expected):
                raise ValueError("RHS derivative dimension must equal state dimension per second")
            values.append(units.to_si(derivative).value)
        if any(not math.isfinite(value) for value in values):
            raise ArithmeticError("RHS returned a non-finite derivative")
        return tuple(values)

    def add_scaled(y: tuple[float, ...], k: tuple[float, ...], scale: float) -> tuple[float, ...]:
        return tuple(a + scale * b for a, b in zip(y, k))

    y = initial_si
    steps = int(round(ratio))
    times: list[float] = []
    trajectory: list[list[float]] = []
    for step in range(steps + 1):
        if step % sample_every == 0 or step == steps:
            times.append(round(step * dt_s, 12))
            trajectory.append(list(y))
        if step == steps:
            break
        t = step * dt_s
        k1 = evaluate(t, y)
        k2 = evaluate(t + dt_s / 2, add_scaled(y, k1, dt_s / 2))
        k3 = evaluate(t + dt_s / 2, add_scaled(y, k2, dt_s / 2))
        k4 = evaluate(t + dt_s, add_scaled(y, k3, dt_s))
        y = tuple(
            value + dt_s * (a + 2 * b + 2 * c + d) / 6
            for value, a, b, c, d in zip(y, k1, k2, k3, k4)
        )
        if any(not math.isfinite(value) for value in y):
            raise ArithmeticError("RK4 integration produced a non-finite state")

    return {
        "model": "unit_aware_fixed_step_ode",
        "solver": "classical_runge_kutta_4",
        "scientific_status": "numerical_solver_requires_domain_specific_equations_and_validation",
        "time_unit": "s",
        "time_s": times,
        "state_names": [v.name for v in variables],
        "state_units": [f"SI[{v.initial.unit}]" for v in variables],
        "state_si_base_dimensions": [list(v.initial.dimension.exponents) for v in variables],
        "state_values_si": trajectory,
        "initial_state_si": list(initial_si),
        "final_state_si": list(y),
        "integration": {"duration_s": duration_s, "dt_s": dt_s, "steps": steps, "sample_every": sample_every},
        "limitations": [
            "fixed time step; no adaptive error control or stiffness detection",
            "caller-supplied equations and parameters require independent scientific validation",
            "no automatic boundary-condition selection, parameter inference or conservation enforcement",
            "SI-normalised output uses base dimensions; original display units are metadata only",
        ],
    }
