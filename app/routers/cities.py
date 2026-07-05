from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.city import CityCreate, CityResponse
from app.services import city_service

router = APIRouter(prefix="/cities", tags=["Cities"])


@router.post("", response_model=CityResponse, status_code=status.HTTP_201_CREATED)
def add_city(payload: CityCreate, db: Session = Depends(get_db)):
    #adding a new city to the monitored list.
    return city_service.create_city(db, payload)


@router.get("", response_model=list[CityResponse])
def get_cities(db: Session = Depends(get_db)):
    return city_service.list_cities(db)
