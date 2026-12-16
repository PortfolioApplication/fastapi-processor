from sqlalchemy import Boolean, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from portfolio_backend.db.db import Base


class EducationModel(Base):
    __tablename__ = "education"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    userId: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    degree: Mapped[str] = mapped_column(String, nullable=False)
    college: Mapped[str] = mapped_column(String, nullable=False)
    passedout_year: Mapped[str] = mapped_column(String, nullable=False)
    is_pursuing: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    # relationship:
    users = relationship(
        "UserModel",
        back_populates="education",
    )
