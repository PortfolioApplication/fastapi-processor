import logging

from fastapi import UploadFile

from portfolio_backend.core.config import settings
from portfolio_backend.core.exceptions import (
    ResourceAlreadyExistsException,
)
from portfolio_backend.daos.multimedia_dao import MultimediaDAO
from portfolio_backend.error.exceptions.mediafile_exceptions import (
    CategoryException,
    InvalidFileException,
    MultimediaNotFoundException,
)
from portfolio_backend.persistence.models.multimedia_models import (
    MultimediaModel,
)
from portfolio_backend.persistence.models.user_models import UserModel
from portfolio_backend.persistence.schemas.multimedia_schema import (
    MediaModuleType,
    multimediaCreateSchema,
    multimediaUrlSchema,
)
from portfolio_backend.utils.file_validation_util import validate_multimedia
from portfolio_backend.utils.image_util import (
    delete_file_from_s3,
    generate_presigned_url,
    generate_s3_key,
    upload_file_to_s3,
)

logger = logging.getLogger(__name__)

SUPPORTED_CATEGORIES = {
    "landingpage": {"img"},
    "about": {"img"},
    "company": {"img"},
    "project": {"img"},
    "domain": {"img"},
    "technical": {"img"},
    "certificate": {"img", "files"},
    "document": {"files"},
}


