import logging

from portfolio_backend.core.config import settings
from portfolio_backend.core.jwt import create_access_token
from portfolio_backend.core.security import hash_password, verify_password
from portfolio_backend.daos.users_dao import UsersDao
from portfolio_backend.error.exceptions.mediafile_exceptions import InvalidFileException
from portfolio_backend.error.exceptions.user_exceptions import (
    EmailAlreadyExistsException,
    InactiveUserException,
    InvalidCredentialsException,
    ReservedEmailException,
    UserNotFoundException,
)
from portfolio_backend.persistence.schemas.users_schema import (
    userCreateSchema,
    userLoginSchema,
    userUpdateSchema,
)
from portfolio_backend.service.multimedia_service import MultimediaService

logger = logging.getLogger(__name__)


class UserService:
    def __init__(
        self,
        dao: UsersDao,
        multimedia_service: MultimediaService,
    ):
        self.dao = dao
        self.multimedia_service = multimedia_service

    def create_user(self, payload: userCreateSchema):
        if payload.email.casefold() == settings.SUPER_ADMIN_EMAIL.casefold():
            raise ReservedEmailException("This email is reserved")
        if self.dao.fetch_user_by_email(payload.email):
            raise EmailAlreadyExistsException("Email already exists")

        hashed_password = hash_password(payload.password)
        return self.dao.create_Users(payload, hashed_password)

    def login_user(self, payload: userLoginSchema) -> dict[str, str]:
        user = self.dao.fetch_user_by_email(payload.email)
        if user is None or not verify_password(payload.password, user.password):
            raise InvalidCredentialsException("Invalid email or password")
        if not user.is_active:
            raise InactiveUserException("User is not active")
        return {
            "access_token": create_access_token(data={"sub": str(user.id)}),
            "token_type": "bearer",
        }

    def list_users(self, page: int = 1, limit: int = 10):
        return self.dao.fetch_users_all(page, limit)

    def get_user_by_id(self, user_id: int):
        user = self.dao.fetch_user_by_id(user_id)
        if user is None:
            raise UserNotFoundException("No user found")
        return user

    def get_user_by_email(self, email: str):
        user = self.dao.fetch_user_by_email(email)
        if user is None:
            raise UserNotFoundException("No user found")
        return user

    def update_user(self, user_id: int, payload: userUpdateSchema):
        user = self.dao.update_user(user_id, payload)
        if user is None:
            raise UserNotFoundException("User not found")
        return user

    def delete_user(self, user_id: int):
        user = self.dao.fetch_user_by_id_for_update(user_id)
        if user is None:
            raise UserNotFoundException("User not found")
        try:
            user.is_active = False
            self.dao.db.flush()
            self.dao.db.commit()
        except Exception:
            self.dao.db.rollback()
            raise

        try:
            storage_cleaned = (
                self.multimedia_service.prepare_and_cleanup_user_multimedia(user_id)
            )
        except Exception:
            self.dao.db.rollback()
            raise

        if not storage_cleaned:
            raise InvalidFileException("User multimedia cleanup failed; retry deletion")

        try:
            user = self.dao.fetch_user_by_id_for_update(user_id)
            if user is None:
                raise UserNotFoundException("User not found")
            user = self.dao.delete_user(user_id)
            self.dao.db.commit()
            return user
        except Exception:
            self.dao.db.rollback()
            raise
