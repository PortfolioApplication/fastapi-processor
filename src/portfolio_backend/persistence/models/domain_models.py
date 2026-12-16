from sqlalchemy import ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from portfolio_backend.db.db import Base


class DomainModels(Base):
    __tablename__ = "domain"
    __table_args__ = (UniqueConstraint("userId", "domain", name="uq_user_domain"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    userId: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    domain: Mapped[str] = mapped_column(String, nullable=False)
    coverimg: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("multimedia.id", ondelete="RESTRICT"),
        unique=True,
        nullable=True,
    )
    users = relationship("UserModel", back_populates="domainRelation")
    # relations
    skills = relationship(
        "SkillModel", back_populates="domain", cascade="all,delete-orphan"
    )
    coverimg_media = relationship(
        "MultimediaModel",
        foreign_keys=[coverimg],
    )
