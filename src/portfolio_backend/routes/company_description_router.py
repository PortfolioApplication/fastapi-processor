from typing import Annotated

from fastapi import APIRouter, Depends, status

from portfolio_backend.dependencies.auth_depends import CurrentUserDependency
from portfolio_backend.dependencies.service_dependencies import (
    get_company_description_service,
)
from portfolio_backend.persistence.schemas import (
    companySortDescCreateSchema,
    companySortDescResponseSchema,
    companySortDescUpdateSchema,
)
from portfolio_backend.service.company_description_service import (
    CompanyDescriptionService,
)

router = APIRouter(
    prefix="/companies/{company_id}/descriptions", tags=["Company descriptions"]
)
CompanyDescriptionServiceDependency = Annotated[
    CompanyDescriptionService, Depends(get_company_description_service)
]


@router.post(
    "",
    response_model=companySortDescResponseSchema,
    status_code=status.HTTP_201_CREATED,
)
def create_company_description(
    company_id: int,
    payload: companySortDescCreateSchema,
    service: CompanyDescriptionServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.create_description(current_user.id, company_id, payload)


@router.get("", response_model=list[companySortDescResponseSchema])
def get_company_descriptions(
    company_id: int,
    service: CompanyDescriptionServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.get_descriptions(current_user.id, company_id)


@router.get("/{description_id}", response_model=companySortDescResponseSchema)
def get_company_description(
    company_id: int,
    description_id: int,
    service: CompanyDescriptionServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.get_description(current_user.id, company_id, description_id)


@router.put("/{description_id}", response_model=companySortDescResponseSchema)
def update_company_description(
    company_id: int,
    description_id: int,
    payload: companySortDescUpdateSchema,
    service: CompanyDescriptionServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.update_description(
        current_user.id, company_id, description_id, payload
    )


@router.delete("/{description_id}", response_model=companySortDescResponseSchema)
def delete_company_description(
    company_id: int,
    description_id: int,
    service: CompanyDescriptionServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.delete_description(current_user.id, company_id, description_id)
