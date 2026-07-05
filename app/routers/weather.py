from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.weather import WeatherHistoryResponse
from app.services import city_service, weather_service

router = APIRouter(prefix="/cities", tags=["Weather History"])


@router.get("/{city}/history", response_model=list[WeatherHistoryResponse])
def get_city_weather_history(city: str, db: Session = Depends(get_db)):
    # Confirms the city is actually being monitored
    city_service.get_city_by_name(db, city)

    return weather_service.get_history_for_city(db, city)
