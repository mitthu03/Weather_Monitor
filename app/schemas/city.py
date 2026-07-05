from datetime import datetime
from pydantic import BaseModel, Field, field_validator

class CityCreate(BaseModel):
    #city schema for city monitor table
    city: str = Field(..., min_length=1, max_length=100, examples=["Mumbai"])
    latitude: float = Field(..., examples=[19.0760])
    longitude: float = Field(..., examples=[72.8777])

    @field_validator("latitude")
    @classmethod
    def validate_latitude(cls, v: float) -> float:
        if not (-90.0 <= v <= 90.0):
            raise ValueError("latitude must be between -90 and 90")
        return v

    @field_validator("longitude")
    @classmethod
    def validate_longitude(cls, v: float) -> float:
        if not (-180.0 <= v <= 180.0):
            raise ValueError("longitude must be between -180 and 180")
        return v

    @field_validator("city")
    @classmethod
    def validate_city_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("city name cannot be blank")
        return v


class CityResponse(BaseModel):
    id: int
    city: str
    latitude: float
    longitude: float
    created_at: datetime

    class Config:
        from_attributes = True
