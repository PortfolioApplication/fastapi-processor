from sqlalchemy.orm import Session

from portfolio_backend.persistence.models import ProjectModel
from portfolio_backend.persistence.schemas import (
    projectCreateSchema,
    projectUpdateSchema,
)


class ProjectDAO:
    def __init__(self, db: Session):
        self.db = db

    # CREATE PROJECT
    def createProject(self, user_id: int, createProject: projectCreateSchema):

        createData = ProjectModel(
            user_id=user_id,
            projectname=createProject.projectname,
            Sortdesc=createProject.Sortdesc,
            gitlink=createProject.gitlink,
            startMonth=createProject.startMonth,
            endMonth=createProject.endMonth,
            isactive=createProject.isactive,
        )

        self.db.add(createData)
        self.db.flush()
        self.db.refresh(createData)

        return createData

    # GET ALL PROJECTS
    def getAllProjects(self, user_id: int):

        return self.db.query(ProjectModel).filter(ProjectModel.user_id == user_id).all()

    # GET PROJECT BY ID
    def getProjectById(self, user_id: int, id: int):

        return (
            self.db.query(ProjectModel)
            .filter(ProjectModel.user_id == user_id, ProjectModel.id == id)
            .first()
        )

    def getProjectByIdForUpdate(self, user_id: int, id: int):
        return (
            self.db.query(ProjectModel)
            .filter(ProjectModel.user_id == user_id, ProjectModel.id == id)
            .populate_existing()
            .with_for_update()
            .first()
        )

    # UPDATE PROJECT (PATCH)
    def updateProject(self, user_id: int, id: int, updateProject: projectUpdateSchema):

        updateData = (
            self.db.query(ProjectModel)
            .filter(ProjectModel.user_id == user_id, ProjectModel.id == id)
            .first()
        )

        if not updateData:
            return None

        update_project = updateProject.model_dump(exclude_unset=True)

        for key, value in update_project.items():
            setattr(updateData, key, value)

        self.db.flush()
        self.db.refresh(updateData)

        return updateData

    # DELETE PROJECT
    def deleteProject(self, user_id: int, id: int):

        deleteData = (
            self.db.query(ProjectModel)
            .filter(ProjectModel.user_id == user_id, ProjectModel.id == id)
            .first()
        )

        if not deleteData:
            return None

        self.db.delete(deleteData)
        self.db.flush()

        return deleteData
