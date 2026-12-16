from portfolio_backend.core.exceptions import (
    ResourceNotFoundException,
    ValidationException,
)
from portfolio_backend.daos.project_dao import ProjectDAO
from portfolio_backend.daos.project_details_dao import ProjectDetailsDAO
from portfolio_backend.persistence.schemas import (
    projectDetailCreateSchema,
    projectDetailUpdateSchema,
)
from portfolio_backend.service._helpers import reject_null_values


class ProjectDetailsService:
    def __init__(self, dao: ProjectDetailsDAO, project_dao: ProjectDAO):
        self.dao = dao
        self.project_dao = project_dao

    def _require_project(self, user_id: int, project_id: int) -> None:
        if self.project_dao.getProjectById(user_id, project_id) is None:
            raise ResourceNotFoundException("Project not found")

    def create_project_detail(
        self, user_id: int, project_id: int, payload: projectDetailCreateSchema
    ):
        self._require_project(user_id, project_id)
        detail = self.dao.createProjectDetails(project_id, payload)
        if detail is None:
            raise ResourceNotFoundException("Project not found")
        return detail

    def get_project_details(self, user_id: int, project_id: int):
        self._require_project(user_id, project_id)
        return self.dao.getAllProjectDetails(project_id)

    def get_project_detail(self, user_id: int, project_id: int, detail_id: int):
        self._require_project(user_id, project_id)
        detail = self.dao.getProjectDetailsById(project_id, detail_id)
        if detail is None:
            raise ResourceNotFoundException("Project detail not found")
        return detail

    def update_project_detail(
        self,
        user_id: int,
        project_id: int,
        detail_id: int,
        payload: projectDetailUpdateSchema,
    ):
        reject_null_values(payload, ("projectId", "Title", "detailsdescription"))
        self._require_project(user_id, project_id)
        if payload.projectId is not None and payload.projectId != project_id:
            raise ValidationException("projectId must match the project in the URL")
        detail = self.dao.updateProjectDetails(project_id, detail_id, payload)
        if detail is None:
            raise ResourceNotFoundException("Project detail not found")
        return detail

    def delete_project_detail(self, user_id: int, project_id: int, detail_id: int):
        self._require_project(user_id, project_id)
        detail = self.dao.deleteProjectDetails(project_id, detail_id)
        if detail is None:
            raise ResourceNotFoundException("Project detail not found")
        return detail
