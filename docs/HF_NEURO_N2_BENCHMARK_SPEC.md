# HF-NEURO N2 — Reproducible Human Neuron Benchmark Specification

**Protocol status:** pre-registration draft; four real NWB files have been parsed across ordinary, unmatched and duplicate-metadata cases, and the complete 706-asset DANDI manifest has a provisional Allen crosswalk. The mapping is not reconciled with archive/paper counts; no cohort-level QC, feature extraction, model fitting or benchmark scoring has been performed.  
**Version:** 0.1  
**Date:** 2026-12-09  
**Primary candidate:** DANDI:000636, subject to a stable version and the gates in the dataset audit.

## 1. Research question

Can a specified, source-traceable neuronal model reproduce selected electrophysiological observables from held-out human neuronal recordings under documented current-clamp protocols, with quantified uncertainty and without transferring non-human parameterisations?

This is a cellular electrophysiology question. It does not test memory, reasoning, language, cognition, consciousness, or whole-brain function.

## 2. Analysis unit and cohort

- Primary observational unit: a recorded cell; generalisation unit: human donor/subject.
- Primary cohort candidate: eligible human current-clamp cells in a single frozen DANDI:000636 version.
- Secondary cohorts: DANDI:000228 and DANDI:000337, only after checking donor overlap, protocol compatibility and cell metadata.
- DANDI:001855 and Allen Cell Types are supplementary until anatomical, donor, protocol and licence gaps are resolved.
- Freeze an asset manifest before analysis: Dandiset/version DOI, asset identifier, file path, checksum, NWB version, subject ID (archive pseudonym), cell ID, brain region/layer where available, cell-type annotation and protocol metadata.
- Exclude no cell silently. Record every exclusion and reason in a machine-readable manifest.

## 3. Eligibility and quality-control gates

A recording is eligible for the primary current-clamp analysis only if the NWB asset provides:
1. Human species and traceable Dandiset/version provenance.
2. A current-clamp stimulus series and corresponding response series with interpretable units and sampling rate.
3. Sufficient protocol metadata to identify stimulus amplitude, duration and timing.
4. A stable baseline segment and an identifiable stimulus epoch.
5. Recording-quality metadata sufficient to assess common artefacts (for example, access/series resistance, bridge balance, holding current, seal/recording quality) where reported.

Voltage-clamp records are catalogued separately and are not mixed into current-clamp model-fitting targets. Missing QC fields are reported as missing; do not infer them. Exclusion thresholds must be selected from the actual acquisition protocol/literature and frozen before inspecting model test performance.

## 4. Preprocessing contract

- Preserve raw NWB assets unchanged and compute SHA-256 checksums.
- Parse stimulus and response series using NWB metadata; never infer units from array magnitude.
- Store the original sampling rate and all unit conversions.
- Baseline correction, filtering and spike detection must be deterministic, versioned and documented. Keep an unfiltered path for waveform analyses.
- Do not resample unless required; if resampling is used, record the method and anti-aliasing filter.
- Detect stimulus epochs from NWB stimulus metadata, not hard-coded time windows.
- Preserve per-sweep and per-cell outputs. Do not average across cells before split assignment.
- Produce a QC report with missingness, exclusions, signal ranges and representative traces before model fitting.

## 5. Target observables

Compute only when the recording protocol and signal quality support the measure:

- Resting/baseline membrane potential (mV).
- Input resistance (MΩ), with the current-step range and fitting method stated.
- Membrane time constant (ms), with the response window and model fit stated.
- Action-potential threshold (mV), amplitude (mV), half-width (ms), peak and after-hyperpolarisation.
- Firing rate versus injected current (F–I curve; Hz versus pA).
- Adaptation metrics across repeated spikes or sustained current steps.

Feature definitions, thresholds, filtering and fitting windows must be fixed in the protocol and version-controlled. Report unavailable features rather than filling them with synthetic values.

## 6. Model ladder and comparators

**B0 — Measurement/statistical baseline:** per-cell descriptive features and a passive RC membrane fit where the data support it. This is a baseline, not a complete neuron model.

**B1 — Reduced spiking baseline:** a named integrate-and-fire family (for example, adaptive exponential integrate-and-fire) with equations and parameter bounds explicitly recorded. Fit on training donors only.

**B2 — Conductance-based candidate:** a human-cell-specific conductance model only when the required channel mechanisms, morphology (if multicompartment), temperature and parameter provenance are available. NEURON is the preferred initial detailed simulator. If required inputs are absent, mark B2 as not estimable rather than borrowing squid parameters.

**Reference-only:** the repository's existing classical Hodgkin–Huxley squid giant-axon implementation remains a numerical/reference example. It is not a human baseline and must not be scored as if it were one.

## 7. Data splitting and leakage prevention

- Group all cells and sweeps from a donor in the same fold.
- Primary internal evaluation: leave-one-donor-out outer evaluation on the eligible primary cohort, if the final cohort has enough independent donors and sufficient per-donor data. Report the exact donor count after QC; if too few donors remain, downgrade to exploratory analysis and do not claim population-level generalisation.
- Any hyperparameter selection occurs inside the training donors only (nested grouped validation).
- Do not use secondary Dandisets as independent external validation until donor overlap and cohort independence are checked.
- Freeze and publish the donor-to-fold manifest (using archive pseudonyms) before final test scoring.

