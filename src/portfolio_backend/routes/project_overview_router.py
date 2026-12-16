from typing import Annotated

from fastapi import APIRouter, Depends, status

from portfolio_backend.dependencies.auth_depends import CurrentUserDependency
from portfolio_backend.dependencies.service_dependencies import (
    get_project_overview_service,
)
from portfolio_backend.persistence.schemas import (
    projectOverviewCreateSchema,
    projectOverviewResponseSchema,
    projectOverviewUpdateSchema,
)
from portfolio_backend.service.project_overview_service import ProjectOverviewService

router = APIRouter(prefix="/projects/{project_id}/overview", tags=["Project overview"])
ProjectOverviewServiceDependency = Annotated[
    ProjectOverviewService, Depends(get_project_overview_service)
]


@router.post(
    "",
    response_model=projectOverviewResponseSchema,
    status_code=status.HTTP_201_CREATED,
)
def create_project_overview(
    project_id: int,
    payload: projectOverviewCreateSchema,
    service: ProjectOverviewServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.create_project_overview(current_user.id, project_id, payload)


@router.get("", response_model=list[projectOverviewResponseSchema])
def get_project_overviews(
    project_id: int,
    service: ProjectOverviewServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.get_project_overviews(current_user.id, project_id)


@router.get("/{overview_id}", response_model=projectOverviewResponseSchema)
def get_project_overview(
    project_id: int,
    overview_id: int,
    service: ProjectOverviewServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.get_project_overview(current_user.id, project_id, overview_id)


@router.put("/{overview_id}", response_model=projectOverviewResponseSchema)
def update_project_overview(
    project_id: int,
    overview_id: int,
    payload: projectOverviewUpdateSchema,
    service: ProjectOverviewServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.update_project_overview(
        current_user.id, project_id, overview_id, payload
    )


@router.delete("/{overview_id}", response_model=projectOverviewResponseSchema)
def delete_project_overview(
    project_id: int,
    overview_id: int,
    service: ProjectOverviewServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.delete_project_overview(current_user.id, project_id, overview_id)
