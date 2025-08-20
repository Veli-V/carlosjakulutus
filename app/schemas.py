from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class BeerLogBase(BaseModel):
    person_name: str
    beer_count: float
    location: Optional[str] = None
    notes: Optional[str] = None

class BeerLogCreate(BeerLogBase):
    pass

class BeerLog(BeerLogBase):
    id: int
    logged_at: datetime
    
    class Config:
        from_attributes = True

class FuelLogBase(BaseModel):
    vehicle_name: str
    fuel_liters: float
    odometer_reading: float
    distance_km: float
    location: Optional[str] = None
    fuel_price_per_liter: Optional[float] = 1.75
    notes: Optional[str] = None

class FuelLogCreate(BaseModel):
    fuel_liters: float
    odometer_reading: float
    location: Optional[str] = None
    fuel_price_per_liter: Optional[float] = 1.75
    notes: Optional[str] = None

class FuelLog(FuelLogBase):
    id: int
    logged_at: datetime
    
    class Config:
        from_attributes = True

class ConsumptionStats(BaseModel):
    person_name: Optional[str] = None
    vehicle_name: Optional[str] = None
    total_beers: Optional[float] = None
    total_fuel_liters: Optional[float] = None
    total_distance_km: Optional[float] = None
    consumption_per_100km: float
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None