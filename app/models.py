from sqlalchemy import Column, Integer, Float, String, DateTime, Text
from sqlalchemy.sql import func
from app.database import Base

class BeerLog(Base):
    __tablename__ = "beer_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    person_name = Column(String(100), nullable=False)
    beer_count = Column(Float, nullable=False)
    location = Column(String(200))
    notes = Column(Text)
    logged_at = Column(DateTime(timezone=True), server_default=func.now())

class FuelLog(Base):
    __tablename__ = "fuel_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    vehicle_name = Column(String(100), nullable=False)
    fuel_liters = Column(Float, nullable=False)
    odometer_reading = Column(Float, nullable=False)
    distance_km = Column(Float, nullable=False)
    location = Column(String(200))
    fuel_price_per_liter = Column(Float, default=1.75)
    notes = Column(Text)
    logged_at = Column(DateTime(timezone=True), server_default=func.now())