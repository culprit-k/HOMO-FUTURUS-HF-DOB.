# HOMO FUTURUS — HF-DOB 0.4 research milestone

**Digital Organism Builder:** an open-world, evidence-aware multiscale computational research platform spanning physical reality, chemistry, thermodynamics, biology, genetics, brain function, whole-organism integration, environmental systems and conditional evolutionary scenarios. The ontology is extensible; it is not an exhaustive catalogue or complete simulation of the universe.

## Scientific priority

The programme spans physics, mathematics, chemistry, thermodynamics, biology, genetics, neuroscience, physiology, evolution and AI. **HF-NEURO (brain and cognitive systems) is the highest-priority scientific workstream**, while every peripheral, regulatory, reproductive, developmental and environmental system remains in scope for whole-organism and future-human research.

## Scientific scope and universe ontology

The programme explicitly spans mathematics, classical and quantum physics, chemistry, thermodynamics, molecular/cellular/evolutionary biology, genetics, neuroscience, physiology, ecology, Earth science, astronomy/cosmology, computational science and AI. A typed open-world entity/interaction registry now covers representative scales from subatomic to cosmic, with SI dimensional algebra, provenance and validation contracts. See [Universe ontology and multiphysics contract](docs/UNIVERSE_ONTOLOGY_AND_MULTIPHYSICS.md). The starter ontology is available through `GET /api/universe/ontology`; it is a framework for extension, not a complete model of all entities in the universe.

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
- **HF-NEURO:** classical single-compartment Hodgkin–Huxley squid giant-axon reference model using RK4; not a human neuron.
- **HF-CHEM:** generic deterministic mass-action reaction-network integrator.
- **HF-THERMO:** lumped open-system thermal energy-balance primitive.
- **HF-CORE:** provenance metadata primitive for units, biological scale and evidence class.
- Research charter, multiscale architecture, AI strategy, evidence policy, experiment protocols and reproducibility guidance.

### HF-NEURO N2 — human neuronal data pilot

- Audited public human Patch-seq datasets and simulator options; DANDI:000636 selected as the leading pilot cohort.
- Implemented optional PyNWB inventory, provenance capture, legacy SweepTable reference traversal, modern ICEphys table inventory and NWB conversion-aware bounded QC.
- Inspected two real DANDI:000636 NWB 2.3.0 assets: 226 series, 113 sweep groups, 96 current-clamp pairs and 17 voltage-clamp pairs.
- Applied NWB conversion/offset and sampled 2,092,850 bounded strided values; all sampled values were finite. Both files remain `requires_manual_review`.
- Verified an exact NWB `session_id` → Allen metadata `nwb_id` crosswalk for both assets. This resolves two specimen/cell groups and two donor groups in the pilot. Each matched `Has_ephys=TRUE` and one reference electrophysiology feature row (93 columns, 90 non-empty values).
- Original Allen donor/specimen identifiers and feature values are not redistributed; committed manifests use sample-local ordinal pseudonyms.
- Synthetic tests cover provenance, unit conversion, table mapping, metadata field inventory and CLI behaviour.

**Scientific boundary:** DANDI:000636 version `0.241120.0510` is marked DRAFT. A 706-asset manifest crosswalk is available, but 16 assets remain unmatched and counts do not reconcile (690 mapped specimen IDs vs 616 archive-reported cells; 102 mapped donors vs 109 archive-reported subjects). This is not a validated cohort, feature-extraction benchmark, human-neuron model fit or biological validation. The Allen companion metadata repository has a separate non-commercial licence. No cognitive or consciousness claims are made.


### HF-DOB 0.4e — universal ontology and physics utilities

- Open-world registry for representative entities and interactions from subatomic/field scales through organisms, ecosystems, planets, stars, galaxies and cosmological domains.
- SI dimensional algebra, explicit unit conversion and uncertainty propagation; unknown and incompatible units are rejected.
- Generic conservation residual evaluator for declared system boundaries and signed external exchange.
- API endpoints: `GET /api/universe/ontology`, `GET /api/universe/equations`, `POST /api/physics/convert`, and `POST /api/physics/conservation-balance`.
- Scope includes mathematics, physics, chemistry, thermodynamics, biology, genetics, neuroscience, physiology, ecology, Earth science, astronomy/cosmology, computational science and AI.

The unit and conservation tools are foundational utilities, not universal physics solvers. Affine units, domain-specific balance laws, automatic flux extraction, a general equation/solver registry and cross-scale coupling remain future work.

