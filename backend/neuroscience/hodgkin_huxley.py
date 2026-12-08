"""Classical single-compartment Hodgkin-Huxley membrane model.

This parameterisation represents squid giant-axon membrane, not a human neuron.
Units: voltage mV, time ms, current density uA/cm^2, conductance mS/cm^2,
capacitance uF/cm^2.
"""
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class HodgkinHuxleyConfig:
    duration_ms: float = 30.0
    dt_ms: float = 0.01
    stimulus_current_uA_cm2: float = 10.0
    stimulus_start_ms: float = 5.0
    stimulus_end_ms: float = 20.0
    initial_voltage_mV: float = -65.0
    sample_every: int = 10


def _vtrap(x: float, y: float) -> float:
    if abs(x / y) < 1e-7:
        return y * (1.0 + x / (2.0 * y))
    return x / (-math.expm1(-x / y))


def _rates(v: float):
    an = 0.01 * _vtrap(v + 55.0, 10.0)
    bn = 0.125 * math.exp(-(v + 65.0) / 80.0)
    am = 0.1 * _vtrap(v + 40.0, 10.0)
    bm = 4.0 * math.exp(-(v + 65.0) / 18.0)
    ah = 0.07 * math.exp(-(v + 65.0) / 20.0)
    bh = 1.0 / (1.0 + math.exp(-(v + 35.0) / 10.0))
    return an, bn, am, bm, ah, bh


def _derivative(state, current):
    v, m, h, n = state
    ina = 120.0 * m**3 * h * (v - 50.0)
    ik = 36.0 * n**4 * (v + 77.0)
    il = 0.3 * (v + 54.387)
    dv = current - ina - ik - il
    an, bn, am, bm, ah, bh = _rates(v)
    return (dv, am * (1-m) - bm*m, ah * (1-h) - bh*h, an * (1-n) - bn*n)


def _add(y, k, scale):
    return tuple(a + scale*b for a, b in zip(y, k))


def _rk4(y, current, dt):
    k1 = _derivative(y, current)
    k2 = _derivative(_add(y, k1, dt/2), current)
    k3 = _derivative(_add(y, k2, dt/2), current)
    k4 = _derivative(_add(y, k3, dt), current)
    return tuple(x + dt*(a+2*b+2*c+d)/6 for x,a,b,c,d in zip(y,k1,k2,k3,k4))


def simulate_hodgkin_huxley(config: HodgkinHuxleyConfig) -> dict:
    if not 0 < config.duration_ms <= 100:
        raise ValueError("duration_ms must be in (0, 100]")
    if not 0.0005 <= config.dt_ms <= 0.05:
        raise ValueError("dt_ms must be between 0.0005 and 0.05 ms")
    if config.duration_ms/config.dt_ms > 200000:
        raise ValueError("simulation exceeds 200,000 integration steps")
    if not -100 <= config.initial_voltage_mV <= 20:
        raise ValueError("initial_voltage_mV must be between -100 and 20")
    if not 0 <= config.stimulus_start_ms < config.stimulus_end_ms <= config.duration_ms:
        raise ValueError("stimulus interval must lie within simulation duration")
    if not -100 <= config.stimulus_current_uA_cm2 <= 200:
        raise ValueError("stimulus_current_uA_cm2 must be between -100 and 200")
    if not 1 <= config.sample_every <= 1000:
        raise ValueError("sample_every must be between 1 and 1000")

    an,bn,am,bm,ah,bh = _rates(config.initial_voltage_mV)
    state = (config.initial_voltage_mV, am/(am+bm), ah/(ah+bh), an/(an+bn))
    steps = int(round(config.duration_ms/config.dt_ms))
    times=[]; voltages=[]; mvals=[]; hvals=[]; nvals=[]
    spikes=0; was_above=state[0] >= 0; peak=state[0]
    for step in range(steps+1):
        t=step*config.dt_ms
        v,m,h,n=state
        peak=max(peak,v)
        above=v >= 0
        if above and not was_above:
            spikes += 1
        was_above=above
        if step % config.sample_every == 0 or step == steps:
            times.append(round(t,6)); voltages.append(round(v,6))
            mvals.append(round(m,8)); hvals.append(round(h,8)); nvals.append(round(n,8))
        if step == steps:
            break
        current=config.stimulus_current_uA_cm2 if config.stimulus_start_ms <= t < config.stimulus_end_ms else 0.0
        state=_rk4(state,current,config.dt_ms)
        if not all(math.isfinite(x) for x in state):
            raise ArithmeticError("non-finite state; reduce dt_ms")

    return {
        "model":"classical_hodgkin_huxley_single_compartment",
        "model_version":"0.3.0",
        "scientific_status":"canonical_reference_model_not_human_neuron",
        "species_context":"classical squid giant-axon parameterisation",
        "units":{"time":"ms","voltage":"mV","current_density":"uA/cm^2","conductance_density":"mS/cm^2","capacitance_density":"uF/cm^2"},
        "config":{"duration_ms":config.duration_ms,"dt_ms":config.dt_ms,"stimulus_current_uA_cm2":config.stimulus_current_uA_cm2,"stimulus_start_ms":config.stimulus_start_ms,"stimulus_end_ms":config.stimulus_end_ms,"initial_voltage_mV":config.initial_voltage_mV,"sample_every":config.sample_every},
        "summary":{"peak_voltage_mV":round(peak,4),"zero_crossing_spikes":spikes},
        "trace":{"time_ms":times,"voltage_mV":voltages,"m_sodium_activation":mvals,"h_sodium_inactivation":hvals,"n_potassium_activation":nvals},
        "limitations":["classical squid giant-axon model, not a human neuronal cell type","single isopotential compartment; no morphology, dendrites or myelination","no synapses, networks, glia, neuromodulation, gene expression or plasticity","not patient-specific and not a clinical prediction","spike count uses upward zero-voltage crossings as a simple numerical marker"]
    }
