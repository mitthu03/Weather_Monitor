#this logic for weather history.

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.exceptions import DatabaseOperationError
from app.models.weather import WeatherHistory


def get_history_for_city(db: Session, city_name: str) -> list[WeatherHistory]:
    #return all weather history records.
    try:
        return (
            db.query(WeatherHistory)
            .filter(WeatherHistory.city.ilike(city_name))
            .order_by(WeatherHistory.fetched_at.desc())
            .all()
        )
    except SQLAlchemyError as exc:
        raise DatabaseOperationError(
            f"Could not retrieve weather history for '{city_name}'."
        ) from exc


def save_weather_reading(
    db: Session,
    city_name: str,
    temperature: float,
    wind_speed: float,
    weather_code: int,
) -> WeatherHistory:
    try:
        record = WeatherHistory(
            city=city_name,
            temperature=temperature,
            wind_speed=wind_speed,
            weather_code=weather_code,
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        return record
    except SQLAlchemyError as exc:
        db.rollback()
        raise DatabaseOperationError(
            f"Could not save weather reading for '{city_name}'."
        ) from exc
