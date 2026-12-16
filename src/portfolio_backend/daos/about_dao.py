from sqlalchemy.orm import Session

from portfolio_backend.persistence.models import AboutModel
from portfolio_backend.persistence.schemas import aboutCreateSchema, aboutUpdateSchema


class AboutDao:
    def __init__(self, db: Session):
        self.db = db

    # create About:
    def createAbout(self, userId: int, create_abt: aboutCreateSchema):
        # check exsisting:
        exsisting = (
            self.db.query(AboutModel).filter(AboutModel.userId == userId).first()
        )

        if exsisting:
            return None

        createData = AboutModel(
            userId=userId,
            profintro=create_abt.profintro,
            yearofexp=create_abt.yearofexp,
            devintrest=create_abt.devintrest,
        )

        self.db.add(createData)
        self.db.flush()
        self.db.refresh(createData)

        return createData

    # get Data

    def GetAbout(self, userId: int):
        return self.db.query(AboutModel).filter(AboutModel.userId == userId).first()

    def GetAboutForUpdate(self, userId: int):
        return (
            self.db.query(AboutModel)
            .filter(AboutModel.userId == userId)
            .populate_existing()
            .with_for_update()
            .first()
        )

    # update about data:

    def updateAboutData(self, userId: int, updateAbt: aboutUpdateSchema):
        update = self.db.query(AboutModel).filter(AboutModel.userId == userId).first()
        if not update:
            return None
        update_data = updateAbt.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(update, key, value)
        self.db.flush()
        self.db.refresh(update)
        return update

    def deleteAbout(self, userId: int):
        delete_data = (
            self.db.query(AboutModel).filter(AboutModel.userId == userId).first()
        )
        if delete_data is None:
            return None

        self.db.delete(delete_data)
        self.db.flush()
        return delete_data
