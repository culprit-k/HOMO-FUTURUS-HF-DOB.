"""Explicit interfaces for exchanging physiological variables across systems.

Contracts describe data flow and numerical handling. They do not implement
causal equations, solve feedback loops or prove biological mechanisms.
"""
from dataclasses import dataclass
from enum import Enum
import math

from backend.universe.ontology import EvidenceClass
from backend.universe.units import DEFAULT_UNITS, UnitRegistry
from .state import PhysiologicalStateRegistry, build_reference_state_registry
from .systems import build_reference_organism_registry


class TemporalPolicy(str, Enum):
    HOLD_LAST = "hold_last"
    LINEAR_INTERPOLATION = "linear_interpolation"
    EVENT_DRIVEN = "event_driven"


@dataclass(frozen=True)
class CouplingContract:
    coupling_id: str
    source_system: str
    target_system: str
    source_variable_id: str
    target_variable_id: str
    transfer_mechanism_id: str
    temporal_policy: TemporalPolicy
    delay_s: float = 0.0
    evidence: EvidenceClass = EvidenceClass.ONTOLOGY
    provenance: str | None = None


class PhysiologicalCouplingRegistry:
    def __init__(
        self,
        *,
        systems=None,
        state: PhysiologicalStateRegistry | None = None,
        units: UnitRegistry = DEFAULT_UNITS,
    ) -> None:
        self.systems = systems or build_reference_organism_registry()
        self.state = state or build_reference_state_registry()
        self.units = units
        self.contracts: dict[str, CouplingContract] = {}

    def add_contract(self, contract: CouplingContract) -> None:
        if contract.coupling_id in self.contracts:
            raise ValueError(f"Duplicate coupling contract: {contract.coupling_id}")
        if contract.source_system not in self.systems.systems or contract.target_system not in self.systems.systems:
            raise ValueError("coupling contract references an unknown organ system")
        if contract.source_system == contract.target_system:
            raise ValueError("cross-system coupling must connect distinct systems")
        if not contract.transfer_mechanism_id.strip():
            raise ValueError("transfer mechanism identifier is required")
        if not math.isfinite(contract.delay_s) or contract.delay_s < 0:
            raise ValueError("coupling delay must be finite and non-negative")
        if contract.evidence in {
            EvidenceClass.MEASURED, EvidenceClass.LITERATURE, EvidenceClass.CALIBRATED
        } and not (contract.provenance and contract.provenance.strip()):
            raise ValueError(f"{contract.evidence.value} coupling contracts require provenance")
        try:
            source = self.state.variables[contract.source_variable_id]
            target = self.state.variables[contract.target_variable_id]
        except KeyError as exc:
            raise ValueError(f"unknown physiological variable: {exc.args[0]}") from exc
        if contract.source_system not in source.owning_systems:
            raise ValueError("source system does not own the source variable")
        if contract.target_system not in target.owning_systems:
            raise ValueError("target system does not own the target variable")
        if not source.dimension.compatible_with(target.dimension):
            raise ValueError("source and target variable dimensions are incompatible")
        source_unit = self.units.definition(source.unit)
        target_unit = self.units.definition(target.unit)
        if not source_unit.dimension.compatible_with(target_unit.dimension):
            raise ValueError("registered source and target units are incompatible")
        self.contracts[contract.coupling_id] = contract

    def audit(self) -> dict[str, object]:
        return {
            "contract_count": len(self.contracts),
            "temporal_policies": sorted({c.temporal_policy.value for c in self.contracts.values()}),
            "feedback_edges_may_exist": True,
            "scope": "interface_metadata_only_not_a_causal_or_dynamic_model",
        }

    def to_dict(self) -> dict[str, object]:
        return {
            "audit": self.audit(),
            "contracts": [
                {
                    "coupling_id": c.coupling_id,
                    "source_system": c.source_system,
                    "target_system": c.target_system,
                    "source_variable_id": c.source_variable_id,
                    "target_variable_id": c.target_variable_id,
                    "source_unit": self.state.variables[c.source_variable_id].unit,
                    "target_unit": self.state.variables[c.target_variable_id].unit,
                    "si_base_exponents": list(self.state.variables[c.source_variable_id].dimension.exponents),
                    "transfer_mechanism_id": c.transfer_mechanism_id,
                    "temporal_policy": c.temporal_policy.value,
                    "delay_s": c.delay_s,
                    "evidence": c.evidence.value,
                    "provenance": c.provenance,
                }
                for c in self.contracts.values()
            ],
            "limitations": [
                "contracts do not prove causality or physiological validity",
                "no feedback equations are executed",
                "temporal policies are metadata; no scheduler or interpolation engine is implemented",
                "each mechanism requires sourced equations, parameters and independent validation",
            ],
        }


def build_reference_coupling_registry() -> PhysiologicalCouplingRegistry:
    registry = PhysiologicalCouplingRegistry()
    contracts = (
        CouplingContract("autonomic_heart_rate", "nervous", "cardiovascular",
            "heart_rate", "heart_rate", "autonomic_heart_rate_control", TemporalPolicy.HOLD_LAST),
        CouplingContract("neuroendocrine_cortisol", "endocrine", "nervous",
            "plasma_cortisol", "plasma_cortisol", "glucocorticoid_feedback_signalling", TemporalPolicy.LINEAR_INTERPOLATION),
        CouplingContract("brainstem_respiratory_drive", "nervous", "respiratory",
            "respiratory_rate", "respiratory_rate", "brainstem_respiratory_control", TemporalPolicy.EVENT_DRIVEN),
        CouplingContract("renal_sodium_volume", "renal_urinary", "cardiovascular",
            "plasma_sodium", "plasma_sodium", "renal_fluid_electrolyte_homeostasis", TemporalPolicy.HOLD_LAST),
        CouplingContract("renal_pressure_natriuresis", "cardiovascular", "renal_urinary",
            "mean_arterial_pressure", "mean_arterial_pressure", "pressure_natriuresis_feedback", TemporalPolicy.LINEAR_INTERPOLATION),
        CouplingContract("gut_liver_glucose", "hepatobiliary", "endocrine",
            "plasma_glucose", "plasma_glucose", "hepatic_glucose_endocrine_feedback", TemporalPolicy.HOLD_LAST),
        CouplingContract("muscle_lactate_transport", "musculoskeletal", "cardiovascular",
            "plasma_lactate", "plasma_lactate", "lactate_release_and_circulatory_transport", TemporalPolicy.HOLD_LAST),
        CouplingContract("thermoregulatory_core_temperature", "integumentary", "thermoregulatory",
            "core_temperature", "core_temperature", "cutaneous_heat_exchange_feedback", TemporalPolicy.LINEAR_INTERPOLATION),
    )
    for contract in contracts:
        registry.add_contract(contract)
    return registry
