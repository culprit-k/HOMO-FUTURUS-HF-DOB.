"""Renal solute filtered-load and urinary-excretion bookkeeping.

This module applies mass-balance identities to a declared solute. It does not
model nephron segment transport or estimate GFR from biomarkers.
"""
from dataclasses import asdict, dataclass
import math


@dataclass(frozen=True)
class RenalSoluteBalanceInputs:
    gfr_ml_min: float = 120.0
    plasma_solute_concentration_mmol_l: float = 140.0
    urine_flow_ml_min: float = 1.0
    urine_solute_concentration_mmol_l: float = 100.0
    solute_name: str = "declared_solute"


def calculate_renal_solute_balance(inputs: RenalSoluteBalanceInputs) -> dict[str, object]:
    """Calculate filtered load, urinary excretion and net tubular handling."""
    values = asdict(inputs)
    for name, value in values.items():
        if isinstance(value, bool):
            raise ValueError(f"{name} must not be boolean")
        if isinstance(value, (int, float)) and not math.isfinite(value):
            raise ValueError(f"{name} must be finite")
    if not isinstance(inputs.solute_name, str) or not inputs.solute_name.strip():
        raise ValueError("solute_name must be a non-empty string")
    if inputs.gfr_ml_min < 0:
        raise ValueError("gfr_ml_min must be non-negative")
    if inputs.plasma_solute_concentration_mmol_l < 0:
        raise ValueError("plasma solute concentration must be non-negative")
    if inputs.urine_flow_ml_min < 0:
        raise ValueError("urine_flow_ml_min must be non-negative")
    if inputs.urine_solute_concentration_mmol_l < 0:
        raise ValueError("urine solute concentration must be non-negative")

    # mL/min -> L/min before multiplying by mmol/L.
    filtered_load = (
        inputs.gfr_ml_min
        * inputs.plasma_solute_concentration_mmol_l
        / 1000.0
    )
    urinary_excretion = (
        inputs.urine_flow_ml_min
        * inputs.urine_solute_concentration_mmol_l
        / 1000.0
    )
    net_reabsorption = filtered_load - urinary_excretion
    fractional_excretion = (
        100.0 * urinary_excretion / filtered_load
        if filtered_load > 0
        else None
    )

    return {
        "model": "hf_dob_renal_solute_mass_balance_reference",
        "model_version": "0.1.0",
        "scientific_status": "renal_bookkeeping_reference_not_a_nephron_or_clinical_model",
        "inputs": values,
        "outputs": {
            "filtered_load_mmol_min": round(filtered_load, 8),
            "urinary_excretion_mmol_min": round(urinary_excretion, 8),
            "net_tubular_reabsorption_mmol_min": round(net_reabsorption, 8),
            "fractional_excretion_percent": (
                None if fractional_excretion is None else round(fractional_excretion, 6)
            ),
            "net_handling": (
                "net_reabsorption" if net_reabsorption > 0
                else "net_secretion" if net_reabsorption < 0
                else "filtered_load_equals_excretion"
            ),
        },
        "equations": {
            "filtered_load": "GFR[mL/min] * Psolute[mmol/L] / 1000 = mmol/min",
            "urinary_excretion": "Vurine[mL/min] * Usolute[mmol/L] / 1000 = mmol/min",
            "net_tubular_reabsorption": "filtered_load - urinary_excretion",
            "fractional_excretion": "100 * urinary_excretion / filtered_load, when filtered_load > 0",
        },
        "assumptions": [
            "plasma and urine concentrations refer to the same explicitly declared solute",
            "GFR and urine flow are supplied values, not estimated by this module",
            "steady measurement interval with compatible time bases",
            "mL-to-L conversion is explicit",
            "net tubular reabsorption is an accounting residual; it does not identify nephron segment or transport mechanism",
        ],
        "limitations": [
            "no nephron anatomy, segmental transporters or tubular concentration gradients",
            "no renal blood-flow autoregulation or tubuloglomerular feedback",
            "no creatinine kinetics, biomarker-based GFR estimation or filtration-barrier model",
            "no sodium-water coupling, acid-base regulation, RAAS or vasopressin dynamics",
            "fractional excretion is undefined when filtered load is zero",
            "not validated for diagnosis, treatment or clinical decisions",
        ],
    }
