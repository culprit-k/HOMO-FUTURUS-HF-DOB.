# Contributing to HOMO FUTURUS / HF-DOB

Before changing a model, define the research question, intended use, species, biological scale, observable, state variables, units, parameter provenance, assumptions, failure modes and validation plan.

Code requirements:
- Keep scientific equations separate from API/UI code.
- Use deterministic seeds where randomness is involved.
- Validate inputs and return informative errors.
- Add unit, regression, conservation, convergence and API tests as appropriate.
- Do not silently clip or transform values without documenting it.
- Run compileall and the full pytest suite before submitting.

A passing test does not validate biology. Do not claim "validated", "predictive", "human brain model", consciousness, digital twin or new species unless the relevant evidence and review gates have been met.
