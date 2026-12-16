from sqlalchemy.orm import Session

from portfolio_backend.persistence.models import LandingPageModel
from portfolio_backend.persistence.schemas import (
    landingPageCreateSchema,
    landingPageUpdateSchema,
)


class LandingpageDAO:
    def __init__(self, db: Session):
        self.db = db

    # create LandingPage

    def createLandingpage(
        self, user_id: int, create_landingpage: landingPageCreateSchema
    ):

        existing_page = (
            self.db.query(LandingPageModel)
            .filter(LandingPageModel.userId == user_id)
            .first()
        )

        if existing_page:
            return None

        createpage = LandingPageModel(
            userId=user_id,
            name=create_landingpage.name,
            designation=create_landingpage.designation,
            preview=create_landingpage.preview,
            profile=None,
        )

        self.db.add(createpage)
        self.db.flush()
        self.db.refresh(createpage)
        return createpage

    def getLandingpage(self, user_id: int):
        return (
            self.db.query(LandingPageModel)
            .filter(LandingPageModel.userId == user_id)
            .first()
        )

    def getLandingpageForUpdate(self, user_id: int):
        return (
            self.db.query(LandingPageModel)
            .filter(LandingPageModel.userId == user_id)
            .populate_existing()
            .with_for_update()
            .first()
        )

    def updateLandingPage(self, user_id: int, updatePage: landingPageUpdateSchema):
        update = (
            self.db.query(LandingPageModel)
            .filter(LandingPageModel.userId == user_id)
            .first()
        )
        if not update:
            return None

        updateData = updatePage.model_dump(exclude_unset=True)
        for key, value in updateData.items():
            setattr(update, key, value)

        self.db.flush()
        self.db.refresh(update)
        return update
