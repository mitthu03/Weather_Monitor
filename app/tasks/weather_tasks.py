#Celery tasks for the weather monitoring service.

from app.database import SessionLocal
from app.exceptions import DatabaseOperationError, WeatherAPIError
from app.services import city_service, open_meteo_client, weather_service
from app.tasks.celery_app import celery_app


@celery_app.task(
    name="app.tasks.weather_tasks.fetch_weather_for_all_cities",
    bind=True,
    max_retries=3,
    default_retry_delay=30,
)
def fetch_weather_for_all_cities(self):
    db = SessionLocal()
    processed = 0
    failed = 0

    try:
        cities = city_service.get_all_cities_raw(db)

        if not cities:
            return {"processed": 0, "failed": 0}

        for city in cities:
            try:
                weather_data = open_meteo_client.fetch_current_weather(
                    latitude=city.latitude, longitude=city.longitude
                )
                weather_service.save_weather_reading(
                    db,
                    city_name=city.city,
                    temperature=weather_data["temperature"],
                    wind_speed=weather_data["wind_speed"],
                    weather_code=weather_data["weather_code"],
                )
                processed += 1

            except WeatherAPIError as exc:
                # API problem fetching this one city's reading — move on.
                failed += 1
            except DatabaseOperationError as exc:
                # DB problem storing this one city's reading — move on.
                failed += 1

        return {"processed": processed, "failed": failed}

    except Exception as exc:
        # Something unexpected at the task level (e.g. DB connection
        raise self.retry(exc=exc)

    finally:
        db.close()
