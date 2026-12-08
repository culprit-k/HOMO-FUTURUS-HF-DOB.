"""HF-DOB 0.2: transparent, steady-state cardiovascular teaching model.

This is a lumped-parameter algebraic approximation, not a validated digital twin.
Units: HR bpm, SV mL/beat, SVR mmHg min/L (Wood units), CVP mmHg,
arterial compliance mL/mmHg, pressure mmHg, cardiac output L/min.
"""
from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class CardiovascularInputs:
    heart_rate_bpm: float = 70.0
    stroke_volume_ml: float = 70.0
    systemic_vascular_resistance: float = 18.0
    central_venous_pressure_mmhg: float = 5.0
    arterial_compliance_ml_per_mmhg: float = 1.5


def calculate_cardiovascular_state(inputs: CardiovascularInputs) -> dict:
    """Calculate a single steady-state hemodynamic snapshot."""
    values = asdict(inputs)
    for name, value in values.items():
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise ValueError(f"{name} must be numeric")
    if not 30.0 <= inputs.heart_rate_bpm <= 220.0:
        raise ValueError("heart_rate_bpm must be between 30 and 220")
    if not 10.0 <= inputs.stroke_volume_ml <= 200.0:
        raise ValueError("stroke_volume_ml must be between 10 and 200")
    if not 1.0 <= inputs.systemic_vascular_resistance <= 60.0:
        raise ValueError("systemic_vascular_resistance must be between 1 and 60")
    if not -2.0 <= inputs.central_venous_pressure_mmhg <= 30.0:
        raise ValueError("central_venous_pressure_mmhg must be between -2 and 30")
    if not 0.2 <= inputs.arterial_compliance_ml_per_mmhg <= 5.0:
        raise ValueError("arterial_compliance_ml_per_mmhg must be between 0.2 and 5")

    cardiac_output = inputs.heart_rate_bpm * inputs.stroke_volume_ml / 1000.0
    mean_arterial_pressure = (
        inputs.central_venous_pressure_mmhg
        + cardiac_output * inputs.systemic_vascular_resistance
    )
    pulse_pressure = (
        inputs.stroke_volume_ml / inputs.arterial_compliance_ml_per_mmhg
    )
    systolic_pressure = mean_arterial_pressure + (2.0 / 3.0) * pulse_pressure
    diastolic_pressure = mean_arterial_pressure - (1.0 / 3.0) * pulse_pressure

    warnings = []
    if diastolic_pressure <= 0:
        warnings.append(
            "Estimated diastolic pressure is non-positive; this parameter "
            "combination is outside the useful range of this approximation."
        )
    if mean_arterial_pressure < 60 or mean_arterial_pressure > 110:
        warnings.append(
            "Calculated MAP is outside a broad adult resting reference band; "
            "this is a model output, not a clinical interpretation."
        )
    if cardiac_output < 3.0 or cardiac_output > 8.0:
        warnings.append(
            "Calculated cardiac output is outside a broad adult resting "
            "reference band; exercise and individual variation are not modelled."
        )

    return {
        "model": "hf_dob_lumped_cardiovascular_snapshot",
        "model_version": "0.2.0",
        "scientific_status": "transparent_unvalidated_research_approximation",
        "inputs": values,
        "outputs": {
            "cardiac_output_l_min": round(cardiac_output, 4),
            "mean_arterial_pressure_mmhg": round(mean_arterial_pressure, 2),
            "pulse_pressure_mmhg": round(pulse_pressure, 2),
            "estimated_systolic_pressure_mmhg": round(systolic_pressure, 2),
            "estimated_diastolic_pressure_mmhg": round(diastolic_pressure, 2),
            "systemic_vascular_resistance_wood_units": round(
                inputs.systemic_vascular_resistance, 3
            ),
        },
        "equations": {
            "cardiac_output_l_min": "HR[bpm] * SV[mL/beat] / 1000",
            "mean_arterial_pressure_mmhg": "CVP[mmHg] + CO[L/min] * SVR[mmHg min/L]",
            "pulse_pressure_mmhg": "SV[mL] / arterial_compliance[mL/mmHg]",
            "systolic_estimate_mmhg": "MAP + 2/3 * pulse_pressure",
            "diastolic_estimate_mmhg": "MAP - 1/3 * pulse_pressure",
        },
        "warnings": warnings,
        "limitations": [
            "steady-state, lumped-parameter snapshot; no beat-to-beat waveform",
            "HR and SV are independent user inputs; no baroreflex or Frank-Starling feedback",
            "SVR is treated as an input, not predicted from vessel geometry or neural control",
            "pulse pressure uses a simplified stroke-volume/compliance approximation",
            "systolic and diastolic values are rough estimates derived from MAP and pulse pressure",
            "no right-left ventricular interaction, pulmonary circulation, valves, or regional flows",
            "not calibrated against a clinical cohort and not for diagnosis or treatment",
        ],
    }
