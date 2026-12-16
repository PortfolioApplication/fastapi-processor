from typing import Annotated

from fastapi import APIRouter, Depends, status

from portfolio_backend.dependencies.auth_depends import CurrentUserDependency
from portfolio_backend.dependencies.service_dependencies import (
    get_company_details_service,
)
from portfolio_backend.persistence.schemas import (
    companyProjectDescCreateSchema,
    companyProjectDescResponseSchema,
    companyProjectDescUpdateSchema,
)
from portfolio_backend.service.company_details_service import CompanyDetailsService

router = APIRouter(
    prefix="/companies/{company_id}/projects/{project_id}/details",
    tags=["Company project details"],
)
CompanyDetailsServiceDependency = Annotated[
    CompanyDetailsService, Depends(get_company_details_service)
]


@router.post(
    "",
    response_model=companyProjectDescResponseSchema,
    status_code=status.HTTP_201_CREATED,
)
def create_company_project_detail(
    company_id: int,
    project_id: int,
    payload: companyProjectDescCreateSchema,
    service: CompanyDetailsServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.create_detail(current_user.id, company_id, project_id, payload)


@router.get("", response_model=list[companyProjectDescResponseSchema])
def get_company_project_details(
    company_id: int,
    project_id: int,
    service: CompanyDetailsServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.get_details(current_user.id, company_id, project_id)


@router.get("/{detail_id}", response_model=companyProjectDescResponseSchema)
def get_company_project_detail(
    company_id: int,
    project_id: int,
    detail_id: int,
    service: CompanyDetailsServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.get_detail(current_user.id, company_id, project_id, detail_id)


@router.put("/{detail_id}", response_model=companyProjectDescResponseSchema)
def update_company_project_detail(
    company_id: int,
    project_id: int,
    detail_id: int,
    payload: companyProjectDescUpdateSchema,
    service: CompanyDetailsServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.update_detail(
        current_user.id, company_id, project_id, detail_id, payload
    )


@router.delete("/{detail_id}", response_model=companyProjectDescResponseSchema)
def delete_company_project_detail(
    company_id: int,
    project_id: int,
    detail_id: int,
    service: CompanyDetailsServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.delete_detail(current_user.id, company_id, project_id, detail_id)