## 8. Evaluation metrics

Report per-cell and donor-aggregated metrics with uncertainty intervals. Candidate metrics:

- Feature error: MAE and RMSE for voltage/time/rate observables with physical units.
- Waveform error: RMSE on held-out response windows after a pre-specified alignment procedure.
- Spike output: absolute spike-count error and, only where sampling/protocol permits, spike-time error.
- F–I curve: curve-level error over current amplitudes observed in both train and test conditions.
- Calibration/uncertainty: empirical coverage and interval width for predictive intervals.
- Generalisation: performance by donor, protocol, region and cell annotation where sample sizes permit.

No single metric is sufficient. Report baseline comparisons, confidence intervals, failure cases and per-donor variation. Do not invent numerical acceptance thresholds before the data distribution and measurement resolution are known; preregister thresholds after the QC-only phase and before test evaluation.

## 9. Numerical and software verification

For each implemented model:
- Unit tests for equations, units, input validation and deterministic seeding.
- Time-step convergence and solver comparison where applicable.
- Finite-state checks and explicit failure on unstable integration.
- Parameter-bound and identifiability checks.
- Reproducible environment lock, simulator version and model configuration.
- CI tests use small synthetic fixtures only for software behaviour; synthetic fixtures are never labelled human observations.

## 10. Reproducibility record

Each experiment must record:
- Protocol version and commit SHA.
- Dandiset identifier, exact version DOI, asset IDs and SHA-256 checksums.
- Data access date, licence, citation and ethics/consent review status.
- Python, NWB, pynwb/hdmf, NEURON/Arbor/Brian2 and dependency versions.
- Preprocessing code/configuration, exclusions and QC manifest.
- Donor-grouped split manifest.
- Model equations, parameter values, source and uncertainty.
- Random seeds, compute hardware, run command and output hashes.
- Metrics, uncertainty, ablations, failures and limitations.

## 11. Stop/go criteria

**GO to exploratory fitting only if:** the exact dataset version and licence are confirmed; human provenance and permitted reuse are documented; NWB assets parse; eligible current-clamp protocols and donor identifiers are available; QC/exclusion rules are frozen; and split feasibility is demonstrated.

**GO to an external validation claim only if:** an independent cohort with no donor overlap and compatible measurements is established, the protocol is frozen, and an independent reviewer can reproduce the result.

**STOP / document gap if:** donor identity grouping is unavailable, protocol units are ambiguous, ethical/reuse terms are unresolved, current-clamp stimuli cannot be mapped to responses, or too few independent donors remain.

## 12. Current status

- Dataset desk audit: completed; see [OPEN_HUMAN_NEURON_DATASET_AUDIT.md](OPEN_HUMAN_NEURON_DATASET_AUDIT.md).
- Raw NWB inspection: two DANDI:000636 assets parsed (NWB 2.3.0); 113 legacy SweepTable groups verified (96 current-clamp pairs and 17 voltage-clamp pairs). Table-derived pairings agree with series-level sweep-number checks.
- Subject grouping: two distinct archive-provided NWB subject IDs observed in this two-file sample; original identifiers are omitted from the public report.
- Cell/donor grouping: electrode.cell_id is absent, but the exact NWB session_id → Allen nwb_id crosswalk succeeded for both assets, mapping one specimen/cell and one donor per asset. Each maps to one Has_ephys=TRUE row and one reference electrophysiology feature row (93 columns; 90 non-empty). This is a two-asset pilot manifest, not cohort-wide validation.
- Signal sampling: 2,092,850 bounded strided values sampled; all were finite. NWB conversion/offset metadata were applied before summary calculations.
- QC manifest: two-asset technical report exists; no cohort-wide, donor/cell-level or manually adjudicated QC manifest yet.
- Model fitting: not started.
- Human-cell benchmark results: none.
- Validation level: software/numerical testing of the existing squid reference module only; no human-neuron empirical validation.

## References

- DANDI:000636 — https://dandiarchive.org/dandiset/000636
- DANDI:000228 — https://dandiarchive.org/dandiset/000228
- DANDI:000337 — https://dandiarchive.org/dandiset/000337
- DANDI:001855 — https://dandiarchive.org/dandiset/001855
- NWB — https://www.nwb.org/
- NEURON — https://www.neuronsimulator.org/
- Allen Cell Types — https://celltypes.brain-map.org/


## N2.2 decision addendum (2026-12-10)

See [HF-NEURO N2.2 dataset and simulator decision update](HF_NEURO_N2_2_DATASET_SIMULATOR_DECISION_2026-12-10.md) for the versioned dataset comparison, simulator licence/role audit and operational freeze. DANDI:000023 is added as a high-priority human cortical Patch-seq candidate; DANDI:000108 is explicitly excluded from electrophysiology because it is imaging-only. DANDI:000636 remains the technically inspected pilot, but its cohort reconciliation gaps remain open.

No human-cell model fitting is authorised by this addendum. The reviewed DANDI:000023 and DANDI:000636 versions are DRAFT, and source-document reuse review, donor overlap, full identity reconciliation and protocol-specific manual QC remain prerequisites. The benchmark must stop if any of those gates cannot be satisfied. No cognition, consciousness, whole-brain or clinical claim is in scope.
