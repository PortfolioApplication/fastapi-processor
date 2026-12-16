from typing import Annotated

from fastapi import APIRouter, Depends, status

from portfolio_backend.dependencies.auth_depends import CurrentUserDependency
from portfolio_backend.dependencies.service_dependencies import (
    get_company_project_service,
)
from portfolio_backend.persistence.schemas import (
    companyProjectCreateSchema,
    companyProjectResponseSchema,
    companyProjectUpdateSchema,
)
from portfolio_backend.service.company_project_service import CompanyProjectService

router = APIRouter(prefix="/companies/{company_id}/projects", tags=["Company projects"])
CompanyProjectServiceDependency = Annotated[
    CompanyProjectService, Depends(get_company_project_service)
]


@router.post(
    "", response_model=companyProjectResponseSchema, status_code=status.HTTP_201_CREATED
)
def create_company_project(
    company_id: int,
    payload: companyProjectCreateSchema,
    service: CompanyProjectServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.create_company_project(current_user.id, company_id, payload)


@router.get("", response_model=list[companyProjectResponseSchema])
def get_company_projects(
    company_id: int,
    service: CompanyProjectServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.get_company_projects(current_user.id, company_id)


@router.get("/{project_id}", response_model=companyProjectResponseSchema)
def get_company_project(
    company_id: int,
    project_id: int,
    service: CompanyProjectServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.get_company_project(current_user.id, company_id, project_id)


@router.put("/{project_id}", response_model=companyProjectResponseSchema)
def update_company_project(
    company_id: int,
    project_id: int,
    payload: companyProjectUpdateSchema,
    service: CompanyProjectServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.update_company_project(
        current_user.id, company_id, project_id, payload
    )


@router.delete("/{project_id}", response_model=companyProjectResponseSchema)
def delete_company_project(
    company_id: int,
    project_id: int,
    service: CompanyProjectServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.delete_company_project(current_user.id, company_id, project_id)
