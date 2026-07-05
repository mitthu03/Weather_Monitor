# It's the ONE place that knows about Open-Meteo's request/response shape.
 # It's easy to mock in tests.
 # All network-related failures are normalized into WeatherAPIError.

import requests

from app.config import settings
from app.exceptions import WeatherAPIError


def fetch_current_weather(latitude: float, longitude: float) -> dict:
    #used to fetch current weather data from Open-Meteo API for given latitude and longitude.
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current_weather": "true",
    }

    try:
        response = requests.get(
            settings.OPEN_METEO_BASE_URL,
            params=params,
            timeout=settings.OPEN_METEO_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
    except requests.exceptions.Timeout as exc:
        raise WeatherAPIError(
            f"Timed out calling Open-Meteo for ({latitude}, {longitude})."
        ) from exc
    except requests.exceptions.ConnectionError as exc:
        raise WeatherAPIError(
            f"Network error calling Open-Meteo for ({latitude}, {longitude})."
        ) from exc
    except requests.exceptions.HTTPError as exc:
        raise WeatherAPIError(
            f"Open-Meteo returned an error status for ({latitude}, {longitude}): "
            f"{response.status_code}."
        ) from exc
    except requests.exceptions.RequestException as exc:
        raise WeatherAPIError(
            f"Unexpected error calling Open-Meteo for ({latitude}, {longitude})."
        ) from exc

    try:
        payload = response.json()
        current = payload["current_weather"]
        return {
            "temperature": float(current["temperature"]),
            "wind_speed": float(current["windspeed"]),
            "weather_code": int(current["weathercode"]),
        }
    except (ValueError, KeyError, TypeError) as exc:
        raise WeatherAPIError(
            "Open-Meteo response was missing expected weather fields."
        ) from exc
