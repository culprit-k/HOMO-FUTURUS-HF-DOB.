"""Whole-organism system atlas for reference and hypothetical future-human research.

This is an architectural catalogue, not a complete anatomical atlas or a
physiological simulator. Future-trait axes are research questions, not
predictions or assertions that those traits will evolve.
"""
from dataclasses import dataclass
from enum import Enum

from backend.universe.ontology import Domain


class EvidenceStatus(str, Enum):
    ESTABLISHED_HUMAN_SYSTEM = "established_human_system"
    COMPARATIVE_RESEARCH_AXIS = "comparative_research_axis"
    HYPOTHETICAL_FUTURE_AXIS = "hypothetical_future_axis"


@dataclass(frozen=True)
class OrganSystem:
    system_id: str
    name: str
    category: str
    core_functions: tuple[str, ...]
    representative_components: tuple[str, ...]
    domains: tuple[Domain, ...]
    coupling_ids: tuple[str, ...]
    future_research_axes: tuple[str, ...]
    evidence_status: EvidenceStatus = EvidenceStatus.ESTABLISHED_HUMAN_SYSTEM


@dataclass(frozen=True)
class SystemCoupling:
    coupling_id: str
    source_system: str
    target_system: str
    mechanism: str
    key_variables: tuple[str, ...]
    domains: tuple[Domain, ...]


class OrganismSystemRegistry:
    def __init__(self) -> None:
        self.systems: dict[str, OrganSystem] = {}
        self.couplings: dict[str, SystemCoupling] = {}

    def add_system(self, system: OrganSystem) -> None:
        if not system.system_id.strip() or not system.name.strip():
            raise ValueError("system ID and name are required")
        if system.system_id in self.systems:
            raise ValueError(f"Duplicate system ID: {system.system_id}")
        if not system.core_functions or not system.representative_components:
            raise ValueError("each system requires functions and representative components")
        if not system.future_research_axes:
            raise ValueError("each system requires explicit future research axes")
        self.systems[system.system_id] = system

    def add_coupling(self, coupling: SystemCoupling) -> None:
        if coupling.coupling_id in self.couplings:
            raise ValueError(f"Duplicate coupling ID: {coupling.coupling_id}")
        if coupling.source_system not in self.systems or coupling.target_system not in self.systems:
            raise ValueError("coupling endpoints must refer to registered systems")
        if coupling.source_system == coupling.target_system:
            raise ValueError("cross-system coupling must connect distinct systems")
        if not coupling.mechanism.strip() or not coupling.key_variables:
            raise ValueError("coupling mechanism and key variables are required")
        self.couplings[coupling.coupling_id] = coupling

    def validate(self) -> None:
        for system in self.systems.values():
            missing = set(system.coupling_ids) - self.couplings.keys()
            if missing:
                raise ValueError(f"Unknown coupling IDs for {system.system_id}: {sorted(missing)}")

    def audit(self) -> dict[str, object]:
        self.validate()
        return {
            "system_count": len(self.systems),
            "coupling_count": len(self.couplings),
            "system_ids": sorted(self.systems),
            "evidence_statuses": sorted({s.evidence_status.value for s in self.systems.values()}),
            "scope": "human_reference_system_atlas_with_comparative_and_hypothetical_future_research_axes",
            "not_a_complete_anatomical_atlas_or_validated_whole_body_model": True,
        }

    def to_dict(self) -> dict[str, object]:
        return {
            "audit": self.audit(),
            "species_context": {
                "reference": "Homo sapiens",
                "comparative_context": "other extant and extinct organisms where justified by data",
                "future_context": "conditional hypothetical descendant or engineered scenarios",
                "warning": "Future traits are hypotheses or design scenarios, not evolutionary predictions.",
                "research_policy": "separate observed human variation, comparative evidence, engineered proposals and speculative scenarios; do not infer inevitability or fitness from a hypothetical trait",
            },
            "systems": [
                {
                    "system_id": s.system_id,
                    "name": s.name,
                    "category": s.category,
                    "core_functions": list(s.core_functions),
                    "representative_components": list(s.representative_components),
                    "domains": [d.value for d in s.domains],
                    "coupling_ids": list(s.coupling_ids),
                    "future_research_axes": list(s.future_research_axes),
                    "evidence_status": s.evidence_status.value,
                }
                for s in self.systems.values()
            ],
            "couplings": [
                {
                    "coupling_id": c.coupling_id,
                    "source_system": c.source_system,
                    "target_system": c.target_system,
                    "mechanism": c.mechanism,
                    "key_variables": list(c.key_variables),
                    "domains": [d.value for d in c.domains],
                }
                for c in self.couplings.values()
            ],
        }


