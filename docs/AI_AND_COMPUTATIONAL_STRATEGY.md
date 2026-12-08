# AI and Computational Strategy

HF-DOB is a hybrid scientific computing platform, not one giant neural network. Select models by task and compare them to mechanistic/statistical baselines.

| Method | Potential task | Essential control |
|---|---|---|
| Physics-informed neural networks | PDE-constrained inference and surrogate models | solver comparison, stiffness and identifiability |
| Graph neural networks | molecular, cellular and connectome graphs | held-out graph evaluation and leakage control |
| Transformers | sequence and multimodal representations | training provenance, domain shift and shortcut checks |
| Neural ODEs / state-space models | continuous-time latent dynamics | solver sensitivity and identifiability |
| Bayesian methods | parameter inference and uncertainty | prior sensitivity and calibration |
| Causal inference | causal structure and intervention hypotheses | confounding and assumptions |
| Reinforcement learning | control in a specified simulated environment | reward specification and simulation-to-reality gap |
| Generative models | candidate structures and scenarios | independent physical/biological validation |
| Evolutionary optimisation | model/parameter search | optimisation is not evidence of biological truth |
| Scientific agents | reproducible workflow orchestration | provenance, permissions and human review |

## Candidate stack
Python, NumPy and SciPy for core numerical computing; PyTorch/JAX for differentiable models; NEURON/Brian2/Arbor for neural simulation; Biopython/OpenMM/RDKit for molecular tasks; SBML tools/COBRApy for biochemical networks; msprime/tskit/SLiM for population genetics; PhysiCell for spatial cell models; Three.js and Blender for visualisation.

Reuse established tools before writing custom large-scale engines. Do not train foundation models from scratch until a benchmarked need, lawful dataset and compute plan exist.

Record model versions, weights, training data, licences, preprocessing, random seeds, evaluation splits, uncertainty, failure modes and runtime environment. Do not send sensitive genomic or health data to external services without the required approvals and safeguards.
