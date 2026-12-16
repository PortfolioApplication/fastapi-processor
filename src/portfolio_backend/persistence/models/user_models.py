from sqlalchemy import Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from portfolio_backend.db.db import Base


class UserModel(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True
    )

    firstName: Mapped[str] = mapped_column(String(100), nullable=False)

    lastName: Mapped[str | None] = mapped_column(String(100), nullable=True)

    profession: Mapped[str] = mapped_column(String(50), nullable=False)

    password: Mapped[str] = mapped_column(String(255), nullable=False)

    emailverified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # relationship:

    landingpage = relationship(
        "LandingPageModel",
        back_populates="users",
        uselist=False,
        cascade="all,delete-orphan",
    )

    aboutSection = relationship(
        "AboutModel", back_populates="users", uselist=False, cascade="all,delete-orphan"
    )

    company = relationship(
        "CompanyModel",
        back_populates="users",
        cascade="all,delete-orphan",
    )
    domainRelation = relationship(
        "DomainModels", back_populates="users", cascade="all,delete-orphan"
    )

    education = relationship(
        "EducationModel", back_populates="users", cascade="all,delete-orphan"
    )

    certificate = relationship(
        "CertificateModel", back_populates="users", cascade="all,delete-orphan"
    )

    contact = relationship(
        "ContactModel",
        back_populates="users",
        cascade="all,delete-orphan",
        uselist=False,
    )

    documents = relationship(
        "DocumentModel", back_populates="users", cascade="all, delete-orphan"
    )
    projects = relationship(
        "ProjectModel", back_populates="users", cascade="all,delete-orphan"
    )
    visibility = relationship(
        "VisibilityModel",
        back_populates="users",
        uselist=False,
        cascade="all,delete-orphan",
    )

    multimedia = relationship(
        "MultimediaModel",
        back_populates="users",
        cascade="all, delete-orphan",
    )
