# Central configuration module or file.

# All environment-specific / deployment-specific values (database URL,
# Redis connection, Celery settings, external API base URL, etc.)
# all values are read from env file.

import os
from functools import lru_cache
class Settings:
    # Database settings
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./weather_monitor.db")
    
    # Redis and celery settings
    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", 6379))
    REDIS_DB: int = int(os.getenv("REDIS_DB", 0))
    
    @property
    def REDIS_URL(self) -> str:
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
    
    CELERY_BROKER_URL: str = os.getenv("CELERY_BROKER_URL", "")
    CELERY_RESULT_BACKEND: str = os.getenv("CELERY_RESULT_BACKEND", "")
    # TASK INTERVAL
    WEATHER_FETCH_INTERVAL_SECONDS: int = int(
        os.getenv("WEATHER_FETCH_INTERVAL_SECONDS", 60)
    )

    #WEATHER API
    OPEN_METEO_BASE_URL: str = os.getenv(
        "OPEN_METEO_BASE_URL", "https://api.open-meteo.com/v1/forecast"
    )
    OPEN_METEO_TIMEOUT_SECONDS: int = int(
        os.getenv("OPEN_METEO_TIMEOUT_SECONDS", 10)
    )
    APP_NAME: str = "Weather Monitoring Service"
    API_V1_PREFIX: str = ""

    def __init__(self):
        # If explicit broker/backend URLs NOT provided, derive them
        # from the Redis settings above.
        if not self.CELERY_BROKER_URL:
            self.CELERY_BROKER_URL = self.REDIS_URL
        if not self.CELERY_RESULT_BACKEND:
            self.CELERY_RESULT_BACKEND = self.REDIS_URL


@lru_cache()
def get_settings() -> Settings:
    """Cached settings accessor so we don't rebuild the object on every call."""
    return Settings()


settings = get_settings()
