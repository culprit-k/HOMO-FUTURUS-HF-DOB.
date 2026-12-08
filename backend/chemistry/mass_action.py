"""Deterministic mass-action reaction network using RK4.

Concentration is mol/L; time is seconds. Rate-constant units depend on
reaction orders and must be consistent with the concentration units.
"""
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class ReactionNetwork:
    species: tuple[str, ...]
    stoichiometry: tuple[tuple[float, ...], ...]
    reactant_orders: tuple[tuple[float, ...], ...]
    rate_constants: tuple[float, ...]


def _validate(network, concentrations):
    ns=len(network.species); nr=len(network.rate_constants)
    if ns == 0 or nr == 0:
        raise ValueError("network must contain species and reactions")
    if len(set(network.species)) != ns:
        raise ValueError("species names must be unique")
    if len(network.stoichiometry) != ns or len(network.reactant_orders) != ns:
        raise ValueError("matrix row counts must match number of species")
    if any(len(row) != nr for row in network.stoichiometry + network.reactant_orders):
        raise ValueError("matrix column counts must match number of reactions")
    if len(concentrations) != ns:
        raise ValueError("concentration count must match number of species")
    if any(not math.isfinite(x) or x < 0 for x in concentrations):
        raise ValueError("concentrations must be finite and non-negative")
    if any(not math.isfinite(k) or k < 0 for k in network.rate_constants):
        raise ValueError("rate constants must be finite and non-negative")
    if any(not math.isfinite(x) or x < 0 for row in network.reactant_orders for x in row):
        raise ValueError("reactant orders must be finite and non-negative")
    if any(not math.isfinite(x) for row in network.stoichiometry for x in row):
        raise ValueError("stoichiometry must be finite")


def _derivative(network, y):
    rates=[]
    for j,k in enumerate(network.rate_constants):
        rate=k
        for i,c in enumerate(y):
            order=network.reactant_orders[i][j]
            if order:
                rate *= max(0.0,c)**order
        rates.append(rate)
    return tuple(sum(network.stoichiometry[i][j]*rates[j] for j in range(len(rates))) for i in range(len(y)))


def _combine(y,k,scale):
    return tuple(a+scale*b for a,b in zip(y,k))


def simulate_mass_action(network, initial_concentrations_mol_l, duration_s, dt_s, sample_every=1):
    y=tuple(float(x) for x in initial_concentrations_mol_l)
    _validate(network,y)
    if not math.isfinite(duration_s) or not 0 < duration_s <= 10000:
        raise ValueError("duration_s must be in (0, 10000]")
    if not math.isfinite(dt_s) or not 1e-6 <= dt_s <= 1:
        raise ValueError("dt_s must be between 1e-6 and 1 second")
    nsteps=duration_s/dt_s
    if abs(nsteps-round(nsteps)) > 1e-8 or nsteps > 200000:
        raise ValueError("duration_s must be divisible by dt_s and use at most 200,000 steps")
    if not isinstance(sample_every,int) or not 1 <= sample_every <= 100000:
        raise ValueError("sample_every must be an integer from 1 to 100000")
    steps=int(round(nsteps)); times=[]; values=[]
    for step in range(steps+1):
        if step%sample_every == 0 or step == steps:
            times.append(round(step*dt_s,9)); values.append([round(x,12) for x in y])
        if step == steps:
            break
        k1=_derivative(network,y)
        k2=_derivative(network,_combine(y,k1,dt_s/2))
        k3=_derivative(network,_combine(y,k2,dt_s/2))
        k4=_derivative(network,_combine(y,k3,dt_s))
        yn=tuple(x+dt_s*(a+2*b+2*c+d)/6 for x,a,b,c,d in zip(y,k1,k2,k3,k4))
        if any(x < -1e-10 or not math.isfinite(x) for x in yn):
            raise ArithmeticError("integration produced invalid concentration; reduce dt_s")
        y=tuple(max(0.0,x) for x in yn)
    return {
        "model":"deterministic_mass_action_rk4",
        "scientific_status":"generic_kinetics_engine_requires_curated_network",
        "units":{"concentration":"mol/L","time":"s","rate":"mol/L/s"},
        "species":list(network.species),"time_s":times,"concentrations_mol_l":values,
        "limitations":["rate-constant units depend on reaction order and concentration units","no stochastic fluctuations or spatial diffusion","no automatic thermodynamic reversibility or detailed-balance enforcement","network topology and parameters must be chemically curated and sourced"]
    }
