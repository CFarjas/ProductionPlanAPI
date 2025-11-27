"""
Pydantic model for power plant result/output.
"""
from pydantic import BaseModel, field_validator


class PowerPlantResult(BaseModel):
    """Schema for power plant result with power allocation."""
    name: str
    p: float

    @field_validator("p")
    def validate_p(cls, v):
        """Validate that p is non-negative."""
        if v < 0:
            raise ValueError("p must be >= 0")
        return v    