### HF-ORGANISM N1 — whole-organism and future-human architecture

- Added an extensible atlas of 21 system domains, including nervous/cognitive, sensory, endocrine, cardiovascular, respiratory, hematologic, immune/lymphatic, digestive, hepatobiliary, renal/urinary, reproductive, musculoskeletal, integumentary, metabolic, developmental, circadian, thermoregulatory, microbiome, genetic/epigenetic, cellular energetics and behavioural/social domains.
- Added 16 explicit cross-system coupling interfaces and registry validation.
- Added `GET /api/organism/systems` for the machine-readable atlas.
- Future-human research axes are explicitly hypotheses, not evolutionary predictions. The atlas does not yet implement a validated whole-body simulator.

### HF-ORGANISM N2 — shared physiological state interface
- Added a unit-aware physiological variable schema with 18 cross-system state variables.
- Added explicit SI conversions for common physiological units, including bpm, mmHg, mV, L/min and mmol/L.
- Added evidence/provenance-aware state-frame validation and SI-normalised output.
- Added `GET /api/organism/state-schema` and `POST /api/organism/validate-state`.
- No universal normal ranges, clinical interpretation or whole-body dynamics are implied.

### HF-ORGANISM N3 — cross-system coupling contracts
- Added typed source/target system and physiological-variable interfaces.
- Added dimensional/unit ownership validation, evidence/provenance rules, delay validation and temporal-policy metadata.
- Added reference contracts for autonomic, neuroendocrine, respiratory, renal, metabolic, lactate and thermoregulatory exchange.
- Added `GET /api/organism/coupling-schema`.
- Feedback edges are represented, not executed; this is not yet an integrated physiological simulator.

### HF-ORGANISM N4 — deterministic multi-rate scheduler
- Added interval/phase-based process registration with explicit system ownership and read/write contracts.
- Added deterministic multi-rate execution with immutable simultaneous snapshots and atomic output commits.
- Added single-writer enforcement, unit/dimension validation, event logs and execution bounds.
- Added synthetic fast/slow process benchmarks.
- No organ-system equations, delay solver, adaptive integration or physiological validity are implied.

### HF-ORGANISM N5 — evidence audit
- Audited published cardiovascular, cardiorespiratory, respiratory gas-exchange and renal model families.
- Identified CellML/Physiome as a model-discovery source, with model-specific licence review required.
- Defined a staged equation, parameter-provenance, benchmark and data-governance gate before implementation.
- No new physiological equations are enabled in this audit milestone.

### HF-ORGANISM N5.2 — respiratory gas-exchange reference
- Added steady-state alveolar ventilation, humidified inspired oxygen and simplified alveolar gas equations with explicit unit conventions.
- Added a reference API endpoint and analytic tests.
- Extended the common organism state schema with eight respiratory/gas-exchange variables.
- This is an analytic reference component, not a dynamic lung model or clinical tool.

### HF-ORGANISM N5.3 — dynamic cardiovascular reference
- Added an analytically solved two-element Windkessel arterial compartment with prescribed rectangular systolic inflow.
- Added periodic steady-state pressure waveform, systolic/diastolic/pulse pressure and mean-flow consistency.
- Added API `POST /api/cardiovascular/windkessel` and analytic tests.
- This is a reduced-order arterial model, not a complete circulation or clinically validated cardiovascular twin.

### HF-ORGANISM N5.4 — renal solute mass balance
- Added filtered-load, urinary-excretion, net tubular handling and fractional-excretion bookkeeping.
- Supports net secretion and fractional excretion above 100%; undefined when filtered load is zero.
- Added API `POST /api/renal/solute-balance` and renal state variables.
- This is a mass-balance reference, not a nephron model or GFR estimator.

## Research documentation

