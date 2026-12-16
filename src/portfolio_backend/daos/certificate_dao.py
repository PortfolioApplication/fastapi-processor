from sqlalchemy.orm import Session

from portfolio_backend.persistence.models import CertificateModel
from portfolio_backend.persistence.schemas import (
    certificateCreateSchema,
    certificateUpdateSchema,
)


class CertificateDAO:
    def __init__(self, db: Session):
        self.db = db

    # CREATE CERTIFICATE
    def createCertificate(
        self, user_id: int, createCertificate: certificateCreateSchema
    ):

        # Check existing certificate
        existing = (
            self.db.query(CertificateModel)
            .filter(
                CertificateModel.user_id == user_id,
                CertificateModel.name == createCertificate.name,
            )
            .first()
        )

        if existing:
            return None

        createData = CertificateModel(
            user_id=user_id,
            name=createCertificate.name,
            issuer=createCertificate.issuer,
            issue_date=createCertificate.issue_date,
            expire_date=createCertificate.expire_date,
        )

        self.db.add(createData)
        self.db.flush()
        self.db.refresh(createData)

        return createData

    # GET ALL CERTIFICATES
    def getAllCertificates(self, user_id: int):

        getAllData = (
            self.db.query(CertificateModel)
            .filter(CertificateModel.user_id == user_id)
            .all()
        )

        return getAllData

    # GET CERTIFICATE BY ID
    def getCertificateById(self, user_id: int, id: int):
        return (
            self.db.query(CertificateModel)
            .filter(CertificateModel.user_id == user_id, CertificateModel.id == id)
            .first()
        )

    def getCertificateByIdForUpdate(self, user_id: int, id: int):
        return (
            self.db.query(CertificateModel)
            .filter(CertificateModel.user_id == user_id, CertificateModel.id == id)
            .populate_existing()
            .with_for_update()
            .first()
        )

    # UPDATE CERTIFICATE (PATCH)
    def updateCertificate(
        self, user_id: int, id: int, updateCertificate: certificateUpdateSchema
    ):

        updateData = (
            self.db.query(CertificateModel)
            .filter(CertificateModel.user_id == user_id, CertificateModel.id == id)
            .first()
        )

        if not updateData:
            return None

        update_certificate = updateCertificate.model_dump(exclude_unset=True)

        for key, value in update_certificate.items():
            setattr(updateData, key, value)

        self.db.flush()
        self.db.refresh(updateData)

        return updateData

    # DELETE CERTIFICATE
    def deleteCertificate(self, user_id: int, id: int):

        deleteData = (
            self.db.query(CertificateModel)
            .filter(CertificateModel.user_id == user_id, CertificateModel.id == id)
            .first()
        )

        if not deleteData:
            return None

        self.db.delete(deleteData)
        self.db.flush()

        return deleteData
