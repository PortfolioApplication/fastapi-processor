import logging

from fastapi import UploadFile

from portfolio_backend.core.exceptions import (
    ResourceAlreadyExistsException,
    ResourceNotFoundException,
    ValidationException,
)
from portfolio_backend.daos.certificate_dao import CertificateDAO
from portfolio_backend.persistence.schemas import (
    certificateCreateSchema,
    certificateUpdateSchema,
)
from portfolio_backend.service._helpers import reject_null_values
from portfolio_backend.service.multimedia_service import MultimediaService

logger = logging.getLogger(__name__)


class CertificateService:
    def __init__(
        self,
        dao: CertificateDAO,
        multimedia_service: MultimediaService,
    ):
        self.dao = dao
        self.multimedia_service = multimedia_service

    def _get_response(self, certificate):
        data = {
            "id": certificate.id,
            "user_id": certificate.user_id,
            "name": certificate.name,
            "issuer": certificate.issuer,
            "issue_date": certificate.issue_date,
            "expire_date": certificate.expire_date,
            "certificate_url": certificate.certificate_url,
            "certificate_access_url": None,
        }
        if certificate.certificate_url is not None:
            try:
                data["certificate_access_url"] = str(
                    self.multimedia_service.get_multimedia_url(
                        certificate.user_id,
                        certificate.certificate_url,
                        "certificate",
                    ).url
                )
            except Exception:
                logger.exception(
                    "Failed to generate certificate URL: %s",
                    certificate.certificate_url,
                )
        return data

    def create_certificate(
        self,
        user_id: int,
        payload: certificateCreateSchema,
        file: UploadFile | None = None,
    ):
        multimedia = None
        try:
            if file is not None:
                multimedia = self.multimedia_service.upload_multimedia(
                    user_id,
                    "certificate",
                    file,
                )
            certificate = self.dao.createCertificate(user_id, payload)
            if certificate is None:
                raise ResourceAlreadyExistsException("Certificate already exists")
            if multimedia is not None:
                multimedia = self.multimedia_service.mark_ready_for_attachment(
                    user_id,
                    "certificate",
                    multimedia.id,
                )
                certificate.certificate_url = multimedia.id
            self.dao.db.commit()
        except Exception:
            self.dao.db.rollback()
            if multimedia is not None:
                try:
                    self.multimedia_service._recover_abandoned_attachment(
                        user_id,
                        "certificate",
                        multimedia.id,
                    )
                except Exception:
                    logger.exception(
                        "Failed to recover abandoned certificate multimedia"
                    )
            raise
        return self._get_response(certificate)

    def get_certificates(self, user_id: int):
        return [
            self._get_response(item) for item in self.dao.getAllCertificates(user_id)
        ]

    def get_certificate(self, user_id: int, certificate_id: int):
        certificate = self.dao.getCertificateById(user_id, certificate_id)
        if certificate is None:
            raise ResourceNotFoundException("Certificate not found")
        return self._get_response(certificate)

    def update_certificate(
        self,
        user_id: int,
        certificate_id: int,
        payload: certificateUpdateSchema,
        file: UploadFile | None = None,
        remove_file: bool = False,
    ):
        if file is not None and remove_file:
            raise ValidationException("Upload a file or remove the existing file")
        reject_null_values(payload, ("name", "issuer", "issue_date"))
        new_media = None
        old_media_id = None
        try:
            if file is not None:
                new_media = self.multimedia_service.upload_multimedia(
                    user_id,
                    "certificate",
                    file,
                )
            certificate = self.dao.getCertificateByIdForUpdate(
                user_id,
                certificate_id,
            )
            if certificate is None:
                raise ResourceNotFoundException("Certificate not found")
            old_media_id = certificate.certificate_url
            if new_media is not None:
                new_media = self.multimedia_service.mark_ready_for_attachment(
                    user_id,
                    "certificate",
                    new_media.id,
                )
                if old_media_id is not None:
                    self.multimedia_service.mark_deleting_for_attachment(
                        user_id,
                        "certificate",
                        old_media_id,
                    )
                certificate.certificate_url = new_media.id
            elif remove_file:
                if old_media_id is not None:
                    self.multimedia_service.mark_deleting_for_attachment(
                        user_id,
                        "certificate",
                        old_media_id,
                    )
                certificate.certificate_url = None
            certificate = self.dao.updateCertificate(
                user_id,
                certificate_id,
                payload,
            )
            if certificate is None:
                raise ResourceNotFoundException("Certificate not found")
            self.dao.db.commit()
        except Exception:
            self.dao.db.rollback()
            if new_media is not None:
                try:
                    self.multimedia_service._recover_abandoned_attachment(
                        user_id,
                        "certificate",
                        new_media.id,
                    )
                except Exception:
                    logger.exception(
                        "Failed to recover abandoned certificate multimedia"
                    )
            raise
        if old_media_id is not None and (file is not None or remove_file):
            try:
                self.multimedia_service.cleanup_unreferenced_multimedia(
                    user_id,
                    old_media_id,
                )
            except Exception:
                logger.exception(
                    "Old certificate multimedia cleanup failed: %s",
                    old_media_id,
                )
        return self._get_response(certificate)

    def delete_certificate(self, user_id: int, certificate_id: int):
        try:
            certificate = self.dao.getCertificateByIdForUpdate(
                user_id,
                certificate_id,
            )
            if certificate is None:
                raise ResourceNotFoundException("Certificate not found")
            old_media_id = certificate.certificate_url
            if old_media_id is not None:
                self.multimedia_service.mark_deleting_for_attachment(
                    user_id,
                    "certificate",
                    old_media_id,
                )
            certificate = self.dao.deleteCertificate(user_id, certificate_id)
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
                    "Old certificate multimedia cleanup failed: %s",
                    old_media_id,
                )
        return certificate
