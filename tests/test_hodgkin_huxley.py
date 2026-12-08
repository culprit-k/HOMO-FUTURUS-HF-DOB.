import pytest
from backend.neuroscience.hodgkin_huxley import HodgkinHuxleyConfig, simulate_hodgkin_huxley


def test_hh_resting_state_without_stimulus():
    result=simulate_hodgkin_huxley(HodgkinHuxleyConfig(duration_ms=10,stimulus_current_uA_cm2=0,stimulus_start_ms=1,stimulus_end_ms=2))
    assert result["summary"]["peak_voltage_mV"] == pytest.approx(-65,abs=0.5)
    assert result["summary"]["zero_crossing_spikes"] == 0


def test_hh_pulse_triggers_action_potential():
    result=simulate_hodgkin_huxley(HodgkinHuxleyConfig())
    assert result["summary"]["peak_voltage_mV"] > 0
    assert result["summary"]["zero_crossing_spikes"] >= 1


def test_hh_gating_variables_remain_bounded():
    result=simulate_hodgkin_huxley(HodgkinHuxleyConfig())
    for key in ("m_sodium_activation","h_sodium_inactivation","n_potassium_activation"):
        assert all(0 <= x <= 1 for x in result["trace"][key])


def test_hh_peak_stable_when_time_step_halved():
    coarse=simulate_hodgkin_huxley(HodgkinHuxleyConfig(dt_ms=0.01,sample_every=10))
    fine=simulate_hodgkin_huxley(HodgkinHuxleyConfig(dt_ms=0.005,sample_every=20))
    assert coarse["summary"]["peak_voltage_mV"] == pytest.approx(fine["summary"]["peak_voltage_mV"],abs=0.1)


def test_hh_rejects_invalid_stimulus_window():
    with pytest.raises(ValueError):
        simulate_hodgkin_huxley(HodgkinHuxleyConfig(duration_ms=10,stimulus_start_ms=7,stimulus_end_ms=12))


def test_hh_rejects_too_large_step():
    with pytest.raises(ValueError):
        simulate_hodgkin_huxley(HodgkinHuxleyConfig(dt_ms=0.2))
