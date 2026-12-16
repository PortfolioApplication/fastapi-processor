from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, UploadFile, status

from portfolio_backend.dependencies.auth_depends import CurrentUserDependency
from portfolio_backend.dependencies.service_dependencies import get_project_service
from portfolio_backend.persistence.schemas import (
    projectCreateSchema,
    projectResponseSchema,
    projectUpdateSchema,
)
from portfolio_backend.service.project_service import ProjectService

router = APIRouter(prefix="/projects", tags=["Projects"])
ProjectServiceDependency = Annotated[ProjectService, Depends(get_project_service)]


@router.post(
    "", response_model=projectResponseSchema, status_code=status.HTTP_201_CREATED
)
def create_project(
    service: ProjectServiceDependency,
    current_user: CurrentUserDependency,
    projectname: Annotated[str, Form()],
    Sortdesc: Annotated[str, Form()],
    gitlink: Annotated[str, Form()],
    startMonth: Annotated[date, Form()],
    endMonth: Annotated[date, Form()],
    isactive: Annotated[bool, Form()] = False,
    file: Annotated[UploadFile | None, File()] = None,
):
    payload = projectCreateSchema(
        projectname=projectname,
        Sortdesc=Sortdesc,
        gitlink=gitlink,
        startMonth=startMonth,
        endMonth=endMonth,
        isactive=isactive,
    )
    return service.create_project(current_user.id, payload, file)


@router.get("", response_model=list[projectResponseSchema])
def get_projects(
    service: ProjectServiceDependency, current_user: CurrentUserDependency
):
    return service.get_projects(current_user.id)


@router.get("/{project_id}", response_model=projectResponseSchema)
def get_project(
    project_id: int,
    service: ProjectServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.get_project(current_user.id, project_id)


@router.put("/{project_id}", response_model=projectResponseSchema)
def update_project(
    project_id: int,
    service: ProjectServiceDependency,
    current_user: CurrentUserDependency,
    projectname: Annotated[str | None, Form()] = None,
    Sortdesc: Annotated[str | None, Form()] = None,
    gitlink: Annotated[str | None, Form()] = None,
    startMonth: Annotated[date | None, Form()] = None,
    endMonth: Annotated[date | None, Form()] = None,
    isactive: Annotated[bool | None, Form()] = None,
    file: Annotated[UploadFile | None, File()] = None,
    remove_file: Annotated[bool, Form()] = False,
):
    payload = projectUpdateSchema.model_validate(
        {
            key: value
            for key, value in {
                "projectname": projectname,
                "Sortdesc": Sortdesc,
                "gitlink": gitlink,
                "startMonth": startMonth,
                "endMonth": endMonth,
                "isactive": isactive,
            }.items()
            if value is not None
        }
    )
    return service.update_project(
        current_user.id,
        project_id,
        payload,
        file,
        remove_file,
    )


@router.delete("/{project_id}", response_model=projectResponseSchema)
def delete_project(
    project_id: int,
    service: ProjectServiceDependency,
    current_user: CurrentUserDependency,
):
    return service.delete_project(current_user.id, project_id)
