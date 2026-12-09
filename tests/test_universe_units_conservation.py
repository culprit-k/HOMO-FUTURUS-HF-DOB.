import pytest

from backend.universe.ontology import ENERGY, LENGTH, Quantity
from backend.universe.units import DEFAULT_UNITS, UnitDefinition, UnitRegistry
from backend.universe.conservation import evaluate_conservation_balance


def test_explicit_unit_conversion_and_uncertainty():
    q = Quantity(120, "cm", LENGTH, uncertainty=1)
    converted = DEFAULT_UNITS.convert(q, "m")
    assert converted.value == pytest.approx(1.2)
    assert converted.uncertainty == pytest.approx(0.01)
    assert converted.dimension.compatible_with(LENGTH)


def test_unknown_or_incompatible_units_are_rejected():
    with pytest.raises(ValueError, match="Unknown unit"):
        DEFAULT_UNITS.convert_value(1, "furlong", "m")
    with pytest.raises(ValueError, match="Incompatible"):
        DEFAULT_UNITS.convert_value(1, "kg", "m")


def test_quantity_must_match_registered_unit_dimension():
    with pytest.raises(ValueError, match="does not match"):
        DEFAULT_UNITS.to_si(Quantity(1, "m", ENERGY))


def test_unit_registry_rejects_duplicate_and_nonpositive_units():
    registry = UnitRegistry((UnitDefinition("custom", LENGTH, 2.0),))
    with pytest.raises(ValueError, match="Duplicate"):
        registry.register(UnitDefinition("custom", LENGTH, 3.0))
    with pytest.raises(ValueError):
        UnitDefinition("bad", LENGTH, 0)


def test_conservation_balance_accepts_mixed_units_and_detects_residual():
    result = evaluate_conservation_balance(
        Quantity(1, "kg", LENGTH ** 0 * ENERGY / ENERGY * LENGTH ** 0) if False else Quantity(1, "kg", DEFAULT_UNITS.definition("kg").dimension),
        Quantity(1200, "g", DEFAULT_UNITS.definition("g").dimension),
        Quantity(0.2, "kg", DEFAULT_UNITS.definition("kg").dimension),
    )
    assert result.passed
    assert result.residual_si == pytest.approx(0)


def test_conservation_balance_rejects_mismatched_dimensions():
    with pytest.raises(ValueError, match="share dimensions"):
        evaluate_conservation_balance(
            Quantity(1, "kg", DEFAULT_UNITS.definition("kg").dimension),
            Quantity(1, "m", LENGTH),
            Quantity(0, "kg", DEFAULT_UNITS.definition("kg").dimension),
        )
