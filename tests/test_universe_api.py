import json

from backend.main import universe_ontology


def test_universe_ontology_api_payload_is_json_serializable():
    payload = universe_ontology()
    encoded = json.dumps(payload)
    assert '"scope": "open_world_extensible_registry_not_an_exhaustive_catalogue"' in encoded
    assert payload["audit"]["entity_count"] >= 14
    assert payload["audit"]["interaction_count"] >= 7
    assert "physics" in payload["audit"]["domains"]
    assert "thermodynamics" in payload["audit"]["domains"]
    assert "genetics" in payload["audit"]["domains"]
    assert "neuroscience" in payload["audit"]["domains"]
    assert "astronomy" in payload["audit"]["domains"]
    assert "mathematics" in payload["audit"]["domains"]
    assert "computational_science" in payload["audit"]["domains"]
    assert "artificial_intelligence" in payload["audit"]["domains"]
