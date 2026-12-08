from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def test_health_reports_hf_dob_03():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["version"] == "0.3.0"


def test_cardiovascular_endpoint_default_values():
    response = client.post("/api/cardiovascular", json={})
    assert response.status_code == 200
    payload = response.json()
    assert payload["model_version"] == "0.2.0"
    assert payload["outputs"]["cardiac_output_l_min"] == 4.9
    assert payload["outputs"]["mean_arterial_pressure_mmhg"] == 93.2


def test_cardiovascular_endpoint_rejects_out_of_range_input():
    response = client.post(
        "/api/cardiovascular",
        json={"heart_rate_bpm": 5},
    )
    assert response.status_code == 422
