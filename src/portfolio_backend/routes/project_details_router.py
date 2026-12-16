from typing import Annotated

from fastapi import APIRouter, Depends, status

from portfolio_backend.dependencies.auth_depends import CurrentUserDependency
from portfolio_backend.dependencies.service_dependencies import (
    get_project_details_service,
)
from portfolio_backend.persistence.schemas import (
    projectDetailCreateSchema,
    projectDetailResponseSchema,
    projectDetailUpdateSchema,
)
from portfolio_backend.service.project_details_service import ProjectDetailsService

router = APIRouter(prefix="/projects/{project_id}/details", tags=["Project details"])
ProjectDetailsServiceDependency = Annotated[
    ProjectDetailsService, Depends(get_project_details_service)
]


@router.post(
    "", response_model=projectDetailResponseSchema, status_code=status.HTTP_201_CREATED
)
def create_project_detail(
    project_id: int,
    payload: projectDetailCreateSchema,
    service: ProjectDetailsServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.create_project_detail(current_user.id, project_id, payload)


@router.get("", response_model=list[projectDetailResponseSchema])
def get_project_details(
    project_id: int,
    service: ProjectDetailsServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.get_project_details(current_user.id, project_id)


@router.get("/{detail_id}", response_model=projectDetailResponseSchema)
def get_project_detail(
    project_id: int,
    detail_id: int,
    service: ProjectDetailsServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.get_project_detail(current_user.id, project_id, detail_id)


@router.put("/{detail_id}", response_model=projectDetailResponseSchema)
def update_project_detail(
    project_id: int,
    detail_id: int,
    payload: projectDetailUpdateSchema,
    service: ProjectDetailsServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.update_project_detail(
        current_user.id, project_id, detail_id, payload
    )


@router.delete("/{detail_id}", response_model=projectDetailResponseSchema)
def delete_project_detail(
    project_id: int,
    detail_id: int,
    service: ProjectDetailsServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.delete_project_detail(current_user.id, project_id, detail_id)
