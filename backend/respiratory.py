"""Steady-state respiratory gas-exchange reference equations.

This module implements two transparent teaching/reference relations:
(1) the alveolar ventilation equation for estimated PACO2, and
(2) the simplified alveolar gas equation for estimated PAO2.

It is not a dynamic lung model, a blood-gas analyser, a V/Q model or a
clinical decision-support tool. Units and assumptions are explicit.
"""
from dataclasses import asdict, dataclass
import math


@dataclass(frozen=True)
class RespiratoryGasExchangeInputs:
    co2_production_ml_min_stpd: float = 200.0
    alveolar_ventilation_l_min_btps: float = 4.2
    inspired_oxygen_fraction: float = 0.21
    barometric_pressure_mmhg: float = 760.0
    water_vapour_pressure_mmhg: float = 47.0
    respiratory_quotient: float = 0.8
    arterial_co2_partial_pressure_mmhg: float | None = None


def calculate_respiratory_gas_exchange(
    inputs: RespiratoryGasExchangeInputs,
) -> dict[str, object]:
    """Calculate steady-state alveolar CO2 and simplified alveolar O2."""
    values = asdict(inputs)
    for name, value in values.items():
        if value is None:
            continue
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError(f"{name} must be a finite number")

    if inputs.co2_production_ml_min_stpd <= 0:
        raise ValueError("co2_production_ml_min_stpd must be positive")
    if inputs.alveolar_ventilation_l_min_btps <= 0:
        raise ValueError("alveolar_ventilation_l_min_btps must be positive")
    if not 0 < inputs.inspired_oxygen_fraction <= 1:
        raise ValueError("inspired_oxygen_fraction must be in (0, 1]")
    if inputs.barometric_pressure_mmhg <= inputs.water_vapour_pressure_mmhg:
        raise ValueError("barometric pressure must exceed water-vapour pressure")
    if inputs.water_vapour_pressure_mmhg < 0:
        raise ValueError("water-vapour pressure must be non-negative")
    if not 0.5 <= inputs.respiratory_quotient <= 1.5:
        raise ValueError("respiratory_quotient must be between 0.5 and 1.5")
    if (
        inputs.arterial_co2_partial_pressure_mmhg is not None
        and inputs.arterial_co2_partial_pressure_mmhg <= 0
    ):
        raise ValueError("arterial CO2 partial pressure must be positive when supplied")

    # K=0.863 when VCO2 is mL/min STPD and VA is L/min BTPS.
    alveolar_co2 = (
        0.863
        * inputs.co2_production_ml_min_stpd
        / inputs.alveolar_ventilation_l_min_btps
    )
    inspired_oxygen_pressure = inputs.inspired_oxygen_fraction * (
        inputs.barometric_pressure_mmhg - inputs.water_vapour_pressure_mmhg
    )
    co2_for_alveolar_gas_equation = (
        inputs.arterial_co2_partial_pressure_mmhg
        if inputs.arterial_co2_partial_pressure_mmhg is not None
        else alveolar_co2
    )
    alveolar_oxygen = (
        inspired_oxygen_pressure
        - co2_for_alveolar_gas_equation / inputs.respiratory_quotient
    )
    if not math.isfinite(alveolar_co2) or not math.isfinite(alveolar_oxygen):
        raise ArithmeticError("respiratory equation result is not finite")
    if alveolar_oxygen < 0:
        raise ValueError("inputs imply negative alveolar oxygen partial pressure")

    return {
        "model": "hf_dob_steady_state_alveolar_gas_exchange_reference",
        "model_version": "0.1.0",
        "scientific_status": "analytic_steady_state_reference_not_dynamic_or_clinically_validated",
        "inputs": values,
        "outputs": {
            "estimated_alveolar_co2_partial_pressure_mmhg": round(alveolar_co2, 4),
            "inspired_oxygen_partial_pressure_mmhg": round(inspired_oxygen_pressure, 4),
            "estimated_alveolar_oxygen_partial_pressure_mmhg": round(alveolar_oxygen, 4),
            "co2_used_for_alveolar_gas_equation_mmhg": round(co2_for_alveolar_gas_equation, 4),
        },
        "equations": {
            "alveolar_ventilation": "PACO2[mmHg] = 0.863 * VCO2[mL/min STPD] / VA[L/min BTPS]",
            "humidified_inspired_oxygen": "PIO2[mmHg] = FiO2 * (PB[mmHg] - PH2O[mmHg])",
            "simplified_alveolar_gas": "PAO2[mmHg] = PIO2[mmHg] - PaCO2[mmHg] / R",
        },
        "assumptions": [
            "steady-state alveolar ventilation relation",
            "VCO2 is expressed at STPD and alveolar ventilation at BTPS",
            "the 0.863 conversion constant is valid only for the stated units",
            "humidified inspired gas is represented by an explicit water-vapour pressure",
            "simplified alveolar gas equation; no high-FiO2 correction term",
            "if arterial CO2 is not supplied, estimated PACO2 is used as a steady-state PaCO2 approximation",
            "respiratory quotient is treated as a constant input",
        ],
        "limitations": [
            "no airway resistance, lung compliance, dead-space compartments or respiratory muscle mechanics",
            "no ventilation-perfusion heterogeneity, shunt or diffusion limitation",
            "no haemoglobin dissociation curve or blood oxygen content calculation",
            "no chemoreflex, neural controller, exercise transient or time integration",
            "not validated for diagnosis, treatment, patient monitoring or clinical decisions",
        ],
    }
