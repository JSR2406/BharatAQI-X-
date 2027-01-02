"""
BharatAQI-X: FastAPI backend for air quality data, forecasts, explainability, and urban guidance.
"""
import logging, sys
from pathlib import Path
from datetime import datetime, timezone

import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field

BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"
OUTPUTS = BASE_DIR / "outputs"
sys.path.insert(0, str(BASE_DIR / "ml"))
sys.path.insert(0, str(BASE_DIR / "agent"))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="BharatAQI-X API",
    description="Air quality digital twin and urban air-quality assistant for India",
    version="1.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL = None
HOTSPOT_DATA = None
MASTER_DF = None


def _load_resources():
    global MODEL, HOTSPOT_DATA, MASTER_DF
    # Historical serialized models and SHAP/hotspot outputs have not been bound
    # to a reviewed model/data manifest. Do not unpickle or present them as live.
    MODEL = None
    HOTSPOT_DATA = None
    MASTER_DF = None
    master_path = BASE_DIR / "data" / "processed" / "master_dataset.csv"
    if master_path.exists():
        try:
            MASTER_DF = pd.read_csv(master_path)
            if "date" in MASTER_DF.columns:
                MASTER_DF["date"] = pd.to_datetime(MASTER_DF["date"], errors="coerce", utc=True)
            logger.info("Master dataset loaded: %s rows", len(MASTER_DF))
        except (ValueError, OSError, pd.errors.ParserError):
            # An unreadable configured file must not silently become demo data.
            MASTER_DF = pd.DataFrame()
            logger.warning("Configured master dataset is unavailable")


@app.on_event("startup")
async def startup():
    _load_resources()


class BoundedInput(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False, extra="forbid")


class PredictRequest(BoundedInput):
    city: str = Field(..., min_length=1, max_length=80, example="Delhi")
    date: str = Field(..., min_length=1, max_length=32, example="2024-06-15")
    pm25: float = Field(0, ge=0, le=1000)
    pm10: float = Field(0, ge=0, le=1000)
    no2: float = Field(0, ge=0, le=500)
    so2: float = Field(0, ge=0, le=500)
    co: float = Field(0, ge=0, le=50)
    o3: float = Field(0, ge=0, le=500)
    HCHO: float = Field(0, ge=0)
    temperature: float = Field(25)
    humidity: float = Field(60, ge=0, le=100)
    pressure: float = Field(1013)
    wind_speed: float = Field(2, ge=0)
    fire_count: int = Field(0, ge=0)
    latitude: float = Field(28.6)
    longitude: float = Field(77.2)


class AnalyzeRequest(BoundedInput):
    city: str = Field(..., min_length=1, max_length=80, example="Delhi")
    aqi: float = Field(..., ge=0, le=500, example=200)
    pm25: float = Field(0)
    pm10: float = Field(0)
    no2: float = Field(0)
    so2: float = Field(0)
    co: float = Field(0)
    o3: float = Field(0)
    hcho: float = Field(0)
    temperature: float = Field(25)
    humidity: float = Field(60)
    wind_speed: float = Field(2)
    fire_count: int = Field(0)
    date: str = Field("2024-01-01", min_length=1, max_length=32)
    use_mock: bool = Field(True)


CITY_COORDS = {
    "Delhi": (28.6139, 77.2090), "Mumbai": (19.0760, 72.8777),
    "Kolkata": (22.5726, 88.3639), "Chennai": (13.0827, 80.2707),
    "Bangalore": (12.9716, 77.5946), "Hyderabad": (17.3850, 78.4867),
    "Pune": (18.5204, 73.8567), "Ahmedabad": (23.0225, 72.5714),
    "Lucknow": (26.8467, 80.9462), "Kanpur": (26.4499, 80.3319),
    "Jaipur": (26.9124, 75.7873), "Patna": (25.5941, 85.1376),
}


def _aqi_category(aqi: float) -> str:
    if aqi <= 50: return "Good"
    if aqi <= 100: return "Satisfactory"
    if aqi <= 200: return "Moderate"
    if aqi <= 300: return "Poor"
    if aqi <= 400: return "Very Poor"
    return "Severe"


