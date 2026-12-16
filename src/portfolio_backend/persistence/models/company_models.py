from datetime import date

from sqlalchemy import Boolean, Date, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from portfolio_backend.db.db import Base


class CompanyModel(Base):
    __tablename__ = "company"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=False
    )
    company_name: Mapped[str] = mapped_column(String, nullable=False)
    company_logo: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("multimedia.id", ondelete="RESTRICT"),
        unique=True,
        nullable=True,
    )
    role: Mapped[str] = mapped_column(String, nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False)
    startDate: Mapped[date] = mapped_column(Date, unique=True, nullable=False)
    endDate: Mapped[date | None] = mapped_column(Date, nullable=True)
    # Relation:
    users = relationship("UserModel", back_populates="company")
    # Relation
    companydesc = relationship(
        "CompanySrtDescModel",
        uselist=True,
        back_populates="company",
        cascade="all,delete-orphan",
    )
    companyproject = relationship(
        "CompanyProjectModel",
        uselist=True,
        back_populates="company",
        cascade="all,delete-orphan",
    )
    company_logo_media = relationship(
        "MultimediaModel",
        foreign_keys=[company_logo],
    )
