# Open-world universe ontology and multiphysics contract

## Why this layer exists

HF-DOB must not be reduced to neuroscience, physiology, or a list of human organs. Its long-term scope is an evidence-aware model of physical reality and the nested systems in which life and brains exist. The ontology therefore spans subatomic and field descriptions, atoms, molecules, cellular biology, organisms, populations, ecosystems, planets, stars, galaxies and cosmological domains.

**This is an extensible ontology, not a claim that the project has enumerated every entity in the universe or discovered a complete theory of nature.** Unknown entity kinds and new scientific domains must be addable without changing the core schema.

## Required disciplinary coverage

| Discipline | Model families and mathematical tools | HF-DOB role |
|---|---|---|
| Mathematics | calculus, linear algebra, differential geometry, probability, statistics, graph theory, optimisation, information theory, numerical analysis | common formal language, uncertainty, geometry and algorithms |
| Physics | classical mechanics, electromagnetism, fluid mechanics, waves, optics, quantum theory, relativity, statistical mechanics, fields | forces, fields, transport, signals, spacetime and constraints |
| Chemistry | quantum chemistry, physical chemistry, kinetics, electrochemistry, acid-base, redox, binding, catalysis | molecular transformations and reaction networks |
| Thermodynamics | first/second laws, entropy, chemical potentials, heat/mass transfer, non-equilibrium systems | energy, entropy, metabolism and open-system exchange |
| Biology | molecular, cellular, developmental, systems, synthetic and evolutionary biology | living systems from molecules to organisms |
| Genetics | sequence variation, gene regulation, epigenetics, inheritance, recombination, population genetics | genotype-to-phenotype links and lineage scenarios |
| Neuroscience | ion channels, synapses, circuits, networks, systems and cognitive neuroscience | highest-priority biological workstream |
| Physiology | neural, cardiovascular, respiratory, renal, endocrine, immune, digestive, reproductive and metabolic systems | whole-organism integration |
| Ecology and Earth science | ecosystems, biogeochemical cycles, climate, geophysics and planetary environments | organism–environment context |
| Astronomy and cosmology | planetary systems, stellar evolution, galaxies, large-scale structure and cosmological models | boundary conditions and cosmic context |
| AI and computational science | mechanistic hybrid models, Bayesian inference, ML, deep learning, graph neural networks, causal models, reinforcement learning, scientific agents | parameter inference, surrogate models, discovery support and model comparison |

A discipline enters a simulation only when its variables, equations, assumptions, data and intended role are specified. Listing a discipline is not equivalent to implementing or validating it.

## Entity and scale model

The starter registry includes representative kinds across:
- Subatomic particles and fields
- Atomic and molecular systems
- Supramolecular complexes and organelles
- Cells, neurons, tissues and organs
- Organisms, populations and ecosystems
- Planetary, stellar, galactic and cosmic domains, including black holes, quantum fields, quasiparticles and explicitly speculative dark-matter candidates\n- Mathematical algorithms and AI models as cross-scale computational entities

The optional `parent_id` points from a narrower entity to its broader containing context (for example, neuron → cell → tissue → brain → organism). It is a simple containment scaffold, not a universal relation system; orbital, causal, interaction, ancestry and other relation types need explicit typed edges in a later milestone.\n\nThe schema supports user-defined kinds, so future catalogues can include additional particles, quasiparticles, fields, chemical species, organisms, anatomical structures, engineered systems, astronomical objects and unknown/hypothetical entities. The registry does not assume that all categories are equally well understood or measurable.

## Typed state variables and dimensional analysis

Every numerical state variable must carry:
1. Numeric value and explicit unit label.
2. SI base-dimension vector: length, mass, time, electric current, thermodynamic temperature, amount of substance and luminous intensity.
3. Optional uncertainty.
4. Evidence class and provenance at the entity or experiment level.

Dimension algebra supports multiplication, division and powers. The explicit unit registry in `backend/universe/units.py` converts registered units to compatible target units, propagates absolute uncertainty by the same scale factor, and rejects unknown or dimensionally incompatible units. It currently uses multiplicative conversions only; affine units such as degrees Celsius are intentionally excluded until offset-aware quantities are implemented. Never infer units from numeric magnitude.

## Interactions and multiphysics coupling

An interaction connects registered entities and records:
- Mechanism and disciplinary domains.
- Spatial/biological scale.
- Optional timescale with a physical time dimension.
- Conserved quantities to monitor.
- Governing equation and solver, when defined.
- Evidence class and provenance.

Examples include electromagnetic binding, chemical reactions, membrane transport, electrochemical neural signalling, organismal heat/mass exchange, genetic inheritance and gravity. These are interface examples, not fully implemented solvers.

Cross-scale coupling must be explicit. A model must document its state mapping, units, time-step, interpolation, boundary conditions, solver, stability checks and conservation residuals. Fast neural/electrical processes must not be naively integrated with slow gene-expression, endocrine or evolutionary processes using one arbitrary time step.

## Conservation and thermodynamic rules

Where applicable, track:
- Mass and elemental composition.
- Electric charge.
- Energy and work/heat exchange.
- Linear and angular momentum.
- Probability normalisation and population/genetic accounting.
- Entropy production for thermodynamic models.

Open systems may exchange matter and energy with their surroundings; conservation applies to the complete system plus its explicitly represented environment. The generic evaluator in `backend/universe/conservation.py` checks `final − initial − net_external_change = 0`, with signed external change and absolute/relative tolerances. It reports a residual; it cannot prove that a control volume, flux inventory or physical law was selected correctly. Entropy is not generally conserved. The relevant balance law and control volume must be stated.

## AI strategy

AI is a method layer, not a replacement for scientific constraints:
1. Establish mechanistic and statistical baselines.
2. Use Bayesian inference for parameter uncertainty and model comparison.
3. Use supervised learning only with suitable labels and donor/subject-aware leakage controls.
4. Use graph models for structured interactions where graph semantics are defensible.
5. Use physics-informed or hybrid models only when the governing constraints are known and tested.
6. Use surrogate models only after comparison with the numerical solver across the declared domain.
7. Report calibration, uncertainty, out-of-distribution failure and ablations.

No AI output is promoted to a biological fact without independent evidence.

## Software status and next gates

Implemented in `backend/universe/ontology.py`, `units.py` and `conservation.py`:
- Open-world entity and interaction registry.
- Multiscale and multidisciplinary tags.
- SI base-dimension algebra and typed quantities.
- Explicit registered-unit conversion with uncertainty propagation.
- Generic conservation residual evaluation for declared signed external exchange.
- Provenance requirements for measured, literature-derived and calibrated records.
- Endpoint, parent, duplicate-ID and interaction-timescale validation.
- JSON-compatible audit/export representation.

Not yet implemented: affine unit conversion, a general equation solver, domain-specific conservation laws and automated flux extraction, quantum field simulation, relativistic spacetime simulation, universal chemical/biological catalogues, a complete human organism, or a unified theory. These remain separate research programmes requiring domain-specific mathematics, data and validation.

## Release rule

The universe ontology is a shared vocabulary and validation boundary. It must never be presented as a single executable model of everything. HF-NEURO remains the first deep biological vertical, but its parameters and outputs must connect to the larger physical, chemical, thermodynamic, genetic, organismal and environmental context through explicit contracts.
