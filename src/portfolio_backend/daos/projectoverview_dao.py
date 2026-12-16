from sqlalchemy.orm import Session

from portfolio_backend.persistence.models import ProjectModel, ProjectOverviewModel
from portfolio_backend.persistence.schemas import (
    projectOverviewCreateSchema,
    projectOverviewUpdateSchema,
)


class ProjectOverviewDAO:
    def __init__(self, db: Session):
        self.db = db

    # CREATE PROJECT OVERVIEW
    def createProjectOverview(
        self, projectId: int, createOverview: projectOverviewCreateSchema
    ):

        # Check whether project exists
        existingProject = (
            self.db.query(ProjectModel).filter(ProjectModel.id == projectId).first()
        )

        if not existingProject:
            return None

        createData = ProjectOverviewModel(projectId=projectId, desc=createOverview.desc)

        self.db.add(createData)
        self.db.commit()
        self.db.refresh(createData)

        return createData

    # GET ALL PROJECT OVERVIEWS
    def getAllProjectOverview(self, projectId: int):

        return (
            self.db.query(ProjectOverviewModel)
            .filter(ProjectOverviewModel.projectId == projectId)
            .all()
        )

    # GET PROJECT OVERVIEW BY ID
    def getProjectOverviewById(self, projectId: int, id: int):

        return (
            self.db.query(ProjectOverviewModel)
            .filter(
                ProjectOverviewModel.projectId == projectId,
                ProjectOverviewModel.id == id,
            )
            .first()
        )

    # UPDATE PROJECT OVERVIEW (PATCH)
    def updateProjectOverview(
        self, projectId: int, id: int, updateOverview: projectOverviewUpdateSchema
    ):

        updateData = (
            self.db.query(ProjectOverviewModel)
            .filter(
                ProjectOverviewModel.projectId == projectId,
                ProjectOverviewModel.id == id,
            )
            .first()
        )

        if not updateData:
            return None

        update_overview = updateOverview.model_dump(exclude_unset=True)

        for key, value in update_overview.items():
            setattr(updateData, key, value)

        self.db.commit()
        self.db.refresh(updateData)

        return updateData

    # DELETE PROJECT OVERVIEW
    def deleteProjectOverview(self, projectId: int, id: int):

        deleteData = (
            self.db.query(ProjectOverviewModel)
            .filter(
                ProjectOverviewModel.projectId == projectId,
                ProjectOverviewModel.id == id,
            )
            .first()
        )

        if not deleteData:
            return None

        self.db.delete(deleteData)
        self.db.commit()

        return deleteData
