from typing import Annotated

from fastapi import APIRouter, Depends, status

from portfolio_backend.dependencies.auth_depends import CurrentUserDependency
from portfolio_backend.dependencies.service_dependencies import (
    get_visibility_service,
)
from portfolio_backend.persistence.schemas import (
    visibilityCreateSchema,
    visibilityResponseSchema,
    visibilityUpdateSchema,
)
from portfolio_backend.service.visibility_service import VisibilityService

router = APIRouter(prefix="/visibility", tags=["Visibility"])
VisibilityServiceDependency = Annotated[
    VisibilityService, Depends(get_visibility_service)
]


@router.post(
    "", response_model=visibilityResponseSchema, status_code=status.HTTP_201_CREATED
)
def create_visibility(
    payload: visibilityCreateSchema,
    service: VisibilityServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.create_visibility(current_user.id, payload)


@router.get("", response_model=visibilityResponseSchema)
def get_visibility(
    service: VisibilityServiceDependency, current_user: CurrentUserDependency
):
    return service.get_visibility(current_user.id)


@router.put("", response_model=visibilityResponseSchema)
def update_visibility(
    payload: visibilityUpdateSchema,
    service: VisibilityServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.update_visibility(current_user.id, payload)


@router.delete("", response_model=visibilityResponseSchema)
def delete_visibility(
    service: VisibilityServiceDependency, current_user: CurrentUserDependency
):
    return service.delete_visibility(current_user.id)
