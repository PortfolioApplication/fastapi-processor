from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, UploadFile, status

from portfolio_backend.core.exceptions import ValidationException
from portfolio_backend.dependencies.auth_depends import CurrentUserDependency
from portfolio_backend.dependencies.service_dependencies import get_skill_service
from portfolio_backend.persistence.schemas import (
    technicalCreateSchema,
    technicalResponseSchema,
    technicalUpdateSchema,
)
from portfolio_backend.service.skill_service import SkillService

router = APIRouter(prefix="/domains/{domain_id}/skills", tags=["Skills"])
SkillServiceDependency = Annotated[SkillService, Depends(get_skill_service)]


@router.post(
    "", response_model=technicalResponseSchema, status_code=status.HTTP_201_CREATED
)
def create_skill(
    domain_id: int,
    service: SkillServiceDependency,
    current_user: CurrentUserDependency,
    domain_id_field: Annotated[int, Form(alias="domain_id")],
    techskill: Annotated[str, Form()],
    file: Annotated[UploadFile | None, File()] = None,
):
    if domain_id_field != domain_id:
        raise ValidationException("domain_id must match the domain in the URL")
    payload = technicalCreateSchema(domain_id=domain_id_field, techskill=techskill)
    return service.create_skill(current_user.id, domain_id, payload, file)


@router.get("", response_model=list[technicalResponseSchema])
def get_skills(
    domain_id: int,
    service: SkillServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.get_skills(current_user.id, domain_id)


@router.get("/{skill_id}", response_model=technicalResponseSchema)
def get_skill(
    domain_id: int,
    skill_id: int,
    service: SkillServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.get_skill(current_user.id, domain_id, skill_id)


@router.put("/{skill_id}", response_model=technicalResponseSchema)
def update_skill(
    domain_id: int,
    skill_id: int,
    service: SkillServiceDependency,
    current_user: CurrentUserDependency,
    domain_id_field: Annotated[int | None, Form(alias="domain_id")] = None,
    techskill: Annotated[str | None, Form()] = None,
    file: Annotated[UploadFile | None, File()] = None,
    remove_file: Annotated[bool, Form()] = False,
):
    data = {}
    if domain_id_field is not None:
        data["domain_id"] = domain_id_field
    if techskill is not None:
        data["techskill"] = techskill
    payload = technicalUpdateSchema.model_validate(data)
    return service.update_skill(
        current_user.id,
        domain_id,
        skill_id,
        payload,
        file,
        remove_file,
    )


@router.delete("/{skill_id}", response_model=technicalResponseSchema)
def delete_skill(
    domain_id: int,
    skill_id: int,
    service: SkillServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.delete_skill(current_user.id, domain_id, skill_id)
