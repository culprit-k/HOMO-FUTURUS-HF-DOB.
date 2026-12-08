# Human Neuron Benchmark — HF-NEURO N2 Protocol Outline

Goal: develop human cell-type-specific neuronal models without transferring squid-axon parameters into human cells.

Assess open human electrophysiology and morphology resources only after recording exact release, sample and cell counts, brain region, age/clinical context where provided, recording protocol, provenance, licence and cohort limitations.

Compare appropriate reduced integrate-and-fire and conductance-based models, with detailed simulators such as NEURON where justified. Candidate outcomes: resting potential, input resistance, membrane time constant, firing-rate/current relationship, spike threshold/width/amplitude, adaptation and after-hyperpolarisation.

Use cell/participant-level held-out splits to prevent leakage. Report fit versus test performance, uncertainty, parameter identifiability, sensitivity and baseline comparisons. Do not label a model human-cell-type-specific or validated until the parameters are traceable and the benchmark is independently reviewed.
