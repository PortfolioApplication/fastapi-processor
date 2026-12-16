from sqlalchemy.orm import Session

from portfolio_backend.persistence.models import ProjectDetailsModels, ProjectModel
from portfolio_backend.persistence.schemas import (
    projectDetailCreateSchema,
    projectDetailUpdateSchema,
)


class ProjectDetailsDAO:
    def __init__(self, db: Session):
        self.db = db

    # CREATE PROJECT DETAILS
    def createProjectDetails(
        self, projectId: int, createDetails: projectDetailCreateSchema
    ):

        # Check whether project exists
        existingProject = (
            self.db.query(ProjectModel).filter(ProjectModel.id == projectId).first()
        )

        if not existingProject:
            return None

        createData = ProjectDetailsModels(
            projectId=projectId,
            Title=createDetails.Title,
            detailsdescription=createDetails.detailsdescription,
        )

        self.db.add(createData)
        self.db.commit()
        self.db.refresh(createData)

        return createData

    # GET ALL PROJECT DETAILS
    def getAllProjectDetails(self, projectId: int):

        return (
            self.db.query(ProjectDetailsModels)
            .filter(ProjectDetailsModels.projectId == projectId)
            .all()
        )

    # GET PROJECT DETAILS BY ID
    def getProjectDetailsById(self, projectId: int, id: int):

        return (
            self.db.query(ProjectDetailsModels)
            .filter(
                ProjectDetailsModels.projectId == projectId,
                ProjectDetailsModels.id == id,
            )
            .first()
        )

    # UPDATE PROJECT DETAILS (PATCH)
    def updateProjectDetails(
        self, projectId: int, id: int, updateDetails: projectDetailUpdateSchema
    ):

        updateData = (
            self.db.query(ProjectDetailsModels)
            .filter(
                ProjectDetailsModels.projectId == projectId,
                ProjectDetailsModels.id == id,
            )
            .first()
        )

        if not updateData:
            return None

        update_details = updateDetails.model_dump(
            exclude_unset=True, exclude={"projectId"}
        )

        for key, value in update_details.items():
            setattr(updateData, key, value)

        self.db.commit()
        self.db.refresh(updateData)

        return updateData

    # DELETE PROJECT DETAILS
    def deleteProjectDetails(self, projectId: int, id: int):

        deleteData = (
            self.db.query(ProjectDetailsModels)
            .filter(
                ProjectDetailsModels.projectId == projectId,
                ProjectDetailsModels.id == id,
            )
            .first()
        )

        if not deleteData:
            return None

        self.db.delete(deleteData)
        self.db.commit()

        return deleteData
