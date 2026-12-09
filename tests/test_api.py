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


def test_physics_unit_conversion_endpoint_converts_units_and_uncertainty():
    response = client.post("/api/physics/convert", json={
        "value": 125, "source_unit": "cm", "target_unit": "m", "uncertainty": 2
    })
    assert response.status_code == 200
    assert response.json()["value"] == 1.25
    assert response.json()["uncertainty"] == 0.02


def test_physics_unit_conversion_rejects_incompatible_dimensions():
    response = client.post("/api/physics/convert", json={
        "value": 1, "source_unit": "kg", "target_unit": "m"
    })
    assert response.status_code == 422


def test_physics_conservation_balance_endpoint_checks_open_system_accounting():
    response = client.post("/api/physics/conservation-balance", json={
        "initial_value": 1, "initial_unit": "kg",
        "final_value": 1200, "final_unit": "g",
        "net_external_change": 0.2, "external_unit": "kg"
    })
    assert response.status_code == 200
    assert response.json()["passed"] is True
    assert abs(response.json()["residual_si"]) < 1e-12


def test_physics_conservation_balance_endpoint_reports_failed_balance():
    response = client.post("/api/physics/conservation-balance", json={
        "initial_value": 1, "initial_unit": "kg",
        "final_value": 1.5, "final_unit": "kg",
        "net_external_change": 0.2, "external_unit": "kg"
    })
    assert response.status_code == 200
    assert response.json()["passed"] is False


def test_universe_equations_endpoint_returns_curated_metadata():
    response = client.get("/api/universe/equations")
    assert response.status_code == 200
    payload = response.json()
    assert payload["equation_count"] == 1
    assert payload["equations"][0]["equation_id"] == "first_order_decay"
    assert "assumptions" in payload["equations"][0]
    assert "validity_domain" in payload["equations"][0]


def test_whole_organism_systems_endpoint_includes_brain_and_peripheral_systems():
    response = client.get("/api/organism/systems")
    assert response.status_code == 200
    payload = response.json()
    assert payload["audit"]["system_count"] >= 20
    ids = {item["system_id"] for item in payload["systems"]}
    assert {"nervous", "cardiovascular", "respiratory", "immune_lymphatic",
            "digestive", "renal_urinary", "reproductive", "genetic_epigenetic"} <= ids
    assert payload["species_context"]["reference"] == "Homo sapiens"
    assert "not evolutionary predictions" in payload["species_context"]["warning"]


def test_organism_state_schema_endpoint_lists_unit_aware_variables():
    response = client.get("/api/organism/state-schema")
    assert response.status_code == 200
    payload = response.json()
    assert payload["variable_count"] >= 18
    assert "heart_rate" in {item["variable_id"] for item in payload["variables"]}


def test_organism_state_validation_endpoint_normalises_units_and_checks_provenance():
    response = client.post("/api/organism/validate-state", json={
        "organism_id": "synthetic-subject-001",
        "species": "Homo sapiens",
        "life_stage": "adult",
        "time_s": 10,
        "observations": [{
            "variable_id": "heart_rate",
            "value": 72,
            "unit": "bpm",
            "uncertainty": 1,
            "evidence": "measured",
            "measurement_method": "synthetic_fixture",
            "time_s": 9,
            "provenance": "synthetic test fixture"
        }]
    })
    assert response.status_code == 200
    assert response.json()["observations"][0]["value_si"] == 1.2

    invalid = client.post("/api/organism/validate-state", json={
        "organism_id": "synthetic-subject-001",
        "species": "Homo sapiens",
        "life_stage": "adult",
        "time_s": 10,
        "observations": [{
            "variable_id": "heart_rate",
            "value": 72,
            "unit": "kg",
            "evidence": "measured",
            "measurement_method": "synthetic_fixture",
            "time_s": 9,
            "provenance": "synthetic test fixture"
        }]
    })
    assert invalid.status_code == 422


