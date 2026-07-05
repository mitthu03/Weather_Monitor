#model for weather history
from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Float, Integer, String
from app.database import Base

class WeatherHistory(Base):

    __tablename__ = "weather_history"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    city = Column(String(100), nullable=False, index=True)
    temperature = Column(Float, nullable=False)
    wind_speed = Column(Float, nullable=False)
    weather_code = Column(Integer, nullable=False)
    fetched_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)
