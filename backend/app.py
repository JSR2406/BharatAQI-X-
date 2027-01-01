"""
BharatAQI-X: FastAPI backend for air quality data, forecasts, explainability, and urban guidance.
"""
import logging, json, os, sys
from pathlib import Path
from typing import Optional, List
from datetime import date, datetime

import numpy as np
import pandas as pd
import joblib
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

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
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL = None
HOTSPOT_DATA = None
MASTER_DF = None


def _load_resources():
    global MODEL, HOTSPOT_DATA, MASTER_DF
    try:
        model_path = MODELS_DIR / "lightgbm_model.pkl"
        if model_path.exists():
            MODEL = joblib.load(model_path)
            logger.info("Model loaded")
        else:
            logger.warning("No trained model found; predictions will use heuristics")
    except Exception as exc:
        logger.error("Model load error: %s", exc)
    hotspot_path = OUTPUTS / "hcho_hotspots_full.csv"
    if hotspot_path.exists():
        HOTSPOT_DATA = pd.read_csv(hotspot_path)
        logger.info("Hotspot data loaded: %s rows", len(HOTSPOT_DATA))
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


class PredictRequest(BaseModel):
    city: str = Field(..., example="Delhi")
    date: str = Field(..., example="2024-06-15")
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


class AnalyzeRequest(BaseModel):
    city: str = Field(..., example="Delhi")
    aqi: float = Field(..., example=200)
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
    date: str = Field("2024-01-01")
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


def _heuristic_aqi(req: PredictRequest) -> float:
    return min(500, max(0, req.pm25 * 1.5 + req.no2 * 0.5 + req.so2 * 0.3 + req.co * 20 + req.pm10 * 0.3 + req.fire_count * 2))


def _build_feature_vector(req: PredictRequest) -> dict:
    dt = pd.to_datetime(req.date)
    return {
        "pm25": req.pm25, "pm10": req.pm10, "no2": req.no2,
        "so2": req.so2, "co": req.co, "o3": req.o3, "HCHO": req.HCHO,
        "temperature": req.temperature, "humidity": req.humidity,
        "pressure": req.pressure, "wind_speed": req.wind_speed,
        "latitude": req.latitude, "longitude": req.longitude,
        "month": dt.month, "fire_count": req.fire_count,
        "day_of_year": dt.day_of_year, "is_weekend": int(dt.weekday() >= 5),
        "month_sin": np.sin(2 * np.pi * dt.month / 12),
        "month_cos": np.cos(2 * np.pi * dt.month / 12),
    }


@app.get("/", tags=["Root"])
def root():
    return {"project": "BharatAQI-X", "version": "1.1.0", "description": "Air quality digital twin and urban air-quality assistant for India", "endpoints": ["/predict", "/forecast", "/hotspots", "/explain", "/analyze", "/assistant/chat", "/cities", "/health", "/docs"]}


@app.get("/health", tags=["Health"])
def health():
    return {"status": "healthy", "model_loaded": MODEL is not None, "hotspot_data": HOTSPOT_DATA is not None, "timestamp": datetime.utcnow().isoformat()}


@app.get("/cities", tags=["Reference"])
def get_cities():
    return {"cities": [{"name": name, "latitude": lat, "longitude": lon} for name, (lat, lon) in CITY_COORDS.items()]}


@app.post("/predict", tags=["Prediction"])
def predict_aqi(req: PredictRequest):
    try:
        if MODEL is not None:
            feats = _build_feature_vector(req)
            X = pd.DataFrame([feats])
            cols = [c for c in X.columns if c in (MODEL.feature_name_() if hasattr(MODEL, "feature_name_") else X.columns)]
            predicted_aqi = float(MODEL.predict(X.reindex(columns=cols if cols else X.columns, fill_value=0))[0])
        else:
            predicted_aqi = _heuristic_aqi(req)
        return {"city": req.city, "date": req.date, "predicted_aqi": round(predicted_aqi, 1), "category": _aqi_category(predicted_aqi), "model_used": "LightGBM" if MODEL else "heuristic", "input_summary": {"pm25": req.pm25, "pm10": req.pm10, "no2": req.no2, "HCHO": req.HCHO}}
    except Exception as exc:
        logger.exception("/predict error")
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/forecast", tags=["Prediction"])
def forecast_aqi(city: str = Query(..., example="Delhi"), days: int = Query(7, ge=1, le=30)):
    try:
        if MASTER_DF is not None and city in MASTER_DF["city"].values:
            city_df = MASTER_DF[MASTER_DF["city"] == city].sort_values("date")
            last_known = city_df["aqi"].tail(30).values
            trend, base_aqi = np.polyfit(range(len(last_known)), last_known, 1)[0], last_known[-1]
        else:
            base_aqi, trend = 150.0, 0.0
        forecast = []
        for i in range(1, days + 1):
            pred_aqi = max(0, min(500, base_aqi + trend * i + np.random.normal(0, 8)))
            forecast.append({"day": i, "aqi": round(pred_aqi, 1), "category": _aqi_category(pred_aqi)})
        return {"city": city, "forecast_days": days, "forecast": forecast}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/hotspots", tags=["Hotspots"])
