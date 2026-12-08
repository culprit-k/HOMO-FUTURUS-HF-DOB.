# HOMO FUTURUS / HF-DOB development roadmap

## Release principles

- Evidence before visual complexity.
- Every model variable must have a definition, unit, source and provenance.
- Distinguish observations, assumptions, fitted parameters, simulated values and speculative scenarios.
- A passing software test is not biological validation.
- Do not describe a simulated branch as a new species without evidence of lineage divergence and reproductive isolation.

## HF-DOB 0.1 — scaffold

- Browser and desktop entry points
- Reference organism profile scaffold
- Abstract, seeded single-allele population simulation
- Basic API, tests and scientific limitations

## HF-DOB 0.2 — cardiovascular foundation

- Transparent steady-state hemodynamic model
- HR, SV, SVR, CVP and arterial compliance inputs
- CO, MAP, pulse pressure and approximate SBP/DBP outputs
- Interactive parameter controls and output visualisation
- Equations, units, limitations, tests and validation plan

Status: prototype implementation. Independent physiological validation remains outstanding.

## HF-DOB 0.3 — respiratory and renal coupling

Proposed modules:
- Respiratory: ventilation, gas exchange and oxygen transport with clearly stated simplifications.
- Renal: filtration and fluid/electrolyte balance at a defensible model scale.
- Explicit interfaces for volume status, acid-base balance and oxygen delivery.
- Unit-aware state variables and conservation checks.

## HF-DOB 0.4 — molecular and cellular integration

- Curated pathway models (SBML/CellML where appropriate)
- Provenance-linked molecular parameters
- Cell/tissue models only where data and validation support them
- No unsupported direct genotype-to-organ-function claims

## HF-DOB 0.5 — population and evolutionary layer

- Multiple virtual individuals and population structure
- Mutation, drift, selection, migration and demographic histories
- Scenario definitions with explicit assumptions
- Uncertainty intervals and sensitivity analysis
- Separate evidence-supported and speculative scenario labels

## HF-DOB 1.0 — integrated research environment

Release only after:
- Reproducible installation and automated CI
- Versioned datasets and parameter provenance
- Independent validation reports for each included subsystem
- Documented model limitations and intended-use statement
- External review and replication
