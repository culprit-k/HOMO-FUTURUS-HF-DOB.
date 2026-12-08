from pydantic import BaseModel, Field


class SimulationRequest(BaseModel):
    population_size: int = Field(default=500, ge=50, le=100000)
    generations: int = Field(default=100, ge=1, le=2000)
    initial_frequency: float = Field(default=0.10, ge=0.001, le=0.999)
    selection_coefficient: float = Field(default=0.01, ge=-0.20, le=0.20)
    seed: int = Field(default=42, ge=0, le=2**32 - 1)
    scenario_name: str = Field(
        default="Illustrative isolated population", max_length=80
    )
