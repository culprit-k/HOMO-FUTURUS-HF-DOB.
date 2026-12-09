import pytest

from backend.universe.ontology import (
    ACCELERATION, DIMENSIONLESS, ENERGY, LENGTH, MASS, TIME, Domain,
    Dimension, Entity, EvidenceClass, Interaction, Quantity, Scale,
    UniverseRegistry, build_reference_registry,
)


def test_si_dimension_algebra():
    assert (LENGTH / TIME).compatible_with(Dimension((1, 0, -1, 0, 0, 0, 0)))
    assert (MASS * ACCELERATION * LENGTH).compatible_with(ENERGY)
    assert (TIME ** 0).compatible_with(DIMENSIONLESS)


def test_dimension_rejects_wrong_vector_length():
    with pytest.raises(ValueError):
        Dimension((1, 2, 3))


def test_quantity_requires_finite_value_and_nonnegative_uncertainty():
    with pytest.raises(ValueError):
        Quantity(float("nan"), "m", LENGTH)
    with pytest.raises(ValueError):
        Quantity(1, "m", LENGTH, uncertainty=-0.1)


def test_empirical_entity_requires_provenance():
    with pytest.raises(ValueError):
        Entity("x", "X", "test", Scale.ATOMIC, (Domain.PHYSICS,),
               evidence=EvidenceClass.MEASURED)


def test_registry_checks_parent_and_duplicate_ids():
    registry = UniverseRegistry()
    with pytest.raises(ValueError):
        registry.add_entity(Entity("child", "Child", "kind", Scale.ATOMIC,
                                   (Domain.PHYSICS,), parent_id="missing"))
    item = Entity("root", "Root", "kind", Scale.ATOMIC, (Domain.PHYSICS,))
    registry.add_entity(item)
    with pytest.raises(ValueError):
        registry.add_entity(item)


def test_interaction_requires_registered_endpoints_and_time_dimension():
    registry = UniverseRegistry()
    registry.add_entity(Entity("a", "A", "kind", Scale.ATOMIC, (Domain.PHYSICS,)))
    with pytest.raises(ValueError):
        registry.add_interaction(Interaction("bad", "a", "missing", "test", (Domain.PHYSICS,)))
    with pytest.raises(ValueError):
        Interaction("bad-time", "a", "a", "test", (Domain.PHYSICS,),
                    timescale_s=Quantity(2, "m", LENGTH))


def test_reference_registry_spans_micro_to_cosmic_scales_and_domains():
    registry = build_reference_registry()
    audit = registry.audit()
    assert audit["entity_count"] >= 14
    assert "subatomic" in audit["scales"]
    assert "cosmic" in audit["scales"]
    assert registry.entities_in_domain(Domain.NEUROSCIENCE)
    assert registry.entities_in_domain(Domain.GENETICS)
    assert registry.entities_in_domain(Domain.ASTRONOMY)
    assert registry.interactions_in_domain(Domain.THERMODYNAMICS)
    assert registry.entities["neuron"].parent_id == "cell"
    assert registry.entities["organism"].parent_id == "population"


def test_registry_is_open_world_for_new_entity_kinds():
    registry = build_reference_registry()
    registry.add_entity(Entity("dark-sector-field", "Hypothetical dark-sector field",
                               "user_defined_field", Scale.COSMIC,
                               (Domain.PHYSICS,), evidence=EvidenceClass.SPECULATIVE))
    assert registry.entities["dark-sector-field"].kind == "user_defined_field"
