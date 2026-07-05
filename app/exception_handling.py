#exception handling for database json response api etc
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from app.exceptions import (
    CityAlreadyExistsError,
    CityNotFoundError,
    DatabaseOperationError,
    InvalidCoordinatesError,
    WeatherAPIError,
    WeatherAppException,
)


def _error_response(status_code: int, message: str) -> JSONResponse:
    return JSONResponse(status_code=status_code, content={"detail": message})


def register_exception_handlers(app: FastAPI) -> None:

    @app.exception_handler(CityAlreadyExistsError)
    async def city_already_exists_handler(request: Request, exc: CityAlreadyExistsError):
        return _error_response(status.HTTP_409_CONFLICT, exc.message)

    @app.exception_handler(CityNotFoundError)
    async def city_not_found_handler(request: Request, exc: CityNotFoundError):
        return _error_response(status.HTTP_404_NOT_FOUND, exc.message)

    @app.exception_handler(InvalidCoordinatesError)
    async def invalid_coordinates_handler(request: Request, exc: InvalidCoordinatesError):
        return _error_response(status.HTTP_422_UNPROCESSABLE_ENTITY, exc.message)

    @app.exception_handler(WeatherAPIError)
    async def weather_api_error_handler(request: Request, exc: WeatherAPIError):
        return _error_response(status.HTTP_502_BAD_GATEWAY, exc.message)

    @app.exception_handler(DatabaseOperationError)
    async def database_error_handler(request: Request, exc: DatabaseOperationError):
        return _error_response(status.HTTP_500_INTERNAL_SERVER_ERROR, exc.message)

    @app.exception_handler(SQLAlchemyError)
    async def sqlalchemy_error_handler(request: Request, exc: SQLAlchemyError):
        return _error_response(
            status.HTTP_500_INTERNAL_SERVER_ERROR, "A database error occurred."
        )

    @app.exception_handler(WeatherAppException)
    async def generic_app_exception_handler(request: Request, exc: WeatherAppException):
        return _error_response(status.HTTP_500_INTERNAL_SERVER_ERROR, exc.message)

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        return _error_response(
            status.HTTP_500_INTERNAL_SERVER_ERROR, "An unexpected error occurred."
        )
