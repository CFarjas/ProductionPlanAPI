"""
Unit tests for PowerPlant model.
"""
import pytest
from src.models.powerplant import PowerPlant
from pydantic import ValidationError


class TestPowerPlant:
    """Test PowerPlant model."""
    
    def test_powerplant_creation(self):
        """Test creating a PowerPlant instance."""
        plant = PowerPlant(
            name="test_plant",
            type="gasfired",
            efficiency=0.5,
            pmin=10,
            pmax=100
        )
        assert plant.name == "test_plant", "test_powerplant_creation: name should be set correctly"
        assert plant.type == "gasfired", "test_powerplant_creation: type should be set correctly"
        assert plant.efficiency == 0.5, "test_powerplant_creation: efficiency should be set correctly"
        assert plant.pmin == 10, "test_powerplant_creation: pmin should be set correctly"
        assert plant.pmax == 100, "test_powerplant_creation: pmax should be set correctly"
    
    def test_powerplant_invalid_type(self):
        """Test PowerPlant with invalid type."""
        with pytest.raises(ValidationError):
            PowerPlant(
                name="test",
                type="invalid_type",
                efficiency=0.5,
                pmin=0,
                pmax=100
            )
    
    def test_powerplant_valid_types(self):
        """Test PowerPlant with all valid types."""
        valid_types = ["gasfired", "turbojet", "windturbine"]
        
        for plant_type in valid_types:
            plant = PowerPlant(
                name=f"test_{plant_type}",
                type=plant_type,
                efficiency=0.5,
                pmin=0,
                pmax=100
            )
            assert plant.type == plant_type, f"test_powerplant_valid_types: plant type '{plant_type}' should be accepted"
    
    def test_powerplant_invalid_type_case_sensitive(self):
        """Test PowerPlant type is case sensitive."""
        with pytest.raises(ValidationError):
            PowerPlant(
                name="test",
                type="GasFired", 
                efficiency=0.5,
                pmin=0,
                pmax=100
            )
    
    def test_powerplant_invalid_efficiency_negative(self):
        """Test PowerPlant with negative efficiency."""
        with pytest.raises(ValidationError) as exc_info:
            PowerPlant(
                name="test",
                type="gasfired",
                efficiency=-0.1,
                pmin=0,
                pmax=100
            )
        assert "efficiency must be between 0 and 1" in str(exc_info.value).lower(), "test_powerplant_invalid_efficiency_negative: should raise ValidationError for negative efficiency"
    
    def test_powerplant_invalid_efficiency_greater_than_one(self):
        """Test PowerPlant with efficiency > 1."""
        with pytest.raises(ValidationError) as exc_info:
            PowerPlant(
                name="test",
                type="gasfired",
                efficiency=1.5,
                pmin=0,
                pmax=100
            )
        assert "efficiency must be between 0 and 1" in str(exc_info.value).lower(), "test_powerplant_invalid_efficiency_greater_than_one: should raise ValidationError for efficiency > 1"
    
    def test_powerplant_valid_efficiency_boundaries(self):
        """Test PowerPlant with valid efficiency boundaries."""
        plant1 = PowerPlant(
            name="test1",
            type="gasfired",
            efficiency=0.0,
            pmin=0,
            pmax=100
        )
        assert plant1.efficiency == 0.0, "test_powerplant_valid_efficiency_boundaries: efficiency = 0 should be valid"
        
        plant2 = PowerPlant(
            name="test2",
            type="gasfired",
            efficiency=1.0,
            pmin=0,
            pmax=100
        )
        assert plant2.efficiency == 1.0, "test_powerplant_valid_efficiency_boundaries: efficiency = 1 should be valid"
    
    def test_powerplant_invalid_pmin_negative(self):
        """Test PowerPlant with negative pmin."""
        with pytest.raises(ValidationError) as exc_info:
            PowerPlant(
                name="test",
                type="gasfired",
                efficiency=0.5,
                pmin=-10,
                pmax=100
            )
        assert "pmin must be >= 0" in str(exc_info.value).lower(), "test_powerplant_invalid_pmin_negative: should raise ValidationError for negative pmin"
    
    def test_powerplant_invalid_pmin_greater_than_pmax(self):
        """Test PowerPlant with pmin >= pmax."""
        with pytest.raises(ValidationError) as exc_info:
            PowerPlant(
                name="test",
                type="gasfired",
                efficiency=0.5,
                pmin=100,
                pmax=50
            )
        assert "pmin must be < pmax" in str(exc_info.value).lower(), "test_powerplant_invalid_pmin_greater_than_pmax: should raise ValidationError when pmin >= pmax"
    
    def test_powerplant_invalid_pmin_equal_pmax(self):
        """Test PowerPlant with pmin == pmax."""
        with pytest.raises(ValidationError) as exc_info:
            PowerPlant(
                name="test",
                type="gasfired",
                efficiency=0.5,
                pmin=100,
                pmax=100
            )
        assert "pmin must be < pmax" in str(exc_info.value).lower(), "test_powerplant_invalid_pmin_equal_pmax: should raise ValidationError when pmin == pmax"
    
    def test_powerplant_valid_pmin_pmax(self):
        """Test PowerPlant with valid pmin and pmax."""
        plant = PowerPlant(
            name="test",
            type="gasfired",
            efficiency=0.5,
            pmin=10,
            pmax=100
        )
        assert plant.pmin == 10, "test_powerplant_valid_pmin_pmax: pmin should be set correctly"
        assert plant.pmax == 100, "test_powerplant_valid_pmin_pmax: pmax should be set correctly"
        assert plant.pmin < plant.pmax, "test_powerplant_valid_pmin_pmax: pmin should be less than pmax"

