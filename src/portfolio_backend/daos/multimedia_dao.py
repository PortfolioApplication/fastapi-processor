from sqlalchemy.orm import Session

from portfolio_backend.persistence.models import (
    AboutModel,
    CertificateModel,
    CompanyModel,
    DocumentModel,
    DomainModels,
    LandingPageModel,
    MultimediaModel,
    ProjectModel,
    SkillModel,
)
from portfolio_backend.persistence.schemas.multimedia_schema import (
    MediaModuleType,
    MediaStatusType,
    multimediaCreateSchema,
)

PORTFOLIO_MEDIA_FIELDS: dict[MediaModuleType, tuple[type, str]] = {
    "landingpage": (LandingPageModel, "profile"),
    "about": (AboutModel, "abtimage"),
    "company": (CompanyModel, "company_logo"),
    "project": (ProjectModel, "coverimg"),
    "domain": (DomainModels, "coverimg"),
    "technical": (SkillModel, "coverimg"),
    "certificate": (CertificateModel, "certificate_url"),
    "document": (DocumentModel, "document"),
}


class MultimediaDAO:
    def __init__(self, db: Session):
        self.db = db

    def create_multimedia(
        self,
        media_data: multimediaCreateSchema,
    ) -> MultimediaModel:

        multimedia = MultimediaModel(**media_data.model_dump())

        self.db.add(multimedia)
        self.db.flush()
        self.db.refresh(multimedia)

        return multimedia

    def fetch_multimedia_by_id(
        self,
        media_id: int,
    ) -> MultimediaModel | None:

        return (
            self.db.query(MultimediaModel)
            .filter(MultimediaModel.id == media_id)
            .first()
        )

    def fetch_multimedia_by_id_for_update(
        self,
        media_id: int,
    ) -> MultimediaModel | None:
        return (
            self.db.query(MultimediaModel)
            .filter(MultimediaModel.id == media_id)
            .populate_existing()
            .with_for_update()
            .first()
        )

    def fetch_multimedia_by_user_id(
        self,
        user_id: int,
    ) -> list[MultimediaModel]:

        return (
            self.db.query(MultimediaModel)
            .filter(MultimediaModel.userId == user_id)
            .all()
        )

    def is_multimedia_referenced(self, media_id: int) -> bool:
        return bool(self.fetch_multimedia_references(media_id))

    def fetch_multimedia_references(
        self,
        media_id: int,
    ) -> list[tuple[MediaModuleType, int]]:
        references = []
        for module, (model, media_field) in PORTFOLIO_MEDIA_FIELDS.items():
            record_id = (
                self.db.query(model.id)
                .filter(getattr(model, media_field) == media_id)
                .scalar()
            )
            if record_id is not None:
                references.append((module, record_id))
        return references

    def update_multimedia_status(
        self,
        media_id: int,
        status: MediaStatusType,
    ) -> MultimediaModel | None:

        multimedia = self.fetch_multimedia_by_id(media_id)

        if multimedia is None:
            return None

        multimedia.status = status

        self.db.flush()
        self.db.refresh(multimedia)

        return multimedia

    def delete_multimedia(
        self,
        media_id: int,
    ) -> bool:

        multimedia = self.fetch_multimedia_by_id(media_id)

        if multimedia is None:
            return False

        self.db.delete(multimedia)
        self.db.flush()

        return True
