import numpy as np


def run_wright_fisher_demo(
    population_size=500,
    generations=100,
    initial_frequency=0.10,
    selection_coefficient=0.01,
    seed=42,
):
    # Deliberately simplified single-allele demonstration.
    # Selection is a simple frequency transformation followed by binomial
    # sampling of 2N gene copies. This is not a full diploid fitness model.
    if population_size < 50:
        raise ValueError("population_size must be at least 50")
    if generations < 1:
        raise ValueError("generations must be positive")
    if not 0.001 <= initial_frequency <= 0.999:
        raise ValueError("initial_frequency must be between 0.001 and 0.999")
    if not -0.20 <= selection_coefficient <= 0.20:
        raise ValueError("selection_coefficient outside permitted demo range")

    rng = np.random.default_rng(seed)
    p = float(initial_frequency)
    trajectory = [p]
    gene_copies = 2 * int(population_size)

    for _ in range(generations):
        numerator = p * (1.0 + selection_coefficient)
        p_selected = numerator / (numerator + (1.0 - p))
        p = int(rng.binomial(gene_copies, p_selected)) / gene_copies
        trajectory.append(p)

    return {
        "model": "simplified_wright_fisher_demo",
        "model_version": "0.1.0",
        "scientific_status": "illustrative_not_calibrated",
        "population_size": int(population_size),
        "generations": int(generations),
        "initial_frequency": float(initial_frequency),
        "selection_coefficient": float(selection_coefficient),
        "seed": int(seed),
        "trajectory": [round(float(x), 6) for x in trajectory],
        "illustrative_trait_index": [
            round(100.0 * float(x), 3) for x in trajectory
        ],
        "final_frequency": round(float(p), 6),
        "limitations": [
            "single abstract allele only",
            "simplified selection transformation, not genotype-specific diploid fitness",
            "no linkage, dominance, migration, mutation, or changing demography",
            "no mapping to a real human gene or measured phenotype",
            "not a forecast of future human evolution",
        ],
    }
