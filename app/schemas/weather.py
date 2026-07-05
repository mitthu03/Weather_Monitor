from datetime import datetime
from pydantic import BaseModel

class WeatherHistoryResponse(BaseModel):
    id: int
    city: str
    temperature: float
    wind_speed: float
    weather_code: int
    fetched_at: datetime

    class Config:
        from_attributes = True
