from portfolio_backend.core.exceptions import ResourceNotFoundException
from portfolio_backend.daos.company_dao import CompanyDAO
from portfolio_backend.daos.company_project_dao import CompanyProjectDAO
from portfolio_backend.persistence.schemas import (
    companyProjectCreateSchema,
    companyProjectUpdateSchema,
)
from portfolio_backend.service._helpers import reject_null_values


class CompanyProjectService:
    def __init__(self, dao: CompanyProjectDAO, company_dao: CompanyDAO):
        self.dao = dao
        self.company_dao = company_dao

    def _require_company(self, user_id: int, company_id: int) -> None:
        if self.company_dao.getCompanyById(user_id, company_id) is None:
            raise ResourceNotFoundException("Company not found")

    def create_company_project(
        self, user_id: int, company_id: int, payload: companyProjectCreateSchema
    ):
        self._require_company(user_id, company_id)
        project = self.dao.createCompanyProject(company_id, payload)
        if project is None:
            raise ResourceNotFoundException("Company not found")
        return project

    def get_company_projects(self, user_id: int, company_id: int):
        self._require_company(user_id, company_id)
        return self.dao.getAllCompanyProjects(company_id)

    def get_company_project(self, user_id: int, company_id: int, project_id: int):
        self._require_company(user_id, company_id)
        project = self.dao.getCompanyProjectById(company_id, project_id)
        if project is None:
            raise ResourceNotFoundException("Company project not found")
        return project

    def update_company_project(
        self,
        user_id: int,
        company_id: int,
        project_id: int,
        payload: companyProjectUpdateSchema,
    ):
        reject_null_values(payload, ("projectName",))
        self._require_company(user_id, company_id)
        project = self.dao.updateCompanyProject(company_id, project_id, payload)
        if project is None:
            raise ResourceNotFoundException("Company project not found")
        return project

    def delete_company_project(self, user_id: int, company_id: int, project_id: int):
        self._require_company(user_id, company_id)
        project = self.dao.deleteCompanyProject(company_id, project_id)
        if project is None:
            raise ResourceNotFoundException("Company project not found")
        return project
