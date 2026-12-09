"""Analytic two-element Windkessel arterial reference model.

A prescribed rectangular ventricular inflow is applied during systolic
ejection. Arterial pressure is the state of a resistance-compliance (RC)
compartment referenced to central venous pressure. The model is analytically
solved over systole and diastole and initialized at its periodic steady state.

This is a reduced-order reference model, not a full circulation simulator.
"""
from dataclasses import asdict, dataclass
import math


@dataclass(frozen=True)
class WindkesselInputs:
    heart_rate_bpm: float = 70.0
    stroke_volume_ml: float = 70.0
    systemic_vascular_resistance_wood_units: float = 18.0
    central_venous_pressure_mmhg: float = 5.0
    arterial_compliance_ml_per_mmhg: float = 1.5
    systolic_ejection_fraction: float = 0.35
    samples_per_cycle: int = 50


def simulate_two_element_windkessel(inputs: WindkesselInputs) -> dict[str, object]:
    """Return one periodic steady-state pressure cycle."""
    values = asdict(inputs)
    for name, value in values.items():
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError(f"{name} must be finite and numeric")

    if not 30.0 <= inputs.heart_rate_bpm <= 220.0:
        raise ValueError("heart_rate_bpm must be between 30 and 220")
    if not 10.0 <= inputs.stroke_volume_ml <= 200.0:
        raise ValueError("stroke_volume_ml must be between 10 and 200")
    if not 1.0 <= inputs.systemic_vascular_resistance_wood_units <= 60.0:
        raise ValueError("systemic vascular resistance must be between 1 and 60 Wood units")
    if not -2.0 <= inputs.central_venous_pressure_mmhg <= 30.0:
        raise ValueError("central venous pressure must be between -2 and 30 mmHg")
    if not 0.2 <= inputs.arterial_compliance_ml_per_mmhg <= 5.0:
        raise ValueError("arterial compliance must be between 0.2 and 5 mL/mmHg")
    if not 0.2 <= inputs.systolic_ejection_fraction <= 0.5:
        raise ValueError("systolic ejection fraction must be between 0.2 and 0.5")
    if not isinstance(inputs.samples_per_cycle, int) or not 10 <= inputs.samples_per_cycle <= 1000:
        raise ValueError("samples_per_cycle must be an integer between 10 and 1000")

    period_s = 60.0 / inputs.heart_rate_bpm
    ejection_time_s = inputs.systolic_ejection_fraction * period_s
    diastolic_time_s = period_s - ejection_time_s

    resistance_mmhg_s_per_l = inputs.systemic_vascular_resistance_wood_units * 60.0
    compliance_l_per_mmhg = inputs.arterial_compliance_ml_per_mmhg / 1000.0
    time_constant_s = resistance_mmhg_s_per_l * compliance_l_per_mmhg
    stroke_volume_l = inputs.stroke_volume_ml / 1000.0
    ejection_flow_l_s = stroke_volume_l / ejection_time_s

    systolic_decay = math.exp(-ejection_time_s / time_constant_s)
    diastolic_decay = math.exp(-diastolic_time_s / time_constant_s)
    denominator = 1.0 - systolic_decay * diastolic_decay
    if denominator <= 0 or not math.isfinite(denominator):
        raise ArithmeticError("periodic steady-state solution is numerically invalid")

    # Pressure above the venous reference pressure at the start of ejection.
    periodic_start_excess = (
        diastolic_decay
        * resistance_mmhg_s_per_l
        * ejection_flow_l_s
        * (1.0 - systolic_decay)
        / denominator
    )
    systolic_end_excess = (
        periodic_start_excess * systolic_decay
        + resistance_mmhg_s_per_l * ejection_flow_l_s * (1.0 - systolic_decay)
    )
    venous_reference = inputs.central_venous_pressure_mmhg
    diastolic_start_pressure = venous_reference + periodic_start_excess
    systolic_end_pressure = venous_reference + systolic_end_excess

    times: list[float] = []
    pressures: list[float] = []
    for index in range(inputs.samples_per_cycle + 1):
        time_s = period_s * index / inputs.samples_per_cycle
        if time_s <= ejection_time_s:
            excess = (
                periodic_start_excess * math.exp(-time_s / time_constant_s)
                + resistance_mmhg_s_per_l * ejection_flow_l_s
                * (1.0 - math.exp(-time_s / time_constant_s))
            )
        else:
            time_after_ejection = time_s - ejection_time_s
            excess = systolic_end_excess * math.exp(-time_after_ejection / time_constant_s)
        times.append(round(time_s, 8))
        pressures.append(round(venous_reference + excess, 6))

    cardiac_output_l_min = inputs.heart_rate_bpm * inputs.stroke_volume_ml / 1000.0
    mean_pressure = (
        venous_reference
        + inputs.systemic_vascular_resistance_wood_units * cardiac_output_l_min
    )
    systolic_pressure = max(diastolic_start_pressure, systolic_end_pressure)
    diastolic_pressure = min(diastolic_start_pressure, systolic_end_pressure)
    pulse_pressure = systolic_pressure - diastolic_pressure

    return {
        "model": "hf_dob_two_element_windkessel_periodic_reference",
        "model_version": "0.1.0",
        "scientific_status": "analytic_reduced_order_reference_not_a_validated_full_circulation_model",
        "inputs": values,
        "derived_parameters": {
            "cardiac_cycle_s": round(period_s, 8),
            "systolic_ejection_time_s": round(ejection_time_s, 8),
            "diastolic_time_s": round(diastolic_time_s, 8),
            "arterial_time_constant_s": round(time_constant_s, 8),
            "prescribed_ejection_flow_l_s": round(ejection_flow_l_s, 8),
        },
        "outputs": {
            "cardiac_output_l_min": round(cardiac_output_l_min, 6),
            "mean_arterial_pressure_mmhg": round(mean_pressure, 6),
            "systolic_pressure_mmhg": round(systolic_pressure, 6),
            "diastolic_pressure_mmhg": round(diastolic_pressure, 6),
            "pulse_pressure_mmhg": round(pulse_pressure, 6),
            "cycle_start_pressure_mmhg": round(pressures[0], 6),
            "cycle_end_pressure_mmhg": round(pressures[-1], 6),
        },
        "waveform": {
            "time_s": times,
            "arterial_pressure_mmhg": pressures,
            "samples_per_cycle": inputs.samples_per_cycle,
        },
        "equations": {
            "arterial_compartment": "C * dP/dt = Qin(t) - (P - Pv) / R",
            "systolic_inflow": "Qin = SV / Te during ejection",
            "diastolic_inflow": "Qin = 0 during diastole",
            "time_constant": "tau = R * C",
            "mean_pressure": "MAP = Pv + R * CO",
            "periodic_initial_condition": "x0 = D * R * Q * (1 - A) / (1 - A * D), A=exp(-Te/tau), D=exp(-Td/tau), x=P-Pv",
        },
        "assumptions": [
            "two-element Windkessel: one resistance and one compliance",
            "prescribed rectangular inflow; ventricular pressure and valve dynamics are not solved",
            "constant resistance, compliance and central venous reference pressure within the cycle",
            "periodic steady state; no transient warm-up from arbitrary initial pressure",
            "all stroke volume enters this single systemic arterial compartment",
            "Wood-unit resistance is converted from mmHg min/L to mmHg s/L",
            "arterial compliance is converted from mL/mmHg to L/mmHg",
        ],
        "limitations": [
            "no explicit ventricular chambers, valves or pressure-volume loops",
            "no pulmonary circulation, regional vascular beds or wave propagation",
            "no baroreflex, autonomic regulation, local autoregulation or exercise control",
            "rectangular systolic inflow is an approximation and does not reproduce a measured aortic flow waveform",
            "not calibrated to an individual or validated for diagnosis, treatment or clinical decisions",
        ],
    }
