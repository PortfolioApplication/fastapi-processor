from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, UploadFile, status

from portfolio_backend.dependencies.auth_depends import CurrentUserDependency
from portfolio_backend.dependencies.service_dependencies import get_company_service
from portfolio_backend.persistence.schemas import (
    companyCreateSchema,
    companyResponseSchema,
    companyUpdateSchema,
)
from portfolio_backend.service.company_service import CompanyService

router = APIRouter(prefix="/companies", tags=["Companies"])
CompanyServiceDependency = Annotated[CompanyService, Depends(get_company_service)]


@router.post(
    "", response_model=companyResponseSchema, status_code=status.HTTP_201_CREATED
)
def create_company(
    service: CompanyServiceDependency,
    current_user: CurrentUserDependency,
    company_name: Annotated[str, Form()],
    role: Annotated[str, Form()],
    startDate: Annotated[date, Form()],
    active: Annotated[bool, Form()] = False,
    endDate: Annotated[date | None, Form()] = None,
    file: Annotated[UploadFile | None, File()] = None,
):
    payload = companyCreateSchema(
        company_name=company_name,
        role=role,
        active=active,
        startDate=startDate,
        endDate=endDate,
    )
    return service.create_company(current_user.id, payload, file)


@router.get("", response_model=list[companyResponseSchema])
def get_companies(
    service: CompanyServiceDependency, current_user: CurrentUserDependency
):
    return service.get_companies(current_user.id)


@router.get("/{company_id}", response_model=companyResponseSchema)
def get_company(
    company_id: int,
    service: CompanyServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.get_company(current_user.id, company_id)


@router.put("/{company_id}", response_model=companyResponseSchema)
def update_company(
    company_id: int,
    service: CompanyServiceDependency,
    current_user: CurrentUserDependency,
    company_name: Annotated[str | None, Form()] = None,
    role: Annotated[str | None, Form()] = None,
    active: Annotated[bool | None, Form()] = None,
    startDate: Annotated[date | None, Form()] = None,
    endDate: Annotated[date | None, Form()] = None,
    file: Annotated[UploadFile | None, File()] = None,
    remove_file: Annotated[bool, Form()] = False,
):
    payload = companyUpdateSchema.model_validate(
        {
            key: value
            for key, value in {
                "company_name": company_name,
                "role": role,
                "active": active,
                "startDate": startDate,
                "endDate": endDate,
            }.items()
            if value is not None
        }
    )
    return service.update_company(
        current_user.id,
        company_id,
        payload,
        file,
        remove_file,
    )


@router.delete("/{company_id}", response_model=companyResponseSchema)
def delete_company(
    company_id: int,
    service: CompanyServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.delete_company(current_user.id, company_id)
