import logging

from fastapi import UploadFile

from portfolio_backend.core.exceptions import (
    ResourceAlreadyExistsException,
    ResourceNotFoundException,
    ValidationException,
)
from portfolio_backend.daos.domain_dao import DomainDAO
from portfolio_backend.daos.skills_dao import SkillsDAO
from portfolio_backend.persistence.schemas import domainCreateSchema, domainUpdateSchema
from portfolio_backend.service._helpers import reject_null_values
from portfolio_backend.service.multimedia_service import MultimediaService

logger = logging.getLogger(__name__)


class DomainService:
    def __init__(
        self,
        dao: DomainDAO,
        multimedia_service: MultimediaService,
        skills_dao: SkillsDAO,
    ):
        self.dao = dao
        self.multimedia_service = multimedia_service
        self.skills_dao = skills_dao

    def _get_response(self, domain):
        data = {
            "id": domain.id,
            "userId": domain.userId,
            "domain": domain.domain,
            "coverimg": domain.coverimg,
            "coverimg_url": None,
        }
        if domain.coverimg is not None:
            try:
                data["coverimg_url"] = str(
                    self.multimedia_service.get_multimedia_url(
                        domain.userId,
                        domain.coverimg,
                        "domain",
                    ).url
                )
            except Exception:
                logger.exception(
                    "Failed to generate domain cover URL: %s", domain.coverimg
                )
        return data

    def create_domain(
        self,
        user_id: int,
        payload: domainCreateSchema,
        file: UploadFile | None = None,
    ):
        if any(
            item.domain == payload.domain for item in self.dao.getAllDomain(user_id)
        ):
            raise ResourceAlreadyExistsException("Domain already exists")
        multimedia = None
        try:
            if file is not None:
                multimedia = self.multimedia_service.upload_multimedia(
                    user_id, "domain", file
                )
            domain = self.dao.CreateDomain(user_id, payload)
            if multimedia is not None:
                multimedia = self.multimedia_service.mark_ready_for_attachment(
                    user_id, "domain", multimedia.id
                )
                domain.coverimg = multimedia.id
            self.dao.db.commit()
        except Exception:
            self.dao.db.rollback()
            if multimedia is not None:
                try:
                    self.multimedia_service._recover_abandoned_attachment(
                        user_id, "domain", multimedia.id
                    )
                except Exception:
                    logger.exception("Failed to recover abandoned domain multimedia")
            raise
        return self._get_response(domain)

    def get_domains(self, user_id: int):
        return [self._get_response(item) for item in self.dao.getAllDomain(user_id)]

    def get_domain(self, user_id: int, domain_id: int):
        domain = self.dao.getDomainById(user_id, domain_id)
        if domain is None:
            raise ResourceNotFoundException("Domain not found")
        return self._get_response(domain)

    def update_domain(
        self,
        user_id: int,
        domain_id: int,
        payload: domainUpdateSchema,
        file: UploadFile | None = None,
        remove_file: bool = False,
    ):
        if file is not None and remove_file:
            raise ValidationException("Upload a file or remove the existing file")
        reject_null_values(payload, ("domain",))
        new_media = None
        old_media_id = None
        try:
            if file is not None:
                new_media = self.multimedia_service.upload_multimedia(
                    user_id, "domain", file
                )
            domain = self.dao.getDomainByIdForUpdate(user_id, domain_id)
            if domain is None:
                raise ResourceNotFoundException("Domain not found")
            old_media_id = domain.coverimg
            if new_media is not None:
                new_media = self.multimedia_service.mark_ready_for_attachment(
                    user_id, "domain", new_media.id
                )
                if old_media_id is not None:
                    self.multimedia_service.mark_deleting_for_attachment(
                        user_id, "domain", old_media_id
                    )
                domain.coverimg = new_media.id
            elif remove_file:
                if old_media_id is not None:
                    self.multimedia_service.mark_deleting_for_attachment(
                        user_id, "domain", old_media_id
                    )
                domain.coverimg = None
            domain = self.dao.updateDomainById(user_id, domain_id, payload)
            if domain is None:
                raise ResourceNotFoundException("Domain not found")
            self.dao.db.commit()
        except Exception:
            self.dao.db.rollback()
            if new_media is not None:
                try:
                    self.multimedia_service._recover_abandoned_attachment(
                        user_id, "domain", new_media.id
                    )
                except Exception:
                    logger.exception("Failed to recover abandoned domain multimedia")
            raise
        if old_media_id is not None and (file is not None or remove_file):
            try:
                self.multimedia_service.cleanup_unreferenced_multimedia(
                    user_id, old_media_id
                )
            except Exception:
                logger.exception(
                    "Old domain multimedia cleanup failed: %s", old_media_id
                )
        return self._get_response(domain)

    def delete_domain(self, user_id: int, domain_id: int):
        old_media_ids = []
        try:
            domain = self.dao.getDomainByIdForUpdate(user_id, domain_id)
            if domain is None:
                raise ResourceNotFoundException("Domain not found")
            if domain.coverimg is not None:
                old_media_ids.append(domain.coverimg)
            for skill in self.skills_dao.getSkillsForUpdate(domain_id):
                if skill.coverimg is not None:
                    old_media_ids.append(skill.coverimg)
                    skill.coverimg = None
                    self.dao.db.flush()
            for media_id in sorted(set(old_media_ids)):
                self.multimedia_service.mark_deleting_for_attachment(
                    user_id,
                    "domain" if media_id == domain.coverimg else "technical",
                    media_id,
                )
            domain.coverimg = None
            domain = self.dao.deleteDomainById(user_id, domain_id)
            self.dao.db.commit()
        except Exception:
            self.dao.db.rollback()
            raise
        for media_id in old_media_ids:
            try:
                self.multimedia_service.cleanup_unreferenced_multimedia(
                    user_id,
                    media_id,
                )
            except Exception:
                logger.exception(
                    "Domain cascade multimedia cleanup failed: %s", media_id
                )
        return domain
