from sqlalchemy.orm import Session

from portfolio_backend.persistence.models import ProjectModel, ProjectTechStackModel
from portfolio_backend.persistence.schemas import (
    projectTechstackCreateSchema,
    projectTechstackUpdateSchema,
)


class ProjectTechStackDAO:
    def __init__(self, db: Session):
        self.db = db

    # CREATE TECH STACK
    def createTechStack(
        self, projectId: int, createTechStack: projectTechstackCreateSchema
    ):

        # Check project exists
        existingProject = (
            self.db.query(ProjectModel).filter(ProjectModel.id == projectId).first()
        )

        if not existingProject:
            return None

        # Check duplicate technology
        existingTech = (
            self.db.query(ProjectTechStackModel)
            .filter(
                ProjectTechStackModel.projectId == projectId,
                ProjectTechStackModel.techStack == createTechStack.techStack,
            )
            .first()
        )

        if existingTech:
            return None

        createData = ProjectTechStackModel(
            projectId=projectId, techStack=createTechStack.techStack
        )

        self.db.add(createData)
        self.db.commit()
        self.db.refresh(createData)

        return createData

    # GET ALL TECH STACKS
    def getAllTechStack(self, projectId: int):

        return (
            self.db.query(ProjectTechStackModel)
            .filter(ProjectTechStackModel.projectId == projectId)
            .all()
        )

    # GET TECH STACK BY ID
    def getTechStackById(self, projectId: int, id: int):

        return (
            self.db.query(ProjectTechStackModel)
            .filter(
                ProjectTechStackModel.projectId == projectId,
                ProjectTechStackModel.id == id,
            )
            .first()
        )

    # UPDATE TECH STACK (PATCH)
    def updateTechStack(
        self, projectId: int, id: int, updateTechStack: projectTechstackUpdateSchema
    ):

        updateData = (
            self.db.query(ProjectTechStackModel)
            .filter(
                ProjectTechStackModel.projectId == projectId,
                ProjectTechStackModel.id == id,
            )
            .first()
        )

        if not updateData:
            return None

        update_tech = updateTechStack.model_dump(exclude_unset=True)

        for key, value in update_tech.items():
            setattr(updateData, key, value)

        self.db.commit()
        self.db.refresh(updateData)

        return updateData

    # DELETE TECH STACK
    def deleteTechStack(self, projectId: int, id: int):

        deleteData = (
            self.db.query(ProjectTechStackModel)
            .filter(
                ProjectTechStackModel.projectId == projectId,
                ProjectTechStackModel.id == id,
            )
            .first()
        )

        if not deleteData:
            return None

        self.db.delete(deleteData)
        self.db.commit()

        return deleteData
