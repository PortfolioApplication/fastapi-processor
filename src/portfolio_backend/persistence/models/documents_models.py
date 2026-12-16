from sqlalchemy import Boolean, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from portfolio_backend.db.db import Base


class DocumentModel(Base):
    __tablename__ = "documents"

    __table_args__ = (UniqueConstraint("userId", "title", name="eq_user_titledoc"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    userId: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)

    title: Mapped[str] = mapped_column(String(50), nullable=False)

    custom_title: Mapped[str | None] = mapped_column(String(150), nullable=True)

    document: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("multimedia.id", ondelete="RESTRICT"),
        unique=True,
        nullable=True,
    )

    visibility: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    users = relationship("UserModel", back_populates="documents")
    document_media = relationship(
        "MultimediaModel",
        foreign_keys=[document],
    )
