from sqlalchemy.orm import Session

from portfolio_backend.persistence.models import CompanyModel, CompanyProjectModel
from portfolio_backend.persistence.schemas import (
    companyProjectCreateSchema,
    companyProjectUpdateSchema,
)


class CompanyProjectDAO:
    def __init__(self, db: Session):
        self.db = db

    # CREATE COMPANY PROJECT
    def createCompanyProject(
        self, company_id: int, createProject: companyProjectCreateSchema
    ):

        # Check company exists
        existingCompany = (
            self.db.query(CompanyModel).filter(CompanyModel.id == company_id).first()
        )

        if not existingCompany:
            return None

        createData = CompanyProjectModel(
            company_id=company_id, projectName=createProject.projectName
        )

        self.db.add(createData)
        self.db.commit()
        self.db.refresh(createData)

        return createData

    # GET ALL COMPANY PROJECTS
    def getAllCompanyProjects(self, company_id: int):

        return (
            self.db.query(CompanyProjectModel)
            .filter(CompanyProjectModel.company_id == company_id)
            .all()
        )

    # GET COMPANY PROJECT BY ID
    def getCompanyProjectById(self, company_id: int, id: int):

        return (
            self.db.query(CompanyProjectModel)
            .filter(
                CompanyProjectModel.company_id == company_id,
                CompanyProjectModel.id == id,
            )
            .first()
        )

    # UPDATE COMPANY PROJECT (PATCH)
    def updateCompanyProject(
        self, company_id: int, id: int, updateProject: companyProjectUpdateSchema
    ):

        updateData = (
            self.db.query(CompanyProjectModel)
            .filter(
                CompanyProjectModel.company_id == company_id,
                CompanyProjectModel.id == id,
            )
            .first()
        )

        if not updateData:
            return None

        update_project = updateProject.model_dump(exclude_unset=True)

        for key, value in update_project.items():
            setattr(updateData, key, value)

        self.db.commit()
        self.db.refresh(updateData)

        return updateData

    # DELETE COMPANY PROJECT
    def deleteCompanyProject(self, company_id: int, id: int):

        deleteData = (
            self.db.query(CompanyProjectModel)
            .filter(
                CompanyProjectModel.company_id == company_id,
                CompanyProjectModel.id == id,
            )
            .first()
        )

        if not deleteData:
            return None

        self.db.delete(deleteData)
        self.db.commit()

        return deleteData
