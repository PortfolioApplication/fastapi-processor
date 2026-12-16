from portfolio_backend.core.exceptions import (
    ResourceNotFoundException,
    ValidationException,
)
from portfolio_backend.daos.company_dao import CompanyDAO
from portfolio_backend.daos.company_sort_desc_dao import CompanySrtDescDAO
from portfolio_backend.persistence.schemas import (
    companySortDescCreateSchema,
    companySortDescUpdateSchema,
)
from portfolio_backend.service._helpers import reject_null_values


class CompanyDescriptionService:
    def __init__(self, dao: CompanySrtDescDAO, company_dao: CompanyDAO):
        self.dao = dao
        self.company_dao = company_dao

    def _require_company(self, user_id: int, company_id: int) -> None:
        if self.company_dao.getCompanyById(user_id, company_id) is None:
            raise ResourceNotFoundException("Company not found")

    def create_description(
        self, user_id: int, company_id: int, payload: companySortDescCreateSchema
    ):
        self._require_company(user_id, company_id)
        if payload.company_id != company_id:
            raise ValidationException("company_id must match the company in the URL")
        description = self.dao.createCompanyDesc(company_id, payload)
        if description is None:
            raise ResourceNotFoundException("Company not found")
        return description

    def get_descriptions(self, user_id: int, company_id: int):
        self._require_company(user_id, company_id)
        return self.dao.getAllCompanyDesc(company_id)

    def get_description(self, user_id: int, company_id: int, description_id: int):
        self._require_company(user_id, company_id)
        description = self.dao.getCompanyDescById(company_id, description_id)
        if description is None:
            raise ResourceNotFoundException("Company description not found")
        return description

    def update_description(
        self,
        user_id: int,
        company_id: int,
        description_id: int,
        payload: companySortDescUpdateSchema,
    ):
        reject_null_values(payload, ("company_id", "sortDesc"))
        self._require_company(user_id, company_id)
        if payload.company_id is not None and payload.company_id != company_id:
            raise ValidationException("company_id must match the company in the URL")
        description = self.dao.updateCompanyDesc(company_id, description_id, payload)
        if description is None:
            raise ResourceNotFoundException("Company description not found")
        return description

    def delete_description(self, user_id: int, company_id: int, description_id: int):
        self._require_company(user_id, company_id)
        description = self.dao.deleteCompanyDesc(company_id, description_id)
        if description is None:
            raise ResourceNotFoundException("Company description not found")
        return description
