# HOMO FUTURUS / HF-DOB Roadmap

## 0.1 — Initial scaffold
- Reference-organism profile scaffold.
- Abstract single-allele population simulation.
- Web and desktop entry points.

## 0.2 — Cardiovascular foundation
- Transparent steady-state cardiovascular approximation.
- Explicit equations, units, input ranges, limitations and automated tests.

## 0.3 — Multidisciplinary architecture and brain-first foundation
- Research charter and multiscale interface principles.
- HF-NEURO classical Hodgkin–Huxley squid giant-axon reference model.
- HF-CHEM generic deterministic mass-action engine.
- HF-THERMO lumped energy-balance primitive.
- HF-CORE provenance metadata and research documentation.
- Research laboratory UI, API, evidence policy and experiment protocols.

## 0.4 — Evidence-backed human neuroscience

### 0.4a — Dataset and simulator desk audit
- Audit public human electrophysiology cohorts, archive release states, access information and simulator options.
- Define the donor-grouped benchmark protocol before model fitting.

### 0.4b — NWB ingestion and first-pass QC software
- Implement optional PyNWB file inventory and provenance capture.
- Record DANDI version DOI, asset UUID, file checksum, subject metadata, NWB series, units, timebase and electrode fields.
- Add bounded descriptive signal QC, JSON/CSV reporting and synthetic-fixture tests.
- Status: software implemented, synthetic-tested and run against real DANDI:000636 assets.

### 0.4c — Empirical asset inspection and cohort reconciliation
- Completed: two initial DANDI:000636 NWB 2.3.0 assets parsed and crosswalked to Allen metadata.
- Completed: full 706-asset manifest retrieval and provisional crosswalk; 690 specimen IDs and 102 donors mapped, 16 assets unmatched, one duplicate metadata row group safely collapsed.
- Completed: external full-file audit identifies the DANDI `numberOfCells=616` as a metadata error; 706 one-cell NWB assets include 690 Allen-linked and 16 unlabelled files. Among linked files, 684 have `Has_ephys=TRUE`, 6 have `FALSE`; 704 ephys-positive Allen rows are not all represented in this DANDI version.
- Completed: 109 archive subject folders are not equivalent to 109 donor IDs; 102 donor IDs appear in the mapped QC-positive subset.
- Completed: sampling-rate audit reports 625 assets at 50 kHz only, 78 at 200 kHz only, one mixed 25/50 kHz, one mixed 50/200 kHz, and one unresolved. This requires protocol review; it is not an automatic exclusion.
- Open: confirm dataset version/release status and reuse terms with maintainers; manually adjudicate the sampling-rate/protocol differences and unmatched assets.

### 0.4c.2 — HF-NEURO N2.2 dataset/simulator decision update (2026-12-10)
- Added DANDI:000023 human cortical Patch-seq as a high-priority alternative pilot (318 files, 56 subjects in archive metadata; reviewed version remains DRAFT).
- Explicitly excluded DANDI:000108 from electrophysiology because its current metadata describes human-brain light-sheet imaging, not ephys.
- Reaffirmed DANDI:000636 as the technically inspected pilot while preserving unresolved cohort count and donor-crosswalk discrepancies.
- Re-audited NEURON, Arbor and Brian2 roles/licences; no simulator dependency added.
- Froze operational benchmark gates for version pinning, human-data reuse review, cell/donor identity, protocol QC, donor-grouped splits, features, metrics and interpretation.
- No new model/data code was scientifically justified; preserve the existing tested NWB tooling.
- Report: [N2.2 dataset and simulator decision](HF_NEURO_N2_2_DATASET_SIMULATOR_DECISION_2026-12-10.md).
- Remaining blocker: both leading DANDI versions are DRAFT; reuse/ethics review, cohort reconciliation and protocol-specific manual QC remain incomplete.

### 0.4d — Human neuronal benchmark (blocked)
- Reproduce core electrophysiology features independently (e.g. IPFX) with explicit protocol handling.
- Implement passive and reduced baselines, then detailed human-cell models only where morphology and channel parameters are sourced.
- Use donor-level held-out evaluation, uncertainty, baseline comparisons and independent review.
- Add synapses and small circuits only after isolated model benchmarks.

