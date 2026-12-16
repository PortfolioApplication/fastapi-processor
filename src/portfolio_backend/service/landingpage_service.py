import logging

from fastapi import UploadFile

from portfolio_backend.core.exceptions import (
    ResourceAlreadyExistsException,
    ResourceNotFoundException,
    ValidationException,
)
from portfolio_backend.daos.landingpage_dao import LandingpageDAO
from portfolio_backend.persistence.schemas import (
    landingPageCreateSchema,
    landingPageUpdateSchema,
)
from portfolio_backend.service._helpers import reject_null_values
from portfolio_backend.service.multimedia_service import MultimediaService

logger = logging.getLogger(__name__)


class LandingPageService:
    def __init__(
        self,
        dao: LandingpageDAO,
        multimedia_service: MultimediaService,
    ):
        self.dao = dao
        self.multimedia_service = multimedia_service

    def _get_response(self, landing_page):
        data = {
            "id": landing_page.id,
            "userId": landing_page.userId,
            "name": landing_page.name,
            "designation": landing_page.designation,
            "preview": landing_page.preview,
            "profile": landing_page.profile,
            "profile_url": None,
        }
        if landing_page.profile is not None:
            try:
                data["profile_url"] = str(
                    self.multimedia_service.get_multimedia_url(
                        landing_page.userId,
                        landing_page.profile,
                        "landingpage",
                    ).url
                )
            except Exception:
                logger.exception(
                    "Failed to generate Landing Page profile URL: %s",
                    landing_page.profile,
                )
        return data

    def create_landing_page(
        self,
        user_id: int,
        payload: landingPageCreateSchema,
        file: UploadFile | None = None,
    ):
        multimedia = None
        try:
            if file is not None:
                multimedia = self.multimedia_service.upload_multimedia(
                    user_id,
                    "landingpage",
                    file,
                )

            landing_page = self.dao.createLandingpage(user_id, payload)
            if landing_page is None:
                raise ResourceAlreadyExistsException("Landing page already exists")

            if multimedia is not None:
                multimedia = self.multimedia_service.mark_ready_for_attachment(
                    user_id,
                    "landingpage",
                    multimedia.id,
                )
                landing_page.profile = multimedia.id

            self.dao.db.commit()
        except Exception:
            self.dao.db.rollback()
            if multimedia is not None:
                try:
                    self.multimedia_service._recover_abandoned_attachment(
                        user_id,
                        "landingpage",
                        multimedia.id,
                    )
                except Exception:
                    logger.exception(
                        "Failed to recover abandoned Landing Page multimedia: %s",
                        multimedia.id,
                    )
            raise
        return self._get_response(landing_page)

    def get_landing_page(self, user_id: int):
        landing_page = self.dao.getLandingpage(user_id)
        if landing_page is None:
            raise ResourceNotFoundException("Landing page not found")
        return self._get_response(landing_page)

    def update_landing_page(
        self,
        user_id: int,
        payload: landingPageUpdateSchema,
        file: UploadFile | None = None,
        remove_file: bool = False,
    ):
        if file is not None and remove_file:
            raise ValidationException(
                "Upload a file or remove the existing file, not both"
            )
        reject_null_values(payload, ("name", "designation", "preview"))

        old_media_id = None
        new_media = None
        try:
            if file is not None:
                new_media = self.multimedia_service.upload_multimedia(
                    user_id,
                    "landingpage",
                    file,
                )

            landing_page = self.dao.getLandingpageForUpdate(user_id)
            if landing_page is None:
                raise ResourceNotFoundException("Landing page not found")
            old_media_id = landing_page.profile

            if new_media is not None:
                new_media = self.multimedia_service.mark_ready_for_attachment(
                    user_id,
                    "landingpage",
                    new_media.id,
                )
                if old_media_id is not None:
                    self.multimedia_service.mark_deleting_for_attachment(
                        user_id,
                        "landingpage",
                        old_media_id,
                    )
                landing_page.profile = new_media.id
            elif remove_file:
                if old_media_id is not None:
                    self.multimedia_service.mark_deleting_for_attachment(
                        user_id,
                        "landingpage",
                        old_media_id,
                    )
                landing_page.profile = None

            landing_page = self.dao.updateLandingPage(user_id, payload)
            if landing_page is None:
                raise ResourceNotFoundException("Landing page not found")

            self.dao.db.commit()
        except Exception:
            self.dao.db.rollback()
            if new_media is not None:
                try:
                    self.multimedia_service._recover_abandoned_attachment(
                        user_id,
                        "landingpage",
                        new_media.id,
                    )
                except Exception:
                    logger.exception(
                        "Failed to recover abandoned Landing Page multimedia: %s",
                        new_media.id,
                    )
            raise

        if (
            old_media_id is not None
            and (file is not None or remove_file)
            and old_media_id != getattr(new_media, "id", None)
        ):
            try:
                self.multimedia_service.cleanup_unreferenced_multimedia(
                    user_id,
                    old_media_id,
                )
            except Exception:
                logger.exception(
                    "Old Landing Page multimedia cleanup failed: %s",
                    old_media_id,
                )
        return self._get_response(landing_page)
