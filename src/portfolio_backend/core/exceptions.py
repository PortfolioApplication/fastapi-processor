class AppBaseException(Exception):
    status_code = 400

    def __init__(self, detail: str):
        self.detail = detail
        super().__init__(detail)


class ResourceNotFoundException(AppBaseException):
    status_code = 404


class ResourceAlreadyExistsException(AppBaseException):
    status_code = 409


class ValidationException(AppBaseException):
    status_code = 422


class DatabaseException(AppBaseException):
    status_code = 500


class BusinessLogicException(AppBaseException):
    status_code = 400
