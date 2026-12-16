from portfolio_backend.core.exceptions import (
    ResourceAlreadyExistsException,
    ResourceNotFoundException,
)
from portfolio_backend.daos.project_dao import ProjectDAO
from portfolio_backend.daos.project_tech_stack_dao import ProjectTechStackDAO
from portfolio_backend.persistence.schemas import (
    projectTechstackCreateSchema,
    projectTechstackUpdateSchema,
)
from portfolio_backend.service._helpers import reject_null_values


class TechStackService:
    def __init__(self, dao: ProjectTechStackDAO, project_dao: ProjectDAO):
        self.dao = dao
        self.project_dao = project_dao

    def _require_project(self, user_id: int, project_id: int) -> None:
        if self.project_dao.getProjectById(user_id, project_id) is None:
            raise ResourceNotFoundException("Project not found")

    def create_tech_stack(
        self, user_id: int, project_id: int, payload: projectTechstackCreateSchema
    ):
        self._require_project(user_id, project_id)
        tech_stack = self.dao.createTechStack(project_id, payload)
        if tech_stack is None:
            raise ResourceAlreadyExistsException("Project technology already exists")
        return tech_stack

    def get_tech_stacks(self, user_id: int, project_id: int):
        self._require_project(user_id, project_id)
        return self.dao.getAllTechStack(project_id)

    def get_tech_stack(self, user_id: int, project_id: int, tech_id: int):
        self._require_project(user_id, project_id)
        tech_stack = self.dao.getTechStackById(project_id, tech_id)
        if tech_stack is None:
            raise ResourceNotFoundException("Project technology not found")
        return tech_stack

    def update_tech_stack(
        self,
        user_id: int,
        project_id: int,
        tech_id: int,
        payload: projectTechstackUpdateSchema,
    ):
        reject_null_values(payload, ("techStack",))
        self._require_project(user_id, project_id)
        if payload.techStack is not None and any(
            item.id != tech_id and item.techStack == payload.techStack
            for item in self.dao.getAllTechStack(project_id)
        ):
            raise ResourceAlreadyExistsException("Project technology already exists")
        tech_stack = self.dao.updateTechStack(project_id, tech_id, payload)
        if tech_stack is None:
            raise ResourceNotFoundException("Project technology not found")
        return tech_stack

    def delete_tech_stack(self, user_id: int, project_id: int, tech_id: int):
        self._require_project(user_id, project_id)
        tech_stack = self.dao.deleteTechStack(project_id, tech_id)
        if tech_stack is None:
            raise ResourceNotFoundException("Project technology not found")
        return tech_stack
