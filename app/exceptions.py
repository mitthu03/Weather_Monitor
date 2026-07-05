#custom exceptions 
class WeatherAppException(Exception):

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class CityAlreadyExistsError(WeatherAppException):
    #raising if city already in db
    pass


class CityNotFoundError(WeatherAppException):
    #raising when city not available or found
    pass


class InvalidCoordinatesError(WeatherAppException):
    #raising when latitude or longitude wrong
    pass


class WeatherAPIError(WeatherAppException):
    #raising when api not work or fails
    pass


class DatabaseOperationError(WeatherAppException):
    #raising database error
    pass
