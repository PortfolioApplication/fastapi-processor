from portfolio_backend.core.exceptions import ResourceNotFoundException
from portfolio_backend.daos.project_dao import ProjectDAO
from portfolio_backend.daos.projectoverview_dao import ProjectOverviewDAO
from portfolio_backend.persistence.schemas import (
    projectOverviewCreateSchema,
    projectOverviewUpdateSchema,
)
from portfolio_backend.service._helpers import reject_null_values


class ProjectOverviewService:
    def __init__(self, dao: ProjectOverviewDAO, project_dao: ProjectDAO):
        self.dao = dao
        self.project_dao = project_dao

    def _require_project(self, user_id: int, project_id: int) -> None:
        if self.project_dao.getProjectById(user_id, project_id) is None:
            raise ResourceNotFoundException("Project not found")

    def create_project_overview(
        self, user_id: int, project_id: int, payload: projectOverviewCreateSchema
    ):
        self._require_project(user_id, project_id)
        overview = self.dao.createProjectOverview(project_id, payload)
        if overview is None:
            raise ResourceNotFoundException("Project not found")
        return overview

    def get_project_overviews(self, user_id: int, project_id: int):
        self._require_project(user_id, project_id)
        return self.dao.getAllProjectOverview(project_id)

    def get_project_overview(self, user_id: int, project_id: int, overview_id: int):
        self._require_project(user_id, project_id)
        overview = self.dao.getProjectOverviewById(project_id, overview_id)
        if overview is None:
            raise ResourceNotFoundException("Project overview not found")
        return overview

    def update_project_overview(
        self,
        user_id: int,
        project_id: int,
        overview_id: int,
        payload: projectOverviewUpdateSchema,
    ):
        reject_null_values(payload, ("desc",))
        self._require_project(user_id, project_id)
        overview = self.dao.updateProjectOverview(project_id, overview_id, payload)
        if overview is None:
            raise ResourceNotFoundException("Project overview not found")
        return overview

    def delete_project_overview(self, user_id: int, project_id: int, overview_id: int):
        self._require_project(user_id, project_id)
        overview = self.dao.deleteProjectOverview(project_id, overview_id)
        if overview is None:
            raise ResourceNotFoundException("Project overview not found")
        return overview
