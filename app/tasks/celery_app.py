# Celery app instance for the weather-monitor project.
#run Celery worker and celery beat scheduler(triggers periodic tasks every 1 minute) with this app instance.
from celery import Celery
from celery.schedules import schedule

from app.config import settings

celery_app = Celery(
    "weather_monitor",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.tasks.weather_tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    broker_connection_retry_on_startup=True,
)

# Celery Beat schedule: run the weather-fetch task every N seconds (60 seconds by default).
celery_app.conf.beat_schedule = {
    "fetch-weather-every-minute": {
        "task": "app.tasks.weather_tasks.fetch_weather_for_all_cities",
        "schedule": schedule(run_every=settings.WEATHER_FETCH_INTERVAL_SECONDS),
    },
}