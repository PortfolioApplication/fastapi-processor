from typing import Annotated

from fastapi import APIRouter, Depends, status

from portfolio_backend.dependencies.auth_depends import CurrentUserDependency
from portfolio_backend.dependencies.service_dependencies import get_tech_stack_service
from portfolio_backend.persistence.schemas import (
    projectTechstackCreateSchema,
    projectTechstackResponseSchema,
    projectTechstackUpdateSchema,
)
from portfolio_backend.service.tech_stack_service import TechStackService

router = APIRouter(
    prefix="/projects/{project_id}/tech-stack", tags=["Project technologies"]
)
TechStackServiceDependency = Annotated[
    TechStackService, Depends(get_tech_stack_service)
]


@router.post(
    "",
    response_model=projectTechstackResponseSchema,
    status_code=status.HTTP_201_CREATED,
)
def create_tech_stack(
    project_id: int,
    payload: projectTechstackCreateSchema,
    service: TechStackServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.create_tech_stack(current_user.id, project_id, payload)


@router.get("", response_model=list[projectTechstackResponseSchema])
def get_tech_stacks(
    project_id: int,
    service: TechStackServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.get_tech_stacks(current_user.id, project_id)


@router.get("/{tech_id}", response_model=projectTechstackResponseSchema)
def get_tech_stack(
    project_id: int,
    tech_id: int,
    service: TechStackServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.get_tech_stack(current_user.id, project_id, tech_id)


@router.put("/{tech_id}", response_model=projectTechstackResponseSchema)
def update_tech_stack(
    project_id: int,
    tech_id: int,
    payload: projectTechstackUpdateSchema,
    service: TechStackServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.update_tech_stack(current_user.id, project_id, tech_id, payload)


@router.delete("/{tech_id}", response_model=projectTechstackResponseSchema)
def delete_tech_stack(
    project_id: int,
    tech_id: int,
    service: TechStackServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.delete_tech_stack(current_user.id, project_id, tech_id)
