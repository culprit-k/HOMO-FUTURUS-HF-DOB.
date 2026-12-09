# HF-ORGANISM N1 — Whole-organism and future-human system architecture

## Mission

HF-DOB models the whole organism. HF-NEURO is the highest-priority biological workstream, but it is not the only biological system and must never be treated as a substitute for whole-body modelling.

The initial system atlas covers 21 connected system domains and 16 explicit coupling interfaces. It is an extensible research map, not a complete anatomical atlas, clinical digital twin or validated integrated physiology model.

## Organism layers

1. **Physical and chemical substrate:** particles, atoms, molecules, reaction networks, energy and transport.
2. **Genome and regulation:** nuclear/mitochondrial genomes, variants, epigenetic regulation, transcription, translation and DNA repair.
3. **Cell and organelle:** cell types, membranes, organelles, signalling, metabolism, cell cycle and cell death.
4. **Tissue:** cell populations, extracellular matrix, vascular supply, innervation, mechanics and diffusion.
5. **Organ:** organ-specific structure, perfusion, control and function.
6. **Organ systems:** interacting nervous, sensory, endocrine, cardiovascular, respiratory, hematologic, immune/lymphatic, digestive, hepatobiliary, renal/urinary, reproductive, musculoskeletal, integumentary, metabolic/adipose, developmental, circadian/sleep, thermoregulatory, microbiome, genetic/epigenetic, cellular energetics and behavioural/social domains.
7. **Whole organism:** homeostasis, development, reproduction, movement, cognition, behaviour, ageing, repair and resilience.
8. **Environment and population:** climate, diet, pathogens, social environment, ecology, inheritance, demographic history and conditional evolutionary scenarios.

## Priority rule

- HF-NEURO receives the deepest and earliest research investment.
- Every other system must have a named owner module, state variables, equations, data requirements, evidence class, interfaces and validation plan.
- Brain models must exchange signals with peripheral systems through explicit physiological mechanisms rather than vague whole-body coupling.

## Initial system atlas

The machine-readable catalogue is implemented in `backend/organism/systems.py` and exposed at `GET /api/organism/systems`.

| System domain | Key functions | Major interfaces |
|---|---|---|
| Nervous/cognitive | sensory integration, cognition, motor and autonomic control | endocrine, immune, cardiovascular, respiratory, muscle, gut |
| Sensory | vision, hearing, balance, smell, taste, touch, interoception | nervous system |
| Endocrine | growth, stress, metabolism, reproduction | nervous, renal, metabolic |
| Cardiovascular | perfusion, transport, heat distribution | nervous, renal, respiratory |
| Respiratory | ventilation, gas exchange, acid-base contribution | nervous, cardiovascular |
| Hematologic | oxygen transport, coagulation, circulating immune cells | immune/lymphatic |
| Immune/lymphatic | defence, tolerance, inflammation, fluid return | nervous, blood, microbiome |
| Digestive | ingestion, digestion, absorption, barrier, motility | nervous, liver, microbiome |
| Hepatobiliary | biotransformation, bile, nutrient processing | gut, metabolic |
| Renal/urinary | filtration, fluid/electrolyte and acid-base balance | cardiovascular, endocrine |
| Reproductive | gametogenesis, fertility, gestation and reproductive signalling | nervous, endocrine, development |
| Musculoskeletal | support, movement, protection and mineral storage | nervous, metabolism |
| Integumentary | barrier, sensation, thermoregulation | immune, thermoregulation |
| Metabolic/adipose | energy storage, fuel selection, thermogenesis | liver, endocrine, muscle |
| Development/life course | embryogenesis, growth, maturation, repair and ageing | endocrine, reproductive |
| Circadian/sleep | sleep-wake and rhythm regulation | nervous, endocrine, immune |
| Thermoregulatory | temperature, heat exchange, sweating and thirst | skin, renal, cardiovascular |
| Microbiome/symbiosis | metabolites, colonisation resistance, immune education | gut, immune |
| Genetic/epigenetic | inheritance, expression, chromatin and genome maintenance | cellular phenotype |
| Cellular energetics | ATP, redox, proteostasis and organelle quality control | metabolism, genome |
| Behavioural/social | communication, social learning and environmental interaction | nervous, sensory, endocrine |

This atlas includes both conventional organ systems and cross-cutting regulatory domains. They are separated to make model interfaces explicit; they are not claims that each is a separate anatomical organ system.

## Future-human and descendant scenarios

A future-human profile must be a conditional scenario layered on top of a clearly specified reference organism. It must not silently replace reference human anatomy or physiology.

Every proposed trait must record:
- Stable trait identifier and affected system(s).
- Baseline reference phenotype and population/context.
- Trait definition and measurable phenotype.
- Evidence class: observed human variation, comparative evidence, experimentally demonstrated intervention, engineered proposal, or speculative hypothesis.
- Genetic/developmental/physiological mechanism, if known.
- Environmental assumptions and selection or design pressures.
- Benefits, costs, pleiotropy and system-level trade-offs.
- Developmental, reproductive, energetic, immune, cognitive and ageing consequences where relevant.
- Uncertainty, alternative explanations, falsification criteria and provenance.
- Whether the scenario is inherited evolution, individual acclimatisation, medical intervention, genetic engineering or external augmentation.

Do not conflate:
- **Evolution:** heritable population change across generations.
- **Development/plasticity:** changes during an individual's life.
- **Acclimatisation:** reversible or partially reversible adjustment to environment.
- **Medical intervention:** treatment or repair, not necessarily inherited.
- **Engineering/augmentation:** designed modification, not natural evolution.
- **Speculation:** a question without sufficient evidence.

A trait that improves one subsystem may harm another. Evaluate total organism performance, reproduction, development, energy budget, robustness, failure modes and environmental fit. Avoid single-trait optimisation and simplistic “more is better” assumptions.

## Required validation ladder

1. Validate a subsystem in isolation against analytical or trusted reference benchmarks.
2. Validate its measurements and parameters with traceable provenance.
3. Validate its interfaces with a second subsystem.
4. Test integrated stability, conservation and sensitivity to uncertainty.
5. Validate across relevant ages, sexes, developmental states and environmental conditions where data permit.
6. Compare models with independent datasets and mechanistic/statistical baselines.
7. Only then evaluate conditional descendant or engineered scenarios; never present simulations as predictions of what humans will become.

## Next engineering sequence

- N1: system atlas and coupling map (this milestone).
- N2: common physiological state and interface contracts with units, time scales, compartments, evidence and provenance.
- N3: endocrine–cardiovascular–renal–respiratory coupling benchmark.
- N4: immune–hematologic–microbiome and gut–liver–metabolic modules.
- N5: reproductive, developmental, musculoskeletal, integumentary, sensory, sleep and ageing modules.
- N6: integrate HF-NEURO with autonomic, endocrine, immune, sensory and behavioural interfaces.
- N7: conditional future-human phenotype scenario engine with explicit trade-off and uncertainty accounting.

## Scientific limitations

The catalogue does not implement the listed physiology. Existing project models remain separate prototypes: the Hodgkin–Huxley model is a squid giant-axon reference, the cardiovascular model is a simplified approximation, the chemistry model is generic mass-action kinetics, and the thermal model is lumped. No integrated whole-body simulation or future-human prediction is claimed.
