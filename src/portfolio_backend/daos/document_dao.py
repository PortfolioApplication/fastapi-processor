from sqlalchemy.orm import Session

from portfolio_backend.persistence.models import DocumentModel
from portfolio_backend.persistence.schemas import (
    documentCreateSchema,
    documentUpdateSchema,
)


class DocumentDAO:
    def __init__(self, db: Session):
        self.db = db

    # CREATE DOCUMENT
    def createDocument(self, userId: int, createDoc: documentCreateSchema):

        # Check duplicate title for this user
        existingDoc = (
            self.db.query(DocumentModel)
            .filter(
                DocumentModel.userId == userId, DocumentModel.title == createDoc.title
            )
            .first()
        )

        if existingDoc:
            return None

        createData = DocumentModel(
            userId=userId,
            title=createDoc.title,
            custom_title=createDoc.custom_title,
            visibility=createDoc.visibility,
        )

        self.db.add(createData)
        self.db.flush()
        self.db.refresh(createData)

        return createData

    # GET ALL DOCUMENTS
    def getAllDocuments(self, userId: int):

        return self.db.query(DocumentModel).filter(DocumentModel.userId == userId).all()

    # GET DOCUMENT BY ID
    def getDocumentById(self, userId: int, id: int):

        return (
            self.db.query(DocumentModel)
            .filter(DocumentModel.userId == userId, DocumentModel.id == id)
            .first()
        )

    def getDocumentByIdForUpdate(self, userId: int, id: int):
        return (
            self.db.query(DocumentModel)
            .filter(DocumentModel.userId == userId, DocumentModel.id == id)
            .populate_existing()
            .with_for_update()
            .first()
        )

    # UPDATE DOCUMENT (PATCH)
    def updateDocument(self, userId: int, id: int, updateDoc: documentUpdateSchema):

        updateData = (
            self.db.query(DocumentModel)
            .filter(DocumentModel.userId == userId, DocumentModel.id == id)
            .first()
        )

        if not updateData:
            return None

        update_doc = updateDoc.model_dump(exclude_unset=True)

        # Convert HttpUrl to string
        # Handle custom title
        if update_doc.get("title") and update_doc["title"] != "Other":
            update_doc["custom_title"] = None

        for key, value in update_doc.items():
            setattr(updateData, key, value)

        self.db.flush()
        self.db.refresh(updateData)

        return updateData

    # DELETE DOCUMENT
    def deleteDocument(self, userId: int, id: int):

        deleteData = (
            self.db.query(DocumentModel)
            .filter(DocumentModel.userId == userId, DocumentModel.id == id)
            .first()
        )

        if not deleteData:
            return None

        self.db.delete(deleteData)
        self.db.flush()

        return deleteData
