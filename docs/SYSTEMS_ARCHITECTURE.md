# HF-DOB — Multiscale Systems Architecture

## Mission and scope

HF-DOB is an open-world, evidence-aware framework for connecting physical reality to living systems, with brain function as the highest-priority biological workstream. It must include physics, mathematics, chemistry, thermodynamics, biology, genetics, neuroscience, whole-organism physiology, ecology, Earth/planetary context, astronomy/cosmology, computational science and AI.

The ontology is extensible: it can represent new known or hypothetical entity kinds without claiming to catalogue every entity in the universe. A unified executable model of all reality is not a current capability or a scientifically justified near-term claim.

## Cross-scale entity and state layers

| Scale | Representative entities | State and model families |
|---|---|---|
| Planck/cosmic | spacetime domains, fields, large-scale structures | mathematical/physical theories; only where the chosen theory and scale are appropriate |
| Subatomic | elementary particles, quasiparticles, fields | quantum mechanics, quantum field theory, statistical models |
| Atomic | atoms, ions, isotopes | quantum chemistry, electromagnetism, spectroscopy |
| Molecular | molecules, macromolecules, complexes | molecular dynamics, quantum/physical chemistry, kinetics |
| Organelle/cellular | membranes, organelles, cells, neurons | electrochemistry, conductance models, stochastic and agent-based models |
| Tissue/organ | matrices, tissues, brain and peripheral organs | reaction-diffusion, continuum mechanics, electrophysiology, fluid transport |
| Organism | human reference organism, interacting organ systems | physiology, control theory, energy/mass balance, biomechanics |
| Population | individuals, genotypes, lineages | population genetics, demography, evolutionary models |
| Ecosystem | communities, habitats, biogeochemical cycles | ecology, Earth systems, network and transport models |
| Planetary/stellar/galactic | planets, stars, galaxies | celestial mechanics, geophysics, stellar and galactic dynamics |

The layers are not a single strict containment chain. Relations such as part-of, composed-of, interacts-with, derived-from, inhabits and orbits must be represented explicitly when implemented.

## Disciplinary coverage

- **Mathematics:** calculus, linear algebra, differential equations, probability, statistics, graph theory, optimisation, information theory, geometry, numerical analysis and uncertainty quantification.
- **Physics:** classical mechanics, electromagnetism, thermodynamics/statistical mechanics, fluids, waves, optics, quantum theory, relativity and field models.
- **Chemistry:** quantum/physical chemistry, molecular structure, electrochemistry, reaction kinetics, acid-base/redox, binding and catalysis.
- **Thermodynamics:** energy and entropy balances, chemical potentials, open systems, heat/mass transfer and non-equilibrium thermodynamics.
- **Biology/genetics:** molecular, cellular, developmental, systems and evolutionary biology; sequence variation, regulation, epigenetics, inheritance and population genetics.
- **Neuroscience/physiology:** ion channels, synapses, circuits, networks, cognitive observables and neural-autonomic/endocrine/immune/organ-level coupling.
- **Ecology/geoscience/astronomy:** organism–environment feedback, climate and biogeochemical cycles, planetary systems, stellar evolution, galaxies and cosmological context.
- **AI/computational science:** mechanistic/statistical baselines, Bayesian inference, supervised/unsupervised learning, deep learning, graph models, causal inference, reinforcement learning, scientific computing and validated surrogate models.

These are required scope domains, not claims that all associated solvers are implemented.

## Biological layers

| Layer | State represented | Model families |
|---|---|---|
| Molecular/genetic | sequences, variants, expression, regulation | population genetics, gene-regulatory networks |
| Cellular | membrane potential, signalling, cell state | conductance-based, agent-based and ODE models |
| Tissue | cell populations, matrix, transport, mechanics | reaction-diffusion and continuum models |
| Organ | anatomy and organ-specific function | compartmental and spatial models |
| Organism | interacting organs, behaviour, energy, homeostasis | coupled dynamical systems and control |
| Population | inheritance, demography, selection, lineage | Wright–Fisher, coalescent, individual-based models |

