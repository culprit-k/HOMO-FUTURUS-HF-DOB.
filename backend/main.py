from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .schemas import (CardiovascularRequest, EnergyBalanceRequest, HodgkinHuxleyRequest, MassActionRequest, SimulationRequest)
from .simulation import run_wright_fisher_demo
from .cardiovascular import CardiovascularInputs, calculate_cardiovascular_state
from .neuroscience.hodgkin_huxley import HodgkinHuxleyConfig, simulate_hodgkin_huxley
from .thermodynamics.energy_balance import EnergyBalanceInputs, simulate_energy_balance
from .chemistry.mass_action import ReactionNetwork, simulate_mass_action
from .universe.ontology import build_reference_registry

STATIC = Path(__file__).resolve().parent / "static"
app = FastAPI(title="HOMO FUTURUS HF-DOB", version="0.4.0", description="Evidence-aware multiscale computational research prototype; not a validated human digital twin or complete model of the universe.")
app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.get("/api/health")
def health():
    return {"status": "ok", "project": "HOMO FUTURUS", "module": "HF-DOB", "version": "0.4.0"}


@app.get("/api/universe/ontology")
def universe_ontology():
    """Return the extensible cross-scale ontology seed and its coverage audit."""
    return build_reference_registry().to_dict()


@app.get("/api/reference-organism")
def reference_organism():
    return {
        "id": "hsapiens_reference_demo",
        "label": "Modern Homo sapiens reference",
        "status": "reference_profile_scaffold",
        "species": "Homo sapiens",
        "note": "Not a complete individual genome, anatomical reconstruction, or clinical digital twin.",
        "systems": ["genome", "molecular networks", "cells and tissues", "anatomy", "brain and nervous system", "physiology", "environment"],
    }


@app.post("/api/simulate")
def simulate(request: SimulationRequest):
    result = run_wright_fisher_demo(population_size=request.population_size, generations=request.generations, initial_frequency=request.initial_frequency, selection_coefficient=request.selection_coefficient, seed=request.seed)
    result["scenario_name"] = request.scenario_name
    result["organism_context"] = {"reference": "Modern Homo sapiens reference scaffold", "branch": "Simulated descendant population", "warning": "Abstract simulated branch; not a predicted future species."}
    return result


@app.post("/api/cardiovascular")
def cardiovascular(request: CardiovascularRequest):
    try:
        return calculate_cardiovascular_state(CardiovascularInputs(**request.model_dump()))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/api/neuroscience/hodgkin-huxley")
def neuroscience_hodgkin_huxley(request: HodgkinHuxleyRequest):
    try:
        return simulate_hodgkin_huxley(HodgkinHuxleyConfig(**request.model_dump()))
    except (ValueError, ArithmeticError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/api/thermodynamics/energy-balance")
def thermodynamics_energy_balance(request: EnergyBalanceRequest):
    try:
        return simulate_energy_balance(EnergyBalanceInputs(**request.model_dump()))
    except (ValueError, ArithmeticError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/api/chemistry/mass-action")
def chemistry_mass_action(request: MassActionRequest):
    try:
        network = ReactionNetwork(species=tuple(request.species), stoichiometry=tuple(tuple(row) for row in request.stoichiometry), reactant_orders=tuple(tuple(row) for row in request.reactant_orders), rate_constants=tuple(request.rate_constants))
        return simulate_mass_action(network, tuple(request.initial_concentrations_mol_l), duration_s=request.duration_s, dt_s=request.dt_s, sample_every=request.sample_every)
    except (ValueError, ArithmeticError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get("/laboratory")
def laboratory():
    return FileResponse(STATIC / "laboratory.html")


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")
