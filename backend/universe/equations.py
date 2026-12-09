"""Provenance-aware metadata registry for equations and model contracts.

Equation metadata is descriptive. It never evaluates symbolic strings or
implies that a solver, parameter set or biological application is validated.
"""
from dataclasses import dataclass
from typing import Sequence

from .ontology import Domain, EvidenceClass
from .units import DEFAULT_UNITS, UnitRegistry


@dataclass(frozen=True)
class EquationSymbol:
    name: str
    unit: str
    meaning: str

    def __post_init__(self) -> None:
        if not self.name.strip() or not self.unit.strip() or not self.meaning.strip():
            raise ValueError("equation symbols require name, unit and meaning")


@dataclass(frozen=True)
class EquationSpec:
    equation_id: str
    name: str
    symbolic_form: str
    description: str
    domains: tuple[Domain, ...]
    state_variables: tuple[EquationSymbol, ...]
    parameters: tuple[EquationSymbol, ...]
    assumptions: tuple[str, ...]
    validity_domain: tuple[str, ...]
    compatible_solvers: tuple[str, ...]
    evidence: EvidenceClass = EvidenceClass.ONTOLOGY
    provenance: str | None = None

    def __post_init__(self) -> None:
        for field_name in ("equation_id", "name", "symbolic_form", "description"):
            if not getattr(self, field_name).strip():
                raise ValueError(f"{field_name} cannot be empty")
        if not self.domains:
            raise ValueError("equation must declare at least one domain")
        if not self.state_variables:
            raise ValueError("equation must declare at least one state variable")
        if not self.assumptions or any(not item.strip() for item in self.assumptions):
            raise ValueError("equation assumptions must be explicit and non-empty")
        if not self.validity_domain or any(not item.strip() for item in self.validity_domain):
            raise ValueError("equation validity domain must be explicit and non-empty")
        if not self.compatible_solvers or any(not item.strip() for item in self.compatible_solvers):
            raise ValueError("equation must declare compatible solver identifiers")
        symbols = self.state_variables + self.parameters
        names = [symbol.name for symbol in symbols]
        if len(set(names)) != len(names):
            raise ValueError("state and parameter symbol names must be unique")
        if self.evidence in {EvidenceClass.MEASURED, EvidenceClass.LITERATURE, EvidenceClass.CALIBRATED}:
            if not self.provenance or not self.provenance.strip():
                raise ValueError(f"{self.evidence.value} equations require provenance")


class EquationRegistry:
    def __init__(self, units: UnitRegistry = DEFAULT_UNITS) -> None:
        self.units = units
        self.equations: dict[str, EquationSpec] = {}

    def register(self, equation: EquationSpec) -> None:
        if equation.equation_id in self.equations:
            raise ValueError(f"Duplicate equation_id: {equation.equation_id}")
        for symbol in equation.state_variables + equation.parameters:
            self.units.definition(symbol.unit)
        self.equations[equation.equation_id] = equation

    def in_domain(self, domain: Domain) -> list[EquationSpec]:
        return [equation for equation in self.equations.values() if domain in equation.domains]

    def to_dict(self) -> dict[str, object]:
        return {
            "scope": "curated_equation_metadata_not_a_universal_equation_catalogue",
            "equation_count": len(self.equations),
            "domains": sorted({domain.value for eq in self.equations.values() for domain in eq.domains}),
            "equations": [
                {
                    "equation_id": eq.equation_id,
                    "name": eq.name,
                    "symbolic_form": eq.symbolic_form,
                    "description": eq.description,
                    "domains": [domain.value for domain in eq.domains],
                    "state_variables": [symbol.__dict__ for symbol in eq.state_variables],
                    "parameters": [symbol.__dict__ for symbol in eq.parameters],
                    "assumptions": list(eq.assumptions),
                    "validity_domain": list(eq.validity_domain),
                    "compatible_solvers": list(eq.compatible_solvers),
                    "evidence": eq.evidence.value,
                    "provenance": eq.provenance,
                } for eq in self.equations.values()
            ],
        }


def build_reference_equation_registry() -> EquationRegistry:
    registry = EquationRegistry()
    registry.register(EquationSpec(
        equation_id="first_order_decay",
        name="First-order decay benchmark",
        symbolic_form="dA/dt = -k A",
        description="Analytic benchmark ODE used to test the unit-aware RK4 solver; not a claim about a particular biological or chemical process.",
        domains=(Domain.MATHEMATICS, Domain.CHEMISTRY, Domain.COMPUTATIONAL_SCIENCE),
        state_variables=(EquationSymbol("A", "mol", "Amount-like state variable"),),
        parameters=(EquationSymbol("k", "s^-1", "First-order decay rate constant"),),
        assumptions=("single scalar state", "constant non-negative rate parameter", "continuous deterministic dynamics"),
        validity_domain=("illustrative first-order linear decay benchmark", "no stochastic or spatial effects"),
        compatible_solvers=("classical_runge_kutta_4", "analytic_exponential"),
        evidence=EvidenceClass.ONTOLOGY,
    ))
    return registry
