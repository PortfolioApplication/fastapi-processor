from portfolio_backend.core.exceptions import ResourceNotFoundException
from portfolio_backend.daos.education_dao import EducationDAO
from portfolio_backend.persistence.schemas import (
    educationCreateSchema,
    educationUpdateSchema,
)
from portfolio_backend.service._helpers import reject_null_values


class EducationService:
    def __init__(self, dao: EducationDAO):
        self.dao = dao

    def create_education(self, user_id: int, payload: educationCreateSchema):
        return self.dao.createEducation(user_id, payload)

    def get_education_records(self, user_id: int):
        return self.dao.getAllEducation(user_id)

    def get_education(self, user_id: int, education_id: int):
        education = self.dao.getEducationById(user_id, education_id)
        if education is None:
            raise ResourceNotFoundException("Education record not found")
        return education

    def update_education(
        self, user_id: int, education_id: int, payload: educationUpdateSchema
    ):
        reject_null_values(
            payload, ("degree", "college", "passedout_year", "is_pursuing")
        )
        education = self.dao.updateEducation(user_id, education_id, payload)
        if education is None:
            raise ResourceNotFoundException("Education record not found")
        return education

    def delete_education(self, user_id: int, education_id: int):
        education = self.dao.deleteEducation(user_id, education_id)
        if education is None:
            raise ResourceNotFoundException("Education record not found")
        return education
