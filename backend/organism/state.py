"""Unit-aware physiological state contracts for cross-system model coupling.

This module validates interfaces and provenance; it does not define normal
ranges, diagnose people or implement a validated whole-body physiology model.
"""
from dataclasses import dataclass, field
from enum import Enum
import math
from typing import Mapping

from backend.universe.ontology import (
    AMOUNT, CHARGE, DIMENSIONLESS, ENERGY, LENGTH, MASS, PRESSURE,
    TEMPERATURE, TIME, Dimension, Domain, EvidenceClass, Quantity,
)
from backend.universe.units import DEFAULT_UNITS, UnitRegistry
from .systems import build_reference_organism_registry


VOLUME = LENGTH ** 3
FLOW = VOLUME / TIME
CONCENTRATION = AMOUNT / VOLUME
FREQUENCY = DIMENSIONLESS / TIME
VOLTAGE = ENERGY / CHARGE


class TemporalScale(str, Enum):
    MILLISECONDS = "milliseconds"
    SECONDS = "seconds"
    MINUTES = "minutes"
    HOURS = "hours"
    DAYS_TO_MONTHS = "days_to_months"


@dataclass(frozen=True)
class PhysiologicalVariable:
    variable_id: str
    name: str
    unit: str
    dimension: Dimension
    owning_systems: tuple[str, ...]
    compartments: tuple[str, ...]
    domain: Domain
    temporal_scale: TemporalScale
    semantic_type: str = "continuous"

    def __post_init__(self) -> None:
        if not self.variable_id.strip() or not self.name.strip():
            raise ValueError("physiological variable ID and name are required")
        if not self.owning_systems or not self.compartments:
            raise ValueError("variables require owning systems and compartments")
        if self.semantic_type not in {"continuous", "ratio", "rate"}:
            raise ValueError("unsupported physiological variable semantic_type")


@dataclass(frozen=True)
class PhysiologicalObservation:
    variable_id: str
    value: Quantity
    evidence: EvidenceClass
    measurement_method: str
    time_s: float
    provenance: str | None = None
    context: Mapping[str, str | float | int | bool] = field(default_factory=dict)


@dataclass(frozen=True)
class PhysiologicalStateFrame:
    organism_id: str
    species: str
    life_stage: str
    time_s: float
    observations: tuple[PhysiologicalObservation, ...]
    sex_context: str | None = None
    environment_context: Mapping[str, str | float | int | bool] = field(default_factory=dict)


class PhysiologicalStateRegistry:
    def __init__(
        self,
        *,
        units: UnitRegistry = DEFAULT_UNITS,
        valid_system_ids: set[str] | None = None,
    ) -> None:
        self.units = units
        self.valid_system_ids = set(build_reference_organism_registry().systems) if valid_system_ids is None else valid_system_ids
        self.variables: dict[str, PhysiologicalVariable] = {}

    def add_variable(self, variable: PhysiologicalVariable) -> None:
        if variable.variable_id in self.variables:
            raise ValueError(f"Duplicate physiological variable: {variable.variable_id}")
        unit = self.units.definition(variable.unit)
        if not unit.dimension.compatible_with(variable.dimension):
            raise ValueError(f"Unit dimension mismatch in variable specification: {variable.variable_id}")
        missing = set(variable.owning_systems) - self.valid_system_ids
        if missing:
            raise ValueError(f"Unknown owning system(s): {sorted(missing)}")
        self.variables[variable.variable_id] = variable

    def validate_frame(self, frame: PhysiologicalStateFrame) -> dict[str, object]:
        if not frame.organism_id.strip() or not frame.species.strip() or not frame.life_stage.strip():
            raise ValueError("organism ID, species and life stage are required")
        if not math.isfinite(frame.time_s) or frame.time_s < 0:
            raise ValueError("frame time_s must be finite and non-negative")
        seen: set[str] = set()
        normalised: list[dict[str, object]] = []
        for observation in frame.observations:
            if observation.variable_id in seen:
                raise ValueError(f"Duplicate observation: {observation.variable_id}")
            seen.add(observation.variable_id)
            try:
                spec = self.variables[observation.variable_id]
            except KeyError as exc:
                raise ValueError(f"Unknown physiological variable: {observation.variable_id}") from exc
            if not math.isfinite(observation.time_s) or observation.time_s < 0 or observation.time_s > frame.time_s:
                raise ValueError("observation time must be finite, non-negative and not later than its frame")
            if not observation.measurement_method.strip():
                raise ValueError("measurement_method or model method is required")
            if observation.evidence in {
                EvidenceClass.MEASURED, EvidenceClass.LITERATURE, EvidenceClass.CALIBRATED
            } and not (observation.provenance and observation.provenance.strip()):
                raise ValueError(f"{observation.evidence.value} observations require provenance")
            if not observation.value.dimension.compatible_with(spec.dimension):
                raise ValueError(f"Dimension mismatch for {observation.variable_id}")
            si_value = self.units.to_si(observation.value)
            normalised.append({
                "variable_id": observation.variable_id,
                "value": observation.value.value,
                "unit": observation.value.unit,
                "value_si": si_value.value,
                "si_unit": "SI base units",
                "si_base_exponents": list(spec.dimension.exponents),
                "uncertainty_si": si_value.uncertainty,
                "evidence": observation.evidence.value,
                "provenance": observation.provenance,
                "measurement_method": observation.measurement_method,
                "time_s": observation.time_s,
                "owning_systems": list(spec.owning_systems),
                "compartments": list(spec.compartments),
                "context": dict(observation.context),
            })
        return {
            "valid": True,
            "organism_context": {
                "organism_id": frame.organism_id,
                "species": frame.species,
                "life_stage": frame.life_stage,
                "sex_context": frame.sex_context,
                "environment_context": dict(frame.environment_context),
                "frame_time_s": frame.time_s,
            },
            "observation_count": len(normalised),
            "observations": normalised,
            "scientific_status": "validated_interface_contract_not_a_clinical_or_whole_body_model",
        }

    def to_dict(self) -> dict[str, object]:
        return {
            "scope": "unit_aware_cross_system_physiological_state_schema",
            "variable_count": len(self.variables),
            "variables": [
                {
                    "variable_id": v.variable_id,
                    "name": v.name,
                    "unit": v.unit,
                    "si_base_exponents": list(v.dimension.exponents),
                    "owning_systems": list(v.owning_systems),
                    "compartments": list(v.compartments),
                    "domain": v.domain.value,
                    "temporal_scale": v.temporal_scale.value,
                    "semantic_type": v.semantic_type,
                }
                for v in self.variables.values()
            ],
            "limitations": [
                "no universal normal ranges are encoded",
                "no clinical interpretation or diagnosis",
                "state schema does not implement physiological dynamics",
                "reference units are explicit; unknown units are rejected",
            ],
        }


