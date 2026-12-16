from sqlalchemy.orm import Session

from portfolio_backend.persistence.models import SkillModel
from portfolio_backend.persistence.schemas import (
    technicalCreateSchema,
    technicalUpdateSchema,
)


class SkillsDAO:
    def __init__(self, db: Session):
        self.db = db

    def createSkills(self, domain_id: int, crtSkills: technicalCreateSchema):
        createData = SkillModel(
            domain_id=domain_id,
            techskill=crtSkills.techskill,
        )

        self.db.add(createData)
        self.db.flush()
        self.db.refresh(createData)
        return createData

    def updateSkills(self, domain_id: int, id: int, updSkills: technicalUpdateSchema):
        updateData = (
            self.db.query(SkillModel)
            .filter(SkillModel.domain_id == domain_id, SkillModel.id == id)
            .first()
        )
        if not updateData:
            return None
        update_skill = updSkills.model_dump(exclude_unset=True)
        for key, value in update_skill.items():
            setattr(updateData, key, value)
        self.db.flush()
        self.db.refresh(updateData)
        return updateData

    def deleteSkills(self, domain_id: int, id: int):
        deleteData = (
            self.db.query(SkillModel)
            .filter(SkillModel.domain_id == domain_id, SkillModel.id == id)
            .first()
        )
        if not deleteData:
            return None
        self.db.delete(deleteData)
        self.db.flush()
        return deleteData

    def getSKills(self, domain_id: int):
        return self.db.query(SkillModel).filter(SkillModel.domain_id == domain_id).all()

    def getSkillsForUpdate(self, domain_id: int):
        return (
            self.db.query(SkillModel)
            .filter(SkillModel.domain_id == domain_id)
            .order_by(SkillModel.id)
            .populate_existing()
            .with_for_update()
            .all()
        )

    def getSkillById(self, domain_id: int, id: int):
        return (
            self.db.query(SkillModel)
            .filter(SkillModel.domain_id == domain_id, SkillModel.id == id)
            .first()
        )

    def getSkillByIdForUpdate(self, domain_id: int, id: int):
        return (
            self.db.query(SkillModel)
            .filter(SkillModel.domain_id == domain_id, SkillModel.id == id)
            .populate_existing()
            .with_for_update()
            .first()
        )