### 0.4e — Open-world universe ontology and multiphysics contract
- Added extensible entity/interaction registry spanning subatomic through cosmic scales.
- Added SI base-dimension algebra, typed quantities, evidence/provenance requirements and registry validation.
- Added explicit registered-unit conversion with uncertainty propagation and dimensional rejection.
- Added a generic conservation residual evaluator for declared signed external exchange.
- Added API endpoints `GET /api/universe/ontology`, `POST /api/physics/convert` and `POST /api/physics/conservation-balance`.
- Added explicit coverage map for mathematics, physics, chemistry, thermodynamics, biology, genetics, neuroscience, physiology, ecology, Earth science, astronomy/cosmology and AI.
- Remaining: affine unit conversions, richer typed relation semantics beyond the starter parent field, equation/solver registry, domain-specific balance laws and automated flux extraction, and cross-scale coupling scheduler.


### 0.4f — Unit-aware mathematical integration engine
- Added SI-normalised state variables and derivative dimension contracts.
- Added fixed-step classical RK4 integration with explicit time-grid and finite-value validation.
- Added analytic exponential-decay benchmark and step-halving convergence test.
- Added solver documentation and limitations.
- Remaining: adaptive error control, stiffness-aware methods, equation registry, boundary-condition metadata and solver selection.


### 0.4g — Scientific equation metadata registry
- Added typed equation specifications with symbolic form, state variables, parameters, units, assumptions, validity domains and solver compatibility.
- Added evidence/provenance rules and registered-unit validation.
- Added curated equation metadata API at `GET /api/universe/equations`.
- Seeded only a first-order decay analytic benchmark; no empirical biological claim is implied.
- Remaining: equation-to-implementation binding, broader curated equations, parameter provenance/calibration, boundary-condition contracts and independent model validation.

### 0.4h — Whole-organism and future-human system atlas
- Added a machine-readable atlas of 21 whole-organism system domains and 16 explicit coupling interfaces.
- Added the `GET /api/organism/systems` endpoint and registry integrity tests.
- Documented a whole-organism layered architecture and future-human trait evidence policy.
- Explicitly separate reference human biology, comparative evidence, acclimatisation, development, medical intervention, engineering and speculative evolutionary scenarios.
- Remaining: common state/interface contracts and independently validated subsystem models.


### 0.4i — Shared physiological state and interface contract
- Added 18 typed cross-system physiological variables with owning systems, compartments, dimensions, units and temporal-scale classes.
- Added explicit physiological unit conversions, including bpm, breaths/min, mmHg, mV, L/min, mL/min and mmol/L.
- Added evidence/provenance-aware observation and state-frame validation with SI-normalised output.
- Added `GET /api/organism/state-schema` and `POST /api/organism/validate-state`.
- Remaining: model-specific reference ranges where justified, richer uncertainty/covariance contracts, spatial coordinates, asynchronous multi-rate coupling and validated subsystem equations.


### 0.4j — Explicit cross-system coupling contracts
- Added typed source/target systems and state-variable mappings.
- Added unit/dimension, ownership, delay and evidence/provenance validation.
- Added temporal policy metadata and reference autonomic, neuroendocrine, respiratory, renal, metabolic, lactate and thermoregulatory interfaces.
- Added `GET /api/organism/coupling-schema`.
- Remaining: multi-rate scheduler, interpolation/event execution, delay handling, feedback stability analysis and validated quantitative transfer functions.


### 0.4k — Deterministic multi-rate process scheduler
- Added interval/phase-based process registration with explicit read/write variable and system ownership contracts.
- Added immutable snapshot semantics for simultaneous processes and atomic updates.
- Added deterministic event logs, single-writer enforcement, dimensional validation and event limits.
- Added synthetic fast/slow scheduler benchmarks.
- Remaining: interpolation/stale-data policies, event queue, explicit delay handling, adaptive integration and coupled-system stability benchmarks.


