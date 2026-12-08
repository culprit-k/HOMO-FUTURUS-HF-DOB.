"""Lumped open-system thermal energy balance; not human thermoregulation."""
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class EnergyBalanceInputs:
    thermal_capacity_j_per_k: float = 245000.0
    initial_temperature_c: float = 37.0
    ambient_temperature_c: float = 22.0
    metabolic_heat_w: float = 100.0
    external_heat_w: float = 0.0
    mechanical_work_out_w: float = 5.0
    thermal_conductance_w_per_k: float = 5.0
    duration_s: float = 600.0
    dt_s: float = 1.0


def simulate_energy_balance(inputs: EnergyBalanceInputs) -> dict:
    vals=inputs.__dict__
    if any(not isinstance(v,(int,float)) or not math.isfinite(v) for v in vals.values()):
        raise ValueError("all inputs must be finite numbers")
    if inputs.thermal_capacity_j_per_k <= 0:
        raise ValueError("thermal_capacity_j_per_k must be positive")
    if not -20 <= inputs.initial_temperature_c <= 60:
        raise ValueError("initial_temperature_c must be between -20 and 60 C")
    if not -50 <= inputs.ambient_temperature_c <= 60:
        raise ValueError("ambient_temperature_c must be between -50 and 60 C")
    if any(x < 0 for x in (inputs.metabolic_heat_w,inputs.external_heat_w,inputs.mechanical_work_out_w,inputs.thermal_conductance_w_per_k)):
        raise ValueError("power and conductance terms must be non-negative")
    if not 0 < inputs.duration_s <= 86400:
        raise ValueError("duration_s must be in (0, 86400]")
    if not 0.01 <= inputs.dt_s <= 10:
        raise ValueError("dt_s must be between 0.01 and 10 seconds")
    n=inputs.duration_s/inputs.dt_s
    if abs(n-round(n)) > 1e-8 or n > 200000:
        raise ValueError("duration_s must be divisible by dt_s and use at most 200,000 steps")
    temp=inputs.initial_temperature_c; total=0.0; steps=int(round(n))
    sample_every=max(1,steps//200); times=[]; temps=[]
    for step in range(steps+1):
        if step%sample_every == 0 or step == steps:
            times.append(round(step*inputs.dt_s,4)); temps.append(round(temp,6))
        if step == steps:
            break
        heat_loss=inputs.thermal_conductance_w_per_k*(temp-inputs.ambient_temperature_c)
        net=inputs.metabolic_heat_w+inputs.external_heat_w-inputs.mechanical_work_out_w-heat_loss
        d_energy=net*inputs.dt_s; total += d_energy
        temp += d_energy/inputs.thermal_capacity_j_per_k
        if not math.isfinite(temp) or not -100 <= temp <= 150:
            raise ArithmeticError("temperature diverged; review parameters or step size")
    return {
        "model":"single_compartment_open_system_energy_balance",
        "scientific_status":"illustrative_physics_primitive_not_thermoregulation",
        "units":{"temperature":"degC","power":"W","energy":"J","thermal_capacity":"J/K","time":"s"},
        "time_s":times,"temperature_c":temps,
        "summary":{"initial_temperature_c":inputs.initial_temperature_c,"final_temperature_c":round(temp,6),"net_internal_energy_change_j":round(total,6)},
        "equation":"C_th * dT/dt = P_metabolic + P_external - P_work - K*(T-T_ambient)",
        "limitations":["single isothermal compartment with constant thermal capacity and conductance","no sweating, vasomotor control, blood-flow redistribution or shivering","metabolic heat and external heat are fixed inputs, not predicted physiology","no spatial gradients or tissue-specific properties","not suitable for patient-specific prediction or clinical use"]
    }
