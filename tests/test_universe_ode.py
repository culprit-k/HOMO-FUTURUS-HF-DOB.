import math

import pytest

from backend.universe.ontology import AMOUNT, LENGTH, MASS, Quantity, TIME
from backend.universe.ode import StateVariable, integrate_rk4


def decay_rhs(t, state):
    return (Quantity(-0.5 * state[0], "mol/s", AMOUNT / TIME),)


def test_unit_aware_rk4_matches_analytic_exponential_decay():
    result = integrate_rk4(
        (StateVariable("amount", Quantity(1.0, "mol", AMOUNT)),),
        decay_rhs, duration_s=2.0, dt_s=0.01, sample_every=20,
    )
    assert result["solver"] == "classical_runge_kutta_4"
    assert result["final_state_si"][0] == pytest.approx(math.exp(-1.0), rel=1e-9)


def test_rk4_converges_when_fixed_step_is_halved():
    coarse = integrate_rk4(
        (StateVariable("amount", Quantity(1.0, "mol", AMOUNT)),),
        decay_rhs, duration_s=2.0, dt_s=0.2,
    )
    fine = integrate_rk4(
        (StateVariable("amount", Quantity(1.0, "mol", AMOUNT)),),
        decay_rhs, duration_s=2.0, dt_s=0.1,
    )
    exact = math.exp(-1.0)
    assert abs(fine["final_state_si"][0] - exact) < abs(coarse["final_state_si"][0] - exact)


def test_rk4_rejects_derivative_with_wrong_dimension():
    with pytest.raises(ValueError, match="derivative dimension"):
        integrate_rk4(
            (StateVariable("position", Quantity(1.0, "m", LENGTH)),),
            lambda t, y: (Quantity(1.0, "kg/s", MASS / TIME),),
            duration_s=1.0, dt_s=0.1,
        )


def test_rk4_rejects_wrong_rhs_length_and_invalid_time_grid():
    variable = (StateVariable("amount", Quantity(1.0, "mol", AMOUNT)),)
    with pytest.raises(ValueError, match="output length"):
        integrate_rk4(variable, lambda t, y: (), duration_s=1.0, dt_s=0.1)
    with pytest.raises(ValueError, match="divisible"):
        integrate_rk4(variable, decay_rhs, duration_s=1.0, dt_s=0.3)


def test_rk4_rejects_nonfinite_derivatives():
    with pytest.raises(ArithmeticError, match="non-finite"):
        integrate_rk4(
            (StateVariable("amount", Quantity(1.0, "mol", AMOUNT)),),
            lambda t, y: (Quantity(float("nan"), "mol/s", AMOUNT / TIME),),
            duration_s=1.0, dt_s=0.1,
        )
