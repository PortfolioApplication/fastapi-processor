from typing import Annotated, Literal

from fastapi import APIRouter, Depends, File, Form, UploadFile, status

from portfolio_backend.dependencies.auth_depends import CurrentUserDependency
from portfolio_backend.dependencies.service_dependencies import get_document_service
from portfolio_backend.persistence.schemas import (
    documentCreateSchema,
    documentResponseSchema,
    documentUpdateSchema,
)
from portfolio_backend.service.document_service import DocumentService

router = APIRouter(prefix="/documents", tags=["Documents"])
DocumentServiceDependency = Annotated[DocumentService, Depends(get_document_service)]


@router.post(
    "", response_model=documentResponseSchema, status_code=status.HTTP_201_CREATED
)
def create_document(
    service: DocumentServiceDependency,
    current_user: CurrentUserDependency,
    title: Annotated[
        Literal["Resume", "CV", "Cover Letter", "Other"],
        Form(),
    ],
    custom_title: Annotated[str | None, Form()] = None,
    visibility: Annotated[bool, Form()] = False,
    file: Annotated[UploadFile | None, File()] = None,
):
    payload = documentCreateSchema(
        title=title,
        custom_title=custom_title,
        visibility=visibility,
    )
    return service.create_document(current_user.id, payload, file)


@router.get("", response_model=list[documentResponseSchema])
def get_documents(
    service: DocumentServiceDependency, current_user: CurrentUserDependency
):
    return service.get_documents(current_user.id)


@router.get("/{document_id}", response_model=documentResponseSchema)
def get_document(
    document_id: int,
    service: DocumentServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.get_document(current_user.id, document_id)


@router.put("/{document_id}", response_model=documentResponseSchema)
def update_document(
    document_id: int,
    service: DocumentServiceDependency,
    current_user: CurrentUserDependency,
    title: Annotated[
        Literal["Resume", "CV", "Cover Letter", "Other"] | None,
        Form(),
    ] = None,
    custom_title: Annotated[str | None, Form()] = None,
    visibility: Annotated[bool | None, Form()] = None,
    file: Annotated[UploadFile | None, File()] = None,
    remove_file: Annotated[bool, Form()] = False,
):
    data = {}
    if title is not None:
        data["title"] = title
    if custom_title is not None:
        data["custom_title"] = custom_title
    if visibility is not None:
        data["visibility"] = visibility
    payload = documentUpdateSchema.model_validate(data)
    return service.update_document(
        current_user.id,
        document_id,
        payload,
        file,
        remove_file,
    )


@router.delete("/{document_id}", response_model=documentResponseSchema)
def delete_document(
    document_id: int,
    service: DocumentServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.delete_document(current_user.id, document_id)
