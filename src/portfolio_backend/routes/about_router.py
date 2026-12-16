from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, UploadFile, status

from portfolio_backend.dependencies.auth_depends import CurrentUserDependency
from portfolio_backend.dependencies.service_dependencies import get_about_service
from portfolio_backend.persistence.schemas import (
    aboutCreateSchema,
    aboutDeleteResponse,
    aboutResponseSchema,
    aboutUpdateSchema,
)
from portfolio_backend.service.about_service import AboutService

router = APIRouter(prefix="/about", tags=["About"])
AboutServiceDependency = Annotated[AboutService, Depends(get_about_service)]


@router.post(
    "", response_model=aboutResponseSchema, status_code=status.HTTP_201_CREATED
)
def create_about(
    service: AboutServiceDependency,
    current_user: CurrentUserDependency,
    profintro: Annotated[str, Form()],
    yearofexp: Annotated[int, Form()],
    devintrest: Annotated[str, Form()],
    file: Annotated[UploadFile | None, File()] = None,
):
    payload = aboutCreateSchema(
        profintro=profintro,
        yearofexp=yearofexp,
        devintrest=devintrest,
    )
    return service.create_about(current_user.id, payload, file)


@router.get("", response_model=aboutResponseSchema)
def get_about(service: AboutServiceDependency, current_user: CurrentUserDependency):
    return service.get_about(current_user.id)


@router.put("", response_model=aboutResponseSchema)
def update_about(
    service: AboutServiceDependency,
    current_user: CurrentUserDependency,
    profintro: Annotated[str | None, Form()] = None,
    yearofexp: Annotated[int | None, Form()] = None,
    devintrest: Annotated[str | None, Form()] = None,
    file: Annotated[UploadFile | None, File()] = None,
    remove_file: Annotated[bool, Form()] = False,
):
    payload = aboutUpdateSchema.model_validate(
        {
            key: value
            for key, value in {
                "profintro": profintro,
                "yearofexp": yearofexp,
                "devintrest": devintrest,
            }.items()
            if value is not None
        }
    )
    return service.update_about(
        current_user.id,
        payload,
        file,
        remove_file,
    )


@router.delete("", response_model=aboutDeleteResponse)
def delete_about(service: AboutServiceDependency, current_user: CurrentUserDependency):
    return service.delete_about(current_user.id)
