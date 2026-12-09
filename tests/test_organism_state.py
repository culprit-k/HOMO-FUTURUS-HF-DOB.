import pytest

from backend.organism.state import (
    CONCENTRATION, FREQUENCY, PhysiologicalObservation, PhysiologicalStateFrame,
    build_reference_state_registry,
)
from backend.universe.ontology import EvidenceClass, MASS, Quantity


def test_reference_state_registry_has_cross_system_variables_and_units():
    registry = build_reference_state_registry()
    payload = registry.to_dict()
    assert payload["variable_count"] >= 18
    assert registry.variables["heart_rate"].unit == "bpm"
    assert registry.variables["plasma_glucose"].dimension.compatible_with(CONCENTRATION)
    assert registry.variables["neural_spike_rate"].dimension.compatible_with(FREQUENCY)
    assert "no universal normal ranges are encoded" in payload["limitations"]


def test_state_frame_validates_and_normalises_heart_rate_to_si():
    registry = build_reference_state_registry()
    frame = PhysiologicalStateFrame(
        organism_id="synthetic-subject-001",
        species="Homo sapiens",
        life_stage="adult",
        time_s=10.0,
        observations=(PhysiologicalObservation(
            variable_id="heart_rate",
            value=Quantity(72.0, "bpm", FREQUENCY, 1.0),
            evidence=EvidenceClass.MEASURED,
            measurement_method="synthetic_fixture",
            time_s=9.0,
            provenance="synthetic test fixture",
        ),),
        sex_context="not specified",
        environment_context={"setting": "synthetic"},
    )
    result = registry.validate_frame(frame)
    assert result["valid"] is True
    assert result["observations"][0]["value_si"] == pytest.approx(1.2)
    assert result["observations"][0]["uncertainty_si"] == pytest.approx(1.0 / 60.0)


def test_state_frame_rejects_wrong_dimensions_and_unknown_variables():
    registry = build_reference_state_registry()
    wrong_dimension = PhysiologicalStateFrame(
        "subject", "Homo sapiens", "adult", 1.0,
        (PhysiologicalObservation(
            "heart_rate", Quantity(1.0, "kg", MASS), EvidenceClass.SIMULATED,
            "test_solver", 1.0,
        ),),
    )
    with pytest.raises(ValueError, match="Dimension mismatch"):
        registry.validate_frame(wrong_dimension)

    unknown = PhysiologicalStateFrame(
        "subject", "Homo sapiens", "adult", 1.0,
        (PhysiologicalObservation(
            "unknown_variable", Quantity(1.0, "1", MASS * 0 + MASS),
            EvidenceClass.SIMULATED, "test_solver", 1.0,
        ),),
    )
    with pytest.raises(ValueError, match="Unknown physiological variable"):
        registry.validate_frame(unknown)


def test_state_frame_requires_provenance_and_valid_time():
    registry = build_reference_state_registry()
    missing_source = PhysiologicalStateFrame(
        "subject", "Homo sapiens", "adult", 1.0,
        (PhysiologicalObservation(
            "heart_rate", Quantity(60.0, "bpm", FREQUENCY),
            EvidenceClass.MEASURED, "monitor", 1.0,
        ),),
    )
    with pytest.raises(ValueError, match="require provenance"):
        registry.validate_frame(missing_source)

    future_observation = PhysiologicalStateFrame(
        "subject", "Homo sapiens", "adult", 1.0,
        (PhysiologicalObservation(
            "heart_rate", Quantity(60.0, "bpm", FREQUENCY),
            EvidenceClass.SIMULATED, "solver", 2.0,
        ),),
    )
    with pytest.raises(ValueError, match="not later than its frame"):
        registry.validate_frame(future_observation)


def test_state_frame_rejects_duplicate_observations_and_unknown_units():
    registry = build_reference_state_registry()
    observation = PhysiologicalObservation(
        "heart_rate", Quantity(60.0, "bpm", FREQUENCY),
        EvidenceClass.SIMULATED, "solver", 1.0,
    )
    duplicate = PhysiologicalStateFrame(
        "subject", "Homo sapiens", "adult", 1.0, (observation, observation)
    )
    with pytest.raises(ValueError, match="Duplicate observation"):
        registry.validate_frame(duplicate)

    bad_unit = PhysiologicalStateFrame(
        "subject", "Homo sapiens", "adult", 1.0,
        (PhysiologicalObservation(
            "heart_rate", Quantity(60.0, "unknown", FREQUENCY),
            EvidenceClass.SIMULATED, "solver", 1.0,
        ),),
    )
    with pytest.raises(ValueError, match="Unknown unit"):
        registry.validate_frame(bad_unit)
