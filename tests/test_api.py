from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def test_health_reports_hf_dob_04():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["version"] == "0.4.0"


def test_laboratory_route_serves_dashboard():
    response = client.get("/laboratory")
    assert response.status_code == 200
    assert "Digital Organism Builder" in response.text


def test_cardiovascular_endpoint_default_values():
    response = client.post("/api/cardiovascular", json={})
    assert response.status_code == 200
    payload = response.json()
    assert payload["model_version"] == "0.2.0"
    assert payload["outputs"]["cardiac_output_l_min"] == 4.9
    assert payload["outputs"]["mean_arterial_pressure_mmhg"] == 93.2


def test_cardiovascular_endpoint_rejects_out_of_range_input():
    response = client.post("/api/cardiovascular", json={"heart_rate_bpm": 5})
    assert response.status_code == 422


def test_hodgkin_huxley_api_returns_canonical_model():
    response = client.post("/api/neuroscience/hodgkin-huxley", json={})
    assert response.status_code == 200
    assert response.json()["model"] == "classical_hodgkin_huxley_single_compartment"
    assert response.json()["scientific_status"] == "canonical_reference_model_not_human_neuron"


def test_hodgkin_huxley_api_rejects_window_after_duration():
    response = client.post("/api/neuroscience/hodgkin-huxley", json={
        "duration_ms": 10, "stimulus_start_ms": 7, "stimulus_end_ms": 12
    })
    assert response.status_code == 422


def test_thermodynamics_api_returns_energy_balance():
    response = client.post("/api/thermodynamics/energy-balance", json={"duration_s": 10, "dt_s": 1})
    assert response.status_code == 200
    assert response.json()["model"] == "single_compartment_open_system_energy_balance"


def test_chemistry_api_returns_mass_action_trajectory():
    payload = {
        "species": ["A", "B"], "stoichiometry": [[-1], [1]],
        "reactant_orders": [[1], [0]], "rate_constants": [0.5],
        "initial_concentrations_mol_l": [1, 0], "duration_s": 1, "dt_s": 0.01,
    }
    response = client.post("/api/chemistry/mass-action", json=payload)
    assert response.status_code == 200
    assert response.json()["concentrations_mol_l"][-1][1] > 0


def test_chemistry_api_rejects_incompatible_matrix_dimensions():
    payload = {
        "species": ["A", "B"], "stoichiometry": [[-1]],
        "reactant_orders": [[1]], "rate_constants": [0.5],
        "initial_concentrations_mol_l": [1, 0], "duration_s": 1, "dt_s": 0.01,
    }
    response = client.post("/api/chemistry/mass-action", json=payload)
    assert response.status_code == 422
