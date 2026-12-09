import math
import pytest

from backend.renal import (
    RenalSoluteBalanceInputs,
    calculate_renal_solute_balance,
)


def test_renal_filtered_load_and_excretion_match_analytic_mass_balance():
    result = calculate_renal_solute_balance(RenalSoluteBalanceInputs())
    outputs = result["outputs"]
    assert outputs["filtered_load_mmol_min"] == pytest.approx(16.8)
    assert outputs["urinary_excretion_mmol_min"] == pytest.approx(0.1)
    assert outputs["net_tubular_reabsorption_mmol_min"] == pytest.approx(16.7)
    assert outputs["fractional_excretion_percent"] == pytest.approx(0.595238)
    assert outputs["net_handling"] == "net_reabsorption"


def test_renal_mass_balance_allows_net_secretion_and_fractional_excretion_above_100():
    result = calculate_renal_solute_balance(RenalSoluteBalanceInputs(
        gfr_ml_min=120,
        plasma_solute_concentration_mmol_l=140,
        urine_flow_ml_min=5,
        urine_solute_concentration_mmol_l=5000,
    ))
    outputs = result["outputs"]
    assert outputs["urinary_excretion_mmol_min"] > outputs["filtered_load_mmol_min"]
    assert outputs["fractional_excretion_percent"] > 100
    assert outputs["net_tubular_reabsorption_mmol_min"] < 0
    assert outputs["net_handling"] == "net_secretion"


def test_renal_zero_filtered_load_marks_fractional_excretion_undefined():
    result = calculate_renal_solute_balance(RenalSoluteBalanceInputs(gfr_ml_min=0))
    outputs = result["outputs"]
    assert outputs["filtered_load_mmol_min"] == 0
    assert outputs["fractional_excretion_percent"] is None
    assert outputs["net_handling"] == "net_secretion"


@pytest.mark.parametrize(
    "kwargs",
    [
        {"gfr_ml_min": -1},
        {"plasma_solute_concentration_mmol_l": -1},
        {"urine_flow_ml_min": -1},
        {"urine_solute_concentration_mmol_l": -1},
        {"solute_name": ""},
        {"gfr_ml_min": math.nan},
    ],
)
def test_renal_mass_balance_rejects_invalid_inputs(kwargs):
    with pytest.raises(ValueError):
        calculate_renal_solute_balance(RenalSoluteBalanceInputs(**kwargs))
