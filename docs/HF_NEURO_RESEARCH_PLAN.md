# HF-NEURO — Brain and Cognitive Systems Research Plan

HF-NEURO is the highest-priority scientific vertical within HF-DOB. The initial goal is a validated ladder of models, not an immediate whole-brain simulation.

## Work packages
- **N1 Membrane electrophysiology:** reproduce established conductance-based dynamics; test resting state, spike generation, current dependence, time-step convergence and stability.
- **N2 Human neuronal diversity:** add human cell-type parameterisations only with traceable sources and suitable electrophysiology benchmarks; preserve cell type, brain region, age, species, temperature and preparation context.
- **N3 Synapses and plasticity:** add excitatory/inhibitory conductances, release, receptor kinetics and selected plasticity mechanisms only when data support them.
- **N4 Circuits and networks:** start with small interpretable microcircuits; specify cell identity, topology, weights, delays and uncertainty.
- **N5 Systems neuroscience:** add regional connectivity and modality-specific observation models; EEG, MEG, fMRI and intracranial recordings are not interchangeable.
- **N6 Cognitive observables:** operationalise learning/memory, attention, perception, executive control, language, motor adaptation, affect and motivation with measurable task outputs.
- **N7 Brain–body coupling:** autonomic, neuroendocrine, respiratory, cardiovascular, metabolic, immune, sleep and gut–brain interactions.

## Current implemented starting point
HF-DOB 0.3 contains the classical single-compartment Hodgkin–Huxley squid giant-axon model. It is a canonical electrophysiology reference, not a human neuron. It does not model synapses, networks, cognition or consciousness.

## Candidate data and software resources
Assess the Allen Institute Cell Types resources for electrophysiology and morphology, and NEURON for detailed single-neuron and network simulation. Dataset terms, species/context, coverage, quality, provenance and suitability must be checked before use. No dataset is presumed downloaded or validated by being listed here.

## References
- Hodgkin AL, Huxley AF. A quantitative description of membrane current and its application to conduction and excitation in nerve. *J Physiol*. 1952;117(4):500–544. DOI: [10.1113/jphysiol.1952.sp004764](https://doi.org/10.1113/jphysiol.1952.sp004764).
- Allen Institute Cell Types / AllenSDK: https://alleninstitute.github.io/AllenSDK/cell_types.html.
- NEURON simulator documentation: https://www.neuronsimulator.org/en/latest/.

## Release gates
Numerical regression tests, step-size convergence, canonical benchmark comparison, traceable parameters, independent data comparison, uncertainty analysis and expert review. Never infer cognition directly from membrane voltage.
