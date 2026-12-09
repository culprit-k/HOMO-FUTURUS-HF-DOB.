import pytest

from backend.organism.coupling import (
    CouplingContract, PhysiologicalCouplingRegistry, TemporalPolicy,
    build_reference_coupling_registry,
)
from backend.universe.ontology import EvidenceClass


def test_reference_coupling_registry_has_cross_system_interfaces():
    registry = build_reference_coupling_registry()
    payload = registry.to_dict()
    assert payload["audit"]["contract_count"] >= 8
    assert payload["audit"]["feedback_edges_may_exist"] is True
    assert any(item["coupling_id"] == "renal_pressure_natriuresis" for item in payload["contracts"])


def test_coupling_contract_rejects_unknown_systems_and_variables():
    registry = PhysiologicalCouplingRegistry()
    with pytest.raises(ValueError, match="unknown organ system"):
        registry.add_contract(CouplingContract(
            "bad_system", "unknown", "cardiovascular", "heart_rate", "heart_rate",
            "unknown_mechanism", TemporalPolicy.HOLD_LAST,
        ))
    with pytest.raises(ValueError, match="unknown physiological variable"):
        registry.add_contract(CouplingContract(
            "bad_variable", "nervous", "cardiovascular", "missing", "heart_rate",
            "unknown_mechanism", TemporalPolicy.HOLD_LAST,
        ))


def test_coupling_contract_checks_variable_ownership_and_dimensions():
    registry = PhysiologicalCouplingRegistry()
    with pytest.raises(ValueError, match="does not own"):
        registry.add_contract(CouplingContract(
            "wrong_owner", "endocrine", "cardiovascular", "heart_rate", "heart_rate",
            "bad_mapping", TemporalPolicy.HOLD_LAST,
        ))
    with pytest.raises(ValueError, match="dimensions are incompatible"):
        registry.add_contract(CouplingContract(
            "wrong_dimension", "nervous", "endocrine", "heart_rate", "plasma_glucose",
            "bad_mapping", TemporalPolicy.HOLD_LAST,
        ))


def test_coupling_contract_requires_valid_delay_and_mechanism():
    registry = PhysiologicalCouplingRegistry()
    with pytest.raises(ValueError, match="non-negative"):
        registry.add_contract(CouplingContract(
            "negative_delay", "nervous", "cardiovascular", "heart_rate", "heart_rate",
            "autonomic", TemporalPolicy.HOLD_LAST, delay_s=-1,
        ))
    with pytest.raises(ValueError, match="mechanism identifier"):
        registry.add_contract(CouplingContract(
            "empty_mechanism", "nervous", "cardiovascular", "heart_rate", "heart_rate",
            " ", TemporalPolicy.HOLD_LAST,
        ))


def test_literature_coupling_requires_provenance_and_duplicate_ids_are_rejected():
    registry = build_reference_coupling_registry()
    with pytest.raises(ValueError, match="require provenance"):
        registry.add_contract(CouplingContract(
            "literature_no_source", "nervous", "cardiovascular", "heart_rate", "heart_rate",
            "mechanism", TemporalPolicy.HOLD_LAST, evidence=EvidenceClass.LITERATURE,
        ))
    with pytest.raises(ValueError, match="Duplicate"):
        registry.add_contract(registry.contracts["autonomic_heart_rate"])
