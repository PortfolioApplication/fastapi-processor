from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, UploadFile, status

from portfolio_backend.dependencies.auth_depends import CurrentUserDependency
from portfolio_backend.dependencies.service_dependencies import (
    get_landingpage_service,
)
from portfolio_backend.persistence.schemas import (
    landingPageCreateSchema,
    landingPageResponseSchema,
    landingPageUpdateSchema,
)
from portfolio_backend.service.landingpage_service import LandingPageService

router = APIRouter(prefix="/landingpage", tags=["landingpage"])
LandingPageServiceDependency = Annotated[
    LandingPageService, Depends(get_landingpage_service)
]


@router.post(
    "", response_model=landingPageResponseSchema, status_code=status.HTTP_201_CREATED
)
def create_landing_page(
    service: LandingPageServiceDependency,
    current_user: CurrentUserDependency,
    name: Annotated[str, Form()],
    designation: Annotated[str, Form()],
    preview: Annotated[str, Form()],
    file: Annotated[UploadFile | None, File()] = None,
):
    payload = landingPageCreateSchema(
        name=name,
        designation=designation,
        preview=preview,
    )
    return service.create_landing_page(current_user.id, payload, file)


@router.get("", response_model=landingPageResponseSchema)
def get_landing_page(
    service: LandingPageServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.get_landing_page(current_user.id)


@router.put("", response_model=landingPageResponseSchema)
def update_landing_page(
    service: LandingPageServiceDependency,
    current_user: CurrentUserDependency,
    name: Annotated[str | None, Form()] = None,
    designation: Annotated[str | None, Form()] = None,
    preview: Annotated[str | None, Form()] = None,
    file: Annotated[UploadFile | None, File()] = None,
    remove_file: Annotated[bool, Form()] = False,
):
    payload = landingPageUpdateSchema.model_validate(
        {
            key: value
            for key, value in {
                "name": name,
                "designation": designation,
                "preview": preview,
            }.items()
            if value is not None
        }
    )
    return service.update_landing_page(
        current_user.id,
        payload,
        file,
        remove_file,
    )
