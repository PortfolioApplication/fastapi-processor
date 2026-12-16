import logging

from fastapi import UploadFile

from portfolio_backend.core.exceptions import (
    ResourceAlreadyExistsException,
    ResourceNotFoundException,
    ValidationException,
)
from portfolio_backend.daos.about_dao import AboutDao
from portfolio_backend.persistence.schemas import aboutCreateSchema, aboutUpdateSchema
from portfolio_backend.service._helpers import reject_null_values
from portfolio_backend.service.multimedia_service import MultimediaService

logger = logging.getLogger(__name__)


class AboutService:
    def __init__(self, dao: AboutDao, multimedia_service: MultimediaService):
        self.dao = dao
        self.multimedia_service = multimedia_service

    def _get_response(self, about):
        data = {
            "id": about.id,
            "userId": about.userId,
            "profintro": about.profintro,
            "yearofexp": about.yearofexp,
            "devintrest": about.devintrest,
            "abtimage": about.abtimage,
            "abtimage_url": None,
        }
        if about.abtimage:
            try:
                data["abtimage_url"] = str(
                    self.multimedia_service.get_multimedia_url(
                        about.userId,
                        about.abtimage,
                        "about",
                    ).url
                )
            except Exception:
                logger.exception(
                    "Failed to generate About image URL: %s",
                    about.abtimage,
                )
        return data

    def create_about(
        self,
        user_id: int,
        payload: aboutCreateSchema,
        file: UploadFile | None = None,
    ):
        multimedia = None
        try:
            if file is not None:
                multimedia = self.multimedia_service.upload_multimedia(
                    user_id,
                    "about",
                    file,
                )
            about = self.dao.createAbout(user_id, payload)
            if about is None:
                raise ResourceAlreadyExistsException("About section already exists")
            if multimedia is not None:
                multimedia = self.multimedia_service.mark_ready_for_attachment(
                    user_id,
                    "about",
                    multimedia.id,
                )
                about.abtimage = multimedia.id
            self.dao.db.commit()
        except Exception:
            self.dao.db.rollback()
            if multimedia is not None:
                try:
                    self.multimedia_service._recover_abandoned_attachment(
                        user_id,
                        "about",
                        multimedia.id,
                    )
                except Exception:
                    logger.exception(
                        "Failed to recover abandoned About multimedia: %s",
                        multimedia.id,
                    )
            raise
        return self._get_response(about)

    def get_about(self, user_id: int):
        about = self.dao.GetAbout(user_id)
        if about is None:
            raise ResourceNotFoundException("About section not found")
        return self._get_response(about)

    def update_about(
        self,
        user_id: int,
        payload: aboutUpdateSchema,
        file: UploadFile | None = None,
        remove_file: bool = False,
    ):
        if file is not None and remove_file:
            raise ValidationException(
                "Upload a file or remove the existing file, not both"
            )
        reject_null_values(payload, ("profintro", "yearofexp", "devintrest"))
        old_media_id = None
        new_media = None
        try:
            if file is not None:
                new_media = self.multimedia_service.upload_multimedia(
                    user_id,
                    "about",
                    file,
                )
            about = self.dao.GetAboutForUpdate(user_id)
            if about is None:
                raise ResourceNotFoundException("About section not found")
            old_media_id = about.abtimage
            if new_media is not None:
                new_media = self.multimedia_service.mark_ready_for_attachment(
                    user_id,
                    "about",
                    new_media.id,
                )
                if old_media_id is not None:
                    self.multimedia_service.mark_deleting_for_attachment(
                        user_id,
                        "about",
                        old_media_id,
                    )
                about.abtimage = new_media.id
            elif remove_file:
                if old_media_id is not None:
                    self.multimedia_service.mark_deleting_for_attachment(
                        user_id,
                        "about",
                        old_media_id,
                    )
                about.abtimage = None
            about = self.dao.updateAboutData(user_id, payload)
            if about is None:
                raise ResourceNotFoundException("About section not found")
            self.dao.db.commit()
        except Exception:
            self.dao.db.rollback()
            if new_media is not None:
                try:
                    self.multimedia_service._recover_abandoned_attachment(
                        user_id,
                        "about",
                        new_media.id,
                    )
                except Exception:
                    logger.exception("Failed to recover abandoned About multimedia")
            raise

        if old_media_id is not None and (file is not None or remove_file):
            try:
                self.multimedia_service.cleanup_unreferenced_multimedia(
                    user_id,
                    old_media_id,
                )
            except Exception:
                logger.exception(
                    "Old About multimedia cleanup failed: %s", old_media_id
                )
        return self._get_response(about)

    def delete_about(self, user_id: int) -> dict[str, str]:
        try:
            about = self.dao.GetAboutForUpdate(user_id)
            if about is None:
                raise ResourceNotFoundException("About section not found")
            old_media_id = about.abtimage
            if old_media_id is not None:
                self.multimedia_service.mark_deleting_for_attachment(
                    user_id,
                    "about",
                    old_media_id,
                )
            about = self.dao.deleteAbout(user_id)
            self.dao.db.commit()
        except Exception:
            self.dao.db.rollback()
            raise
        if old_media_id is not None:
            try:
                self.multimedia_service.cleanup_unreferenced_multimedia(
                    user_id,
                    old_media_id,
                )
            except Exception:
                logger.exception(
                    "Old About multimedia cleanup failed: %s", old_media_id
                )
        return {"message": "About section deleted"}
