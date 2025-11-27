"""
Pydantic model for POST response validation.
"""
from typing import List
from pydantic import RootModel, model_validator
from src.models.powerplant_result import PowerPlantResult


class PostResponse(RootModel[List[PowerPlantResult]]):
    """Schema for POST response - a non-empty list of PowerPlantResult objects."""
    
    @model_validator(mode='after')
    def validate_not_empty(self):
        """Validate that the list is not empty."""
        if len(self.root) == 0:
            raise ValueError("PostResponse list cannot be empty")
        return self

