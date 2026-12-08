# HF-DOB — Multiscale Systems Architecture

## Biological layers

| Layer | State represented | Model families |
|---|---|---|
| Physical | forces, fields, geometry, transport, mechanics | ODE/PDE solvers, finite elements, fluid dynamics |
| Chemical | concentrations, binding, reaction rates, energetic state | mass-action kinetics, stochastic chemistry |
| Molecular/genetic | sequences, variants, expression, regulation | population genetics, gene-regulatory networks |
| Cellular | membrane potential, signalling, cell state | conductance-based, agent-based and ODE models |
| Tissue | cell populations, matrix, transport, mechanics | reaction-diffusion and continuum models |
| Organ | anatomical and organ-specific function | compartmental and spatial models |
| Organism | interacting organs, behaviour, energy, homeostasis | coupled dynamical systems and control |
| Population | inheritance, demography, selection, lineage | Wright–Fisher, coalescent, individual-based models |

## Cross-cutting disciplines
Physics; mathematics; chemistry; non-equilibrium thermodynamics; biology; genetics/genomics; AI and scientific computing. These are model constraints and methods, not cosmetic labels.

## HF-NEURO hierarchy
1. Ion channels and membrane electrophysiology.
2. Neuronal intrinsic properties and cell-type-specific dynamics.
3. Synapses, neurotransmission and plasticity.
4. Microcircuits and long-range connectivity.
5. Brain regions and large-scale networks.
6. Sleep, arousal, autonomic and neuromodulatory state.
7. Operationalised cognitive tasks: learning, memory, attention, perception, language, executive control.
8. Behaviour and brain–body interaction.

## Interface contract
Every exchanged variable needs an identifier, definition, numeric type, unit, reference frame, biological and temporal scale, evidence class, source, uncertainty, sampling/coupling method and valid range.

## Coupling rules
Start with independently tested modules and explicit one-way interfaces. Check units and conservation at every boundary. Manage fast neural/cardiac dynamics separately from slower endocrine, expression and evolutionary dynamics. Record solvers, time steps, interpolation and numerical tolerances. Do not create feedback loops without an explicit mechanism and stability analysis.

## Software boundaries
Each subsystem owns its equations and tests. The API orchestrates models; it is not the scientific model. Use domain formats such as SBML or CellML where appropriate, and preserve original standards for imaging, electrophysiology, genomics and clinical data.
