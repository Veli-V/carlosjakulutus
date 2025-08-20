from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import List, Optional
from datetime import datetime, timedelta
from app.database import get_db
from app.models import BeerLog, FuelLog
from app.schemas import ConsumptionStats
from app.config import settings

router = APIRouter()

@router.get("/stats/fuel-consumption", response_model=ConsumptionStats)
def get_fuel_consumption(
    days: Optional[int] = None,
    db: Session = Depends(get_db)
):
    query = db.query(FuelLog).filter(FuelLog.vehicle_name == settings.default_vehicle_name)
    
    if days:
        start_date = datetime.now() - timedelta(days=days)
        query = query.filter(FuelLog.logged_at >= start_date)
    
    fuel_logs = query.all()
    
    if not fuel_logs:
        raise HTTPException(status_code=404, detail="No fuel logs found for vehicle")
    
    total_fuel = sum(log.fuel_liters for log in fuel_logs)
    total_distance = sum(log.distance_km for log in fuel_logs)
    
    if total_distance == 0:
        raise HTTPException(status_code=400, detail="Total distance is zero")
    
    consumption_per_100km = (total_fuel / total_distance) * 100
    
    return ConsumptionStats(
        vehicle_name=settings.default_vehicle_name,
        total_fuel_liters=total_fuel,
        total_distance_km=total_distance,
        consumption_per_100km=consumption_per_100km,
        period_start=fuel_logs[-1].logged_at if fuel_logs else None,
        period_end=fuel_logs[0].logged_at if fuel_logs else None
    )

@router.get("/stats/beer-consumption/{person_name}", response_model=ConsumptionStats)
def get_beer_consumption_per_distance(
    person_name: str,
    days: Optional[int] = None,
    db: Session = Depends(get_db)
):
    beer_query = db.query(BeerLog).filter(BeerLog.person_name == person_name)
    fuel_query = db.query(FuelLog).filter(FuelLog.vehicle_name == settings.default_vehicle_name)
    
    if days:
        start_date = datetime.now() - timedelta(days=days)
        beer_query = beer_query.filter(BeerLog.logged_at >= start_date)
        fuel_query = fuel_query.filter(FuelLog.logged_at >= start_date)
    
    beer_logs = beer_query.all()
    fuel_logs = fuel_query.all()
    
    if not beer_logs:
        raise HTTPException(status_code=404, detail="No beer logs found for person")
    
    if not fuel_logs:
        raise HTTPException(status_code=404, detail="No fuel logs found for distance calculation")
    
    total_beers = sum(log.beer_count for log in beer_logs)
    total_distance = sum(log.distance_km for log in fuel_logs)
    
    if total_distance == 0:
        raise HTTPException(status_code=400, detail="Total distance is zero")
    
    beers_per_100km = (total_beers / total_distance) * 100
    
    return ConsumptionStats(
        person_name=person_name,
        total_beers=total_beers,
        total_distance_km=total_distance,
        consumption_per_100km=beers_per_100km,
        period_start=min(beer_logs[-1].logged_at, fuel_logs[-1].logged_at) if beer_logs and fuel_logs else None,
        period_end=max(beer_logs[0].logged_at, fuel_logs[0].logged_at) if beer_logs and fuel_logs else None
    )

@router.get("/stats/summary")
def get_consumption_summary(days: Optional[int] = 30, db: Session = Depends(get_db)):
    start_date = datetime.now() - timedelta(days=days) if days else None
    
    # Hae polttoainetilastot baseline:n jälkeen
    fuel_query = db.query(FuelLog).filter(
        FuelLog.vehicle_name == settings.default_vehicle_name,
        FuelLog.odometer_reading >= settings.baseline_odometer_reading
    ).order_by(FuelLog.logged_at)
    
    if start_date:
        fuel_query = fuel_query.filter(FuelLog.logged_at >= start_date)
    
    fuel_logs = fuel_query.all()
    
    # Laske todellinen kulutus (ohita ensimmäinen tankkaus)
    if len(fuel_logs) <= 1:
        # Ei tarpeeksi dataa kulutuksen laskentaan
        total_fuel = 0
        total_distance = 0
    else:
        # Ohita ensimmäinen tankkaus (indeksi 0)
        consumption_logs = fuel_logs[1:]  # Aloita toisesta tankkauksesta
        
        total_fuel = sum(log.fuel_liters for log in consumption_logs)
        
        # Laske todellinen ajettu matka baseline:stä viimeiseen tankkaukseen
        if consumption_logs:
            first_consumption_reading = fuel_logs[0].odometer_reading  # Ensimmäinen tankkaus baseline:n jälkeen
            last_reading = consumption_logs[-1].odometer_reading
            total_distance = last_reading - first_consumption_reading
        else:
            total_distance = 0
    
    # Beer stats
    beer_query = db.query(BeerLog)
    if start_date:
        beer_query = beer_query.filter(BeerLog.logged_at >= start_date)
    
    beer_stats = beer_query.with_entities(
        BeerLog.person_name,
        func.sum(BeerLog.beer_count).label('total_beers')
    ).group_by(BeerLog.person_name).all()
    
    result = {
        "period_days": days,
        "fuel_consumption": [],
        "beer_consumption": [],
        "baseline_odometer": settings.baseline_odometer_reading
    }
    
    # Polttoainetilastot
    if total_distance > 0 and total_fuel > 0:
        consumption = (total_fuel / total_distance) * 100
        result["fuel_consumption"].append({
            "vehicle_name": settings.default_vehicle_name,
            "consumption_l_per_100km": round(consumption, 2),
            "total_fuel_liters": round(total_fuel, 1),
            "total_distance_km": round(total_distance, 0),
            "baseline_used": True
        })
    
    # Oluttilastot
    for stat in beer_stats:
        consumption_per_100km = 0
        if total_distance > 0:
            consumption_per_100km = (stat.total_beers / total_distance) * 100
        
        result["beer_consumption"].append({
            "person_name": stat.person_name,
            "consumption_beers_per_100km": round(consumption_per_100km, 2) if total_distance > 0 else 0,
            "total_beers": stat.total_beers,
            "total_distance_km": round(total_distance, 0) if total_distance > 0 else 0,
            "has_distance_data": total_distance > 0
        })
    
    return result