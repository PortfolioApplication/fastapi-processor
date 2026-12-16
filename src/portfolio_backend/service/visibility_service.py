from portfolio_backend.core.exceptions import (
    ResourceAlreadyExistsException,
    ResourceNotFoundException,
)
from portfolio_backend.daos.visibility_dao import VisibilityDAO
from portfolio_backend.persistence.schemas import (
    visibilityCreateSchema,
    visibilityUpdateSchema,
)
from portfolio_backend.service._helpers import reject_null_values


class VisibilityService:
    def __init__(self, dao: VisibilityDAO):
        self.dao = dao

    def create_visibility(self, user_id: int, payload: visibilityCreateSchema):
        visibility = self.dao.createVisibility(user_id, payload)
        if visibility is None:
            raise ResourceAlreadyExistsException("Visibility settings already exist")
        return visibility

    def get_visibility(self, user_id: int):
        visibility = self.dao.getVisibility(user_id)
        if visibility is None:
            raise ResourceNotFoundException("Visibility settings not found")
        return visibility

    def update_visibility(self, user_id: int, payload: visibilityUpdateSchema):
        reject_null_values(
            payload,
            (
                "show_landing",
                "show_about",
                "show_company",
                "show_skills",
                "show_projects",
                "show_education",
                "show_documents",
                "show_certificates",
                "show_contact",
            ),
        )
        visibility = self.dao.updateVisibility(user_id, payload)
        if visibility is None:
            raise ResourceNotFoundException("Visibility settings not found")
        return visibility

    def delete_visibility(self, user_id: int):
        visibility = self.dao.deleteVisibility(user_id)
        if visibility is None:
            raise ResourceNotFoundException("Visibility settings not found")
        return visibility
