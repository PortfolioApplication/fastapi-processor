from sqlalchemy.orm import Session

from portfolio_backend.persistence.models import DomainModels
from portfolio_backend.persistence.schemas import (
    domainCreateSchema,
    domainUpdateSchema,
)


class DomainDAO:
    def __init__(self, db: Session):
        self.db = db

    def CreateDomain(self, userId: int, crtDomain: domainCreateSchema):
        createData = DomainModels(
            userId=userId,
            domain=crtDomain.domain,
        )

        self.db.add(createData)
        self.db.flush()
        self.db.refresh(createData)
        return createData

    def getAllDomain(self, userId: int):
        getAllData = (
            self.db.query(DomainModels).filter(DomainModels.userId == userId).all()
        )
        return getAllData

    def getDomainById(self, userId: int, id: int):
        return (
            self.db.query(DomainModels)
            .filter(DomainModels.userId == userId, DomainModels.id == id)
            .first()
        )

    def getDomainByIdForUpdate(self, userId: int, id: int):
        return (
            self.db.query(DomainModels)
            .filter(DomainModels.userId == userId, DomainModels.id == id)
            .populate_existing()
            .with_for_update()
            .first()
        )

    def updateDomainById(self, userId: int, id: int, updateDomain: domainUpdateSchema):
        update = (
            self.db.query(DomainModels)
            .filter(DomainModels.userId == userId, DomainModels.id == id)
            .first()
        )
        if not update:
            return None
        update_domain = updateDomain.model_dump(exclude_unset=True)

        for key, value in update_domain.items():
            setattr(update, key, value)

        self.db.flush()
        self.db.refresh(update)
        return update

    def deleteDomainById(self, userId: int, domainId: int):
        deleteData = (
            self.db.query(DomainModels)
            .filter(DomainModels.userId == userId, DomainModels.id == domainId)
            .first()
        )
        if not deleteData:
            return None

        self.db.delete(deleteData)
        self.db.flush()

        return deleteData
