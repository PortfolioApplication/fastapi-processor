from portfolio_backend.error.base import AppBaseException


class UserNotFoundException(AppBaseException):
    status_code = 404


class EmailAlreadyExistsException(AppBaseException):
    status_code = 409


class InvalidCredentialsException(AppBaseException):
    status_code = 401


class ReservedEmailException(AppBaseException):
    status_code = 403


class InactiveUserException(AppBaseException):
    status_code = 403


class ForbiddenException(AppBaseException):
    status_code = 403
