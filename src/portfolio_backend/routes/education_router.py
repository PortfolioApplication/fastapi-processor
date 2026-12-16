from typing import Annotated

from fastapi import APIRouter, Depends, status

from portfolio_backend.dependencies.auth_depends import CurrentUserDependency
from portfolio_backend.dependencies.service_dependencies import get_education_service
from portfolio_backend.persistence.schemas import (
    educationCreateSchema,
    educationResponseSchema,
    educationUpdateSchema,
)
from portfolio_backend.service.education_service import EducationService

router = APIRouter(prefix="/education", tags=["Education"])
EducationServiceDependency = Annotated[EducationService, Depends(get_education_service)]


@router.post(
    "", response_model=educationResponseSchema, status_code=status.HTTP_201_CREATED
)
def create_education(
    payload: educationCreateSchema,
    service: EducationServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.create_education(current_user.id, payload)


@router.get("", response_model=list[educationResponseSchema])
def get_education_records(
    service: EducationServiceDependency, current_user: CurrentUserDependency
):
    return service.get_education_records(current_user.id)


@router.get("/{education_id}", response_model=educationResponseSchema)
def get_education(
    education_id: int,
    service: EducationServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.get_education(current_user.id, education_id)


@router.put("/{education_id}", response_model=educationResponseSchema)
def update_education(
    education_id: int,
    payload: educationUpdateSchema,
    service: EducationServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.update_education(current_user.id, education_id, payload)


@router.delete("/{education_id}", response_model=educationResponseSchema)
def delete_education(
    education_id: int,
    service: EducationServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.delete_education(current_user.id, education_id)
