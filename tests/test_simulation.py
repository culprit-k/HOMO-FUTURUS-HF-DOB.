from backend.simulation import run_wright_fisher_demo


def test_reproducibility():
    first = run_wright_fisher_demo(seed=123)
    second = run_wright_fisher_demo(seed=123)
    assert first["trajectory"] == second["trajectory"]


def test_trajectory_length_and_bounds():
    result = run_wright_fisher_demo(
        population_size=100,
        generations=25,
        initial_frequency=0.2,
        seed=7,
    )
    assert len(result["trajectory"]) == 26
    assert all(0 <= frequency <= 1 for frequency in result["trajectory"])


def test_illustrative_status_and_limitations():
    result = run_wright_fisher_demo()
    assert result["scientific_status"] == "illustrative_not_calibrated"
    assert "not a forecast of future human evolution" in result["limitations"]
