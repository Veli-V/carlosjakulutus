from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Optional
from datetime import datetime, timedelta
from app.database import get_db
from app.models import FuelLog
from app.schemas import FuelLog as FuelLogSchema, FuelLogCreate, ConsumptionStats
from app.config import settings

router = APIRouter()

@router.post("/fuel", response_model=FuelLogSchema)
def log_fuel(fuel_log: FuelLogCreate, db: Session = Depends(get_db)):
    fuel_data = fuel_log.dict()
    fuel_data['vehicle_name'] = settings.default_vehicle_name
    
    # Laske ajettu matka edellisen tankkauksen perusteella
    previous_fuel_log = db.query(FuelLog).filter(
        FuelLog.vehicle_name == settings.default_vehicle_name
    ).order_by(desc(FuelLog.logged_at)).first()
    
    if previous_fuel_log and hasattr(previous_fuel_log, 'odometer_reading') and previous_fuel_log.odometer_reading is not None:
        # Laske matka edellisestä tankkauksesta
        distance_km = fuel_data['odometer_reading'] - previous_fuel_log.odometer_reading
        if distance_km < 0:
            raise HTTPException(status_code=400, detail="Matkamittarin lukema ei voi olla pienempi kuin edellinen")
        fuel_data['distance_km'] = distance_km
    else:
        # Ensimmäinen tankkaus tai edellisellä ei ole mittarilukemaa
        fuel_data['distance_km'] = 0
    
    db_fuel_log = FuelLog(**fuel_data)
    db.add(db_fuel_log)
    db.commit()
    db.refresh(db_fuel_log)
    return db_fuel_log

@router.get("/fuel", response_model=List[FuelLogSchema])
def get_fuel_logs(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db)
):
    query = db.query(FuelLog).filter(FuelLog.vehicle_name == settings.default_vehicle_name)
    return query.order_by(desc(FuelLog.logged_at)).offset(skip).limit(limit).all()

@router.get("/fuel/{fuel_id}", response_model=FuelLogSchema)
def get_fuel_log(fuel_id: int, db: Session = Depends(get_db)):
    fuel_log = db.query(FuelLog).filter(FuelLog.id == fuel_id).first()
    if not fuel_log:
        raise HTTPException(status_code=404, detail="Fuel log not found")
    return fuel_log

@router.delete("/fuel/{fuel_id}")
def delete_fuel_log(fuel_id: int, db: Session = Depends(get_db)):
    fuel_log = db.query(FuelLog).filter(FuelLog.id == fuel_id).first()
    if not fuel_log:
        raise HTTPException(status_code=404, detail="Fuel log not found")
    db.delete(fuel_log)
    db.commit()
    return {"message": "Fuel log deleted successfully"}