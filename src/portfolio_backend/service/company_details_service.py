from portfolio_backend.core.exceptions import (
    ResourceNotFoundException,
    ValidationException,
)
from portfolio_backend.daos.company_dao import CompanyDAO
from portfolio_backend.daos.company_project_dao import CompanyProjectDAO
from portfolio_backend.daos.company_project_details_dao import CompanyProjectDetailDAO
from portfolio_backend.persistence.schemas import (
    companyProjectDescCreateSchema,
    companyProjectDescUpdateSchema,
)
from portfolio_backend.service._helpers import reject_null_values


class CompanyDetailsService:
    def __init__(
        self,
        dao: CompanyProjectDetailDAO,
        company_project_dao: CompanyProjectDAO,
        company_dao: CompanyDAO,
    ):
        self.dao = dao
        self.company_project_dao = company_project_dao
        self.company_dao = company_dao

    def _require_project(self, user_id: int, company_id: int, project_id: int) -> None:
        if self.company_dao.getCompanyById(user_id, company_id) is None:
            raise ResourceNotFoundException("Company not found")
        if (
            self.company_project_dao.getCompanyProjectById(company_id, project_id)
            is None
        ):
            raise ResourceNotFoundException("Company project not found")

    def create_detail(
        self,
        user_id: int,
        company_id: int,
        project_id: int,
        payload: companyProjectDescCreateSchema,
    ):
        self._require_project(user_id, company_id, project_id)
        if payload.companyprojectId != project_id:
            raise ValidationException(
                "companyprojectId must match the company project in the URL"
            )
        detail = self.dao.createProjectDetail(project_id, payload)
        if detail is None:
            raise ResourceNotFoundException("Company project not found")
        return detail

    def get_details(self, user_id: int, company_id: int, project_id: int):
        self._require_project(user_id, company_id, project_id)
        return self.dao.getAllProjectDetails(project_id)

    def get_detail(
        self, user_id: int, company_id: int, project_id: int, detail_id: int
    ):
        self._require_project(user_id, company_id, project_id)
        detail = self.dao.getProjectDetailById(project_id, detail_id)
        if detail is None:
            raise ResourceNotFoundException("Company project detail not found")
        return detail

    def update_detail(
        self,
        user_id: int,
        company_id: int,
        project_id: int,
        detail_id: int,
        payload: companyProjectDescUpdateSchema,
    ):
        reject_null_values(payload, ("companyprojectId", "sortDescription"))
        self._require_project(user_id, company_id, project_id)
        if (
            payload.companyprojectId is not None
            and payload.companyprojectId != project_id
        ):
            raise ValidationException(
                "companyprojectId must match the company project in the URL"
            )
        detail = self.dao.updateProjectDetail(project_id, detail_id, payload)
        if detail is None:
            raise ResourceNotFoundException("Company project detail not found")
        return detail

    def delete_detail(
        self, user_id: int, company_id: int, project_id: int, detail_id: int
    ):
        self._require_project(user_id, company_id, project_id)
        detail = self.dao.deleteProjectDetail(project_id, detail_id)
        if detail is None:
            raise ResourceNotFoundException("Company project detail not found")
        return detail
