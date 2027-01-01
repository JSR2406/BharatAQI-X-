"""Educational city-context assistant; no live health or weather inference."""
import math
from typing import Any

import pandas as pd
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

DEMO_AQI = {
    "Delhi": 285, "Mumbai": 118, "Kolkata": 198, "Chennai": 92,
    "Bangalore": 85, "Hyderabad": 105, "Pune": 97, "Ahmedabad": 142,
    "Lucknow": 220, "Kanpur": 268, "Patna": 245, "Jaipur": 165,
}
DISCLAIMER = (
    "Educational information only, not medical advice or an official air-quality advisory. "
    "Check your local official readings and public-health guidance for current decisions."
)


def city_snapshot(master: Any, city: str, category):
    """Do not mix an unavailable dataset city with example values."""
    if master is None:
        aqi = DEMO_AQI.get(city)
        source = "Bundled example (not a current observation)"
        observed_at = None
    else:
        aqi, observed_at = None, None
        source = "Configured dataset (freshness and provenance unverified)"
        if {"city", "aqi"}.issubset(master.columns):
            rows = master.loc[master["city"] == city]
            if "date" in rows:
                dates = pd.to_datetime(rows["date"], errors="coerce", utc=True)
                rows = rows.assign(_observed=dates).sort_values("_observed", na_position="first")
            # No earlier data is silently substituted for an invalid latest row.
            if not rows.empty:
                row = rows.iloc[-1]
                try:
                    value = float(row["aqi"])
                    if math.isfinite(value) and 0 <= value <= 500:
                        aqi = value
                except (TypeError, ValueError):
                    pass
                if aqi is not None and "_observed" in row and pd.notna(row["_observed"]):
                    observed_at = row["_observed"].isoformat()
    return {
        "aqi": aqi, "category": category(aqi) if aqi is not None else None,
        "source": source, "updated_at": observed_at,
        "is_demo": master is None,
    }


class AssistantRequest(BaseModel):
    city: str = Field(..., min_length=1, max_length=80)
    question: str = Field(..., min_length=1, max_length=500)


def build_router(get_master, city_coords, category):
    router = APIRouter()

    @router.post("/assistant/chat")
    def assistant(req: AssistantRequest):
        city, question = req.city.strip(), req.question.strip()
        if city not in city_coords:
            raise HTTPException(400, "Unknown city")
        if not question:
            raise HTTPException(422, "Question must not be empty")
        snapshot = city_snapshot(get_master(), city, category)
        if snapshot["aqi"] is None:
            answer = f"No valid AQI reading is available for {city} in the configured dataset."
        else:
            answer = (
                f"{city}: the available {'example' if snapshot['is_demo'] else 'dataset'} "
                f"AQI is {snapshot['aqi']:g} ({snapshot['category']}). "
                "This is not a verified current reading."
            )
        if any(word in question.lower() for word in ("forecast", "tomorrow", "predict", "next day")):
            answer += " A single AQI value cannot establish a reliable forecast."
        if any(word in question.lower() for word in ("cause", "source", "pollutant", "hcho", "fire")):
            answer += " AQI alone cannot identify pollutant concentrations or emission sources."
        return {
            "city": city, **snapshot, "answer": answer,
            "recommendations": [
                "Check official local AQI readings and advisories before making outdoor plans.",
                "Discuss individual health concerns with a healthcare professional.",
            ],
            "disclaimer": DISCLAIMER,
        }

    return router
