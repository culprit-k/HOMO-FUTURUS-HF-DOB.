from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .schemas import CardiovascularRequest, SimulationRequest
from .simulation import run_wright_fisher_demo
from .cardiovascular import CardiovascularInputs, calculate_cardiovascular_state

STATIC = Path(__file__).resolve().parent / "static"

app = FastAPI(
    title="HOMO FUTURUS HF-DOB",
    version="0.2.0",
    description="Evidence-aware research software prototype.",
)
app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "project": "HOMO FUTURUS",
        "module": "HF-DOB",
        "version": "0.2.0",
    }


@app.get("/api/reference-organism")
def reference_organism():
    return {
        "id": "hsapiens_reference_demo",
        "label": "Modern Homo sapiens reference",
        "status": "reference_profile_scaffold",
        "species": "Homo sapiens",
        "note": (
            "Not a complete individual genome, anatomical reconstruction, "
            "or clinical digital twin."
        ),
        "systems": [
            "genome",
            "molecular networks",
            "cells and tissues",
            "anatomy",
            "physiology",
            "environment",
        ],
    }


@app.post("/api/simulate")
def simulate(request: SimulationRequest):
    result = run_wright_fisher_demo(
        population_size=request.population_size,
        generations=request.generations,
        initial_frequency=request.initial_frequency,
        selection_coefficient=request.selection_coefficient,
        seed=request.seed,
    )
    result["scenario_name"] = request.scenario_name
    result["organism_context"] = {
        "reference": "Modern Homo sapiens reference scaffold",
        "branch": "Simulated descendant population",
        "warning": "Abstract simulated branch; not a predicted future species.",
    }
    return result


@app.post("/api/cardiovascular")
def cardiovascular(request: CardiovascularRequest):
    inputs = CardiovascularInputs(**request.model_dump())
    return calculate_cardiovascular_state(inputs)


@app.get("/")

def index():
    return FileResponse(STATIC / "index.html")
