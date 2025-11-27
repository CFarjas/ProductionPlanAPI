"""
Pydantic model for power plant data.
"""
from pydantic import BaseModel, field_validator, model_validator
from typing import Literal


class PowerPlant(BaseModel):
    """Schema for power plant information."""
    name: str
    type: Literal["gasfired", "turbojet", "windturbine"]
    efficiency: float
    pmin: float
    pmax: float
    
    @field_validator("efficiency")
    def validate_efficiency(cls, v):
        """Validate that efficiency is between 0 and 1."""
        if v < 0 or v > 1:
            raise ValueError("efficiency must be between 0 and 1 (inclusive)")
        return v
    
    @model_validator(mode='after')            
    def validate_pmin_pmax(self):
        if self.pmin >= self.pmax:
                raise ValueError("pmin must be < pmax")
        if self.pmin < 0:
            raise ValueError("pmin must be >= 0")                
        if self.pmax < 0:
            raise ValueError("pmax must be >= 0")                
        return self
    