def build_reference_state_registry() -> PhysiologicalStateRegistry:
    registry = PhysiologicalStateRegistry()
    variables = (
        PhysiologicalVariable("membrane_potential", "Cell membrane potential", "mV", VOLTAGE,
            ("nervous",), ("cell_membrane",), Domain.NEUROSCIENCE, TemporalScale.MILLISECONDS),
        PhysiologicalVariable("neural_spike_rate", "Neural firing rate", "Hz", FREQUENCY,
            ("nervous",), ("neural_population",), Domain.NEUROSCIENCE, TemporalScale.MILLISECONDS, "rate"),
        PhysiologicalVariable("heart_rate", "Heart rate", "bpm", FREQUENCY,
            ("cardiovascular", "nervous"), ("heart",), Domain.PHYSIOLOGY, TemporalScale.SECONDS, "rate"),
        PhysiologicalVariable("cardiac_output", "Cardiac output", "L/min", FLOW,
            ("cardiovascular",), ("systemic_circulation",), Domain.PHYSIOLOGY, TemporalScale.SECONDS),
        PhysiologicalVariable("mean_arterial_pressure", "Mean arterial pressure", "mmHg", PRESSURE,
            ("cardiovascular", "renal_urinary"), ("arterial_blood",), Domain.PHYSIOLOGY, TemporalScale.SECONDS),
        PhysiologicalVariable("respiratory_rate", "Respiratory rate", "breaths/min", FREQUENCY,
            ("respiratory", "nervous"), ("respiratory_system",), Domain.PHYSIOLOGY, TemporalScale.SECONDS, "rate"),
        PhysiologicalVariable("tidal_volume", "Tidal volume", "mL", VOLUME,
            ("respiratory",), ("lung",), Domain.PHYSIOLOGY, TemporalScale.SECONDS),
        PhysiologicalVariable("oxygen_saturation", "Peripheral oxygen saturation ratio", "1", DIMENSIONLESS,
            ("respiratory", "hematologic"), ("arterial_blood", "peripheral_tissue"), Domain.PHYSIOLOGY, TemporalScale.SECONDS, "ratio"),
        PhysiologicalVariable("arterial_oxygen_partial_pressure", "Arterial oxygen partial pressure", "mmHg", PRESSURE,
            ("respiratory", "hematologic"), ("arterial_plasma",), Domain.PHYSIOLOGY, TemporalScale.SECONDS),
        PhysiologicalVariable("core_temperature", "Core body temperature", "K", TEMPERATURE,
            ("thermoregulatory", "integumentary"), ("core_body",), Domain.PHYSIOLOGY, TemporalScale.MINUTES),
        PhysiologicalVariable("plasma_glucose", "Plasma glucose concentration", "mmol/L", CONCENTRATION,
            ("metabolic_adipose", "hepatobiliary", "endocrine"), ("blood_plasma",), Domain.BIOLOGY, TemporalScale.MINUTES),
        PhysiologicalVariable("plasma_sodium", "Plasma sodium concentration", "mmol/L", CONCENTRATION,
            ("renal_urinary", "cardiovascular"), ("blood_plasma",), Domain.PHYSIOLOGY, TemporalScale.HOURS),
        PhysiologicalVariable("glomerular_filtration_rate", "Glomerular filtration rate", "mL/min", FLOW,
            ("renal_urinary",), ("kidney",), Domain.PHYSIOLOGY, TemporalScale.MINUTES),
        PhysiologicalVariable("urine_flow", "Urine flow rate", "mL/min", FLOW,
            ("renal_urinary",), ("urinary_tract",), Domain.PHYSIOLOGY, TemporalScale.MINUTES, "rate"),
        PhysiologicalVariable("plasma_cortisol", "Plasma cortisol concentration", "mol/L", CONCENTRATION,
            ("endocrine", "nervous"), ("blood_plasma",), Domain.PHYSIOLOGY, TemporalScale.HOURS),
        PhysiologicalVariable("plasma_lactate", "Plasma lactate concentration", "mmol/L", CONCENTRATION,
            ("metabolic_adipose", "cardiovascular", "musculoskeletal"), ("blood_plasma",), Domain.BIOLOGY, TemporalScale.MINUTES),
        PhysiologicalVariable("body_mass", "Body mass", "kg", MASS,
            ("metabolic_adipose", "musculoskeletal"), ("whole_organism",), Domain.BIOLOGY, TemporalScale.DAYS_TO_MONTHS),
        PhysiologicalVariable("skeletal_muscle_force", "Skeletal muscle force", "N", MASS * LENGTH / (TIME ** 2),
            ("musculoskeletal", "nervous"), ("skeletal_muscle",), Domain.PHYSICS, TemporalScale.MILLISECONDS),
        PhysiologicalVariable("minute_ventilation", "Minute ventilation", "L/min", FLOW,
            ("respiratory",), ("airways", "lung"), Domain.PHYSIOLOGY, TemporalScale.SECONDS, "rate"),
        PhysiologicalVariable("alveolar_ventilation", "Alveolar ventilation", "L/min", FLOW,
            ("respiratory",), ("alveoli",), Domain.PHYSIOLOGY, TemporalScale.SECONDS, "rate"),
        PhysiologicalVariable("carbon_dioxide_production", "Metabolic carbon dioxide production", "mL/min", FLOW,
            ("metabolic_adipose",), ("whole_organism",), Domain.PHYSIOLOGY, TemporalScale.MINUTES, "rate"),
        PhysiologicalVariable("arterial_co2_partial_pressure", "Arterial carbon dioxide partial pressure", "mmHg", PRESSURE,
            ("respiratory", "hematologic"), ("arterial_blood",), Domain.PHYSIOLOGY, TemporalScale.SECONDS),
        PhysiologicalVariable("alveolar_co2_partial_pressure", "Alveolar carbon dioxide partial pressure", "mmHg", PRESSURE,
            ("respiratory",), ("alveolar_gas",), Domain.PHYSIOLOGY, TemporalScale.SECONDS),
        PhysiologicalVariable("alveolar_oxygen_partial_pressure", "Alveolar oxygen partial pressure", "mmHg", PRESSURE,
            ("respiratory",), ("alveolar_gas",), Domain.PHYSIOLOGY, TemporalScale.SECONDS),
        PhysiologicalVariable("inspired_oxygen_fraction", "Inspired oxygen fraction", "1", DIMENSIONLESS,
            ("respiratory",), ("inspired_gas",), Domain.PHYSIOLOGY, TemporalScale.SECONDS, "ratio"),
        PhysiologicalVariable("respiratory_quotient", "Respiratory quotient", "1", DIMENSIONLESS,
            ("respiratory", "metabolic_adipose"), ("whole_organism",), Domain.PHYSIOLOGY, TemporalScale.MINUTES, "ratio"),
        PhysiologicalVariable("renal_plasma_flow", "Renal plasma flow", "L/min", FLOW,
            ("renal_urinary", "cardiovascular"), ("renal_circulation",), Domain.PHYSIOLOGY, TemporalScale.SECONDS, "rate"),
        PhysiologicalVariable("filtration_fraction", "Renal filtration fraction", "1", DIMENSIONLESS,
            ("renal_urinary",), ("glomerular_circulation",), Domain.PHYSIOLOGY, TemporalScale.MINUTES, "ratio"),
        PhysiologicalVariable("urine_sodium_concentration", "Urinary sodium concentration", "mmol/L", CONCENTRATION,
            ("renal_urinary",), ("urine",), Domain.PHYSIOLOGY, TemporalScale.MINUTES),
    )
    for variable in variables:
        registry.add_variable(variable)
    return registry
