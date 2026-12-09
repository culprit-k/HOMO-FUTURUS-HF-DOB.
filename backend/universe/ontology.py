"""Open-world, evidence-aware ontology for cross-scale physical and biological models.

This module defines a typed interface, not an exhaustive inventory of reality.
New entity kinds, domains, state variables and interaction mechanisms can be
registered without changing the core schema.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
import math
from typing import Mapping


class Scale(str, Enum):
    PLANCK = "planck"
    SUBATOMIC = "subatomic"
    ATOMIC = "atomic"
    MOLECULAR = "molecular"
    SUPRAMOLECULAR = "supramolecular"
    ORGANELLE = "organelle"
    CELLULAR = "cellular"
    TISSUE = "tissue"
    ORGAN = "organ"
    ORGANISM = "organism"
    POPULATION = "population"
    ECOSYSTEM = "ecosystem"
    PLANETARY = "planetary"
    STELLAR = "stellar"
    GALACTIC = "galactic"
    COSMIC = "cosmic"
    CROSS_SCALE = "cross_scale"


class Domain(str, Enum):
    MATHEMATICS = "mathematics"
    PHYSICS = "physics"
    CHEMISTRY = "chemistry"
    THERMODYNAMICS = "thermodynamics"
    BIOLOGY = "biology"
    GENETICS = "genetics"
    NEUROSCIENCE = "neuroscience"
    PHYSIOLOGY = "physiology"
    ECOLOGY = "ecology"
    GEOLOGY = "geology"
    ASTRONOMY = "astronomy"
    COMPUTATIONAL_SCIENCE = "computational_science"
    ARTIFICIAL_INTELLIGENCE = "artificial_intelligence"


class EvidenceClass(str, Enum):
    ONTOLOGY = "ontology"
    MEASURED = "measured"
    LITERATURE = "literature_derived"
    CALIBRATED = "calibrated"
    ASSUMED = "assumed"
    SIMULATED = "simulated"
    SPECULATIVE = "speculative"


# SI base-dimension order: length, mass, time, electric current,
# thermodynamic temperature, amount of substance, luminous intensity.
@dataclass(frozen=True)
class Dimension:
    exponents: tuple[float, float, float, float, float, float, float]

    def __post_init__(self) -> None:
        if len(self.exponents) != 7 or not all(math.isfinite(x) for x in self.exponents):
            raise ValueError("Dimension requires seven finite SI base exponents")

    def __mul__(self, other: "Dimension") -> "Dimension":
        return Dimension(tuple(a + b for a, b in zip(self.exponents, other.exponents)))

    def __truediv__(self, other: "Dimension") -> "Dimension":
        return Dimension(tuple(a - b for a, b in zip(self.exponents, other.exponents)))

    def __pow__(self, power: float) -> "Dimension":
        if not math.isfinite(power):
            raise ValueError("Dimension power must be finite")
        return Dimension(tuple(a * power for a in self.exponents))

    def compatible_with(self, other: "Dimension") -> bool:
        return all(math.isclose(a, b, rel_tol=0.0, abs_tol=1e-12)
                   for a, b in zip(self.exponents, other.exponents))


DIMENSIONLESS = Dimension((0, 0, 0, 0, 0, 0, 0))
LENGTH = Dimension((1, 0, 0, 0, 0, 0, 0))
MASS = Dimension((0, 1, 0, 0, 0, 0, 0))
TIME = Dimension((0, 0, 1, 0, 0, 0, 0))
CURRENT = Dimension((0, 0, 0, 1, 0, 0, 0))
TEMPERATURE = Dimension((0, 0, 0, 0, 1, 0, 0))
AMOUNT = Dimension((0, 0, 0, 0, 0, 1, 0))
LUMINOUS_INTENSITY = Dimension((0, 0, 0, 0, 0, 0, 1))
VELOCITY = LENGTH / TIME
ACCELERATION = LENGTH / (TIME ** 2)
FORCE = MASS * ACCELERATION
ENERGY = FORCE * LENGTH
POWER = ENERGY / TIME
PRESSURE = FORCE / (LENGTH ** 2)
CHARGE = CURRENT * TIME


@dataclass(frozen=True)
class Quantity:
    value: float
    unit: str
    dimension: Dimension
    uncertainty: float | None = None

    def __post_init__(self) -> None:
        if not math.isfinite(self.value):
            raise ValueError("Quantity value must be finite")
        if not self.unit.strip():
            raise ValueError("Quantity unit label cannot be empty")
        if self.uncertainty is not None and (
            not math.isfinite(self.uncertainty) or self.uncertainty < 0
        ):
            raise ValueError("Quantity uncertainty must be finite and non-negative")


@dataclass(frozen=True)
class Entity:
    entity_id: str
    label: str
    kind: str
    scale: Scale
    domains: tuple[Domain, ...]
    parent_id: str | None = None
    state: Mapping[str, Quantity] = field(default_factory=dict)
    evidence: EvidenceClass = EvidenceClass.ONTOLOGY
    provenance: str | None = None
    metadata: Mapping[str, str | float | int | bool] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for name, value in (("entity_id", self.entity_id), ("label", self.label), ("kind", self.kind)):
            if not value.strip():
                raise ValueError(f"{name} cannot be empty")
        if self.evidence in {EvidenceClass.MEASURED, EvidenceClass.LITERATURE, EvidenceClass.CALIBRATED}:
            if not self.provenance or not self.provenance.strip():
                raise ValueError(f"{self.evidence.value} entities require provenance")


@dataclass(frozen=True)
class Interaction:
    interaction_id: str
    source_id: str
    target_id: str
    mechanism: str
    domains: tuple[Domain, ...]
    scale: Scale = Scale.CROSS_SCALE
    timescale_s: Quantity | None = None
    conserved_quantities: tuple[str, ...] = ()
    governing_equation: str | None = None
    solver: str | None = None
    evidence: EvidenceClass = EvidenceClass.ONTOLOGY
    provenance: str | None = None

    def __post_init__(self) -> None:
        for name, value in (
            ("interaction_id", self.interaction_id),
            ("source_id", self.source_id),
            ("target_id", self.target_id),
            ("mechanism", self.mechanism),
        ):
            if not value.strip():
                raise ValueError(f"{name} cannot be empty")
        if self.timescale_s is not None and not self.timescale_s.dimension.compatible_with(TIME):
            raise ValueError("Interaction timescale must have time dimension")
        if self.evidence in {EvidenceClass.MEASURED, EvidenceClass.LITERATURE, EvidenceClass.CALIBRATED}:
            if not self.provenance or not self.provenance.strip():
                raise ValueError(f"{self.evidence.value} interactions require provenance")


class UniverseRegistry:
    """Validated, extensible registry; unknown kinds are intentionally allowed."""

    def __init__(self) -> None:
        self.entities: dict[str, Entity] = {}
        self.interactions: dict[str, Interaction] = {}

    def add_entity(self, entity: Entity) -> None:
        if entity.entity_id in self.entities:
            raise ValueError(f"Duplicate entity_id: {entity.entity_id}")
        if entity.parent_id is not None and entity.parent_id not in self.entities:
            raise ValueError(f"Unknown parent entity: {entity.parent_id}")
        self.entities[entity.entity_id] = entity

    def add_interaction(self, interaction: Interaction) -> None:
        if interaction.interaction_id in self.interactions:
            raise ValueError(f"Duplicate interaction_id: {interaction.interaction_id}")
        missing = {interaction.source_id, interaction.target_id} - self.entities.keys()
        if missing:
            raise ValueError(f"Unknown interaction endpoint(s): {sorted(missing)}")
        self.interactions[interaction.interaction_id] = interaction

    def entities_in_domain(self, domain: Domain) -> list[Entity]:
        return [item for item in self.entities.values() if domain in item.domains]

    def interactions_in_domain(self, domain: Domain) -> list[Interaction]:
        return [item for item in self.interactions.values() if domain in item.domains]

    def audit(self) -> dict[str, object]:
        return {
            "entity_count": len(self.entities),
            "interaction_count": len(self.interactions),
            "domains": sorted({d.value for e in self.entities.values() for d in e.domains}
                              | {d.value for i in self.interactions.values() for d in i.domains}),
            "scales": sorted({e.scale.value for e in self.entities.values()}
                             | {i.scale.value for i in self.interactions.values()}),
            "evidence_classes": sorted({e.evidence.value for e in self.entities.values()}
                                       | {i.evidence.value for i in self.interactions.values()}),
            "scope": "open_world_extensible_registry_not_an_exhaustive_catalogue",
        }

    def to_dict(self) -> dict[str, object]:
        def dimension_dict(value: Dimension) -> dict[str, object]:
            return {"si_base_exponents": list(value.exponents)}

        def quantity_dict(value: Quantity) -> dict[str, object]:
            return {
                "value": value.value,
                "unit": value.unit,
                "dimension": dimension_dict(value.dimension),
                "uncertainty": value.uncertainty,
            }

        return {
            "audit": self.audit(),
            "entities": [
                {
                    "entity_id": e.entity_id, "label": e.label, "kind": e.kind,
                    "scale": e.scale.value, "domains": [d.value for d in e.domains],
                    "parent_id": e.parent_id,
                    "state": {k: quantity_dict(v) for k, v in e.state.items()},
                    "evidence": e.evidence.value, "provenance": e.provenance,
                    "metadata": dict(e.metadata),
                } for e in self.entities.values()
            ],
            "interactions": [
                {
                    "interaction_id": i.interaction_id, "source_id": i.source_id,
                    "target_id": i.target_id, "mechanism": i.mechanism,
                    "domains": [d.value for d in i.domains], "scale": i.scale.value,
                    "timescale_s": quantity_dict(i.timescale_s) if i.timescale_s else None,
                    "conserved_quantities": list(i.conserved_quantities),
                    "governing_equation": i.governing_equation, "solver": i.solver,
                    "evidence": i.evidence.value, "provenance": i.provenance,
                } for i in self.interactions.values()
            ],
        }


def build_reference_registry() -> UniverseRegistry:
    """Build a small illustrative cross-scale seed, not a complete universe model."""
    r = UniverseRegistry()
    seed_entities = [
        Entity("ecosystem", "Ecosystem", "ecosystem", Scale.ECOSYSTEM,
               (Domain.ECOLOGY, Domain.BIOLOGY)),
        Entity("population", "Population", "population", Scale.POPULATION,
               (Domain.GENETICS, Domain.BIOLOGY, Domain.ECOLOGY), parent_id="ecosystem"),
        Entity("organism", "Human reference organism", "organism", Scale.ORGANISM,
               (Domain.BIOLOGY, Domain.GENETICS, Domain.PHYSIOLOGY), parent_id="population"),
        Entity("brain", "Brain", "organ", Scale.ORGAN,
               (Domain.BIOLOGY, Domain.NEUROSCIENCE, Domain.PHYSIOLOGY), parent_id="organism"),
        Entity("tissue", "Tissue", "biological_tissue", Scale.TISSUE,
               (Domain.BIOLOGY, Domain.PHYSIOLOGY), parent_id="brain"),
        Entity("cell", "Cell", "living_cell", Scale.CELLULAR,
               (Domain.BIOLOGY, Domain.GENETICS, Domain.CHEMISTRY), parent_id="tissue"),
        Entity("neuron", "Neuron", "excitable_cell", Scale.CELLULAR,
               (Domain.BIOLOGY, Domain.NEUROSCIENCE, Domain.PHYSICS), parent_id="cell"),
        Entity("organelle", "Organelle", "cellular_component", Scale.ORGANELLE,
               (Domain.BIOLOGY, Domain.CHEMISTRY), parent_id="cell"),
        Entity("molecule", "Molecule", "molecular_system", Scale.MOLECULAR,
               (Domain.CHEMISTRY, Domain.BIOLOGY), parent_id="organelle"),
        Entity("atom", "Atom", "atomic_system", Scale.ATOMIC,
               (Domain.PHYSICS, Domain.CHEMISTRY), parent_id="molecule"),
        Entity("electron", "Electron", "elementary_particle", Scale.SUBATOMIC,
               (Domain.PHYSICS, Domain.CHEMISTRY), parent_id="atom"),
        Entity("planet", "Planet", "planetary_body", Scale.PLANETARY,
               (Domain.PHYSICS, Domain.GEOLOGY, Domain.ASTRONOMY)),
        Entity("star", "Star", "stellar_body", Scale.STELLAR,
               (Domain.PHYSICS, Domain.ASTRONOMY)),
        Entity("black_hole", "Black hole", "compact_astrophysical_object", Scale.STELLAR,
               (Domain.PHYSICS, Domain.ASTRONOMY)),
        Entity("galaxy", "Galaxy", "galactic_system", Scale.GALACTIC,
               (Domain.PHYSICS, Domain.ASTRONOMY)),
        Entity("quantum_field", "Quantum field", "field", Scale.SUBATOMIC,
               (Domain.PHYSICS, Domain.MATHEMATICS)),
        Entity("quasiparticle", "Quasiparticle", "emergent_excitation", Scale.SUBATOMIC,
               (Domain.PHYSICS, Domain.CHEMISTRY)),
        Entity("dark_matter_candidate", "Dark-matter candidate", "hypothetical_entity", Scale.COSMIC,
               (Domain.PHYSICS, Domain.ASTRONOMY), evidence=EvidenceClass.SPECULATIVE),
        Entity("cosmic_region", "Cosmic region / spacetime domain", "spacetime_region",
               Scale.COSMIC, (Domain.PHYSICS, Domain.ASTRONOMY, Domain.MATHEMATICS)),
        Entity("algorithm", "Mathematical algorithm", "computational_method", Scale.CROSS_SCALE,
               (Domain.MATHEMATICS, Domain.COMPUTATIONAL_SCIENCE)),
        Entity("ai_model", "Artificial-intelligence model", "computational_model", Scale.CROSS_SCALE,
               (Domain.MATHEMATICS, Domain.COMPUTATIONAL_SCIENCE, Domain.ARTIFICIAL_INTELLIGENCE)),
    ]
    for entity in seed_entities:
        r.add_entity(entity)

    seed_interactions = [
        Interaction("electromagnetic_binding", "electron", "atom",
                    "electromagnetic interaction", (Domain.PHYSICS, Domain.CHEMISTRY),
                    conserved_quantities=("electric charge", "energy", "angular momentum")),
        Interaction("chemical_reaction", "molecule", "molecule",
                    "chemical transformation", (Domain.CHEMISTRY, Domain.THERMODYNAMICS),
                    conserved_quantities=("atoms by element", "electric charge", "energy")),
        Interaction("membrane_transport", "organelle", "cell",
                    "selective membrane transport", (Domain.BIOLOGY, Domain.CHEMISTRY, Domain.PHYSICS),
                    conserved_quantities=("mass", "electric charge")),
        Interaction("neural_signalling", "neuron", "neuron",
                    "electrochemical synaptic signalling", (Domain.NEUROSCIENCE, Domain.BIOLOGY, Domain.PHYSICS),
                    conserved_quantities=("electric charge",)),
        Interaction("organism_heat_exchange", "organism", "ecosystem",
                    "heat and mass exchange", (Domain.THERMODYNAMICS, Domain.PHYSIOLOGY, Domain.PHYSICS),
                    conserved_quantities=("energy", "mass")),
        Interaction("inheritance", "organism", "population",
                    "genetic transmission", (Domain.GENETICS, Domain.BIOLOGY),
                    conserved_quantities=("allele-copy accounting",)),
        Interaction("gravity", "star", "planet",
                    "gravitational interaction", (Domain.PHYSICS, Domain.ASTRONOMY),
                    conserved_quantities=("energy", "linear momentum", "angular momentum")),
        Interaction("numerical_integration", "algorithm", "neuron",
                    "numerical solution of dynamical equations",
                    (Domain.MATHEMATICS, Domain.COMPUTATIONAL_SCIENCE, Domain.PHYSICS)),
        Interaction("model_inference", "ai_model", "organism",
                    "data-driven parameter or state inference",
                    (Domain.ARTIFICIAL_INTELLIGENCE, Domain.MATHEMATICS, Domain.BIOLOGY)),
    ]
    for interaction in seed_interactions:
        r.add_interaction(interaction)
    return r