- [Dataset and simulator audit](docs/OPEN_HUMAN_NEURON_DATASET_AUDIT.md)
- [HF-NEURO benchmark specification](docs/HF_NEURO_N2_BENCHMARK_SPEC.md)
- [NWB ingestion and QC workflow](docs/HF_NEURO_NWB_INGESTION_QC.md)
- [First single-asset NWB pilot report](reports/HF_NEURO_DANDI_000636_PILOT_2026-12-09.md)
- [Two-asset NWB pilot report](reports/HF_NEURO_DANDI_000636_MULTI_ASSET_PILOT_2026-12-09.md)
- [Full DANDI cohort crosswalk audit](reports/HF_NEURO_DANDI_000636_COHORT_CROSSWALK_2026-12-09.md)
- [Asset provenance manifest](data/provenance/hf_neuro_dandi_asset_manifest.csv)
- [Pseudonymised cell/donor manifest](data/provenance/hf_neuro_dandi_cell_donor_manifest.csv)
- [Roadmap](docs/ROADMAP.md)
- [Research charter](docs/RESEARCH_CHARTER.md)
- [HF-NEURO research plan](docs/HF_NEURO_RESEARCH_PLAN.md)
- [Systems architecture](docs/SYSTEMS_ARCHITECTURE.md)
- [Whole-organism and future-human architecture](docs/HF_ORGANISM_N1_WHOLE_BODY_ARCHITECTURE.md)
- [Physiological state interface](docs/HF_ORGANISM_N2_STATE_INTERFACE.md)
- [Cross-system coupling contracts](docs/HF_ORGANISM_N3_COUPLING_CONTRACTS.md)
- [Multi-rate scheduler](docs/HF_ORGANISM_N4_MULTIRATE_SCHEDULER.md)
- [N5 cardiorespiratory and cardiorenal evidence audit](docs/HF_ORGANISM_N5_EVIDENCE_AUDIT.md)
- [N5.2 respiratory gas-exchange reference](docs/HF_ORGANISM_N5_2_RESPIRATORY_REFERENCE.md)
- [N5.3 Windkessel cardiovascular reference](docs/HF_ORGANISM_N5_3_WINDKESSEL_REFERENCE.md)
- [N5.4 renal mass-balance reference](docs/HF_ORGANISM_N5_4_RENAL_MASS_BALANCE.md)
- [Validation and evidence policy](docs/VALIDATION_AND_EVIDENCE_POLICY.md)

## Run the web application

    python -m venv .venv
    pip install -r requirements.txt
    uvicorn backend.main:app --reload

Open http://127.0.0.1:8000, the research dashboard at http://127.0.0.1:8000/laboratory, and API documentation at http://127.0.0.1:8000/docs.

## Run the desktop shell

    pip install -r requirements-desktop.txt
    python desktop.py

## Run tests

    pip install -r requirements-dev.txt
    python -m compileall -q backend scripts desktop.py
    python -m pytest -q

GitHub Actions compiles Python and runs the complete test suite. Software tests verify code behaviour against fixtures and specified equations; they do not establish biological validity.

## Run the HF-NEURO NWB audit (optional)

PyNWB is optional and is not needed for the main application or normal tests:

    pip install -r requirements-neurodata.txt

Download an exact DANDI version/asset using the [official DANDI download instructions](https://docs.dandiarchive.org/user-guide-using/accessing-data/downloading/). Check the release status, licence and permitted reuse first. Example candidate asset from DANDI:000228:

    dandi download https://api.dandiarchive.org/api/dandisets/000228/versions/0.260829.2040/assets/3b989677-8749-4aaa-b32a-f6006b12a697/download/

Then provide the downloaded local path, exact version and asset UUID:

    python scripts/hf_neuro_nwb_audit.py path/to/asset.nwb --dandiset-id 000228 --version 0.260829.2040 --version-doi https://doi.org/10.48324/dandi.000228/0.260829.2040 --license CC-BY-4.0 --access-information OpenAccess --asset-id 3b989677-8749-4aaa-b32a-f6006b12a697 --output reports/nwb-audit.json --csv-output reports/nwb-audit.csv

The reviewed DANDI version is marked DRAFT in archive metadata. Re-check before use. The asset above is a manifest entry, not an asset already downloaded or inspected by the project. See [NWB workflow documentation](docs/HF_NEURO_NWB_INGESTION_QC.md).

## Scientific status and limitations

HF-DOB 0.4 remains a computational research prototype, not a validated human digital twin. The existing neural simulation uses classical squid giant-axon parameters. The NWB tool is a first-pass inventory and bounded QC helper; it does not make final cell-eligibility decisions, de-identify donors, resolve ethical permissions, fit models, extract final electrophysiological features, or validate human neurons. The project does not model memory, reasoning, cognition or consciousness.

No result should be used for diagnosis, treatment, clinical decisions or prediction of an individual's health. Passing software tests is not physiological validation. Human neuronal modelling remains blocked until the exact dataset version and reuse terms are reviewed, at least one real NWB asset is inspected, donor/cell grouping and protocols are verified, and dataset-specific QC rules are frozen.

Do not describe simulated branches as new species without appropriate evidence. Do not claim exact prediction of deep-time evolution or consciousness from a simulation.
