from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, UploadFile, status

from portfolio_backend.dependencies.auth_depends import CurrentUserDependency
from portfolio_backend.dependencies.service_dependencies import (
    get_certificate_service,
)
from portfolio_backend.persistence.schemas import (
    certificateCreateSchema,
    certificateResponseSchema,
    certificateUpdateSchema,
)
from portfolio_backend.service.certificate_service import CertificateService

router = APIRouter(prefix="/certificates", tags=["Certificates"])
CertificateServiceDependency = Annotated[
    CertificateService, Depends(get_certificate_service)
]


@router.post(
    "", response_model=certificateResponseSchema, status_code=status.HTTP_201_CREATED
)
def create_certificate(
    service: CertificateServiceDependency,
    current_user: CurrentUserDependency,
    name: Annotated[str, Form()],
    issuer: Annotated[str, Form()],
    issue_date: Annotated[date, Form()],
    expire_date: Annotated[date | None, Form()] = None,
    file: Annotated[UploadFile | None, File()] = None,
):
    payload = certificateCreateSchema(
        name=name,
        issuer=issuer,
        issue_date=issue_date,
        expire_date=expire_date,
    )
    return service.create_certificate(current_user.id, payload, file)


@router.get("", response_model=list[certificateResponseSchema])
def get_certificates(
    service: CertificateServiceDependency, current_user: CurrentUserDependency
):
    return service.get_certificates(current_user.id)


@router.get("/{certificate_id}", response_model=certificateResponseSchema)
def get_certificate(
    certificate_id: int,
    service: CertificateServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.get_certificate(current_user.id, certificate_id)


@router.put("/{certificate_id}", response_model=certificateResponseSchema)
def update_certificate(
    certificate_id: int,
    service: CertificateServiceDependency,
    current_user: CurrentUserDependency,
    name: Annotated[str | None, Form()] = None,
    issuer: Annotated[str | None, Form()] = None,
    issue_date: Annotated[date | None, Form()] = None,
    expire_date: Annotated[date | None, Form()] = None,
    file: Annotated[UploadFile | None, File()] = None,
    remove_file: Annotated[bool, Form()] = False,
):
    payload = certificateUpdateSchema.model_validate(
        {
            key: value
            for key, value in {
                "name": name,
                "issuer": issuer,
                "issue_date": issue_date,
                "expire_date": expire_date,
            }.items()
            if value is not None
        }
    )
    return service.update_certificate(
        current_user.id,
        certificate_id,
        payload,
        file,
        remove_file,
    )


@router.delete("/{certificate_id}", response_model=certificateResponseSchema)
def delete_certificate(
    certificate_id: int,
    service: CertificateServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.delete_certificate(current_user.id, certificate_id)
