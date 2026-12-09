# HF-ORGANISM N5 — Cardiorespiratory and cardiorenal evidence audit

**Status:** literature and model-selection audit; no new physiological equation is enabled by this milestone.  
**Branch:** `research/hf-organism-n5-physiology-audit`  
**Scope:** cardiovascular, respiratory, renal, endocrine regulation and their interfaces.

## 1. Decision summary

Do not replace the current cardiovascular module yet. It is a transparent steady-state algebraic teaching approximation. It is useful as a baseline and unit-test fixture, but it does not represent beat-to-beat dynamics, ventricular mechanics, pulmonary circulation, regional perfusion, baroreflexes or autoregulation.

The evidence supports a staged model strategy:

1. Preserve the current algebraic cardiovascular snapshot as the **baseline**.
2. Select a documented 0D cardiovascular model with explicit compliance, resistance, pressure/flow compartments and a stated validity domain.
3. Develop a respiratory gas-exchange component from mass-balance equations, then add pulmonary mechanics and control only when the parameterisation is documented.
4. Treat renal filtration, tubular transport and whole-kidney pressure/volume regulation as separate model layers; do not compress nephron transport into a single unqualified GFR equation.
5. Couple these modules only after each passes independent tests and unit/conservation audits.

A published model is a candidate, not an automatically reusable implementation. Every candidate requires source-code availability, licence, parameter provenance, species, population, assumptions and validation review.

## 2. Candidate literature and model assets

| Domain | Candidate evidence | What it supports | Limitations / decision |
|---|---|---|---|
| Cardiovascular | Shi, Lawford & Hose (2011), review of 0D/1D blood-flow models. DOI: 10.1186/1475-925X-10-33 | Taxonomy of lumped and 1D models, boundary conditions, vessel properties, neuroregulation and multiscale interfaces. | Use to select model structure; review does not supply one universal best model. |
| Cardiovascular + respiratory | Albanese et al. (2016), integrated cardiopulmonary model. DOI: 10.1152/ajpheart.00230.2014 | Coupled circulation, respiratory mechanics, alveolar/tissue gas exchange and short-term neural control; published comparison against human/animal literature. | Strong architectural candidate. Reproduction requires full equations, parameter tables, validation paper and reuse/licence review. |
| Cardiorespiratory exercise | Sarmiento et al. (2021), integrated rest/exercise model. DOI: 10.1152/ajpheart.00074.2020 | Explicit comparison with CPET observations from 30 healthy male volunteers and comparison to other models in steady and transient states. | Cohort is narrow (healthy men); not a general population validation. Treat as a benchmark reference, not a universal human parameter set. |
| Respiratory gas exchange | Wang et al. (2020), alveolar equations derived from mass balance. DOI: 10.1152/advan.00064.2019 | Derivation and interpretation of alveolar ventilation and alveolar gas equations. | Good first analytic benchmark; assumptions and unit conventions must be explicit. |
| Respiratory mechanics | Jbaily, Frank & Szeri (2020), pulmonary mechanics and gas exchange framework. DOI: 10.1016/j.ijengsci.2020.103276 | Alveolar gas, capillary perfusion, surfactant and pleural mechanics in a mathematical framework. | More complex research candidate; not the first implementation target. |
| Renal transport | Layton (2013), mathematical modelling of kidney transport. DOI: 10.1002/wsbm.1232 | GFR and renal blood-flow regulation, tubuloglomerular feedback, myogenic response, urine concentration, epithelial transport and renal oxygen. | Review maps a model family; individual models have distinct assumptions and species. |
| Human nephron | Layton & Layton (2019), computational human nephron transport model. PMCID: PMC6405173 | Human nephron epithelial transport from Bowman space to papillary tip; coupled ODE/algebraic system and solute/water fluxes. | Steady-state nephron-scale model, not whole-kidney systemic regulation. Verify implementation and reuse terms. |
| Whole-kidney regulation | Moss & Thomas (2014), hormonal salt/water excretion and pressure natriuresis. DOI: 10.1152/ajprenal.00089.2013 | Lumped nephron model with tubular/vascular hormonal regulation; reported comparison with experimental rat conditions. | Species is rat; do not relabel parameters as human. Useful for mechanism/structure comparison. |
| Renal uncertainty | Weinstein (2003), renal fluid/electrolyte transport model uncertainty. DOI: 10.1152/ajprenal.00330.2002 | Documents uncertainty in tubular transport mechanisms and parameter assignments. | Requires explicit uncertainty and sensitivity treatment; avoid false precision. |
| Renal open implementation candidate | 2022 modular proximal convoluted tubule model, PMCID: PMC9648790 | Reusable Python implementation and reproducibility/sensitivity-analysis orientation. | Audit repository version, licence, dependencies, model species/segment and benchmark files before reuse. |

## 3. Model repository audit

### CellML / Physiome Model Repository

