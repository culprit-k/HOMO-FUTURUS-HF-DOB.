import pytest

from backend.cardiovascular import (
    CardiovascularInputs,
    calculate_cardiovascular_state,
)


def test_default_state_expected_hemodynamics():
    result = calculate_cardiovascular_state(CardiovascularInputs())
    outputs = result["outputs"]
    assert outputs["cardiac_output_l_min"] == pytest.approx(4.9)
    assert outputs["mean_arterial_pressure_mmhg"] == pytest.approx(93.2)
    assert outputs["pulse_pressure_mmhg"] == pytest.approx(46.67, abs=0.01)
    assert outputs["estimated_systolic_pressure_mmhg"] > outputs["estimated_diastolic_pressure_mmhg"]


def test_cardiac_output_scales_with_heart_rate():
    baseline = calculate_cardiovascular_state(CardiovascularInputs())
    faster = calculate_cardiovascular_state(
        CardiovascularInputs(heart_rate_bpm=80)
    )
    assert faster["outputs"]["cardiac_output_l_min"] > baseline["outputs"]["cardiac_output_l_min"]


def test_map_increases_with_svr_at_fixed_flow():
    low = calculate_cardiovascular_state(
        CardiovascularInputs(systemic_vascular_resistance=15)
    )
    high = calculate_cardiovascular_state(
        CardiovascularInputs(systemic_vascular_resistance=20)
    )
    assert high["outputs"]["mean_arterial_pressure_mmhg"] > low["outputs"]["mean_arterial_pressure_mmhg"]


def test_lower_compliance_increases_pulse_pressure():
    compliant = calculate_cardiovascular_state(
        CardiovascularInputs(arterial_compliance_ml_per_mmhg=2.0)
    )
    stiff = calculate_cardiovascular_state(
        CardiovascularInputs(arterial_compliance_ml_per_mmhg=1.0)
    )
    assert stiff["outputs"]["pulse_pressure_mmhg"] > compliant["outputs"]["pulse_pressure_mmhg"]


@pytest.mark.parametrize(
    "kwargs",
    [
        {"heart_rate_bpm": 0},
        {"stroke_volume_ml": 500},
        {"systemic_vascular_resistance": 0},
        {"central_venous_pressure_mmhg": -10},
        {"arterial_compliance_ml_per_mmhg": 0},
    ],
)
def test_invalid_inputs_are_rejected(kwargs):
    with pytest.raises(ValueError):
        calculate_cardiovascular_state(CardiovascularInputs(**kwargs))
