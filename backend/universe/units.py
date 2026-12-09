"""Explicit, auditable unit conversion to SI base units.

Only units registered here are accepted. Affine temperature units are deliberately
excluded until a separate offset-aware quantity representation is implemented.
"""
from dataclasses import dataclass
import math

from .ontology import (
    AMOUNT, CHARGE, CURRENT, DIMENSIONLESS, ENERGY, LENGTH, MASS, POWER,
    PRESSURE, TEMPERATURE, TIME, VELOCITY, ACCELERATION, Dimension, Quantity,
)


@dataclass(frozen=True)
class UnitDefinition:
    symbol: str
    dimension: Dimension
    scale_to_si: float

    def __post_init__(self) -> None:
        if not self.symbol.strip():
            raise ValueError("unit symbol cannot be empty")
        if not math.isfinite(self.scale_to_si) or self.scale_to_si <= 0:
            raise ValueError("unit scale_to_si must be finite and positive")


class UnitRegistry:
    """Small explicit unit registry; unknown symbols are rejected, never guessed."""

    def __init__(self, definitions: tuple[UnitDefinition, ...] | None = None) -> None:
        base = definitions or self._si_definitions()
        self._units: dict[str, UnitDefinition] = {}
        for definition in base:
            self.register(definition)

    @staticmethod
    def _si_definitions() -> tuple[UnitDefinition, ...]:
        area = LENGTH ** 2
        volume = LENGTH ** 3
        frequency = DIMENSIONLESS / TIME
        return (
            UnitDefinition("1", DIMENSIONLESS, 1.0),
            UnitDefinition("m", LENGTH, 1.0),
            UnitDefinition("cm", LENGTH, 1e-2),
            UnitDefinition("mm", LENGTH, 1e-3),
            UnitDefinition("km", LENGTH, 1e3),
            UnitDefinition("m2", area, 1.0),
            UnitDefinition("m3", volume, 1.0),
            UnitDefinition("L", volume, 1e-3),
            UnitDefinition("mL", volume, 1e-6),
            UnitDefinition("kg", MASS, 1.0),
            UnitDefinition("g", MASS, 1e-3),
            UnitDefinition("s", TIME, 1.0),
            UnitDefinition("ms", TIME, 1e-3),
            UnitDefinition("min", TIME, 60.0),
            UnitDefinition("h", TIME, 3600.0),
            UnitDefinition("A", CURRENT, 1.0),
            UnitDefinition("K", TEMPERATURE, 1.0),
            UnitDefinition("mol", AMOUNT, 1.0),
            UnitDefinition("cd", Dimension((0, 0, 0, 0, 0, 0, 1)), 1.0),
            UnitDefinition("m/s", VELOCITY, 1.0),
            UnitDefinition("m/s2", ACCELERATION, 1.0),
            UnitDefinition("Hz", frequency, 1.0),
            UnitDefinition("N", Dimension((1, 1, -2, 0, 0, 0, 0)), 1.0),
            UnitDefinition("J", ENERGY, 1.0),
            UnitDefinition("kJ", ENERGY, 1e3),
            UnitDefinition("W", POWER, 1.0),
            UnitDefinition("kW", POWER, 1e3),
            UnitDefinition("Pa", PRESSURE, 1.0),
            UnitDefinition("kPa", PRESSURE, 1e3),
            UnitDefinition("C", CHARGE, 1.0),
            UnitDefinition("kg/s", MASS / TIME, 1.0),
            UnitDefinition("mol/s", AMOUNT / TIME, 1.0),
            UnitDefinition("K/s", TEMPERATURE / TIME, 1.0),
            UnitDefinition("A/s", CURRENT / TIME, 1.0),
            UnitDefinition("cd/s", Dimension((0, 0, 0, 0, 0, 0, 1)) / TIME, 1.0),
            UnitDefinition("s^-1", DIMENSIONLESS / TIME, 1.0),
            UnitDefinition("J/s", POWER, 1.0),
            UnitDefinition("mV", ENERGY / CHARGE, 1e-3),
            UnitDefinition("V", ENERGY / CHARGE, 1.0),
            UnitDefinition("mmHg", PRESSURE, 133.322387415),
            UnitDefinition("bpm", frequency, 1.0 / 60.0),
            UnitDefinition("breaths/min", frequency, 1.0 / 60.0),
            UnitDefinition("L/min", volume / TIME, 1e-3 / 60.0),
            UnitDefinition("mL/s", volume / TIME, 1e-6),
            UnitDefinition("mL/min", volume / TIME, 1e-6 / 60.0),
            UnitDefinition("mol/m3", AMOUNT / volume, 1.0),
            UnitDefinition("mol/L", AMOUNT / volume, 1e3),
            UnitDefinition("mmol/L", AMOUNT / volume, 1.0),
            UnitDefinition("mmol/m3", AMOUNT / volume, 1e-3),
        )

    def register(self, definition: UnitDefinition) -> None:
        if definition.symbol in self._units:
            raise ValueError(f"Duplicate unit symbol: {definition.symbol}")
        self._units[definition.symbol] = definition

    def definition(self, symbol: str) -> UnitDefinition:
        try:
            return self._units[symbol]
        except KeyError as exc:
            raise ValueError(f"Unknown unit symbol: {symbol}") from exc

    def convert_value(self, value: float, source: str, target: str) -> float:
        if not math.isfinite(value):
            raise ValueError("value must be finite")
        src = self.definition(source)
        dst = self.definition(target)
        if not src.dimension.compatible_with(dst.dimension):
            raise ValueError(f"Incompatible dimensions: {source} and {target}")
        converted = value * src.scale_to_si / dst.scale_to_si
        if not math.isfinite(converted):
            raise ArithmeticError("unit conversion overflowed")
        return converted

    def convert(self, quantity: Quantity, target: str) -> Quantity:
        src = self.definition(quantity.unit)
        if not src.dimension.compatible_with(quantity.dimension):
            raise ValueError("Quantity dimension does not match its registered source unit")
        dst = self.definition(target)
        value = self.convert_value(quantity.value, quantity.unit, target)
        uncertainty = None
        if quantity.uncertainty is not None:
            uncertainty = self.convert_value(quantity.uncertainty, quantity.unit, target)
        return Quantity(value, target, dst.dimension, uncertainty)

    def to_si(self, quantity: Quantity) -> Quantity:
        src = self.definition(quantity.unit)
        if not src.dimension.compatible_with(quantity.dimension):
            raise ValueError("Quantity dimension does not match its registered source unit")
        return Quantity(
            quantity.value * src.scale_to_si,
            f"SI[{quantity.unit}]",
            src.dimension,
            None if quantity.uncertainty is None else quantity.uncertainty * src.scale_to_si,
        )


DEFAULT_UNITS = UnitRegistry()