The CellML Model Repository contains curated descriptions of published models, including cardiovascular circulation, endocrine, ion transport, metabolism, electrophysiology and other categories. It is a discovery and provenance resource, not a blanket licence to reuse every model.

Required checks before importing any model:
- Permanent model URI and exact revision/commit.
- Original publication and model documentation.
- Model status and curator notes.
- Model-specific copyright/licence and attribution requirements.
- Units, initial conditions, parameter sources and solver assumptions.
- Reproduction of at least one published reference output.

Repository: https://models.cellml.org/cellml  
Model catalogue: https://www.cellml.org/model/index

### HumMod and other integrative models

HumMod is a documented integrative physiology environment with thousands of variables spanning cardiovascular, respiratory, renal, neural, endocrine and metabolic physiology. It is a useful scope comparator. Its software/data reuse terms and executable compatibility must be independently reviewed before any integration; do not copy model equations or parameter tables without rights and attribution review.

Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC3082131/

## 4. Dataset strategy and access constraints

| Resource | Potential use | Access / governance |
|---|---|---|
| PhysioNet database catalogue | Discover signal and clinical datasets for external validation. | Each dataset has its own access policy; inspect the exact dataset page and terms. |
| MIMIC-IV | Retrospective hospital observations for carefully scoped external checks, not as a source of mechanistic equations. | Credentialing, human-subjects training and a dataset-specific Data Use Agreement are required. |
| CPET published cohorts | Rest/exercise respiratory and cardiovascular trajectories. | Prefer the exact published cohort/model supplementary data where reuse is permitted; do not assume raw patient-level data are public. |
| Synthetic analytic fixtures | Unit tests, conservation, known steady states, limiting cases and solver convergence. | No human data; must not be described as biological validation. |

MIMIC access guide: https://mimic.mit.edu/docs/faq/how-to-get-access.html  
PhysioNet database catalogue: https://physionet.org/about/database/

No clinical dataset is being downloaded or ingested in N5. Dataset selection, ethics, licensing, cohort representativeness and intended use remain separate gates.

## 5. Proposed implementation sequence

### N5.1 — Equation and parameter provenance
Create an equation registry entry for each selected subsystem equation. Each entry must contain:
- Stable equation ID and mathematical expression.
- State variables, parameters, units and SI dimensions.
- Source citation for the equation and each nontrivial parameter.
- Species/population, life stage and physiological condition.
- Assumptions, boundary/initial conditions and validity domain.
- Evidence class, uncertainty and implementation status.

### N5.2 — Independent component baselines
- Cardiovascular: add a documented Windkessel/0D candidate only after model selection; retain the existing snapshot as baseline.
- Respiratory: begin with mass-balance alveolar ventilation and alveolar gas equations; define inspired gas, humidity, respiratory quotient and pressure conventions explicitly.
- Renal: begin with a deliberately simple filtration/clearance bookkeeping component only after defining plasma flow, filtration fraction, units and boundary conditions. Keep tubular transport and pressure-natriuresis as separate later layers.
- Endocrine: do not add RAAS/vasopressin dynamics until their state variables, delays, parameter sources and feedback structure are sourced.

### N5.3 — Verification and validation ladder
1. Unit tests for dimensions, unit conversion, non-finite inputs and parameter domains.
2. Analytic limiting cases and conservation/bookkeeping identities.
3. Reproduction of published model reference cases.
4. Sensitivity and uncertainty analysis.
5. Time-step / solver convergence and stability tests for dynamic models.
6. External comparison against appropriately licensed human or experimental data.
7. Only then, coupled subsystem experiments.

### N5.4 — Coupled-system integration
Use N1–N4 contracts, but extend the state schema before connecting modules. Required candidate state variables include alveolar ventilation, minute ventilation, arterial CO2 partial pressure, blood oxygen content, renal plasma flow, filtration fraction, extracellular-fluid volume, urine sodium concentration and hormone concentrations. Do not infer missing values or use surrogate variables without explicit mapping.

## 6. Explicit stop conditions

Do not:
- Claim clinical validation from synthetic tests or one narrow cohort.
- Treat rat renal parameters as human values.
- use a CellML/HumMod model without model-specific licence review.
- Treat MIMIC as open access or bypass credentialing/DUA.
- Couple modules when units, compartments, time scales or conservation terms do not match.
- Add speculative future-human traits to the baseline reference physiology.
- Enable a subsystem by default when its equations, parameters or benchmark evidence are incomplete.

## 7. N5 audit outcome

**Ready to proceed:** build a small, auditable respiratory gas-exchange reference component and a documented cardiovascular 0D candidate comparison, with analytic tests first.

**Not ready:** a fully coupled cardiorespiratory–renal–endocrine simulation. The available literature establishes promising model families, but implementation-level equations, parameter provenance, rights and reproducibility still need to be audited individually.

This audit is a model-selection record, not a systematic review or clinical validation study.
