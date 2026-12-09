import json

import pytest

from backend.organism.systems import (
    EvidenceStatus, OrganismSystemRegistry, OrganSystem, build_reference_organism_registry,
)
from backend.universe.ontology import Domain


def test_whole_organism_atlas_covers_major_human_systems():
    registry = build_reference_organism_registry()
    payload = registry.to_dict()
    json.dumps(payload)
    ids = set(registry.systems)
    expected = {
        "nervous", "sensory", "endocrine", "cardiovascular", "respiratory",
        "hematologic", "immune_lymphatic", "digestive", "hepatobiliary",
        "renal_urinary", "reproductive", "musculoskeletal", "integumentary",
        "metabolic_adipose", "reproductive_developmental", "circadian_sleep",
        "thermoregulatory", "microbiome_symbiosis", "genetic_epigenetic",
        "mitochondrial_cellular", "behavioural_social",
    }
    assert expected <= ids
    assert payload["audit"]["system_count"] >= 20
    assert payload["audit"]["coupling_count"] >= 15


def test_brain_is_priority_but_all_other_systems_are_included():
    registry = build_reference_organism_registry()
    nervous = registry.systems["nervous"]
    assert nervous.category == "brain_priority"
    assert "cardiovascular" in registry.systems
    assert "reproductive" in registry.systems
    assert "immune_lymphatic" in registry.systems
    assert "renal_urinary" in registry.systems


def test_all_declared_system_couplings_resolve():
    registry = build_reference_organism_registry()
    registry.validate()
    coupling_ids = set(registry.couplings)
    for system in registry.systems.values():
        assert set(system.coupling_ids) <= coupling_ids
    for coupling in registry.couplings.values():
        assert coupling.source_system in registry.systems
        assert coupling.target_system in registry.systems


def test_future_trait_axes_are_explicitly_not_evolutionary_predictions():
    payload = build_reference_organism_registry().to_dict()
    assert payload["species_context"]["reference"] == "Homo sapiens"
    assert "not evolutionary predictions" in payload["species_context"]["warning"]
    assert "research_policy" in payload["species_context"]
    assert all(system["future_research_axes"] for system in payload["systems"])
    assert all(system["evidence_status"] == EvidenceStatus.ESTABLISHED_HUMAN_SYSTEM.value
               for system in payload["systems"])


def test_registry_rejects_duplicate_system_and_unresolved_coupling():
    registry = OrganismSystemRegistry()
    system = OrganSystem(
        "test", "Test system", "test", ("function",), ("component",),
        (Domain.BIOLOGY,), (), ("research axis",),
    )
    registry.add_system(system)
    with pytest.raises(ValueError, match="Duplicate"):
        registry.add_system(system)
    with pytest.raises(ValueError, match="endpoints"):
        from backend.organism.systems import SystemCoupling
        registry.add_coupling(SystemCoupling(
            "bad", "missing", "test", "mechanism", ("variable",), (Domain.BIOLOGY,)
        ))


def test_registry_requires_functions_components_and_future_axes():
    registry = OrganismSystemRegistry()
    with pytest.raises(ValueError, match="functions and representative components"):
        registry.add_system(OrganSystem(
            "empty", "Empty", "test", (), (), (Domain.BIOLOGY,), (), ("axis",)
        ))
