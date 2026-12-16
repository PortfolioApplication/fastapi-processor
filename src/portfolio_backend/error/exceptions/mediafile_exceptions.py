from portfolio_backend.core.exceptions import AppBaseException


class CategoryException(AppBaseException):
    status_code = 400


class userNotFoundException(AppBaseException):
    status_code = 404


class ExtensionException(AppBaseException):
    status_code = 415


class EmptyFileException(AppBaseException):
    status_code = 400


class FileTooLargeException(AppBaseException):
    status_code = 413


class UnsupportedFileTypeException(AppBaseException):
    status_code = 415


class InvalidFileException(AppBaseException):
    status_code = 422


class StorageException(AppBaseException):
    status_code = 503


class MultimediaNotFoundException(AppBaseException):
    status_code = 404
