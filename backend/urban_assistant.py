from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app import app, CITY_COORDS, MASTER_DF, _aqi_category