def unavailable(message: str):
    """Typed failure without exposing internal paths, credentials, or fake data."""
    raise HTTPException(status_code=503, detail={"status": "unavailable", "reason": message})


@app.get("/", tags=["Root"])
def root():
    return {"project": "BharatAQI-X", "version": "1.1.0", "description": "Air quality digital twin and urban air-quality assistant for India", "endpoints": ["/predict", "/forecast", "/hotspots", "/explain", "/analyze", "/assistant/chat", "/cities", "/health", "/docs"]}


@app.get("/health", tags=["Health"])
def health():
    return {"status": "healthy", "model_loaded": False, "hotspot_data": False, "release": "educational_reviewer", "timestamp": datetime.now(timezone.utc).isoformat()}


@app.get("/cities", tags=["Reference"])
def get_cities():
    return {"cities": [{"name": name, "latitude": lat, "longitude": lon} for name, (lat, lon) in CITY_COORDS.items()]}


@app.post("/predict", tags=["Prediction"])
def predict_aqi(req: PredictRequest):
    unavailable("No validated model artifact and feature/data manifest is available.")


@app.get("/forecast", tags=["Prediction"])
def forecast_aqi(city: str = Query(..., min_length=1, max_length=80), days: int = Query(7, ge=1, le=30)):
    unavailable("No independently evaluated forecasting model or verified data window is available.")


@app.get("/hotspots", tags=["Hotspots"])
def get_hotspots(top_n: int = Query(50, ge=1, le=500), method: str = Query("any", pattern="^(pct|dbscan|iso|any)$"), min_hcho: float = Query(0.0, ge=0)):
    unavailable("No reviewed hotspot dataset with source, observation time, and units is available.")


@app.get("/explain", tags=["Explainability"])
def get_explanations(city: str = Query("Delhi", min_length=1, max_length=80), top_n: int = Query(10, ge=1, le=50)):
    unavailable("No explanation tied to a validated model artifact is available.")


@app.post("/analyze", tags=["Agent"])
def ai_analyze(req: AnalyzeRequest):
    if not req.use_mock:
        unavailable("Provider analysis is not enabled in this educational release.")
    return {
        "city": req.city, "aqi": req.aqi,
        "analysis": (
            f"Entered AQI {req.aqi:g} ({_aqi_category(req.aqi)}). "
            "These are operator-supplied values, not verified measurements. "
            "They do not establish causes, forecasts, health safety, or current restrictions. "
            "For current decisions consult official local advisories."
        ),
        "source": "User-entered illustrative inputs",
        "is_demo": True,
    }


from urban_assistant import build_router, city_snapshot


@app.get("/map-data", tags=["Map"])
def get_map_data(pollutant: str = Query("aqi")):
    if pollutant not in {"aqi", "pm25", "HCHO", "no2", "fire"}:
        raise HTTPException(400, "Unsupported pollutant")
    records = []
    for city, (lat, lon) in CITY_COORDS.items():
        if pollutant == "aqi":
            snap = city_snapshot(MASTER_DF, city, _aqi_category)
            records.append({"city": city, "latitude": lat, "longitude": lon, **snap})
        elif MASTER_DF is not None and {"city", pollutant}.issubset(MASTER_DF.columns):
            rows = MASTER_DF.loc[MASTER_DF["city"] == city]
            if "date" in rows:
                rows = rows.sort_values("date", na_position="first")
            if rows.empty:
                continue
            try:
                val = float(rows.iloc[-1][pollutant])
            except (TypeError, ValueError):
                continue
            if np.isfinite(val) and val >= 0:
                records.append({"city": city, "latitude": lat, "longitude": lon, pollutant: val})
    source = "Configured dataset (freshness and provenance unverified)" if MASTER_DF is not None else "Bundled examples (not current observations)"
    return {"pollutant": pollutant, "source": source, "data": records}


app.include_router(build_router(lambda: MASTER_DF, CITY_COORDS, _aqi_category))
