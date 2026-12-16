from sqlalchemy.orm import Session

from portfolio_backend.persistence.models import EducationModel
from portfolio_backend.persistence.schemas import (
    educationCreateSchema,
    educationUpdateSchema,
)


class EducationDAO:
    def __init__(self, db: Session):
        self.db = db

    # CREATE EDUCATION
    def createEducation(self, userId: int, createEducation: educationCreateSchema):

        createData = EducationModel(
            userId=userId,
            degree=createEducation.degree,
            college=createEducation.college,
            passedout_year=createEducation.passedout_year,
            is_pursuing=createEducation.is_pursuing,
        )

        self.db.add(createData)
        self.db.commit()
        self.db.refresh(createData)

        return createData

    # GET ALL EDUCATION
    def getAllEducation(self, userId: int):

        getAllData = (
            self.db.query(EducationModel).filter(EducationModel.userId == userId).all()
        )

        return getAllData

    # GET EDUCATION BY ID
    def getEducationById(self, userId: int, id: int):

        getById = (
            self.db.query(EducationModel)
            .filter(EducationModel.userId == userId, EducationModel.id == id)
            .first()
        )

        return getById

    # UPDATE EDUCATION (PATCH)
    def updateEducation(
        self, userId: int, id: int, updateEducation: educationUpdateSchema
    ):

        updateData = (
            self.db.query(EducationModel)
            .filter(EducationModel.userId == userId, EducationModel.id == id)
            .first()
        )

        if not updateData:
            return None

        update_education = updateEducation.model_dump(exclude_unset=True)

        for key, value in update_education.items():
            setattr(updateData, key, value)

        self.db.commit()
        self.db.refresh(updateData)

        return updateData

    # DELETE EDUCATION
    def deleteEducation(self, userId: int, id: int):

        deleteData = (
            self.db.query(EducationModel)
            .filter(EducationModel.userId == userId, EducationModel.id == id)
            .first()
        )

        if not deleteData:
            return None

        self.db.delete(deleteData)
        self.db.commit()

        return deleteData
