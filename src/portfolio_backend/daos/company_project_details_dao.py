from sqlalchemy.orm import Session

from portfolio_backend.persistence.models import (
    CompanyProjectDetailModel,
    CompanyProjectModel,
)
from portfolio_backend.persistence.schemas import (
    companyProjectDescCreateSchema,
    companyProjectDescUpdateSchema,
)


class CompanyProjectDetailDAO:
    def __init__(self, db: Session):
        self.db = db

    # CREATE PROJECT DESCRIPTION
    def createProjectDetail(
        self, companyprojectId: int, createDetail: companyProjectDescCreateSchema
    ):

        # Check company project exists
        existingProject = (
            self.db.query(CompanyProjectModel)
            .filter(CompanyProjectModel.id == companyprojectId)
            .first()
        )

        if not existingProject:
            return None

        createData = CompanyProjectDetailModel(
            companyprojectId=companyprojectId,
            sortDescription=createDetail.sortDescription,
        )

        self.db.add(createData)
        self.db.commit()
        self.db.refresh(createData)

        return createData

    # GET ALL PROJECT DETAILS
    def getAllProjectDetails(self, companyprojectId: int):

        return (
            self.db.query(CompanyProjectDetailModel)
            .filter(CompanyProjectDetailModel.companyprojectId == companyprojectId)
            .all()
        )

    # GET PROJECT DETAIL BY ID
    def getProjectDetailById(self, companyprojectId: int, id: int):

        return (
            self.db.query(CompanyProjectDetailModel)
            .filter(
                CompanyProjectDetailModel.companyprojectId == companyprojectId,
                CompanyProjectDetailModel.id == id,
            )
            .first()
        )

    # UPDATE PROJECT DETAIL (PATCH)
    def updateProjectDetail(
        self,
        companyprojectId: int,
        id: int,
        updateDetail: companyProjectDescUpdateSchema,
    ):

        updateData = (
            self.db.query(CompanyProjectDetailModel)
            .filter(
                CompanyProjectDetailModel.companyprojectId == companyprojectId,
                CompanyProjectDetailModel.id == id,
            )
            .first()
        )

        if not updateData:
            return None

        update_detail = updateDetail.model_dump(exclude_unset=True)

        for key, value in update_detail.items():
            setattr(updateData, key, value)

        self.db.commit()
        self.db.refresh(updateData)

        return updateData

    # DELETE PROJECT DETAIL
    def deleteProjectDetail(self, companyprojectId: int, id: int):

        deleteData = (
            self.db.query(CompanyProjectDetailModel)
            .filter(
                CompanyProjectDetailModel.companyprojectId == companyprojectId,
                CompanyProjectDetailModel.id == id,
            )
            .first()
        )

        if not deleteData:
            return None

        self.db.delete(deleteData)
        self.db.commit()

        return deleteData
