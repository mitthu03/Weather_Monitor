"""
It is business logic for managing monitored cities.
  - Routers stay minimal (just HTTP code).
  - This logic can be reused  by Celery tasks without going
    through the HTTP layer.
"""

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.exceptions import (
    CityAlreadyExistsError,
    CityNotFoundError,
    DatabaseOperationError,
)
from app.models.city import MonitoredCity
from app.schemas.city import CityCreate


def create_city(db: Session, payload: CityCreate) -> MonitoredCity:
    #Insert a new monitored city.
    existing = (
        db.query(MonitoredCity)
        .filter(MonitoredCity.city.ilike(payload.city))
        .first()
    )
    # If a city with the same name already exists, raise an error.
    if existing:
        raise CityAlreadyExistsError(
            f"City '{payload.city}' is already being monitored."
        )

    try:
        new_city = MonitoredCity(
            city=payload.city,
            latitude=payload.latitude,
            longitude=payload.longitude,
        )
        db.add(new_city)
        db.commit()
        db.refresh(new_city)
        return new_city
    except SQLAlchemyError as exc:
        db.rollback()
        raise DatabaseOperationError(
            f"Could not save city '{payload.city}' due to a database error."
        ) from exc


def list_cities(db: Session) -> list[MonitoredCity]:
    #used to return all monitored cities.
    try:
        return db.query(MonitoredCity).order_by(MonitoredCity.id).all()
    except SQLAlchemyError as exc:
        raise DatabaseOperationError("Could not retrieve cities.") from exc


def get_city_by_name(db: Session, city_name: str) -> MonitoredCity:

    #Fetch a single city by name 
    try:
        city_obj = (
            db.query(MonitoredCity)
            .filter(MonitoredCity.city.ilike(city_name))
            .first()
        )
    # If a database error occurs, raise a DatabaseOperationError.
    except SQLAlchemyError as exc:
        raise DatabaseOperationError(f"Could not retrieve city '{city_name}'.") from exc

    if not city_obj:
        raise CityNotFoundError(f"City '{city_name}' is not being monitored.")
    return city_obj


def get_all_cities_raw(db: Session) -> list[MonitoredCity]:
    #celery use this internally
    return db.query(MonitoredCity).all()
