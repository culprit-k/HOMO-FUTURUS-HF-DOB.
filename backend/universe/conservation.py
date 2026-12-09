"""Generic conservation residuals for explicitly declared system boundaries."""
from dataclasses import dataclass
import math

from .ontology import Quantity
from .units import UnitRegistry, DEFAULT_UNITS


@dataclass(frozen=True)
class BalanceResult:
    initial_si: float
    final_si: float
    net_external_change_si: float
    residual_si: float
    tolerance_si: float
    relative_residual: float
    passed: bool
    unit_dimension: tuple[float, ...]


def evaluate_conservation_balance(
    initial: Quantity,
    final: Quantity,
    net_external_change: Quantity,
    *,
    absolute_tolerance_si: float = 1e-9,
    relative_tolerance: float = 1e-8,
    units: UnitRegistry = DEFAULT_UNITS,
) -> BalanceResult:
    """Check final - initial - net external change = 0.

    External change is signed: inputs are positive, outputs negative. This is
    a numerical accounting check, not proof that the selected control volume or
    physical model is complete.
    """
    if not math.isfinite(absolute_tolerance_si) or absolute_tolerance_si < 0:
        raise ValueError("absolute tolerance must be finite and non-negative")
    if not math.isfinite(relative_tolerance) or relative_tolerance < 0:
        raise ValueError("relative tolerance must be finite and non-negative")
    quantities = (initial, final, net_external_change)
    si = tuple(units.to_si(q) for q in quantities)
    dimension = si[0].dimension
    if any(not dimension.compatible_with(q.dimension) for q in si[1:]):
        raise ValueError("Initial, final and external-change quantities must share dimensions")
    residual = si[1].value - si[0].value - si[2].value
    reference = max(abs(si[0].value), abs(si[1].value), abs(si[2].value), 1e-30)
    tolerance = absolute_tolerance_si + relative_tolerance * reference
    return BalanceResult(
        initial_si=si[0].value,
        final_si=si[1].value,
        net_external_change_si=si[2].value,
        residual_si=residual,
        tolerance_si=tolerance,
        relative_residual=abs(residual) / reference,
        passed=abs(residual) <= tolerance,
        unit_dimension=dimension.exponents,
    )
