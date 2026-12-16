import logging

from fastapi import UploadFile

from portfolio_backend.core.exceptions import (
    ResourceAlreadyExistsException,
    ResourceNotFoundException,
    ValidationException,
)
from portfolio_backend.daos.project_dao import ProjectDAO
from portfolio_backend.persistence.schemas import (
    projectCreateSchema,
    projectUpdateSchema,
)
from portfolio_backend.service._helpers import reject_null_values
from portfolio_backend.service.multimedia_service import MultimediaService

logger = logging.getLogger(__name__)


class ProjectService:
    def __init__(self, dao: ProjectDAO, multimedia_service: MultimediaService):
        self.dao = dao
        self.multimedia_service = multimedia_service

    def _get_response(self, project):
        data = {
            "id": project.id,
            "user_id": project.user_id,
            "projectname": project.projectname,
            "Sortdesc": project.Sortdesc,
            "gitlink": project.gitlink,
            "startMonth": project.startMonth,
            "endMonth": project.endMonth,
            "isactive": project.isactive,
            "coverimg": project.coverimg,
            "coverimg_url": None,
        }
        if project.coverimg is not None:
            try:
                data["coverimg_url"] = str(
                    self.multimedia_service.get_multimedia_url(
                        project.user_id,
                        project.coverimg,
                        "project",
                    ).url
                )
            except Exception:
                logger.exception(
                    "Failed to generate project cover URL: %s", project.coverimg
                )
        return data

    def create_project(
        self,
        user_id: int,
        payload: projectCreateSchema,
        file: UploadFile | None = None,
    ):
        if any(
            item.projectname == payload.projectname and item.gitlink == payload.gitlink
            for item in self.dao.getAllProjects(user_id)
        ):
            raise ResourceAlreadyExistsException("Project already exists")
        multimedia = None
        try:
            if file is not None:
                multimedia = self.multimedia_service.upload_multimedia(
                    user_id, "project", file
                )
            project = self.dao.createProject(user_id, payload)
            if multimedia is not None:
                multimedia = self.multimedia_service.mark_ready_for_attachment(
                    user_id, "project", multimedia.id
                )
                project.coverimg = multimedia.id
            self.dao.db.commit()
        except Exception:
            self.dao.db.rollback()
            if multimedia is not None:
                try:
                    self.multimedia_service._recover_abandoned_attachment(
                        user_id, "project", multimedia.id
                    )
                except Exception:
                    logger.exception("Failed to recover abandoned project multimedia")
            raise
        return self._get_response(project)

    def get_projects(self, user_id: int):
        return [self._get_response(item) for item in self.dao.getAllProjects(user_id)]

    def get_project(self, user_id: int, project_id: int):
        project = self.dao.getProjectById(user_id, project_id)
        if project is None:
            raise ResourceNotFoundException("Project not found")
        return self._get_response(project)

    def update_project(
        self,
        user_id: int,
        project_id: int,
        payload: projectUpdateSchema,
        file: UploadFile | None = None,
        remove_file: bool = False,
    ):
        if file is not None and remove_file:
            raise ValidationException("Upload a file or remove the existing file")
        reject_null_values(
            payload,
            (
                "projectname",
                "Sortdesc",
                "gitlink",
                "startMonth",
                "endMonth",
                "isactive",
            ),
        )
        new_media = None
        old_media_id = None
        try:
            if file is not None:
                new_media = self.multimedia_service.upload_multimedia(
                    user_id, "project", file
                )
            project = self.dao.getProjectByIdForUpdate(user_id, project_id)
            if project is None:
                raise ResourceNotFoundException("Project not found")
            old_media_id = project.coverimg
            if new_media is not None:
                new_media = self.multimedia_service.mark_ready_for_attachment(
                    user_id, "project", new_media.id
                )
                if old_media_id is not None:
                    self.multimedia_service.mark_deleting_for_attachment(
                        user_id, "project", old_media_id
                    )
                project.coverimg = new_media.id
            elif remove_file:
                if old_media_id is not None:
                    self.multimedia_service.mark_deleting_for_attachment(
                        user_id, "project", old_media_id
                    )
                project.coverimg = None
            project = self.dao.updateProject(user_id, project_id, payload)
            if project is None:
                raise ResourceNotFoundException("Project not found")
            self.dao.db.commit()
        except Exception:
            self.dao.db.rollback()
            if new_media is not None:
                try:
                    self.multimedia_service._recover_abandoned_attachment(
                        user_id, "project", new_media.id
                    )
                except Exception:
                    logger.exception("Failed to recover abandoned project multimedia")
            raise
        if old_media_id is not None and (file is not None or remove_file):
            try:
                self.multimedia_service.cleanup_unreferenced_multimedia(
                    user_id, old_media_id
                )
            except Exception:
                logger.exception(
                    "Old project multimedia cleanup failed: %s", old_media_id
                )
        return self._get_response(project)

    def delete_project(self, user_id: int, project_id: int):
        try:
            project = self.dao.getProjectByIdForUpdate(user_id, project_id)
            if project is None:
                raise ResourceNotFoundException("Project not found")
            old_media_id = project.coverimg
            if old_media_id is not None:
                self.multimedia_service.mark_deleting_for_attachment(
                    user_id, "project", old_media_id
                )
            project = self.dao.deleteProject(user_id, project_id)
            self.dao.db.commit()
        except Exception:
            self.dao.db.rollback()
            raise
        if old_media_id is not None:
            try:
                self.multimedia_service.cleanup_unreferenced_multimedia(
                    user_id, old_media_id
                )
            except Exception:
                logger.exception(
                    "Old project multimedia cleanup failed: %s", old_media_id
                )
        return project
