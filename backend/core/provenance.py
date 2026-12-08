"""Provenance metadata primitive for variables and parameters."""
from dataclasses import dataclass
from typing import Literal

EvidenceClass = Literal["measured","literature_parameter","calibrated","assumed","simulated","speculative"]


@dataclass(frozen=True)
class VariableMetadata:
    name: str
    description: str
    unit: str
    biological_scale: str
    evidence_class: EvidenceClass
    source: str | None = None

    def validate(self) -> None:
        if not self.name.strip() or not self.description.strip() or not self.unit.strip():
            raise ValueError("name, description and unit are required")
        if self.evidence_class in ("measured","literature_parameter","calibrated") and not self.source:
            raise ValueError("evidence-backed values require a source or provenance record")
