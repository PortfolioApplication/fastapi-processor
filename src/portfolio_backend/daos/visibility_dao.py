from sqlalchemy.orm import Session

from portfolio_backend.persistence.models import VisibilityModel
from portfolio_backend.persistence.schemas import (
    visibilityCreateSchema,
    visibilityUpdateSchema,
)


class VisibilityDAO:
    def __init__(self, db: Session):
        self.db = db

    # CREATE VISIBILITY SETTINGS
    def createVisibility(self, userId: int, createVisibility: visibilityCreateSchema):

        # Check existing visibility settings
        existing = (
            self.db.query(VisibilityModel)
            .filter(VisibilityModel.userId == userId)
            .first()
        )

        if existing:
            return None

        createData = VisibilityModel(userId=userId, **createVisibility.model_dump())

        self.db.add(createData)
        self.db.commit()
        self.db.refresh(createData)

        return createData

    # GET VISIBILITY SETTINGS
    def getVisibility(self, userId: int):

        return (
            self.db.query(VisibilityModel)
            .filter(VisibilityModel.userId == userId)
            .first()
        )

    # UPDATE VISIBILITY SETTINGS (PATCH)
    def updateVisibility(self, userId: int, updateVisibility: visibilityUpdateSchema):

        updateData = (
            self.db.query(VisibilityModel)
            .filter(VisibilityModel.userId == userId)
            .first()
        )

        if not updateData:
            return None

        update_visibility = updateVisibility.model_dump(exclude_unset=True)

        for key, value in update_visibility.items():
            setattr(updateData, key, value)

        self.db.commit()
        self.db.refresh(updateData)

        return updateData

    # DELETE VISIBILITY SETTINGS
    def deleteVisibility(self, userId: int):

        deleteData = (
            self.db.query(VisibilityModel)
            .filter(VisibilityModel.userId == userId)
            .first()
        )

        if not deleteData:
            return None

        self.db.delete(deleteData)
        self.db.commit()

        return deleteData
