from pydantic import BaseModel, Field


class SimulationRequest(BaseModel):
    population_size: int = Field(default=500, ge=50, le=100000)
    generations: int = Field(default=100, ge=1, le=2000)
    initial_frequency: float = Field(default=0.10, ge=0.001, le=0.999)
    selection_coefficient: float = Field(default=0.01, ge=-0.20, le=0.20)
    seed: int = Field(default=42, ge=0, le=2**32 - 1)
    scenario_name: str = Field(default="Illustrative isolated population", max_length=80)


class CardiovascularRequest(BaseModel):
    heart_rate_bpm: float = Field(default=70.0, ge=30.0, le=220.0)
    stroke_volume_ml: float = Field(default=70.0, ge=10.0, le=200.0)
    systemic_vascular_resistance: float = Field(default=18.0, ge=1.0, le=60.0)
    central_venous_pressure_mmhg: float = Field(default=5.0, ge=-2.0, le=30.0)
    arterial_compliance_ml_per_mmhg: float = Field(default=1.5, ge=0.2, le=5.0)


class HodgkinHuxleyRequest(BaseModel):
    duration_ms: float = Field(default=30.0, gt=0.0, le=100.0)
    dt_ms: float = Field(default=0.01, ge=0.0005, le=0.05)
    stimulus_current_uA_cm2: float = Field(default=10.0, ge=-100.0, le=200.0)
    stimulus_start_ms: float = Field(default=5.0, ge=0.0)
    stimulus_end_ms: float = Field(default=20.0, gt=0.0)
    initial_voltage_mV: float = Field(default=-65.0, ge=-100.0, le=20.0)
    sample_every: int = Field(default=10, ge=1, le=1000)


class EnergyBalanceRequest(BaseModel):
    thermal_capacity_j_per_k: float = Field(default=245000.0, gt=0.0, le=1e8)
    initial_temperature_c: float = Field(default=37.0, ge=-20.0, le=60.0)
    ambient_temperature_c: float = Field(default=22.0, ge=-50.0, le=60.0)
    metabolic_heat_w: float = Field(default=100.0, ge=0.0, le=5000.0)
    external_heat_w: float = Field(default=0.0, ge=0.0, le=10000.0)
    mechanical_work_out_w: float = Field(default=5.0, ge=0.0, le=5000.0)
    thermal_conductance_w_per_k: float = Field(default=5.0, ge=0.0, le=1000.0)
    duration_s: float = Field(default=600.0, gt=0.0, le=86400.0)
    dt_s: float = Field(default=1.0, ge=0.01, le=10.0)


class MassActionRequest(BaseModel):
    species: list[str] = Field(min_length=1, max_length=50)
    stoichiometry: list[list[float]] = Field(min_length=1, max_length=50)
    reactant_orders: list[list[float]] = Field(min_length=1, max_length=50)
    rate_constants: list[float] = Field(min_length=1, max_length=50)
    initial_concentrations_mol_l: list[float] = Field(min_length=1, max_length=50)
    duration_s: float = Field(gt=0.0, le=10000.0)
    dt_s: float = Field(ge=1e-6, le=1.0)
    sample_every: int = Field(default=1, ge=1, le=100000)


class UnitConversionRequest(BaseModel):
    value: float
    source_unit: str = Field(min_length=1, max_length=24)
    target_unit: str = Field(min_length=1, max_length=24)
    uncertainty: float | None = Field(default=None, ge=0.0)


class ConservationBalanceRequest(BaseModel):
    initial_value: float
    initial_unit: str = Field(min_length=1, max_length=24)
    final_value: float
    final_unit: str = Field(min_length=1, max_length=24)
    net_external_change: float
    external_unit: str = Field(min_length=1, max_length=24)
    absolute_tolerance_si: float = Field(default=1e-9, ge=0.0)
    relative_tolerance: float = Field(default=1e-8, ge=0.0)


class PhysiologicalObservationRequest(BaseModel):
    variable_id: str = Field(min_length=1, max_length=100)
    value: float
    unit: str = Field(min_length=1, max_length=32)
    uncertainty: float | None = Field(default=None, ge=0.0)
    evidence: str = Field(min_length=1, max_length=40)
    measurement_method: str = Field(min_length=1, max_length=160)
    time_s: float = Field(ge=0.0)
    provenance: str | None = Field(default=None, max_length=1000)
    context: dict[str, str | float | int | bool] = Field(default_factory=dict)


class PhysiologicalStateFrameRequest(BaseModel):
    organism_id: str = Field(min_length=1, max_length=100)
    species: str = Field(min_length=1, max_length=100)
    life_stage: str = Field(min_length=1, max_length=80)
    time_s: float = Field(ge=0.0)
    observations: list[PhysiologicalObservationRequest] = Field(default_factory=list, max_length=500)
    sex_context: str | None = Field(default=None, max_length=80)
    environment_context: dict[str, str | float | int | bool] = Field(default_factory=dict)


class RespiratoryGasExchangeRequest(BaseModel):
    co2_production_ml_min_stpd: float = Field(default=200.0, gt=0.0, le=2000.0)
    alveolar_ventilation_l_min_btps: float = Field(default=4.2, gt=0.0, le=100.0)
    inspired_oxygen_fraction: float = Field(default=0.21, gt=0.0, le=1.0)
    barometric_pressure_mmhg: float = Field(default=760.0, gt=47.0, le=900.0)
    water_vapour_pressure_mmhg: float = Field(default=47.0, ge=0.0, le=100.0)
    respiratory_quotient: float = Field(default=0.8, ge=0.5, le=1.5)
    arterial_co2_partial_pressure_mmhg: float | None = Field(default=None, gt=0.0, le=300.0)


class WindkesselRequest(BaseModel):
    heart_rate_bpm: float = Field(default=70.0, ge=30.0, le=220.0)
    stroke_volume_ml: float = Field(default=70.0, ge=10.0, le=200.0)
    systemic_vascular_resistance_wood_units: float = Field(default=18.0, ge=1.0, le=60.0)
    central_venous_pressure_mmhg: float = Field(default=5.0, ge=-2.0, le=30.0)
    arterial_compliance_ml_per_mmhg: float = Field(default=1.5, ge=0.2, le=5.0)
    systolic_ejection_fraction: float = Field(default=0.35, ge=0.2, le=0.5)
    samples_per_cycle: int = Field(default=50, ge=10, le=1000)


class RenalSoluteBalanceRequest(BaseModel):
    gfr_ml_min: float = Field(default=120.0, ge=0.0, le=300.0)
    plasma_solute_concentration_mmol_l: float = Field(default=140.0, ge=0.0, le=1000.0)
    urine_flow_ml_min: float = Field(default=1.0, ge=0.0, le=100.0)
    urine_solute_concentration_mmol_l: float = Field(default=100.0, ge=0.0, le=5000.0)
    solute_name: str = Field(default="declared_solute", min_length=1, max_length=80)
