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



class CardiovascularRequest(BaseModel):
    heart_rate_bpm: float = Field(default=70.0, ge=30.0, le=220.0)
    stroke_volume_ml: float = Field(default=70.0, ge=10.0, le=200.0)
    systemic_vascular_resistance: float = Field(default=18.0, ge=1.0, le=60.0)
    central_venous_pressure_mmhg: float = Field(default=5.0, ge=-2.0, le=30.0)
    arterial_compliance_ml_per_mmhg: float = Field(default=1.5, ge=0.2, le=5.0)