def get_hotspots(top_n: int = Query(50, ge=1, le=500), method: str = Query("any", enum=["pct", "dbscan", "iso", "any"]), min_hcho: float = Query(0.0, ge=0)):
    try:
        if HOTSPOT_DATA is None:
            mock = [{"latitude": 28.6, "longitude": 77.2, "HCHO": 8.2e-5, "state": "Delhi", "cluster": 0}, {"latitude": 30.2, "longitude": 75.8, "HCHO": 7.1e-5, "state": "Punjab", "cluster": 1}, {"latitude": 25.3, "longitude": 83.0, "HCHO": 6.8e-5, "state": "Uttar Pradesh", "cluster": 2}]
            return {"count": len(mock), "hotspots": mock, "method": method}
        df = HOTSPOT_DATA.copy()
        if method == "pct": mask = df.get("is_hotspot_pct", pd.Series(False, index=df.index))
        elif method == "dbscan": mask = df.get("cluster", pd.Series(-1, index=df.index)) >= 0
        elif method == "iso": mask = df.get("is_hotspot_iso", pd.Series(False, index=df.index))
        else: mask = df.get("hotspot_any", pd.Series(False, index=df.index))
        if "HCHO" in df.columns: df = df[df["HCHO"] >= min_hcho]
        hotspots = df[mask].nlargest(top_n, "HCHO") if "HCHO" in df.columns else df[mask].head(top_n)
        return {"count": len(hotspots), "method": method, "hotspots": hotspots[["latitude", "longitude", "HCHO", "state", "cluster"]].fillna("N/A").to_dict(orient="records")}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/explain", tags=["Explainability"])
def get_explanations(city: str = Query("Delhi"), top_n: int = Query(10)):
    fig_dir = BASE_DIR / "figures"
    local_exp_path, global_fi_path = fig_dir / "local_explanations.json", fig_dir / "global_shap_importance.csv"
    response = {"city": city, "status": "ok"}
    if local_exp_path.exists():
        with open(local_exp_path) as file: response["local_explanations"] = json.load(file)
    if global_fi_path.exists():
        response["global_feature_importance"] = pd.read_csv(global_fi_path).head(top_n).to_dict(orient="records")
    else:
        response["global_feature_importance"] = [{"feature": "pm25", "mean_abs_shap": 45.2}, {"feature": "aqi_lag1", "mean_abs_shap": 38.7}, {"feature": "no2", "mean_abs_shap": 22.1}, {"feature": "HCHO", "mean_abs_shap": 18.5}, {"feature": "fire_count", "mean_abs_shap": 12.3}, {"feature": "humidity", "mean_abs_shap": 9.8}, {"feature": "wind_speed", "mean_abs_shap": 8.4}, {"feature": "temperature", "mean_abs_shap": 6.7}][:top_n]
    return response


@app.post("/analyze", tags=["Agent"])
def ai_analyze(req: AnalyzeRequest):
    try:
        from agent import analyze_location
        analysis = analyze_location(city=req.city, aqi=req.aqi, pm25=req.pm25, pm10=req.pm10, no2=req.no2, so2=req.so2, co=req.co, o3=req.o3, hcho=req.hcho, temperature=req.temperature, humidity=req.humidity, wind_speed=req.wind_speed, fire_count=req.fire_count, date=req.date, use_mock=req.use_mock)
        return {"city": req.city, "aqi": req.aqi, "analysis": analysis}
    except Exception as exc:
        logger.exception("/analyze error")
        raise HTTPException(status_code=500, detail=str(exc))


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