class MultimediaService:
    def __init__(self, dao: MultimediaDAO):
        self.dao = dao

    def upload_multimedia(
        self,
        user_id: int,
        module: MediaModuleType,
        file: UploadFile,
    ) -> MultimediaModel:
        user = (
            self.dao.db.query(UserModel)
            .filter(UserModel.id == user_id)
            .populate_existing()
            .with_for_update()
            .first()
        )
        if user is None or not user.is_active:
            raise MultimediaNotFoundException("Active user not found")

        validated_file = validate_multimedia(file)
        if validated_file.category not in SUPPORTED_CATEGORIES[module]:
            raise CategoryException(
                f"Module '{module}' does not support this file category"
            )

        object_key = generate_s3_key(
            user_id=user_id,
            category=validated_file.category,
            extension=validated_file.extension,
        )
        media_data = multimediaCreateSchema(
            userId=user_id,
            module=module,
            original_filename=validated_file.original_filename[:255],
            object_key=object_key,
            content_type=validated_file.content_type,
            file_size=validated_file.file_size,
            category=validated_file.category,
        )

        try:
            multimedia = self.dao.create_multimedia(media_data)
            media_id = multimedia.id
            self.dao.db.commit()
        except Exception:
            self.dao.db.rollback()
            raise

        try:
            upload_file_to_s3(
                file=file.file,
                object_key=object_key,
                content_type=validated_file.content_type,
            )
        except Exception:
            try:
                failed = self.dao.update_multimedia_status(media_id, "failed")
                if failed is not None:
                    self.dao.db.commit()
            except Exception:
                self.dao.db.rollback()
                logger.exception(
                    "Failed to update multimedia status: %s",
                    media_id,
                )
            raise

        return multimedia

    def mark_ready_for_attachment(
        self,
        user_id: int,
        module: MediaModuleType,
        media_id: int,
    ) -> MultimediaModel:
        user = (
            self.dao.db.query(UserModel)
            .filter(UserModel.id == user_id)
            .populate_existing()
            .with_for_update()
            .first()
        )
        if user is None or not user.is_active:
            raise InvalidFileException("User account is not active")

        multimedia = self.dao.fetch_multimedia_by_id_for_update(media_id)
        if multimedia is None or multimedia.userId != user_id:
            raise MultimediaNotFoundException("Multimedia record not found")
        if multimedia.module != module:
            raise InvalidFileException(
                "Multimedia belongs to a different portfolio module"
            )
        if multimedia.status != "pending":
            raise InvalidFileException("Multimedia is not available")
        if self.dao.is_multimedia_referenced(media_id):
            raise ResourceAlreadyExistsException(
                "Multimedia is already attached to a portfolio record"
            )

        multimedia.status = "ready"
        self.dao.db.flush()
        return multimedia

    def mark_deleting_for_attachment(
        self,
        user_id: int,
        module: MediaModuleType,
        media_id: int,
    ) -> MultimediaModel:
        user = (
            self.dao.db.query(UserModel)
            .filter(UserModel.id == user_id)
            .populate_existing()
            .with_for_update()
            .first()
        )
        if user is None:
            raise MultimediaNotFoundException("User not found")

        multimedia = self.dao.fetch_multimedia_by_id_for_update(media_id)
        if multimedia is None or multimedia.userId != user_id:
            raise MultimediaNotFoundException("Multimedia record not found")
        if multimedia.module != module:
            raise InvalidFileException(
                "Multimedia belongs to a different portfolio module"
            )
        if multimedia.status not in {"ready", "deleting"}:
            raise InvalidFileException("Multimedia is not available")

        multimedia.status = "deleting"
        self.dao.db.flush()
        return multimedia

    def _recover_abandoned_attachment(
        self,
        user_id: int,
        module: MediaModuleType,
        media_id: int,
    ) -> bool:
        self.dao.db.rollback()

        try:
            multimedia = self.dao.fetch_multimedia_by_id_for_update(media_id)
            if multimedia is None or multimedia.userId != user_id:
                raise MultimediaNotFoundException("Multimedia record not found")
            if multimedia.module != module:
                raise InvalidFileException(
                    "Multimedia belongs to a different portfolio module"
                )
            if multimedia.status not in {"pending", "failed"}:
                raise InvalidFileException(
                    "Only abandoned pending or failed multimedia can be recovered"
                )
            if self.dao.is_multimedia_referenced(media_id):
                raise ResourceAlreadyExistsException(
                    "Multimedia is attached to a portfolio record"
                )

            multimedia.status = "deleting"
            self.dao.db.flush()
            self.dao.db.commit()
        except Exception:
            self.dao.db.rollback()
            raise

        return self.cleanup_unreferenced_multimedia(user_id, media_id)

    def fetch_multimedia_by_id(
        self,
        user_id: int,
        media_id: int,
    ) -> MultimediaModel:
        multimedia = self.dao.fetch_multimedia_by_id(media_id)
        if multimedia is None or multimedia.userId != user_id:
            raise MultimediaNotFoundException("Multimedia record not found")
        return multimedia

    def fetch_user_multimedia(
        self,
        user_id: int,
    ) -> list[MultimediaModel]:
        return self.dao.fetch_multimedia_by_user_id(user_id)

    def get_multimedia_url(
        self,
        user_id: int,
        media_id: int,
        module: MediaModuleType | None = None,
    ) -> multimediaUrlSchema:
        multimedia = self.fetch_multimedia_by_id(user_id, media_id)
        if module is not None and multimedia.module != module:
            raise InvalidFileException(
                "Multimedia belongs to a different portfolio module"
            )
        if multimedia.status != "ready":
            raise InvalidFileException("Multimedia file is not available")

        url = generate_presigned_url(multimedia.object_key)
        return multimediaUrlSchema(
            id=multimedia.id,
            url=url,
            expires_in=settings.S3_PRESIGNED_URL_EXPIRY,
        )

    def cleanup_unreferenced_multimedia(
        self,
        user_id: int,
        media_id: int,
    ) -> bool:
        try:
            multimedia = self.dao.fetch_multimedia_by_id_for_update(media_id)
            if multimedia is None or multimedia.userId != user_id:
                raise MultimediaNotFoundException("Multimedia record not found")
            if multimedia.status == "pending":
                raise InvalidFileException("Pending multimedia cannot be deleted")
            if multimedia.status not in {"ready", "failed", "deleting"}:
                raise InvalidFileException("Multimedia is not available")
            if self.dao.is_multimedia_referenced(media_id):
                raise ResourceAlreadyExistsException(
                    "Multimedia is attached to a portfolio record"
                )
        except Exception:
            self.dao.db.rollback()
            raise

        object_key = multimedia.object_key
        try:
            if multimedia.status != "deleting":
                multimedia.status = "deleting"
                self.dao.db.flush()
            self.dao.db.commit()
        except Exception:
            self.dao.db.rollback()
            raise

        try:
            delete_file_from_s3(object_key)
        except Exception:
            logger.exception(
                "S3 cleanup failed for multimedia: %s",
                media_id,
            )
            raise

        try:
            if not self.dao.delete_multimedia(media_id):
                raise MultimediaNotFoundException("Multimedia record not found")
            self.dao.db.commit()
            return True
        except Exception:
            self.dao.db.rollback()
            raise

    def delete_multimedia(
        self,
        user_id: int,
        media_id: int,
    ) -> bool:
        multimedia = self.dao.fetch_multimedia_by_id(media_id)
        if multimedia is None or multimedia.userId != user_id:
            raise MultimediaNotFoundException("Multimedia record not found")
        if self.dao.is_multimedia_referenced(media_id):
            raise ResourceAlreadyExistsException(
                "Multimedia is attached to a portfolio record"
            )
        return self.cleanup_unreferenced_multimedia(user_id, media_id)

    def prepare_and_cleanup_user_multimedia(
        self,
        user_id: int,
    ) -> bool:
        media_items = self.dao.fetch_multimedia_by_user_id(user_id)
        if any(media.status == "pending" for media in media_items):
            raise InvalidFileException(
                "User deletion cannot proceed while multimedia upload is active"
            )

        ordered_media = sorted(media_items, key=lambda media: media.id)
        try:
            for media in ordered_media:
                locked = self.dao.fetch_multimedia_by_id_for_update(media.id)
                if (
                    locked is None
                    or locked.userId != user_id
                    or locked.status not in {"ready", "failed", "deleting"}
                ):
                    raise InvalidFileException(
                        "Multimedia status or ownership changed during cleanup"
                    )
                locked.status = "deleting"
            self.dao.db.flush()
            self.dao.db.commit()
        except Exception:
            self.dao.db.rollback()
            raise

        cleanup_failed = False
        for media in ordered_media:
            try:
                delete_file_from_s3(media.object_key)
            except Exception:
                cleanup_failed = True
                logger.exception(
                    "User multimedia cleanup failed: %s",
                    media.id,
                )

        return not cleanup_failed
