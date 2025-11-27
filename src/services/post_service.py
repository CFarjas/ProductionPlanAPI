"""
Service layer for handling POST request business logic.
"""
from src.models.post_data import PostData
from src.models.post_response import PostResponse
from src.models.powerplant import PowerPlant
from src.models.powerplant_result import PowerPlantResult
from src.models.fuels import Fuels
from typing import List, Tuple


class PostService:
    """Service for processing POST requests and power allocation."""
    
    @staticmethod
    def calculate_cost_per_mwh(plant: PowerPlant, fuels: Fuels) -> float:
        """
        Calculate the cost per MWh for a powerplant.
        
        Args:
            plant: PowerPlant model
            fuels: Fuels model with pricing information
            
        Returns:
            Cost per MWh in euros
        """
        if plant.type == "windturbine":
            return 0.0
        elif plant.type == "gasfired":
            gas_cost = fuels.gas_euro_mwh / plant.efficiency
            co2_cost_per_mwh = fuels.co2_euro_ton * 0.3
            return gas_cost + co2_cost_per_mwh
        elif plant.type == "turbojet":
            return fuels.kerosine_euro_mwh / plant.efficiency
        else:
            raise ValueError("Unknown plant type")
    
    @staticmethod
    def calculate_available_power(plant: PowerPlant, fuels: Fuels) -> float:
        """
        Calculate available power for a powerplant considering wind percentage.
        
        Args:
            plant: PowerPlant model
            fuels: Fuels model with wind percentage
            
        Returns:
            Available power in MW
        """
        if plant.type == "windturbine":
            wind_factor = fuels.wind_percent / 100.0
            return plant.pmax * wind_factor
        else:
            return plant.pmax
    
    def _prepare_plant_data(
        self, 
        plants: List[PowerPlant], 
        fuels: Fuels
    ) -> List[Tuple[PowerPlant, float, float]]:
        """
        Prepare plant data with costs and available power, sorted by cost.
        
        Args:
            plants: List of power plants
            fuels: Fuels model with pricing information
            
        Returns:
            List of tuples (plant, cost, available_power) sorted by cost
        """
        plant_data = []
        for plant in plants:
            cost = self.calculate_cost_per_mwh(plant, fuels)
            available = self.calculate_available_power(plant, fuels)
            plant_data.append((plant, cost, available))
        
        plant_data.sort(key=lambda x: x[1])
        return plant_data
    
    def _allocate_all_possible_power(
        self,
        plants: List[PowerPlant],
        fuels: Fuels
    ) -> dict:
        """
        Allocate all possible power from all plants (up to their max capacity).
        
        Args:
            plants: List of power plants
            fuels: Fuels model with pricing information
            
        Returns:
            Dictionary with plant names as keys and allocated power as values
        """
        results = {}
        for plant in plants:
            available_power = self.calculate_available_power(plant, fuels)
            results[plant.name] = available_power
        return results
    
    def _reduce_from_most_expensive(
        self,
        results: dict,
        target_load: float,
        plant_data: List[Tuple[PowerPlant, float, float]]
    ) -> None:
        """
        Reduce power allocation from most expensive plants to match target load.
        
        Args:
            results: Dictionary with allocation results
            target_load: Target load to match
            plant_data: All plant data sorted by cost (cheapest first)
        """
        total_allocated = sum(results.values())
        excess = total_allocated - target_load
        
        if excess <= 0.01:
            return
        
        allocated_plants = [
            plant 
            for plant, _, _ in plant_data 
            if results[plant.name] > 0
        ]
        
        remaining_reduction = excess
        for idx, plant in enumerate(reversed(allocated_plants)):
            if remaining_reduction <= 0.01:
                break
            
            current_power = results[plant.name]
            is_last_plant = (idx == len(allocated_plants) - 1)
            not_enough_power = remaining_reduction < current_power
            min_power = plant.pmin if is_last_plant | not_enough_power else 0.0
            max_reduction = current_power - min_power
            reduction = min(remaining_reduction, max_reduction)

            if reduction > 0:
                results[plant.name] -= reduction
                remaining_reduction -= reduction
    
    def _build_results(
        self,
        results: dict,
        plants: List[PowerPlant]
    ) -> List[PowerPlantResult]:
        """
        Build PowerPlantResult list from allocation results.
        
        Args:
            results: Dictionary with allocation results
            plants: Original list of plants (to maintain order)
            
        Returns:
            List of PowerPlantResult
        """
        return [
            PowerPlantResult(name=plant.name, p=round(results[plant.name], 1))
            for plant in plants
        ]
    
    def allocate_power(self, data: PostData) -> List[PowerPlantResult]:
        """
        Allocate power to powerplants based on merit-order.
        First allocates all possible power, then reduces from most expensive if needed.
        
        Args:
            data: PostData model with load, fuels, and powerplants
            
        Returns:
            List of PowerPlantResult with allocated power
        """
        results = self._allocate_all_possible_power(data.powerplants, data.fuels)
        total_allocated = sum(results.values())
        
        if total_allocated > data.load:
            plant_data = self._prepare_plant_data(data.powerplants, data.fuels)
            self._reduce_from_most_expensive(results, data.load, plant_data)
        
        return self._build_results(results, data.powerplants)
    
    async def process_post_data(self, data: PostData) -> PostResponse:
        """
        Process POST request data.
        
        Args:
            data: PostData model containing request data
            
        Returns:
            PostResponse containing a non-empty list of PowerPlantResult with power allocation based on merit-order
        """
        result_list = self.allocate_power(data)
        return PostResponse(root=result_list)
