from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    database_url: str = "postgresql://user:password@localhost:5432/carlosjapyhimykset"
    redis_url: str = "redis://localhost:6379/0"
    debug: bool = True
    default_vehicle_name: str = "Auto"
    baseline_odometer_reading: float = 316761.0
    
    class Config:
        env_file = ".env"

settings = Settings()