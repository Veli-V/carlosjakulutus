from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.database import engine, Base
from app.routers import beer, fuel, stats
from app.config import settings

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Carlosjapyhimykset", version="1.0.0")

# Staattisten tiedostojen tarjoaminen
app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(beer.router, prefix="/api/v1", tags=["beer"])
app.include_router(fuel.router, prefix="/api/v1", tags=["fuel"])
app.include_router(stats.router, prefix="/api/v1", tags=["stats"])

@app.get("/")
def read_root():
    return FileResponse('static/index.html')

@app.get("/health")
def health_check():
    return {"status": "healthy"}