def build_reference_organism_registry() -> OrganismSystemRegistry:
    r = OrganismSystemRegistry()
    systems = [
        OrganSystem("nervous", "Nervous and cognitive system", "brain_priority",
            ("sensory integration", "motor control", "autonomic regulation", "learning and cognition"),
            ("brain", "spinal cord", "peripheral nerves", "autonomic ganglia"),
            (Domain.NEUROSCIENCE, Domain.PHYSIOLOGY, Domain.BIOLOGY),
            ("neuro_endocrine", "neuro_immune", "neuro_cardiac", "neuro_respiratory", "neuro_musculoskeletal", "neuro_digestive", "neuro_reproductive", "neuro_sensory"),
            ("cell-type diversity", "network connectivity and plasticity", "sensory processing", "sleep and circadian regulation", "cognitive resilience", "brain-computer interfaces")),
        OrganSystem("sensory", "Special sensory and somatic perception system", "sensory",
            ("vision", "hearing", "balance", "smell", "taste", "touch", "proprioception", "nociception"),
            ("retina", "cochlea", "vestibular apparatus", "olfactory epithelium", "taste buds", "cutaneous receptors"),
            (Domain.NEUROSCIENCE, Domain.BIOLOGY, Domain.PHYSIOLOGY),
            ("neuro_sensory",),
            ("spectral sensitivity", "hearing range", "multisensory integration", "interoception", "sensory prostheses")),
        OrganSystem("endocrine", "Endocrine and neuroendocrine system", "regulatory",
            ("hormonal signalling", "growth", "reproduction", "stress response", "metabolic regulation"),
            ("hypothalamus", "pituitary", "thyroid", "parathyroids", "adrenals", "pancreatic islets", "gonads"),
            (Domain.BIOLOGY, Domain.PHYSIOLOGY, Domain.CHEMISTRY),
            ("neuro_endocrine",),
            ("hormone sensitivity", "feedback dynamics", "stress adaptation", "metabolic regulation", "reproductive timing")),
        OrganSystem("cardiovascular", "Cardiovascular system", "transport",
            ("perfusion", "oxygen and nutrient delivery", "heat distribution", "circulatory transport"),
            ("heart", "arteries", "veins", "capillaries", "microcirculation"),
            (Domain.PHYSIOLOGY, Domain.BIOLOGY, Domain.PHYSICS),
            ("neuro_cardiac",),
            ("cardiac reserve", "vascular remodelling", "microcirculatory adaptation", "orthostatic tolerance", "bioengineered tissue")),
        OrganSystem("respiratory", "Respiratory system", "exchange",
            ("ventilation", "gas exchange", "acid-base contribution", "airway defence"),
            ("airways", "lungs", "alveoli", "respiratory muscles", "pulmonary vasculature"),
            (Domain.PHYSIOLOGY, Domain.BIOLOGY, Domain.PHYSICS),
            ("neuro_respiratory",),
            ("hypoxia tolerance", "altitude adaptation", "airway defence", "respiratory mechanics", "gas-exchange efficiency")),
        OrganSystem("hematologic", "Hematologic and blood system", "transport_defence",
            ("oxygen transport", "coagulation", "immune-cell circulation", "haemostasis"),
            ("erythrocytes", "leukocytes", "platelets", "plasma", "bone marrow"),
            (Domain.BIOLOGY, Domain.PHYSIOLOGY, Domain.CHEMISTRY),
            ("immune_lymphatic",),
            ("haemoglobin variation", "coagulation balance", "oxygen carriage", "marrow resilience")),
        OrganSystem("immune_lymphatic", "Immune and lymphatic system", "defence",
            ("pathogen recognition", "immune tolerance", "inflammation", "fluid return", "immune memory"),
            ("innate immune cells", "B cells", "T cells", "lymph nodes", "spleen", "thymus", "lymphatic vessels"),
            (Domain.BIOLOGY, Domain.GENETICS, Domain.PHYSIOLOGY),
            ("neuro_immune", "immune_microbiome"),
            ("pathogen resistance", "autoimmunity risk", "immune ageing", "tissue repair", "microbiome interactions")),
        OrganSystem("digestive", "Digestive system", "nutrient_acquisition",
            ("ingestion", "digestion", "absorption", "gut barrier", "motility"),
            ("oral cavity", "oesophagus", "stomach", "small intestine", "colon"),
            (Domain.BIOLOGY, Domain.PHYSIOLOGY, Domain.CHEMISTRY),
            ("neuro_digestive", "digestive_hepatic", "immune_microbiome"),
            ("dietary flexibility", "nutrient absorption", "gut barrier", "host-microbe co-metabolism")),
        OrganSystem("hepatobiliary", "Hepatobiliary system", "metabolic_processing",
            ("biotransformation", "bile production", "nutrient processing", "plasma protein synthesis"),
            ("liver", "intrahepatic ducts", "gallbladder", "bile ducts"),
            (Domain.BIOLOGY, Domain.PHYSIOLOGY, Domain.CHEMISTRY),
            ("digestive_hepatic", "hepatic_metabolic"),
            ("xenobiotic handling", "metabolic flexibility", "regenerative capacity", "bile-acid signalling")),
        OrganSystem("renal_urinary", "Renal and urinary system", "homeostasis",
            ("filtration", "electrolyte balance", "acid-base balance", "fluid balance", "waste excretion"),
            ("kidneys", "nephrons", "ureters", "bladder", "urethra"),
            (Domain.BIOLOGY, Domain.PHYSIOLOGY, Domain.CHEMISTRY),
            ("renal_cardiovascular", "renal_endocrine"),
            ("water conservation", "salt tolerance", "nephron reserve", "acid-base adaptation")),
        OrganSystem("reproductive", "Reproductive system and fertility", "reproduction",
            ("gametogenesis", "fertilisation", "gestation where applicable", "parturition", "reproductive hormone signalling"),
            ("ovaries", "uterus", "testes", "duct systems", "external genital structures", "placenta during pregnancy"),
            (Domain.BIOLOGY, Domain.GENETICS, Domain.PHYSIOLOGY),
            ("neuro_reproductive",),
            ("fertility biology", "reproductive timing", "placentation and gestation", "developmental trade-offs", "assisted reproduction")),
        OrganSystem("musculoskeletal", "Musculoskeletal system", "structure_movement",
            ("support", "movement", "mechanical protection", "mineral storage"),
            ("bones", "skeletal muscles", "tendons", "ligaments", "cartilage", "joints"),
            (Domain.BIOLOGY, Domain.PHYSIOLOGY, Domain.PHYSICS),
            ("neuro_musculoskeletal",),
            ("bone geometry", "muscle energetics", "tendon mechanics", "bipedal loading", "injury repair")),
        OrganSystem("integumentary", "Integumentary system", "barrier",
            ("barrier protection", "thermoregulation", "sensation", "vitamin D synthesis"),
            ("skin", "hair", "nails", "sweat glands", "sebaceous glands"),
            (Domain.BIOLOGY, Domain.PHYSIOLOGY, Domain.CHEMISTRY),
            ("skin_thermoregulation", "immune_lymphatic"),
            ("UV response", "barrier resilience", "thermoregulation", "wound healing", "cutaneous sensing")),
        OrganSystem("metabolic_adipose", "Metabolic and adipose regulation", "energy_homeostasis",
            ("energy storage", "fuel selection", "thermogenesis", "metabolic signalling"),
            ("adipose depots", "liver metabolic pathways", "skeletal muscle metabolism", "pancreatic islets"),
            (Domain.BIOLOGY, Domain.PHYSIOLOGY, Domain.THERMODYNAMICS),
            ("hepatic_metabolic", "renal_endocrine", "neuro_endocrine"),
            ("metabolic flexibility", "energy efficiency", "thermogenesis", "nutrient-sensing pathways")),
        OrganSystem("reproductive_developmental", "Development, growth and life-course system", "life_course",
            ("embryogenesis", "organogenesis", "puberty", "growth", "maturation", "repair and ageing"),
            ("embryonic germ layers", "stem-cell niches", "growth plates", "developmental signalling networks"),
            (Domain.BIOLOGY, Domain.GENETICS, Domain.PHYSIOLOGY),
            ("neuro_endocrine", "neuro_reproductive"),
            ("developmental plasticity", "stem-cell regulation", "regeneration", "senescence", "life-history trade-offs")),
        OrganSystem("circadian_sleep", "Sleep and circadian system", "temporal_regulation",
            ("sleep-wake regulation", "circadian timing", "biological rhythm synchronisation"),
            ("suprachiasmatic nucleus", "pineal signalling", "sleep-regulatory networks", "peripheral clocks"),
            (Domain.NEUROSCIENCE, Domain.BIOLOGY, Domain.PHYSIOLOGY),
            ("neuro_endocrine", "neuro_immune"),
            ("chronotype", "sleep architecture", "circadian resilience", "shifted environmental cycles")),
        OrganSystem("thermoregulatory", "Thermoregulatory and fluid-balance functions", "homeostasis",
            ("core temperature regulation", "heat exchange", "sweating", "vasomotor control", "thirst regulation"),
            ("hypothalamic circuits", "skin vasculature", "sweat glands", "kidney", "behavioural effectors"),
            (Domain.PHYSIOLOGY, Domain.THERMODYNAMICS, Domain.PHYSICS),
            ("skin_thermoregulation", "renal_cardiovascular"),
            ("heat tolerance", "cold tolerance", "water economy", "climate acclimatisation")),
        OrganSystem("microbiome_symbiosis", "Microbiome and host symbiosis", "symbiosis",
            ("metabolite production", "colonisation resistance", "immune education", "barrier interactions"),
            ("gut microbiota", "oral microbiota", "skin microbiota", "microbial metabolites"),
            (Domain.BIOLOGY, Domain.CHEMISTRY, Domain.ECOLOGY),
            ("immune_microbiome",),
            ("host-microbe coevolution", "diet-microbiome interactions", "pathobiont control", "synthetic symbiosis")),
        OrganSystem("genetic_epigenetic", "Genetic and epigenetic regulation", "information_inheritance",
            ("inheritance", "gene expression regulation", "chromatin regulation", "genome maintenance"),
            ("nuclear genome", "mitochondrial genome", "chromatin", "regulatory RNAs", "DNA repair systems"),
            (Domain.GENETICS, Domain.BIOLOGY, Domain.CHEMISTRY),
            ("genome_phenotype",),
            ("variant effects", "gene regulation", "epigenetic inheritance limits", "polygenic adaptation", "gene-editing safety")),
        OrganSystem("mitochondrial_cellular", "Cellular energetics and organelle systems", "cellular_foundation",
            ("ATP production", "redox balance", "intracellular transport", "proteostasis", "cell signalling"),
            ("mitochondria", "nucleus", "endoplasmic reticulum", "Golgi apparatus", "lysosomes", "peroxisomes", "ribosomes"),
            (Domain.BIOLOGY, Domain.CHEMISTRY, Domain.THERMODYNAMICS),
            ("hepatic_metabolic", "genome_phenotype"),
            ("mitochondrial performance", "cellular stress resistance", "proteostasis", "organelle quality control")),
        OrganSystem("behavioural_social", "Behavioural and social interaction systems", "organism_environment",
            ("behavioural adaptation", "communication", "social learning", "cooperation", "environmental interaction"),
            ("neural control networks", "endocrine stress pathways", "sensory and motor effectors"),
            (Domain.NEUROSCIENCE, Domain.BIOLOGY, Domain.ECOLOGY),
            ("neuro_sensory", "neuro_endocrine"),
            ("social cognition", "communication modalities", "human-machine interaction", "environmental niche adaptation")),
    ]
    for item in systems:
        r.add_system(item)

    couplings = [
        SystemCoupling("neuro_endocrine", "nervous", "endocrine", "hypothalamic-pituitary and autonomic regulation", ("neural firing", "hormone concentration", "feedback gain"), (Domain.NEUROSCIENCE, Domain.PHYSIOLOGY)),
        SystemCoupling("neuro_immune", "nervous", "immune_lymphatic", "neuroimmune signalling and stress modulation", ("cytokines", "autonomic tone", "glucocorticoids"), (Domain.NEUROSCIENCE, Domain.BIOLOGY)),
        SystemCoupling("neuro_cardiac", "nervous", "cardiovascular", "autonomic control of heart and vascular tone", ("heart rate", "vascular resistance", "baroreflex"), (Domain.NEUROSCIENCE, Domain.PHYSIOLOGY)),
        SystemCoupling("neuro_respiratory", "nervous", "respiratory", "brainstem respiratory rhythm and chemoreflexes", ("ventilation", "CO2", "O2", "pH"), (Domain.NEUROSCIENCE, Domain.PHYSIOLOGY)),
        SystemCoupling("neuro_musculoskeletal", "nervous", "musculoskeletal", "motor-unit recruitment and proprioceptive feedback", ("motor commands", "force", "joint position"), (Domain.NEUROSCIENCE, Domain.PHYSICS)),
        SystemCoupling("neuro_digestive", "nervous", "digestive", "enteric, autonomic and central gut regulation", ("motility", "secretion", "vagal activity"), (Domain.NEUROSCIENCE, Domain.PHYSIOLOGY)),
        SystemCoupling("neuro_reproductive", "nervous", "reproductive", "neural and behavioural modulation of reproductive function", ("gonadotropin release", "autonomic state", "behaviour"), (Domain.NEUROSCIENCE, Domain.PHYSIOLOGY)),
        SystemCoupling("neuro_sensory", "sensory", "nervous", "afferent sensory encoding and central integration", ("receptor activity", "spike rate", "perceptual task"), (Domain.NEUROSCIENCE, Domain.BIOLOGY)),
        SystemCoupling("immune_lymphatic", "immune_lymphatic", "hematologic", "immune-cell trafficking through blood and lymph", ("leukocyte count", "lymph flow", "chemokines"), (Domain.BIOLOGY, Domain.PHYSIOLOGY)),
        SystemCoupling("digestive_hepatic", "digestive", "hepatobiliary", "portal nutrient delivery and bile cycling", ("portal flow", "bile acids", "nutrient flux"), (Domain.PHYSIOLOGY, Domain.CHEMISTRY)),
        SystemCoupling("hepatic_metabolic", "hepatobiliary", "metabolic_adipose", "substrate processing and metabolic hormone signalling", ("glucose", "lipids", "ketones", "insulin"), (Domain.BIOLOGY, Domain.CHEMISTRY)),
        SystemCoupling("renal_cardiovascular", "renal_urinary", "cardiovascular", "pressure-natriuresis, volume regulation and perfusion", ("blood pressure", "GFR", "sodium", "plasma volume"), (Domain.PHYSIOLOGY, Domain.BIOLOGY)),
        SystemCoupling("renal_endocrine", "renal_urinary", "endocrine", "renin-angiotensin-aldosterone and erythropoietin signalling", ("renin", "angiotensin", "aldosterone", "erythropoietin"), (Domain.PHYSIOLOGY, Domain.BIOLOGY)),
        SystemCoupling("skin_thermoregulation", "integumentary", "thermoregulatory", "cutaneous heat exchange and sweating", ("skin blood flow", "sweat rate", "core temperature"), (Domain.THERMODYNAMICS, Domain.PHYSIOLOGY)),
        SystemCoupling("immune_microbiome", "microbiome_symbiosis", "immune_lymphatic", "microbial metabolites and immune education", ("microbial metabolites", "barrier integrity", "immune tolerance"), (Domain.BIOLOGY, Domain.CHEMISTRY)),
        SystemCoupling("genome_phenotype", "genetic_epigenetic", "mitochondrial_cellular", "gene expression and cellular phenotype regulation", ("genotype", "expression", "protein abundance"), (Domain.GENETICS, Domain.BIOLOGY)),
    ]
    for item in couplings:
        r.add_coupling(item)
    return r
