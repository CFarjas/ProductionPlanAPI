"""
Unit tests for PowerPlantResult model.
"""
import pytest
from src.models.powerplant_result import PowerPlantResult
from pydantic import ValidationError


class TestPowerPlantResult:
    """Test PowerPlantResult model."""
    
    def test_powerplant_result_creation(self):
        """Test creating a PowerPlantResult instance."""
        result = PowerPlantResult(name="test_plant", p=50.0)
        assert result.name == "test_plant", "test_powerplant_result_creation: name should be set correctly"
        assert result.p == 50.0, "test_powerplant_result_creation: power should be set correctly"
    
    def test_powerplant_result_validation_negative_power(self):
        """Test PowerPlantResult validation with negative power."""
        with pytest.raises(ValidationError) as exc_info:
            PowerPlantResult(name="test_plant", p=-50.0)
        assert "p must be >= 0" in str(exc_info.value).lower(), "test_powerplant_result_validation_negative_power: should raise ValidationError for negative power"

