import logging

from fastapi import UploadFile

from portfolio_backend.core.exceptions import (
    ResourceAlreadyExistsException,
    ResourceNotFoundException,
    ValidationException,
)
from portfolio_backend.daos.company_dao import CompanyDAO
from portfolio_backend.persistence.schemas import (
    companyCreateSchema,
    companyUpdateSchema,
)
from portfolio_backend.service._helpers import reject_null_values
from portfolio_backend.service.multimedia_service import MultimediaService

logger = logging.getLogger(__name__)


class CompanyService:
    def __init__(self, dao: CompanyDAO, multimedia_service: MultimediaService):
        self.dao = dao
        self.multimedia_service = multimedia_service

    def _get_response(self, company):
        data = {
            "id": company.id,
            "user_id": company.user_id,
            "company_name": company.company_name,
            "role": company.role,
            "active": company.active,
            "startDate": company.startDate,
            "endDate": company.endDate,
            "company_logo": company.company_logo,
            "company_logo_url": None,
        }
        if company.company_logo is not None:
            try:
                data["company_logo_url"] = str(
                    self.multimedia_service.get_multimedia_url(
                        company.user_id,
                        company.company_logo,
                        "company",
                    ).url
                )
            except Exception:
                logger.exception(
                    "Failed to generate company logo URL: %s",
                    company.company_logo,
                )
        return data

    def create_company(
        self,
        user_id: int,
        payload: companyCreateSchema,
        file: UploadFile | None = None,
    ):
        if self.dao.getCompanyByStartDate(payload.startDate) is not None:
            raise ResourceAlreadyExistsException("Company start date already exists")
        multimedia = None
        try:
            if file is not None:
                multimedia = self.multimedia_service.upload_multimedia(
                    user_id, "company", file
                )
            company = self.dao.createCompany(user_id, payload)
            if multimedia is not None:
                multimedia = self.multimedia_service.mark_ready_for_attachment(
                    user_id, "company", multimedia.id
                )
                company.company_logo = multimedia.id
            self.dao.db.commit()
        except Exception:
            self.dao.db.rollback()
            if multimedia is not None:
                try:
                    self.multimedia_service._recover_abandoned_attachment(
                        user_id, "company", multimedia.id
                    )
                except Exception:
                    logger.exception("Failed to recover abandoned company multimedia")
            raise
        return self._get_response(company)

    def get_companies(self, user_id: int):
        return [self._get_response(item) for item in self.dao.getCompanies(user_id)]

    def get_company(self, user_id: int, company_id: int):
        company = self.dao.getCompanyById(user_id, company_id)
        if company is None:
            raise ResourceNotFoundException("Company not found")
        return self._get_response(company)

    def update_company(
        self,
        user_id: int,
        company_id: int,
        payload: companyUpdateSchema,
        file: UploadFile | None = None,
        remove_file: bool = False,
    ):
        if file is not None and remove_file:
            raise ValidationException("Upload a file or remove the existing file")
        reject_null_values(payload, ("company_name", "role", "active", "startDate"))
        new_media = None
        old_media_id = None
        try:
            if file is not None:
                new_media = self.multimedia_service.upload_multimedia(
                    user_id, "company", file
                )
            company = self.dao.getCompanyByIdForUpdate(user_id, company_id)
            if company is None:
                raise ResourceNotFoundException("Company not found")
            old_media_id = company.company_logo
            if new_media is not None:
                new_media = self.multimedia_service.mark_ready_for_attachment(
                    user_id, "company", new_media.id
                )
                if old_media_id is not None:
                    self.multimedia_service.mark_deleting_for_attachment(
                        user_id, "company", old_media_id
                    )
                company.company_logo = new_media.id
            elif remove_file:
                if old_media_id is not None:
                    self.multimedia_service.mark_deleting_for_attachment(
                        user_id, "company", old_media_id
                    )
                company.company_logo = None
            company = self.dao.getCompanyUpdate(user_id, company_id, payload)
            if company is None:
                raise ResourceNotFoundException("Company not found")
            self.dao.db.commit()
        except Exception:
            self.dao.db.rollback()
            if new_media is not None:
                try:
                    self.multimedia_service._recover_abandoned_attachment(
                        user_id, "company", new_media.id
                    )
                except Exception:
                    logger.exception("Failed to recover abandoned company multimedia")
            raise
        if old_media_id is not None and (file is not None or remove_file):
            try:
                self.multimedia_service.cleanup_unreferenced_multimedia(
                    user_id, old_media_id
                )
            except Exception:
                logger.exception(
                    "Old company multimedia cleanup failed: %s", old_media_id
                )
        return self._get_response(company)

    def delete_company(self, user_id: int, company_id: int):
        try:
            company = self.dao.getCompanyByIdForUpdate(user_id, company_id)
            if company is None:
                raise ResourceNotFoundException("Company not found")
            old_media_id = company.company_logo
            if old_media_id is not None:
                self.multimedia_service.mark_deleting_for_attachment(
                    user_id, "company", old_media_id
                )
            company = self.dao.deleteCompany(user_id, company_id)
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
                    "Old company multimedia cleanup failed: %s", old_media_id
                )
        return company
