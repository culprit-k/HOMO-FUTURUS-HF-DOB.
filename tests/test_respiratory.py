import math
import pytest

from backend.respiratory import (
    RespiratoryGasExchangeInputs,
    calculate_respiratory_gas_exchange,
)


def test_reference_gas_exchange_default_matches_analytic_values():
    result = calculate_respiratory_gas_exchange(RespiratoryGasExchangeInputs())
    outputs = result["outputs"]
    assert outputs["estimated_alveolar_co2_partial_pressure_mmhg"] == pytest.approx(41.0952, abs=1e-4)
    assert outputs["inspired_oxygen_partial_pressure_mmhg"] == pytest.approx(149.73)
    assert outputs["estimated_alveolar_oxygen_partial_pressure_mmhg"] == pytest.approx(98.361, abs=0.01)
    assert result["scientific_status"] == "analytic_steady_state_reference_not_dynamic_or_clinically_validated"


def test_alveolar_co2_varies_inversely_with_alveolar_ventilation():
    low_ventilation = calculate_respiratory_gas_exchange(
        RespiratoryGasExchangeInputs(alveolar_ventilation_l_min_btps=3.0)
    )
    high_ventilation = calculate_respiratory_gas_exchange(
        RespiratoryGasExchangeInputs(alveolar_ventilation_l_min_btps=6.0)
    )
    low = low_ventilation["outputs"]["estimated_alveolar_co2_partial_pressure_mmhg"]
    high = high_ventilation["outputs"]["estimated_alveolar_co2_partial_pressure_mmhg"]
    assert low == pytest.approx(2 * high, abs=1e-4)


def test_measured_arterial_co2_is_used_for_alveolar_oxygen_estimate():
    result = calculate_respiratory_gas_exchange(
        RespiratoryGasExchangeInputs(arterial_co2_partial_pressure_mmhg=40.0)
    )
    assert result["outputs"]["co2_used_for_alveolar_gas_equation_mmhg"] == 40.0
    assert result["outputs"]["estimated_alveolar_oxygen_partial_pressure_mmhg"] == pytest.approx(99.73)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"co2_production_ml_min_stpd": 0},
        {"alveolar_ventilation_l_min_btps": 0},
        {"inspired_oxygen_fraction": 0},
        {"inspired_oxygen_fraction": 1.1},
        {"barometric_pressure_mmhg": 40},
        {"water_vapour_pressure_mmhg": -1},
        {"respiratory_quotient": 0.1},
        {"arterial_co2_partial_pressure_mmhg": 0},
        {"co2_production_ml_min_stpd": math.nan},
    ],
)
def test_invalid_gas_exchange_inputs_are_rejected(kwargs):
    with pytest.raises(ValueError):
        calculate_respiratory_gas_exchange(RespiratoryGasExchangeInputs(**kwargs))


def test_gas_exchange_rejects_negative_alveolar_oxygen_result():
    with pytest.raises(ValueError, match="negative alveolar oxygen"):
        calculate_respiratory_gas_exchange(
            RespiratoryGasExchangeInputs(
                inspired_oxygen_fraction=0.1,
                arterial_co2_partial_pressure_mmhg=250.0,
            )
        )
