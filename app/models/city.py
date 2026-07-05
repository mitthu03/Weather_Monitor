#model for monitoring city
from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Float, Integer, String

from app.database import Base

class MonitoredCity(Base):

    __tablename__ = "monitored_cities"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    city = Column(String(100), nullable=False, unique=True, index=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))