from sqlalchemy.orm import Session

from portfolio_backend.persistence.models import CompanyModel, CompanySrtDescModel
from portfolio_backend.persistence.schemas import (
    companySortDescCreateSchema,
    companySortDescUpdateSchema,
)


class CompanySrtDescDAO:
    def __init__(self, db: Session):
        self.db = db

    # CREATE COMPANY DESCRIPTION
    def createCompanyDesc(
        self, company_id: int, createDesc: companySortDescCreateSchema
    ):

        # Check company exists
        existingCompany = (
            self.db.query(CompanyModel).filter(CompanyModel.id == company_id).first()
        )

        if not existingCompany:
            return None

        createData = CompanySrtDescModel(
            company_id=company_id, sortDesc=createDesc.sortDesc
        )

        self.db.add(createData)
        self.db.commit()
        self.db.refresh(createData)

        return createData

    # GET ALL COMPANY DESCRIPTIONS
    def getAllCompanyDesc(self, company_id: int):

        return (
            self.db.query(CompanySrtDescModel)
            .filter(CompanySrtDescModel.company_id == company_id)
            .all()
        )

    # GET DESCRIPTION BY ID
    def getCompanyDescById(self, company_id: int, id: int):

        return (
            self.db.query(CompanySrtDescModel)
            .filter(
                CompanySrtDescModel.company_id == company_id,
                CompanySrtDescModel.id == id,
            )
            .first()
        )

    # UPDATE DESCRIPTION (PATCH)
    def updateCompanyDesc(
        self, company_id: int, id: int, updateDesc: companySortDescUpdateSchema
    ):

        updateData = (
            self.db.query(CompanySrtDescModel)
            .filter(
                CompanySrtDescModel.company_id == company_id,
                CompanySrtDescModel.id == id,
            )
            .first()
        )

        if not updateData:
            return None

        update_desc = updateDesc.model_dump(exclude_unset=True)

        for key, value in update_desc.items():
            setattr(updateData, key, value)

        self.db.commit()
        self.db.refresh(updateData)

        return updateData

    # DELETE DESCRIPTION
    def deleteCompanyDesc(self, company_id: int, id: int):

        deleteData = (
            self.db.query(CompanySrtDescModel)
            .filter(
                CompanySrtDescModel.company_id == company_id,
                CompanySrtDescModel.id == id,
            )
            .first()
        )

        if not deleteData:
            return None

        self.db.delete(deleteData)
        self.db.commit()

        return deleteData
