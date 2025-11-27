"""
Pydantic model for POST request data validation.
"""
from pydantic import BaseModel, field_validator
from typing import List
from src.models.fuels import Fuels
from src.models.powerplant import PowerPlant


class PostData(BaseModel):
    """Schema for POST request data."""
    load: float
    fuels: Fuels
    powerplants: List[PowerPlant]
    
    @field_validator("load")
    def validate_load(cls, v):
        """Validate that load is non-negative."""
        if v < 0:
            raise ValueError("load must be >= 0")
        return v
    
    @field_validator("powerplants")
    def validate_powerplants_not_empty(cls, v):
        """Validate that powerplants list is not empty."""
        if len(v) == 0:
            raise ValueError("powerplants list cannot be empty")
        return v
    

