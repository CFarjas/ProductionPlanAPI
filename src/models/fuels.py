"""
Pydantic model for fuels data.
"""
from pydantic import BaseModel, Field, ConfigDict


class Fuels(BaseModel):
    """Schema for fuels pricing and wind percentage."""
    gas_euro_mwh: float = Field(alias="gas(euro/MWh)")
    kerosine_euro_mwh: float = Field(alias="kerosine(euro/MWh)")
    co2_euro_ton: float = Field(alias="co2(euro/ton)")
    wind_percent: float = Field(alias="wind(%)")

    model_config = ConfigDict(populate_by_name=True)
 