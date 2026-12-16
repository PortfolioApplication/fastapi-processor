from datetime import date

from sqlalchemy import Date, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from portfolio_backend.db.db import Base


class CertificateModel(Base):
    __tablename__ = "certificates"
    __table_args__ = (UniqueConstraint("user_id", "name", name="eq_user_certificate"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=False
    )
    name: Mapped[str] = mapped_column(String, nullable=False)
    issuer: Mapped[str] = mapped_column(String, nullable=False)
    issue_date: Mapped[date] = mapped_column(Date, nullable=False)
    expire_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    certificate_url: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("multimedia.id", ondelete="RESTRICT"),
        unique=True,
        nullable=True,
    )
    # relation:
    users = relationship("UserModel", back_populates="certificate")
    certificate_url_media = relationship(
        "MultimediaModel",
        foreign_keys=[certificate_url],
    )
