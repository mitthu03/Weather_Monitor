# FastAPI application entry point. Run with `uvicorn app.main:app --reload` for development.

from fastapi import FastAPI

from app.config import settings
from app.database import init_db
from app.exception_handling import register_exception_handlers
from app.routers import cities, weather

app = FastAPI(
    title=settings.APP_NAME,
    description="A FastAPI + Celery + Redis service that periodically "
    "fetches and stores weather data for configured cities.",
    version="1.0.0",
)

register_exception_handlers(app)

app.include_router(cities.router)
app.include_router(weather.router)


@app.on_event("startup")
def on_startup():
    #Create database tables if they don't exist.
    init_db()


@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok", "service": settings.APP_NAME}