def test_organism_coupling_schema_endpoint_exposes_validated_interfaces():
    response = client.get("/api/organism/coupling-schema")
    assert response.status_code == 200
    payload = response.json()
    assert payload["audit"]["contract_count"] >= 8
    ids = {item["coupling_id"] for item in payload["contracts"]}
    assert {"autonomic_heart_rate", "renal_pressure_natriuresis",
            "gut_liver_glucose"} <= ids
    assert "no feedback equations are executed" in payload["limitations"]


def test_respiratory_gas_exchange_reference_api_returns_analytic_estimates():
    response = client.post("/api/respiratory/gas-exchange-reference", json={})
    assert response.status_code == 200
    payload = response.json()
    assert payload["model"] == "hf_dob_steady_state_alveolar_gas_exchange_reference"
    assert payload["outputs"]["estimated_alveolar_co2_partial_pressure_mmhg"] == 41.0952
    assert payload["outputs"]["estimated_alveolar_oxygen_partial_pressure_mmhg"] == 98.361
    assert any("no ventilation-perfusion heterogeneity" in item for item in payload["limitations"])


def test_respiratory_gas_exchange_api_rejects_invalid_pressure_and_ventilation():
    pressure = client.post("/api/respiratory/gas-exchange-reference", json={
        "barometric_pressure_mmhg": 40
    })
    ventilation = client.post("/api/respiratory/gas-exchange-reference", json={
        "alveolar_ventilation_l_min_btps": 0
    })
    assert pressure.status_code == 422
    assert ventilation.status_code == 422


def test_organism_state_schema_includes_respiratory_gas_exchange_variables():
    response = client.get("/api/organism/state-schema")
    assert response.status_code == 200
    ids = {item["variable_id"] for item in response.json()["variables"]}
    assert {"alveolar_ventilation", "carbon_dioxide_production",
            "arterial_co2_partial_pressure", "alveolar_oxygen_partial_pressure",
            "inspired_oxygen_fraction"} <= ids


def test_cardiovascular_windkessel_api_returns_periodic_pressure_waveform():
    response = client.post("/api/cardiovascular/windkessel", json={"samples_per_cycle": 20})
    assert response.status_code == 200
    payload = response.json()
    assert payload["model"] == "hf_dob_two_element_windkessel_periodic_reference"
    assert payload["outputs"]["mean_arterial_pressure_mmhg"] == 93.2
    assert len(payload["waveform"]["time_s"]) == 21
    assert payload["outputs"]["cycle_start_pressure_mmhg"] == payload["outputs"]["cycle_end_pressure_mmhg"]


def test_cardiovascular_windkessel_api_rejects_invalid_ejection_fraction():
    response = client.post("/api/cardiovascular/windkessel", json={
        "systolic_ejection_fraction": 0.8
    })
    assert response.status_code == 422


def test_renal_solute_balance_api_returns_filtered_and_excreted_loads():
    response = client.post("/api/renal/solute-balance", json={
        "gfr_ml_min": 120,
        "plasma_solute_concentration_mmol_l": 140,
        "urine_flow_ml_min": 1,
        "urine_solute_concentration_mmol_l": 100,
        "solute_name": "sodium"
    })
    assert response.status_code == 200
    payload = response.json()
    assert payload["outputs"]["filtered_load_mmol_min"] == 16.8
    assert payload["outputs"]["urinary_excretion_mmol_min"] == 0.1
    assert payload["inputs"]["solute_name"] == "sodium"


def test_renal_solute_balance_api_rejects_negative_gfr():
    response = client.post("/api/renal/solute-balance", json={"gfr_ml_min": -1})
    assert response.status_code == 422


def test_organism_state_schema_includes_renal_perfusion_and_solute_variables():
    response = client.get("/api/organism/state-schema")
    assert response.status_code == 200
    ids = {item["variable_id"] for item in response.json()["variables"]}
    assert {"glomerular_filtration_rate", "renal_plasma_flow",
            "filtration_fraction", "urine_sodium_concentration"} <= ids
