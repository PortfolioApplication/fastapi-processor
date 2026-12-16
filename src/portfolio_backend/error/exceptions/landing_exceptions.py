from portfolio_backend.core.exceptions import (
    ResourceAlreadyExistsException,
    ResourceNotFoundException,
)


class LandingPageAlreadyExistsException(ResourceAlreadyExistsException):
    pass


class LandingPageNotFoundException(ResourceNotFoundException):
    pass
