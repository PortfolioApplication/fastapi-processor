from sqlalchemy import ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from portfolio_backend.db.db import Base


class SkillModel(Base):
    __tablename__ = "skills"
    __table_args__ = (
        UniqueConstraint("domain_id", "techskill", name="uq_domain_skill"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    domain_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("domain.id"), nullable=False
    )
    techskill: Mapped[str] = mapped_column(String, nullable=False)
    coverimg: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("multimedia.id", ondelete="RESTRICT"),
        unique=True,
        nullable=True,
    )
    # relations:
    domain = relationship("DomainModels", back_populates="skills")
    coverimg_media = relationship(
        "MultimediaModel",
        foreign_keys=[coverimg],
    )
