import math
import pytest

from backend.cardiovascular_windkessel import (
    WindkesselInputs,
    simulate_two_element_windkessel,
)


def test_windkessel_default_periodic_solution_matches_analytic_fixture():
    result = simulate_two_element_windkessel(WindkesselInputs())
    outputs = result["outputs"]
    assert outputs["cardiac_output_l_min"] == pytest.approx(4.9)
    assert outputs["mean_arterial_pressure_mmhg"] == pytest.approx(93.2)
    assert outputs["diastolic_pressure_mmhg"] == pytest.approx(78.511393, abs=1e-6)
    assert outputs["systolic_pressure_mmhg"] == pytest.approx(108.684822, abs=1e-6)
    assert outputs["pulse_pressure_mmhg"] == pytest.approx(30.173429, abs=1e-6)


def test_windkessel_waveform_is_periodic_and_has_requested_samples():
    result = simulate_two_element_windkessel(WindkesselInputs(samples_per_cycle=100))
    waveform = result["waveform"]
    assert len(waveform["time_s"]) == 101
    assert len(waveform["arterial_pressure_mmhg"]) == 101
    assert waveform["time_s"][0] == 0.0
    assert waveform["arterial_pressure_mmhg"][0] == pytest.approx(
        waveform["arterial_pressure_mmhg"][-1], abs=1e-6
    )


def test_windkessel_cycle_mean_obeys_lumped_resistance_flow_relation():
    result = simulate_two_element_windkessel(WindkesselInputs())
    inputs = result["inputs"]
    outputs = result["outputs"]
    expected_map = (
        inputs["central_venous_pressure_mmhg"]
        + inputs["systemic_vascular_resistance_wood_units"]
        * outputs["cardiac_output_l_min"]
    )
    assert outputs["mean_arterial_pressure_mmhg"] == pytest.approx(expected_map)


def test_windkessel_compliance_changes_pulse_pressure_but_not_mean_pressure():
    compliant = simulate_two_element_windkessel(
        WindkesselInputs(arterial_compliance_ml_per_mmhg=2.0)
    )
    stiff = simulate_two_element_windkessel(
        WindkesselInputs(arterial_compliance_ml_per_mmhg=1.0)
    )
    assert stiff["outputs"]["pulse_pressure_mmhg"] > compliant["outputs"]["pulse_pressure_mmhg"]
    assert stiff["outputs"]["mean_arterial_pressure_mmhg"] == pytest.approx(
        compliant["outputs"]["mean_arterial_pressure_mmhg"]
    )


@pytest.mark.parametrize(
    "kwargs",
    [
        {"heart_rate_bpm": 0},
        {"stroke_volume_ml": 500},
        {"systemic_vascular_resistance_wood_units": 0},
        {"central_venous_pressure_mmhg": -10},
        {"arterial_compliance_ml_per_mmhg": 0},
        {"systolic_ejection_fraction": 0.8},
        {"samples_per_cycle": 5},
        {"heart_rate_bpm": math.nan},
    ],
)
def test_windkessel_rejects_invalid_parameters(kwargs):
    with pytest.raises(ValueError):
        simulate_two_element_windkessel(WindkesselInputs(**kwargs))
