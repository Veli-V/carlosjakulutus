from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Optional
from datetime import datetime, timedelta
from app.database import get_db
from app.models import BeerLog
from app.schemas import BeerLog as BeerLogSchema, BeerLogCreate, ConsumptionStats

router = APIRouter()

@router.post("/beer", response_model=BeerLogSchema)
def log_beer(beer_log: BeerLogCreate, db: Session = Depends(get_db)):
    db_beer_log = BeerLog(**beer_log.dict())
    db.add(db_beer_log)
    db.commit()
    db.refresh(db_beer_log)
    return db_beer_log

@router.get("/beer", response_model=List[BeerLogSchema])
def get_beer_logs(
    skip: int = 0, 
    limit: int = 100, 
    person_name: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(BeerLog)
    if person_name:
        query = query.filter(BeerLog.person_name == person_name)
    return query.order_by(desc(BeerLog.logged_at)).offset(skip).limit(limit).all()

@router.get("/beer/{beer_id}", response_model=BeerLogSchema)
def get_beer_log(beer_id: int, db: Session = Depends(get_db)):
    beer_log = db.query(BeerLog).filter(BeerLog.id == beer_id).first()
    if not beer_log:
        raise HTTPException(status_code=404, detail="Beer log not found")
    return beer_log

@router.delete("/beer/{beer_id}")
def delete_beer_log(beer_id: int, db: Session = Depends(get_db)):
    beer_log = db.query(BeerLog).filter(BeerLog.id == beer_id).first()
    if not beer_log:
        raise HTTPException(status_code=404, detail="Beer log not found")
    db.delete(beer_log)
    db.commit()
    return {"message": "Beer log deleted successfully"}