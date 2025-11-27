"""
Unit tests for PostData model.
"""
import pytest
from src.models.post_data import PostData
from pydantic import ValidationError


class TestPostData:
    """Test PostData model."""
    
    def test_post_data_creation(self, sample_fuels, sample_powerplants):
        """Test creating a PostData instance."""
        data = PostData(
            load=910.0,
            fuels=sample_fuels,
            powerplants=sample_powerplants
        )
        assert data.load == 910.0, "test_post_data_creation: load should be set correctly"
        assert len(data.powerplants) == 6, "test_post_data_creation: powerplants list should contain all plants"
        assert data.fuels.wind_percent == 60.0, "test_post_data_creation: fuels should be set correctly"
    
    def test_post_data_validation_negative_load(self, sample_fuels, sample_powerplants):
        """Test PostData validation with negative load."""
        with pytest.raises(ValidationError) as exc_info:
            PostData(load=-100, fuels=sample_fuels, powerplants=sample_powerplants)
        assert "load must be >= 0" in str(exc_info.value).lower(), "test_post_data_validation_negative_load: should raise ValidationError for negative load"
    
    def test_post_data_validation_zero_load(self, sample_fuels, sample_powerplants):
        """Test PostData with zero load (should be valid)."""
        data = PostData(load=0.0, fuels=sample_fuels, powerplants=sample_powerplants)
        assert data.load == 0.0, "test_post_data_validation_zero_load: zero load should be valid"

