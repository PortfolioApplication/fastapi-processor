from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, UploadFile, status

from portfolio_backend.dependencies.auth_depends import CurrentUserDependency
from portfolio_backend.dependencies.service_dependencies import get_domain_service
from portfolio_backend.persistence.schemas import (
    domainCreateSchema,
    domainResponseSchema,
    domainUpdateSchema,
)
from portfolio_backend.service.domain_service import DomainService

router = APIRouter(prefix="/domains", tags=["Domains"])
DomainServiceDependency = Annotated[DomainService, Depends(get_domain_service)]


@router.post(
    "", response_model=domainResponseSchema, status_code=status.HTTP_201_CREATED
)
def create_domain(
    service: DomainServiceDependency,
    current_user: CurrentUserDependency,
    domain: Annotated[str, Form()],
    file: Annotated[UploadFile | None, File()] = None,
):
    payload = domainCreateSchema(domain=domain)
    return service.create_domain(current_user.id, payload, file)


@router.get("", response_model=list[domainResponseSchema])
def get_domains(service: DomainServiceDependency, current_user: CurrentUserDependency):
    return service.get_domains(current_user.id)


@router.get("/{domain_id}", response_model=domainResponseSchema)
def get_domain(
    domain_id: int,
    service: DomainServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.get_domain(current_user.id, domain_id)


@router.put("/{domain_id}", response_model=domainResponseSchema)
def update_domain(
    domain_id: int,
    service: DomainServiceDependency,
    current_user: CurrentUserDependency,
    domain: Annotated[str | None, Form()] = None,
    file: Annotated[UploadFile | None, File()] = None,
    remove_file: Annotated[bool, Form()] = False,
):
    payload = domainUpdateSchema.model_validate(
        {"domain": domain} if domain is not None else {}
    )
    return service.update_domain(
        current_user.id,
        domain_id,
        payload,
        file,
        remove_file,
    )


@router.delete("/{domain_id}", response_model=domainResponseSchema)
def delete_domain(
    domain_id: int,
    service: DomainServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.delete_domain(current_user.id, domain_id)
