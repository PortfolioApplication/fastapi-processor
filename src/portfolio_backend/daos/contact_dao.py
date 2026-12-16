from sqlalchemy.orm import Session

from portfolio_backend.persistence.models import ContactModel
from portfolio_backend.persistence.schemas import (
    contactCreateSchema,
    contactUpdateSchema,
)


class ContactDAO:
    def __init__(self, db: Session):
        self.db = db

    # CREATE CONTACT
    def createContact(self, userId: int, createContact: contactCreateSchema):

        # Check existing contact
        existing = (
            self.db.query(ContactModel).filter(ContactModel.userId == userId).first()
        )

        if existing:
            return None

        createData = ContactModel(
            userId=userId,
            email=createContact.email,
            linkedIn=str(createContact.linkedIn) if createContact.linkedIn else None,
            github=str(createContact.github) if createContact.github else None,
            phone=createContact.phone,
        )

        self.db.add(createData)
        self.db.commit()
        self.db.refresh(createData)

        return createData

    # GET CONTACT
    def getContact(self, userId: int):

        getData = (
            self.db.query(ContactModel).filter(ContactModel.userId == userId).first()
        )

        return getData

    # UPDATE CONTACT (PATCH)
    def updateContact(self, userId: int, updateContact: contactUpdateSchema):

        updateData = (
            self.db.query(ContactModel).filter(ContactModel.userId == userId).first()
        )

        if not updateData:
            return None

        update_contact = updateContact.model_dump(exclude_unset=True)

        for key, value in update_contact.items():
            if key in ["linkedIn", "github"] and value is not None:
                value = str(value)

            setattr(updateData, key, value)

        self.db.commit()
        self.db.refresh(updateData)

        return updateData

    # DELETE CONTACT
    def deleteContact(self, userId: int):

        deleteData = (
            self.db.query(ContactModel).filter(ContactModel.userId == userId).first()
        )

        if not deleteData:
            return None

        self.db.delete(deleteData)
        self.db.commit()

        return deleteData
