import pytest
from backend.thermodynamics.energy_balance import EnergyBalanceInputs, simulate_energy_balance


def test_energy_balance_heats_for_positive_net_power():
    result=simulate_energy_balance(EnergyBalanceInputs(ambient_temperature_c=37,metabolic_heat_w=100,mechanical_work_out_w=0,thermal_conductance_w_per_k=0,duration_s=10,dt_s=1))
    assert result["summary"]["final_temperature_c"] > 37
    assert result["summary"]["net_internal_energy_change_j"] == pytest.approx(1000)


def test_energy_balance_cools_when_heat_loss_exceeds_input():
    result=simulate_energy_balance(EnergyBalanceInputs(initial_temperature_c=37,ambient_temperature_c=20,metabolic_heat_w=0,mechanical_work_out_w=0,thermal_conductance_w_per_k=10,duration_s=10,dt_s=1))
    assert result["summary"]["final_temperature_c"] < 37


def test_energy_balance_rejects_incompatible_steps():
    with pytest.raises(ValueError):
        simulate_energy_balance(EnergyBalanceInputs(duration_s=10,dt_s=3))
