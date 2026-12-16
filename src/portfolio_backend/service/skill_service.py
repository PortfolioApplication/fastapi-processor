import logging

from fastapi import UploadFile

from portfolio_backend.core.exceptions import (
    ResourceAlreadyExistsException,
    ResourceNotFoundException,
    ValidationException,
)
from portfolio_backend.daos.domain_dao import DomainDAO
from portfolio_backend.daos.skills_dao import SkillsDAO
from portfolio_backend.persistence.schemas import (
    technicalCreateSchema,
    technicalUpdateSchema,
)
from portfolio_backend.service._helpers import reject_null_values
from portfolio_backend.service.multimedia_service import MultimediaService

logger = logging.getLogger(__name__)


class SkillService:
    def __init__(
        self,
        dao: SkillsDAO,
        domain_dao: DomainDAO,
        multimedia_service: MultimediaService,
    ):
        self.dao = dao
        self.domain_dao = domain_dao
        self.multimedia_service = multimedia_service

    def _require_domain(self, user_id: int, domain_id: int) -> None:
        if self.domain_dao.getDomainByIdForUpdate(user_id, domain_id) is None:
            raise ResourceNotFoundException("Domain not found")

    def _get_response(self, user_id: int, skill):
        data = {
            "id": skill.id,
            "domain_id": skill.domain_id,
            "techskill": skill.techskill,
            "coverimg": skill.coverimg,
            "coverimg_url": None,
        }
        domain = self.domain_dao.getDomainById(user_id, skill.domain_id)
        if skill.coverimg is not None and domain is not None:
            try:
                data["coverimg_url"] = str(
                    self.multimedia_service.get_multimedia_url(
                        domain.userId,
                        skill.coverimg,
                        "technical",
                    ).url
                )
            except Exception:
                logger.exception(
                    "Failed to generate skill cover URL: %s", skill.coverimg
                )
        return data

    def create_skill(
        self,
        user_id: int,
        domain_id: int,
        payload: technicalCreateSchema,
        file: UploadFile | None = None,
    ):
        self._require_domain(user_id, domain_id)
        if payload.domain_id != domain_id:
            raise ValidationException("domain_id must match the domain in the URL")
        if any(
            item.techskill == payload.techskill
            for item in self.dao.getSKills(domain_id)
        ):
            raise ResourceAlreadyExistsException("Skill already exists")
        multimedia = None
        try:
            if file is not None:
                multimedia = self.multimedia_service.upload_multimedia(
                    user_id, "technical", file
                )
                self._require_domain(user_id, domain_id)
            skill = self.dao.createSkills(domain_id, payload)
            if multimedia is not None:
                multimedia = self.multimedia_service.mark_ready_for_attachment(
                    user_id, "technical", multimedia.id
                )
                skill.coverimg = multimedia.id
            self.dao.db.commit()
        except Exception:
            self.dao.db.rollback()
            if multimedia is not None:
                try:
                    self.multimedia_service._recover_abandoned_attachment(
                        user_id, "technical", multimedia.id
                    )
                except Exception:
                    logger.exception("Failed to recover abandoned skill multimedia")
            raise
        return self._get_response(user_id, skill)

    def get_skills(self, user_id: int, domain_id: int):
        self._require_domain(user_id, domain_id)
        return [
            self._get_response(user_id, item) for item in self.dao.getSKills(domain_id)
        ]

    def get_skill(self, user_id: int, domain_id: int, skill_id: int):
        self._require_domain(user_id, domain_id)
        skill = self.dao.getSkillById(domain_id, skill_id)
        if skill is None:
            raise ResourceNotFoundException("Skill not found")
        return self._get_response(user_id, skill)

    def update_skill(
        self,
        user_id: int,
        domain_id: int,
        skill_id: int,
        payload: technicalUpdateSchema,
        file: UploadFile | None = None,
        remove_file: bool = False,
    ):
        if file is not None and remove_file:
            raise ValidationException("Upload a file or remove the existing file")
        reject_null_values(payload, ("domain_id", "techskill"))
        self._require_domain(user_id, domain_id)
        new_media = None
        old_media_id = None
        try:
            if file is not None:
                new_media = self.multimedia_service.upload_multimedia(
                    user_id, "technical", file
                )
                self._require_domain(user_id, domain_id)
            skill = self.dao.getSkillByIdForUpdate(domain_id, skill_id)
            if skill is None:
                raise ResourceNotFoundException("Skill not found")
            old_media_id = skill.coverimg
            if new_media is not None:
                new_media = self.multimedia_service.mark_ready_for_attachment(
                    user_id, "technical", new_media.id
                )
                if old_media_id is not None:
                    self.multimedia_service.mark_deleting_for_attachment(
                        user_id, "technical", old_media_id
                    )
                skill.coverimg = new_media.id
            elif remove_file:
                if old_media_id is not None:
                    self.multimedia_service.mark_deleting_for_attachment(
                        user_id, "technical", old_media_id
                    )
                skill.coverimg = None
            skill = self.dao.updateSkills(domain_id, skill_id, payload)
            if skill is None:
                raise ResourceNotFoundException("Skill not found")
            self.dao.db.commit()
        except Exception:
            self.dao.db.rollback()
            if new_media is not None:
                try:
                    self.multimedia_service._recover_abandoned_attachment(
                        user_id, "technical", new_media.id
                    )
                except Exception:
                    logger.exception("Failed to recover abandoned skill multimedia")
            raise
        if old_media_id is not None and (file is not None or remove_file):
            try:
                self.multimedia_service.cleanup_unreferenced_multimedia(
                    user_id, old_media_id
                )
            except Exception:
                logger.exception(
                    "Old skill multimedia cleanup failed: %s", old_media_id
                )
        return self._get_response(user_id, skill)

    def delete_skill(self, user_id: int, domain_id: int, skill_id: int):
        old_media_id = None
        try:
            self._require_domain(user_id, domain_id)
            skill = self.dao.getSkillByIdForUpdate(domain_id, skill_id)
            if skill is None:
                raise ResourceNotFoundException("Skill not found")
            old_media_id = skill.coverimg
            if old_media_id is not None:
                self.multimedia_service.mark_deleting_for_attachment(
                    user_id, "technical", old_media_id
                )
            skill = self.dao.deleteSkills(domain_id, skill_id)
            self.dao.db.commit()
        except Exception:
            self.dao.db.rollback()
            raise
        if old_media_id is not None:
            try:
                self.multimedia_service.cleanup_unreferenced_multimedia(
                    user_id, old_media_id
                )
            except Exception:
                logger.exception(
                    "Old skill multimedia cleanup failed: %s", old_media_id
                )
        return skill
