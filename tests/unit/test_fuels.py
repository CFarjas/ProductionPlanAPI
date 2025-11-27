"""
Unit tests for Fuels model.
"""
import pytest
from src.models.fuels import Fuels


class TestFuels:
    """Test Fuels model."""
    
    def test_fuels_creation(self):
        """Test creating a Fuels instance."""
        fuels = Fuels(
            gas_euro_mwh=13.4,
            kerosine_euro_mwh=50.8,
            co2_euro_ton=20.0,
            wind_percent=60.0
        )
        assert fuels.gas_euro_mwh == 13.4, "test_fuels_creation: gas_euro_mwh should be set correctly"
        assert fuels.kerosine_euro_mwh == 50.8, "test_fuels_creation: kerosine_euro_mwh should be set correctly"
        assert fuels.co2_euro_ton == 20.0, "test_fuels_creation: co2_euro_ton should be set correctly"
        assert fuels.wind_percent == 60.0, "test_fuels_creation: wind_percent should be set correctly"
       
    def test_fuels_with_aliases(self):
        """Test Fuels with all valid field names."""
        fuels_dict = {
            "gas(euro/MWh)": 13.4,
            "kerosine(euro/MWh)": 50.8,
            "co2(euro/ton)": 20.0,
            "wind(%)": 60.0
        }
        fuels = Fuels(**fuels_dict)
        assert fuels.gas_euro_mwh == 13.4, "test_fuels_with_aliases: gas_euro_mwh should be set correctly from alias"
        assert fuels.kerosine_euro_mwh == 50.8, "test_fuels_with_aliases: kerosine_euro_mwh should be set correctly from alias"
        assert fuels.co2_euro_ton == 20.0, "test_fuels_with_aliases: co2_euro_ton should be set correctly from alias"
        assert fuels.wind_percent == 60.0, "test_fuels_with_aliases: wind_percent should be set correctly from alias"

