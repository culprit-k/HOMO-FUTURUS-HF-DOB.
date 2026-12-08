# HOMO FUTURUS — HF-DOB 0.3

**Digital Organism Builder:** an evidence-aware multiscale computational research platform for studying human biology, brain function, whole-organism integration and conditional human-descended evolutionary scenarios.

## Scientific priority

The programme spans physics, mathematics, chemistry, thermodynamics, biology, genetics, neuroscience, physiology, evolution and AI. **HF-NEURO (brain and cognitive systems) is the highest-priority scientific workstream**, while the whole organism remains the modelling context. See the [research charter](docs/RESEARCH_CHARTER.md), [systems architecture](docs/SYSTEMS_ARCHITECTURE.md), [HF-NEURO research plan](docs/HF_NEURO_RESEARCH_PLAN.md), [AI strategy](docs/AI_AND_COMPUTATIONAL_STRATEGY.md) and [mathematical/physical framework](docs/MATHEMATICAL_AND_PHYSICAL_FRAMEWORK.md).

## Current capabilities

### HF-DOB 0.1 foundation
- Modern *Homo sapiens* reference-profile scaffold.
- Separate abstract simulated-descendant population.
- Seeded, simplified Wright–Fisher-style single-allele simulation.
- Browser interface and optional desktop shell.

### HF-DOB 0.2 cardiovascular subsystem
- Interactive heart rate, stroke volume, systemic vascular resistance, central venous pressure and arterial compliance inputs.
- Cardiac output, mean arterial pressure, approximate pulse pressure and rough systolic/diastolic estimates.
- Explicit equations, units, warnings, assumptions and limitations.

### HF-DOB 0.3 multidisciplinary foundations
- **HF-NEURO:** classical single-compartment Hodgkin–Huxley squid giant-axon electrophysiology model using RK4. This is a canonical reference model, not a human neuron.
- **HF-CHEM:** generic deterministic mass-action reaction-network integrator.
- **HF-THERMO:** lumped open-system thermal energy-balance primitive.
- **HF-CORE:** provenance metadata primitive for units, biological scale and evidence class.
- Research charter, multiscale architecture, research workstreams, AI strategy, evidence policy, experiment protocols and reproducibility guidance.

These new modules are deliberately small and auditable. They are not yet coupled into a full organism simulation.

## Run the web application

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn backend.main:app --reload
```

Open http://127.0.0.1:8000 for the original application, http://127.0.0.1:8000/laboratory for the HF-DOB 0.3 research dashboard, and http://127.0.0.1:8000/docs for interactive API documentation.

## Run the desktop shell

```bash
pip install -r requirements-desktop.txt
python desktop.py
```

## API endpoints

- `GET /api/health`
- `GET /api/reference-organism`
- `POST /api/simulate`
- `POST /api/cardiovascular`
- `POST /api/neuroscience/hodgkin-huxley`
- `POST /api/chemistry/mass-action`
- `POST /api/thermodynamics/energy-balance`

## Tests and continuous integration

```bash
pip install -r requirements-dev.txt
python -m compileall -q backend desktop.py
python -m pytest -q
```

GitHub Actions compiles Python and runs the test suite. Software tests verify code behaviour against specified equations; they do not establish biological validity.

## HF-NEURO N2 — next research milestone

The current milestone is an evidence-first human-neuron benchmark, not a claim that a human neuronal model already exists:
- [Open human neuronal electrophysiology dataset and simulator audit](docs/OPEN_HUMAN_NEURON_DATASET_AUDIT.md)
- [Reproducible HF-NEURO N2 benchmark specification](docs/HF_NEURO_N2_BENCHMARK_SPEC.md)

The desk audit identifies candidate open DANDI Patch-seq cohorts and simulator options. Raw NWB assets have not yet been downloaded or inspected. Dataset versions, donor overlap, protocol metadata, consent/ethics documentation and usable recording counts must be verified before fitting. The current squid-axon model remains a reference-only model and must not be scored as a human neuron.

## Scientific status and limitations

HF-DOB 0.3 is a software and computational research prototype, not a validated human digital twin. The neural module is parameterised for the classical squid giant axon. It does not model human neuronal diversity, synapses, circuits, memory, reasoning, cognition or consciousness. The chemical module requires curated reaction networks and sourced parameters. The thermal module is a single-compartment physical primitive, not human thermoregulation. The cardiovascular module is a steady-state approximation, not a patient-specific model.

No result should be used for diagnosis, treatment, clinical decisions or prediction of an individual's health. A passing software test is not physiological validation. Independent benchmarking, uncertainty analysis, expert review and external validation remain outstanding for the new modules. See [implementation status](docs/IMPLEMENTATION_STATUS_0_3.md), [validation policy](docs/VALIDATION_AND_EVIDENCE_POLICY.md), [research governance](docs/RESEARCH_GOVERNANCE.md) and [data provenance template](docs/DATA_PROVENANCE_TEMPLATE.md).

## Research operations

The repository includes a scoping-review protocol, research question register, project governance, risk register, reproducibility standard, experiment-record template, E01 numerical reproduction protocol, human-neuron benchmark outline and publication strategy. These are planning artefacts; they do not indicate that reviews, dataset curation or independent validations are already complete.

## Next research milestones

1. Complete NWB asset and donor/protocol audit for the selected human Patch-seq cohort.
2. Implement and test provenance-preserving ingestion and electrophysiology feature extraction.
3. Compare passive and reduced models on donor-held-out recordings.
4. Evaluate detailed human-cell conductance models only where morphology and channel parameters are sourced.
5. Add synapses and small circuits with independent benchmarks.
6. Expand respiratory, renal, endocrine, immune and metabolic modules.
7. Integrate brain–body coupling and hybrid AI only after subsystem validation.
8. Develop population and evolutionary simulations with demographic, genetic and environmental uncertainty.

Do not describe simulated branches as new species without appropriate evidence. Do not claim exact prediction of deep-time evolution or consciousness from a simulation.
