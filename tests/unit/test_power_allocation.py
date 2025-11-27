"""
Unit tests for PostService power allocation functionality.
"""
import pytest
from src.services.post_service import PostService
from src.models.post_data import PostData
from src.models.fuels import Fuels
from src.models.powerplant import PowerPlant


class TestPowerAllocation:
    """Test PostService power allocation methods."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.service = PostService()
    
    def test_calculate_cost_per_mwh_windturbine(self, sample_fuels):
        """Test cost calculation for windturbine."""
        plant = PowerPlant(
            name="wind",
            type="windturbine",
            efficiency=1.0,
            pmin=0,
            pmax=100
        )
        cost = self.service.calculate_cost_per_mwh(plant, sample_fuels)
        assert cost == 0.0, "test_calculate_cost_per_mwh_windturbine: windturbine cost should be 0.0"
    
    def test_calculate_cost_per_mwh_gasfired(self, sample_fuels):
        """Test cost calculation for gas-fired plant."""
        plant = PowerPlant(
            name="gas",
            type="gasfired",
            efficiency=0.53,
            pmin=100,
            pmax=460
        )
        cost = self.service.calculate_cost_per_mwh(plant, sample_fuels)
        expected = (13.4 / 0.53) + (20.0 * 0.3)
        assert abs(cost - expected) < 0.01, "test_calculate_cost_per_mwh_gasfired: gas-fired plant cost calculation should match expected value"
    
    def test_calculate_cost_per_mwh_turbojet(self, sample_fuels):
        """Test cost calculation for turbojet."""
        plant = PowerPlant(
            name="turbo",
            type="turbojet",
            efficiency=0.3,
            pmin=0,
            pmax=16
        )
        cost = self.service.calculate_cost_per_mwh(plant, sample_fuels)
        expected = 50.8 / 0.3
        assert abs(cost - expected) < 0.01, "test_calculate_cost_per_mwh_turbojet: turbojet cost calculation should match expected value"
    
    def test_calculate_available_power_windturbine(self, sample_fuels):
        """Test available power calculation for windturbine."""
        plant = PowerPlant(
            name="wind",
            type="windturbine",
            efficiency=1.0,
            pmin=0,
            pmax=150
        )
        available = self.service.calculate_available_power(plant, sample_fuels)
        assert available == 90.0, "test_calculate_available_power_windturbine: windturbine available power should account for wind percentage"
    
    def test_calculate_available_power_gasfired(self, sample_fuels):
        """Test available power calculation for gas-fired plant."""
        plant = PowerPlant(
            name="gas",
            type="gasfired",
            efficiency=0.53,
            pmin=100,
            pmax=460
        )
        available = self.service.calculate_available_power(plant, sample_fuels)
        assert available == 460.0, "test_calculate_available_power_gasfired: gas-fired plant available power should equal pmax (not affected by wind)"
    
    def test_allocate_power_exact_match(self, sample_post_data):
        """Test power allocation matches load exactly."""
        results = self.service.allocate_power(sample_post_data)
        total = sum(result.p for result in results)
        assert abs(total - sample_post_data.load) < 0.1, "test_allocate_power_exact_match: allocated power total should match load exactly"
    
    def test_allocate_power_merit_order(self, sample_post_data):
        """Test power allocation follows merit order (cheapest first)."""
        results = self.service.allocate_power(sample_post_data)
        windpark1 = next(r for r in results if r.name == "windpark1")
        windpark2 = next(r for r in results if r.name == "windpark2")
        assert windpark1.p == 150 * 60 / 100, "test_allocate_power_merit_order: windpark1 should be allocated power (merit order - cheapest first)"
        assert windpark2.p == 36 * 60 / 100, "test_allocate_power_merit_order: windpark2 should be allocated power (merit order - cheapest first)"
    
    def test_allocate_power_respects_pmin(self):
        """Test power allocation respects pmin for gas-fired plants."""
        fuels = Fuels(gas_euro_mwh=10.0, kerosine_euro_mwh=0.0, co2_euro_ton=0.0, wind_percent=0.0)
        plants = [
            PowerPlant(name="gas1", type="gasfired", efficiency=0.5, pmin=100, pmax=200),
            PowerPlant(name="wind1", type="windturbine", efficiency=1.0, pmin=0, pmax=50)
        ]
        data = PostData(load=90.0, fuels=fuels, powerplants=plants)
        
        results = self.service.allocate_power(data)
        gas1 = next(r for r in results if r.name == "gas1")
        assert gas1.p == plants[0].pmin, "test_allocate_power_respects_pmin: gas plant power should be at least pmin when turned on"
    
    def test_allocate_power_small_load(self):
        """Test power allocation with small load."""
        fuels = Fuels(gas_euro_mwh=10.0, kerosine_euro_mwh=0.0, co2_euro_ton=0.0, wind_percent=50.0)
        plants = [
            PowerPlant(name="wind1", type="windturbine", efficiency=1.0, pmin=0, pmax=100)
        ]
        data = PostData(load=25.0, fuels=fuels, powerplants=plants)
        
        results = self.service.allocate_power(data)
        total = sum(r.p for r in results)
        assert abs(total - 25.0) < 0.1, "test_allocate_power_small_load: allocated power total should match small load exactly"

    def test_allocate_power_insufficient_load_with_pmin_plant(self):
        """Test that when load requires a plant with pmin>0, it's assigned exactly pmin."""
        fuels = Fuels(gas_euro_mwh=10.0, kerosine_euro_mwh=0.0, co2_euro_ton=0.0, wind_percent=50.0)
        plants = [
            PowerPlant(name="wind1", type="windturbine", efficiency=1.0, pmin=0, pmax=50),
            PowerPlant(name="gas1", type="gasfired", efficiency=0.5, pmin=100, pmax=200)
        ]
        data = PostData(load=120.0, fuels=fuels, powerplants=plants)
        
        results = self.service.allocate_power(data)
        wind1 = next(r for r in results if r.name == "wind1")
        gas1 = next(r for r in results if r.name == "gas1")
        
        assert gas1.p == 100.0, "test_allocate_power_insufficient_load_with_pmin_plant: gas plant should be assigned exactly pmin when load requires it"
        assert wind1.p == 20.0, "test_allocate_power_insufficient_load_with_pmin_plant: wind1 should be allocated 50% of pmax (50 * 0.5) minus the gas plant's pmin excess power"
        total = sum(r.p for r in results)
        assert total == 120.0, "test_allocate_power_insufficient_load_with_pmin_plant: total should be wind (20) + gas pmin (100) = 120"

    def test_allocate_power_uses_cheapest_plants_first(self):
        """Test that power is allocated to cheapest plants when multiple gas-fired plants with different efficiencies are available."""
        fuels = Fuels(gas_euro_mwh=10.0, kerosine_euro_mwh=0.0, co2_euro_ton=0.0, wind_percent=0.0)
        plants = [
            PowerPlant(name="gas1", type="gasfired", efficiency=0.6, pmin=100, pmax=200),
            PowerPlant(name="gas2", type="gasfired", efficiency=0.5, pmin=100, pmax=200),
            PowerPlant(name="gas3", type="gasfired", efficiency=0.4, pmin=100, pmax=200)
        ]
        data = PostData(load=250.0, fuels=fuels, powerplants=plants)
        
        results = self.service.allocate_power(data)
        gas1 = next(r for r in results if r.name == "gas1")
        gas2 = next(r for r in results if r.name == "gas2")
        gas3 = next(r for r in results if r.name == "gas3")
        
        assert gas1.p > 0, "test_allocate_power_uses_cheapest_plants_first: gas1 (most efficient/cheapest) should be used"
        assert gas2.p > 0, "test_allocate_power_uses_cheapest_plants_first: gas2 (second cheapest) should be used"
        assert gas3.p == 0.0, "test_allocate_power_uses_cheapest_plants_first: gas3 (least efficient/most expensive) should not be used"
        
        total = sum(r.p for r in results)
        assert abs(total - 250.0) < 0.1, "test_allocate_power_uses_cheapest_plants_first: total should match load (250)"
        
        assert gas1.p >= 100.0, "test_allocate_power_uses_cheapest_plants_first: gas1 should be at least pmin"
        assert gas2.p >= 100.0, "test_allocate_power_uses_cheapest_plants_first: gas2 should be at least pmin"

