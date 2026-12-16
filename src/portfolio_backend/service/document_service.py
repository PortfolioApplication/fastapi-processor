import logging

from fastapi import UploadFile

from portfolio_backend.core.exceptions import (
    ResourceAlreadyExistsException,
    ResourceNotFoundException,
    ValidationException,
)
from portfolio_backend.daos.document_dao import DocumentDAO
from portfolio_backend.persistence.schemas import (
    documentCreateSchema,
    documentUpdateSchema,
)
from portfolio_backend.service._helpers import reject_null_values
from portfolio_backend.service.multimedia_service import MultimediaService

logger = logging.getLogger(__name__)


class DocumentService:
    def __init__(
        self,
        dao: DocumentDAO,
        multimedia_service: MultimediaService,
    ):
        self.dao = dao
        self.multimedia_service = multimedia_service

    def _get_response(self, document):
        data = {
            "id": document.id,
            "userId": document.userId,
            "title": document.title,
            "custom_title": document.custom_title,
            "document": document.document,
            "visibility": document.visibility,
            "document_url": None,
        }
        if document.document is not None:
            try:
                data["document_url"] = str(
                    self.multimedia_service.get_multimedia_url(
                        document.userId,
                        document.document,
                        "document",
                    ).url
                )
            except Exception:
                logger.exception(
                    "Failed to generate document URL: %s",
                    document.document,
                )
        return data

    def create_document(
        self,
        user_id: int,
        payload: documentCreateSchema,
        file: UploadFile | None = None,
    ):
        multimedia = None
        try:
            if file is not None:
                multimedia = self.multimedia_service.upload_multimedia(
                    user_id,
                    "document",
                    file,
                )
            document = self.dao.createDocument(user_id, payload)
            if document is None:
                raise ResourceAlreadyExistsException("Document title already exists")
            if multimedia is not None:
                multimedia = self.multimedia_service.mark_ready_for_attachment(
                    user_id,
                    "document",
                    multimedia.id,
                )
                document.document = multimedia.id
            self.dao.db.commit()
        except Exception:
            self.dao.db.rollback()
            if multimedia is not None:
                try:
                    self.multimedia_service._recover_abandoned_attachment(
                        user_id,
                        "document",
                        multimedia.id,
                    )
                except Exception:
                    logger.exception("Failed to recover abandoned document multimedia")
            raise
        return self._get_response(document)

    def get_documents(self, user_id: int):
        return [self._get_response(item) for item in self.dao.getAllDocuments(user_id)]

    def get_document(self, user_id: int, document_id: int):
        document = self.dao.getDocumentById(user_id, document_id)
        if document is None:
            raise ResourceNotFoundException("Document not found")
        return self._get_response(document)

    def update_document(
        self,
        user_id: int,
        document_id: int,
        payload: documentUpdateSchema,
        file: UploadFile | None = None,
        remove_file: bool = False,
    ):
        if file is not None and remove_file:
            raise ValidationException("Upload a file or remove the existing file")
        reject_null_values(payload, ("title", "visibility"))
        new_media = None
        old_media_id = None
        try:
            if file is not None:
                new_media = self.multimedia_service.upload_multimedia(
                    user_id,
                    "document",
                    file,
                )
            document = self.dao.getDocumentByIdForUpdate(user_id, document_id)
            if document is None:
                raise ResourceNotFoundException("Document not found")
            old_media_id = document.document
            if new_media is not None:
                new_media = self.multimedia_service.mark_ready_for_attachment(
                    user_id,
                    "document",
                    new_media.id,
                )
                if old_media_id is not None:
                    self.multimedia_service.mark_deleting_for_attachment(
                        user_id,
                        "document",
                        old_media_id,
                    )
                document.document = new_media.id
            elif remove_file:
                if old_media_id is not None:
                    self.multimedia_service.mark_deleting_for_attachment(
                        user_id,
                        "document",
                        old_media_id,
                    )
                document.document = None
            document = self.dao.updateDocument(user_id, document_id, payload)
            if document is None:
                raise ResourceNotFoundException("Document not found")
            self.dao.db.commit()
        except Exception:
            self.dao.db.rollback()
            if new_media is not None:
                try:
                    self.multimedia_service._recover_abandoned_attachment(
                        user_id,
                        "document",
                        new_media.id,
                    )
                except Exception:
                    logger.exception("Failed to recover abandoned document multimedia")
            raise
        if old_media_id is not None and (file is not None or remove_file):
            try:
                self.multimedia_service.cleanup_unreferenced_multimedia(
                    user_id,
                    old_media_id,
                )
            except Exception:
                logger.exception(
                    "Old document multimedia cleanup failed: %s",
                    old_media_id,
                )
        return self._get_response(document)

    def delete_document(self, user_id: int, document_id: int):
        try:
            document = self.dao.getDocumentByIdForUpdate(user_id, document_id)
            if document is None:
                raise ResourceNotFoundException("Document not found")
            old_media_id = document.document
            if old_media_id is not None:
                self.multimedia_service.mark_deleting_for_attachment(
                    user_id,
                    "document",
                    old_media_id,
                )
            document = self.dao.deleteDocument(user_id, document_id)
            self.dao.db.commit()
        except Exception:
            self.dao.db.rollback()
            raise
        if old_media_id is not None:
            try:
                self.multimedia_service.cleanup_unreferenced_multimedia(
                    user_id,
                    old_media_id,
                )
            except Exception:
                logger.exception(
                    "Old document multimedia cleanup failed: %s",
                    old_media_id,
                )
        return document
