import json

import pytest

from backend.universe.equations import (
    EquationRegistry, EquationSpec, EquationSymbol, build_reference_equation_registry,
)
from backend.universe.ontology import Domain, EvidenceClass


def test_reference_equation_registry_exports_machine_readable_metadata():
    registry = build_reference_equation_registry()
    payload = registry.to_dict()
    json.dumps(payload)
    assert payload["equation_count"] == 1
    assert payload["equations"][0]["equation_id"] == "first_order_decay"
    assert registry.in_domain(Domain.CHEMISTRY)


def test_equation_registry_rejects_duplicate_ids_and_unknown_units():
    registry = build_reference_equation_registry()
    existing = registry.equations["first_order_decay"]
    with pytest.raises(ValueError, match="Duplicate"):
        registry.register(existing)

    invalid = EquationSpec(
        equation_id="unknown_unit", name="Invalid", symbolic_form="dx/dt = 1",
        description="test", domains=(Domain.MATHEMATICS,),
        state_variables=(EquationSymbol("x", "parsec", "position"),),
        parameters=(), assumptions=("test",), validity_domain=("test",),
        compatible_solvers=("classical_runge_kutta_4",),
    )
    with pytest.raises(ValueError, match="Unknown unit"):
        registry.register(invalid)


def test_empirical_equation_requires_provenance():
    with pytest.raises(ValueError, match="require provenance"):
        EquationSpec(
            equation_id="empirical", name="Empirical", symbolic_form="x = f(t)",
            description="test", domains=(Domain.PHYSICS,),
            state_variables=(EquationSymbol("x", "m", "position"),),
            parameters=(), assumptions=("test",), validity_domain=("test",),
            compatible_solvers=("solver",), evidence=EvidenceClass.MEASURED,
        )


def test_equation_requires_assumptions_and_unique_symbols():
    with pytest.raises(ValueError, match="assumptions"):
        EquationSpec(
            equation_id="no_assumptions", name="Invalid", symbolic_form="x = x",
            description="test", domains=(Domain.MATHEMATICS,),
            state_variables=(EquationSymbol("x", "m", "position"),),
            parameters=(), assumptions=(), validity_domain=("test",),
            compatible_solvers=("solver",),
        )
    with pytest.raises(ValueError, match="unique"):
        EquationSpec(
            equation_id="duplicate_symbols", name="Invalid", symbolic_form="x = kx",
            description="test", domains=(Domain.MATHEMATICS,),
            state_variables=(EquationSymbol("x", "m", "position"),),
            parameters=(EquationSymbol("x", "s^-1", "rate"),),
            assumptions=("test",), validity_domain=("test",),
            compatible_solvers=("solver",),
        )
