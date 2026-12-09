from pathlib import Path
from dataclasses import asdict

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .schemas import (CardiovascularRequest, ConservationBalanceRequest, EnergyBalanceRequest, HodgkinHuxleyRequest, MassActionRequest, PhysiologicalStateFrameRequest, RespiratoryGasExchangeRequest, SimulationRequest, UnitConversionRequest, WindkesselRequest, RenalSoluteBalanceRequest)
from .simulation import run_wright_fisher_demo
from .cardiovascular import CardiovascularInputs, calculate_cardiovascular_state
from .cardiovascular_windkessel import WindkesselInputs, simulate_two_element_windkessel
from .renal import RenalSoluteBalanceInputs, calculate_renal_solute_balance
from .respiratory import RespiratoryGasExchangeInputs, calculate_respiratory_gas_exchange
from .neuroscience.hodgkin_huxley import HodgkinHuxleyConfig, simulate_hodgkin_huxley
from .thermodynamics.energy_balance import EnergyBalanceInputs, simulate_energy_balance
from .chemistry.mass_action import ReactionNetwork, simulate_mass_action
from .universe.ontology import EvidenceClass, Quantity, build_reference_registry
from .universe.equations import build_reference_equation_registry
from .universe.units import DEFAULT_UNITS
from .universe.conservation import evaluate_conservation_balance
from .organism.systems import build_reference_organism_registry
from .organism.state import (PhysiologicalObservation, PhysiologicalStateFrame, build_reference_state_registry)
from .organism.coupling import build_reference_coupling_registry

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




@app.get("/api/universe/equations")
def universe_equations():
    """Return curated equation metadata, assumptions and solver compatibility."""
    return build_reference_equation_registry().to_dict()


@app.post("/api/physics/convert")
def physics_unit_conversion(request: UnitConversionRequest):
    try:
        source = DEFAULT_UNITS.definition(request.source_unit)
        quantity = Quantity(request.value, request.source_unit, source.dimension, request.uncertainty)
        converted = DEFAULT_UNITS.convert(quantity, request.target_unit)
        return {
            "value": converted.value,
            "unit": converted.unit,
            "uncertainty": converted.uncertainty,
            "si_base_exponents": list(converted.dimension.exponents),
        }
    except (ValueError, ArithmeticError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/api/physics/conservation-balance")
def physics_conservation_balance(request: ConservationBalanceRequest):
    try:
        initial_unit = DEFAULT_UNITS.definition(request.initial_unit)
        final_unit = DEFAULT_UNITS.definition(request.final_unit)
        external_unit = DEFAULT_UNITS.definition(request.external_unit)
        result = evaluate_conservation_balance(
            Quantity(request.initial_value, request.initial_unit, initial_unit.dimension),
            Quantity(request.final_value, request.final_unit, final_unit.dimension),
            Quantity(request.net_external_change, request.external_unit, external_unit.dimension),
            absolute_tolerance_si=request.absolute_tolerance_si,
            relative_tolerance=request.relative_tolerance,
        )
        return asdict(result)
    except (ValueError, ArithmeticError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get("/api/organism/systems")
def organism_systems():
    """Return the whole-organism system atlas and explicit coupling map."""
    return build_reference_organism_registry().to_dict()



@app.get("/api/organism/state-schema")
def organism_state_schema():
    """Return the unit-aware shared physiological variable schema."""
    return build_reference_state_registry().to_dict()


@app.post("/api/organism/validate-state")
def organism_validate_state(request: PhysiologicalStateFrameRequest):
    """Validate a cross-system state frame; does not interpret clinical meaning."""
    try:
        registry = build_reference_state_registry()
        observations = []
        for item in request.observations:
            unit = DEFAULT_UNITS.definition(item.unit)
            observations.append(PhysiologicalObservation(
                variable_id=item.variable_id,
                value=Quantity(item.value, item.unit, unit.dimension, item.uncertainty),
                evidence=EvidenceClass(item.evidence),
                measurement_method=item.measurement_method,
                time_s=item.time_s,
                provenance=item.provenance,
                context=item.context,
            ))
        frame = PhysiologicalStateFrame(
            organism_id=request.organism_id,
            species=request.species,
            life_stage=request.life_stage,
            time_s=request.time_s,
            observations=tuple(observations),
            sex_context=request.sex_context,
            environment_context=request.environment_context,
        )
        return registry.validate_frame(frame)
    except (ValueError, ArithmeticError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get("/api/organism/coupling-schema")
def organism_coupling_schema():
    """Return explicit cross-system variable transfer contracts."""
    return build_reference_coupling_registry().to_dict()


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








@app.post("/api/renal/solute-balance")
def renal_solute_balance(request: RenalSoluteBalanceRequest):
    """Calculate filtered load and urinary excretion for a declared solute."""
    try:
        return calculate_renal_solute_balance(
            RenalSoluteBalanceInputs(**request.model_dump())
        )
    except (ValueError, ArithmeticError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/api/cardiovascular/windkessel")
def cardiovascular_windkessel(request: WindkesselRequest):
    """Return one analytic periodic cycle from a two-element Windkessel model."""
    try:
        return simulate_two_element_windkessel(WindkesselInputs(**request.model_dump()))
    except (ValueError, ArithmeticError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/api/respiratory/gas-exchange-reference")
def respiratory_gas_exchange_reference(request: RespiratoryGasExchangeRequest):
    """Evaluate steady-state alveolar ventilation and simplified gas equations."""
    try:
        return calculate_respiratory_gas_exchange(
            RespiratoryGasExchangeInputs(**request.model_dump())
        )
    except (ValueError, ArithmeticError) as exc:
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
