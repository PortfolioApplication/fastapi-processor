from typing import Annotated

from fastapi import APIRouter, Depends, status

from portfolio_backend.dependencies.auth_depends import CurrentUserDependency
from portfolio_backend.dependencies.service_dependencies import get_contact_service
from portfolio_backend.persistence.schemas import (
    contactCreateSchema,
    contactResponseSchema,
    contactUpdateSchema,
)
from portfolio_backend.service.contact_service import ContactService

router = APIRouter(prefix="/contact", tags=["Contact"])
ContactServiceDependency = Annotated[ContactService, Depends(get_contact_service)]


@router.post(
    "", response_model=contactResponseSchema, status_code=status.HTTP_201_CREATED
)
def create_contact(
    payload: contactCreateSchema,
    service: ContactServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.create_contact(current_user.id, payload)


@router.get("", response_model=contactResponseSchema)
def get_contact(service: ContactServiceDependency, current_user: CurrentUserDependency):
    return service.get_contact(current_user.id)


@router.put("", response_model=contactResponseSchema)
def update_contact(
    payload: contactUpdateSchema,
    service: ContactServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.update_contact(current_user.id, payload)


@router.delete("", response_model=contactResponseSchema)
def delete_contact(
    service: ContactServiceDependency, current_user: CurrentUserDependency
):
    return service.delete_contact(current_user.id)