### 0.5a — HF-ORGANISM N5 evidence and model-selection audit
- Audited candidate cardiovascular 0D/1D, integrated cardiorespiratory, respiratory gas-exchange and renal transport model families.
- Recorded CellML/Physiome and HumMod as model-discovery/comparison resources; reuse requires per-model rights and provenance review.
- Documented MIMIC-IV credentialing/DUA constraints and the distinction between observational datasets and mechanistic equation sources.
- Defined an equation/parameter registry gate, independent component benchmarks, uncertainty analysis and coupled-system validation ladder.
- No new physiological equation or clinical dataset has been enabled or ingested.
- Next: add sourced respiratory state variables and implement a minimal analytic gas-exchange reference component with explicit assumptions and unit tests.


### 0.5b — HF-ORGANISM N5.2 respiratory analytic reference
- Added alveolar ventilation relation, humidified inspired oxygen pressure and simplified alveolar gas equation with explicit STPD/BTPS and pressure assumptions.
- Added API `POST /api/respiratory/gas-exchange-reference`.
- Extended state schema with eight respiratory/gas-exchange variables.
- Added analytic, domain-validation and API tests.
- Remaining: dead-space partition, V/Q distribution, gas diffusion, haemoglobin oxygen carriage, respiratory mechanics and dynamic control; these require separate sourced models and validation.


### 0.5c — HF-ORGANISM N5.3 two-element Windkessel reference
- Added an exact periodic steady-state solution of a two-element arterial resistance/compliance compartment with prescribed rectangular ejection flow.
- Added pressure waveform, systolic/diastolic/pulse pressure and cardiac output/mean-pressure consistency checks.
- Added `POST /api/cardiovascular/windkessel` and analytic tests.
- Remaining: realistic ventricular ejection waveform, multi-compartment vascular beds, pulmonary circulation, autoregulation, baroreflex and parameter validation against external datasets.


### 0.5d — HF-ORGANISM N5.4 renal solute mass-balance reference
- Added explicit filtered-load and urinary-excretion accounting with unit conversion from mL/min × mmol/L to mmol/min.
- Added net tubular reabsorption/secretion residual and fractional excretion with correct zero-filtered-load handling.
- Added API `POST /api/renal/solute-balance`, renal state variables and analytic edge-case tests.
- Remaining: nephron segment transport, renal blood-flow autoregulation, tubuloglomerular feedback, medullary concentration, sodium/water balance and hormonal regulation.

## 0.5 — Whole-body physiology and multiscale coupling
- Build respiratory, renal, endocrine, immune, digestive, metabolic, reproductive, musculoskeletal and other peripheral modules.
- Integrate neural-autonomic, neuroendocrine, neuroimmune, sensory, gut-brain and brain–body couplings.
- Establish shared physiological state, compartments, time scales, units, provenance and uncertainty contracts.
- Validate subsystem models independently before coupled simulations; check stability, sensitivity and conservation where applicable.

## 0.6 — Molecular systems, genetics and AI
- Curated molecular reaction and gene-regulatory models.
- Genotype and expression provenance; cautious links to cellular phenotypes.
- Hybrid AI benchmarks against mechanistic and statistical baselines.

## 0.7 — Spatial, geophysical and multidimensional simulation
- Geometry-aware tissue/organ models where data and equations support them.
- Multiphysics, reaction-diffusion and biomechanics.
- Extend spatial models to planetary/environmental domains only with suitable boundary conditions and validation.

## 0.8 — Population, ecology and evolutionary scenarios
- Multiple simulated individuals and populations.
- Mutation, recombination, drift, selection, migration, demographic history and environmental assumptions.
- Uncertainty-aware conditional scenarios.

## 0.9 — Broader physical universe interfaces
- Domain-specific adapters for atomic/molecular, materials, planetary, stellar and large-scale physical models.
- Explicit separation between established physics solvers, approximate models and speculative hypotheses.
- No single universal equation or all-purpose solver is assumed.

## 1.0 — Integrated research environment
Release only after subsystem-specific benchmarks, independent validation, reproducible provenance, software-quality checks, expert review and clear intended-use limitations.

The roadmap is a research sequence, not a guarantee of completion dates or results. The project is not a complete model of the universe, a validated digital human, a whole-brain emulation or a predictive theory of future evolution.
