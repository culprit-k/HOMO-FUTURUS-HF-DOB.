# HOMO FUTURUS — HF-DOB 0.1

Hybrid Digital Organism Builder prototype.

## What this prototype does
- Provides a modern *Homo sapiens* reference-profile scaffold.
- Represents a separate simulated descendant population.
- Runs a seeded, simplified Wright–Fisher-style single-allele simulation.
- Visualises the reference anatomy and abstract molecular motifs.
- Runs in a browser or an optional desktop shell.

## Scientific limitations
This is not a validated digital human, clinical model, complete evolutionary simulator, or prediction of future human anatomy. The simulated allele is abstract, the selection parameter is illustrative, and the displayed trait index is synthetic with no biological units. The anatomical graphic is an interface illustration, not a functional anatomical model.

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
The desktop shell uses pywebview and the same local FastAPI application.

## Tests
```bash
pip install -r requirements-dev.txt
pytest
```

## Next gates
- 0.2: integrate one documented physiological subsystem and validate it against an independent benchmark.
- 0.3: add selected molecular/cellular models with provenance and units.
- 0.4: connect validated inherited parameters to validated organism-level traits.
- 0.5: simulate multiple populations and lineage scenarios with uncertainty analysis.

Never promote an illustrative module to evidence-backed status without source provenance, tests and independent validation.
