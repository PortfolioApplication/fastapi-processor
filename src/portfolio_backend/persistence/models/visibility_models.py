from sqlalchemy import Boolean, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from portfolio_backend.db.db import Base


class VisibilityModel(Base):
    __tablename__ = "sectionvisibility"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    userId: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True
    )

    show_landing: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    show_about: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    show_company: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    show_skills: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    show_projects: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    show_education: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    show_documents: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    show_certificates: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False
    )

    show_contact: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    users = relationship("UserModel", back_populates="visibility")
