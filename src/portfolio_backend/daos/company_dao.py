from sqlalchemy.orm import Session

from portfolio_backend.persistence.models import CompanyModel
from portfolio_backend.persistence.schemas import (
    companyCreateSchema,
    companyUpdateSchema,
)


class CompanyDAO:
    def __init__(self, db: Session):
        self.db = db

    # CREATE COMPANY
    def createCompany(self, user_id: int, crtCompanySchema: companyCreateSchema):

        createData = CompanyModel(
            user_id=user_id,
            company_name=crtCompanySchema.company_name,
            role=crtCompanySchema.role,
            active=crtCompanySchema.active,
            startDate=crtCompanySchema.startDate,
            endDate=crtCompanySchema.endDate,
        )

        self.db.add(createData)
        self.db.flush()
        self.db.refresh(createData)

        return createData

    # GET ALL COMPANIES
    def getCompanies(self, user_id: int):

        return self.db.query(CompanyModel).filter(CompanyModel.user_id == user_id).all()

    # GET COMPANY BY ID
    def getCompanyById(self, user_id: int, companyId: int):

        return (
            self.db.query(CompanyModel)
            .filter(CompanyModel.user_id == user_id, CompanyModel.id == companyId)
            .first()
        )

    def getCompanyByIdForUpdate(self, user_id: int, companyId: int):
        return (
            self.db.query(CompanyModel)
            .filter(CompanyModel.user_id == user_id, CompanyModel.id == companyId)
            .populate_existing()
            .with_for_update()
            .first()
        )

    def getCompanyByStartDate(self, start_date, exclude_id: int | None = None):
        query = self.db.query(CompanyModel).filter(CompanyModel.startDate == start_date)
        if exclude_id is not None:
            query = query.filter(CompanyModel.id != exclude_id)
        return query.first()

    # UPDATE COMPANY (PATCH)
    def getCompanyUpdate(
        self, user_id: int, companyId: int, updtCompany: companyUpdateSchema
    ):

        updateData = (
            self.db.query(CompanyModel)
            .filter(CompanyModel.user_id == user_id, CompanyModel.id == companyId)
            .first()
        )

        if not updateData:
            return None

        update = updtCompany.model_dump(exclude_unset=True)

        for key, value in update.items():
            setattr(updateData, key, value)

        self.db.flush()
        self.db.refresh(updateData)

        return updateData

    # DELETE COMPANY
    def deleteCompany(self, user_id: int, companyId: int):

        deleteData = (
            self.db.query(CompanyModel)
            .filter(CompanyModel.user_id == user_id, CompanyModel.id == companyId)
            .first()
        )

        if not deleteData:
            return None

        self.db.delete(deleteData)
        self.db.flush()

        return deleteData
