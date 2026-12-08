# HOMO FUTURUS — HF-DOB 0.2

**Digital Organism Builder:** an evidence-aware, multiscale computational research prototype for modelling selected aspects of human biology and conditional human-descended evolutionary scenarios.

## Current capabilities

### HF-DOB 0.1 foundation
- Modern *Homo sapiens* reference-profile scaffold.
- Separate abstract simulated-descendant population.
- Seeded, simplified Wright–Fisher-style single-allele simulation.
- Browser interface and optional desktop shell.

### HF-DOB 0.2 cardiovascular subsystem
- Interactive inputs for heart rate, stroke volume, systemic vascular resistance, central venous pressure and arterial compliance.
- Calculated cardiac output, mean arterial pressure, approximate pulse pressure and rough systolic/diastolic estimates.
- Explicit equations, units, warnings, assumptions and limitations.
- Automated tests for arithmetic, input validation and selected directional relationships.

## Run as web app

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn backend.main:app --reload
```

Open http://127.0.0.1:8000

## Run as desktop app

```bash
pip install -r requirements-desktop.txt
python desktop.py
```

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

## Continuous integration

GitHub Actions compiles the Python modules and runs the automated test suite on pushes and pull requests to `main`.

## API endpoints

- `GET /api/health`
- `GET /api/reference-organism`
- `POST /api/simulate`
- `POST /api/cardiovascular`

## Scientific status and intended use

HF-DOB 0.2 is a software and physiology teaching/research prototype. Its cardiovascular subsystem is a steady-state lumped-parameter approximation, not a validated patient-specific digital twin. Estimated SBP/DBP are especially simplified. It is not for diagnosis, treatment, clinical decision-making or prediction of an individual's health.

Passing software tests verifies implementation behaviour against stated equations; it does not establish physiological validity. Independent benchmarking, external validation, uncertainty analysis and model review remain outstanding. See [the cardiovascular model specification](docs/CARDIOVASCULAR_MODEL.md), [validation plan](docs/VALIDATION_PLAN.md), [development roadmap](docs/ROADMAP.md), [research governance](docs/RESEARCH_GOVERNANCE.md) and [data provenance template](docs/DATA_PROVENANCE_TEMPLATE.md).

## Roadmap

- **0.3:** respiratory and renal subsystems with explicit physiological coupling.
- **0.4:** provenance-linked molecular and cellular integration.
- **0.5:** multi-individual population and evolutionary simulation.
- **1.0:** integrated, reproducible research environment after independent validation gates.

Never promote an illustrative module to evidence-backed status without source provenance, documented assumptions, tests and independent validation.