## HF-NEURO hierarchy

1. Ion channels and membrane electrophysiology.
2. Neuronal intrinsic properties and cell-type-specific dynamics.
3. Synapses, neurotransmission and plasticity.
4. Microcircuits and long-range connectivity.
5. Brain regions and large-scale networks.
6. Sleep, arousal, autonomic and neuromodulatory state.
7. Operationalised cognitive tasks: learning, memory, attention, perception, language, executive control.
8. Behaviour and brain–body interaction.

HF-NEURO is the first deep biological vertical, not the only domain in the programme.

## Interface contract

Every exchanged variable needs an identifier, definition, numeric type, unit, SI dimension, reference frame, biological/physical and temporal scale, evidence class, source, uncertainty, sampling/coupling method and valid range.

The initial universe ontology and physics utilities in `backend/universe/` provide:
- Extensible entity kinds, scale and domain tags.
- Typed quantities with SI base-dimension vectors.
- Entity and interaction provenance.
- Basic parent/endpoint/timescale validation.
- A JSON-compatible audit/export representation.\n- Explicit registered-unit conversion with uncertainty propagation.\n- A generic conservation residual check for declared external exchange.

The API exposes the starter ontology at `GET /api/universe/ontology`. It is a small illustrative seed, not a comprehensive catalogue or universal simulator.

## Coupling rules

Start with independently tested modules and explicit interfaces. Check units and conservation at every boundary. Manage fast neural/cardiac dynamics separately from slower endocrine, expression, climate and evolutionary dynamics. Record solvers, time steps, interpolation and numerical tolerances. Do not create feedback loops without an explicit mechanism and stability analysis.

For open systems, conservation balances must include declared exchange across the system boundary. Entropy is not generally conserved; entropy production and transport must be handled according to the chosen thermodynamic model.

## AI and scientific inference

AI augments rather than replaces domain science. Every learned component must be compared with mechanistic/statistical baselines, use leakage-resistant splits, report uncertainty/calibration and document out-of-distribution failure. Physics-informed or hybrid learning is appropriate only when the governing constraints are explicit and independently tested.

## Software boundaries

Each subsystem owns its equations, data adapters and tests. The API orchestrates models; it is not the scientific model. Use domain formats such as SBML or CellML where appropriate, and preserve original standards for imaging, electrophysiology, genomics and clinical data. Use adapters rather than flattening incompatible modalities into one generic data type.


## Whole-organism and future-human architecture

The nervous system and cognition are the highest-priority biological workstream, but the target organism is the entire living system. The machine-readable catalogue in `backend/organism/systems.py` represents 21 domains and 16 explicit cross-system interfaces. It is exposed through `GET /api/organism/systems`.

The atlas includes nervous/cognitive, sensory, endocrine, cardiovascular, respiratory, hematologic, immune/lymphatic, digestive, hepatobiliary, renal/urinary, reproductive, musculoskeletal, integumentary, metabolic/adipose, developmental/life-course, circadian/sleep, thermoregulatory, microbiome/symbiosis, genetic/epigenetic, cellular energetics and behavioural/social domains.

A future-human profile must extend a defined reference organism through a conditional scenario, never silently replace reference biology. Every candidate trait must record its evidence class, measurable phenotype, mechanism, environmental assumptions, genetic/developmental basis where known, trade-offs across other systems, uncertainty, provenance and falsification criteria.

Evolution across generations must be distinguished from development, acclimatisation, medical intervention, genetic engineering and external augmentation. The model must not treat speculative adaptations as inevitable or assume that a trait beneficial to one organ is beneficial to the whole organism.

The next step is a common physiological state/interface contract, followed by independently benchmarked subsystem models and then carefully validated coupled models. The system atlas is an architectural map, not an implemented whole-body simulator.
