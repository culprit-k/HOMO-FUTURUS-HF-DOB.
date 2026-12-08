import pytest
from backend.core.provenance import VariableMetadata


def test_literature_parameter_requires_source():
    item=VariableMetadata("g_na","Sodium conductance","mS/cm^2","cell","literature_parameter")
    with pytest.raises(ValueError):
        item.validate()


def test_assumption_can_be_recorded_without_source():
    VariableMetadata("g_na","Sodium conductance","mS/cm^2","cell","assumed").validate()
