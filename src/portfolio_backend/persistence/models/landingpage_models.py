from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from portfolio_backend.db.db import Base


# create class for Table:
class LandingPageModel(Base):
    __tablename__ = "landingpage"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    userId: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), unique=True, nullable=False
    )
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    designation: Mapped[str] = mapped_column(String(80), nullable=False)
    preview: Mapped[str | None] = mapped_column(String(100), nullable=True)
    profile: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("multimedia.id", ondelete="RESTRICT"),
        unique=True,
        nullable=True,
    )
    # Relationship
    users = relationship("UserModel", back_populates="landingpage")
    profile_media = relationship(
        "MultimediaModel",
        foreign_keys=[profile],
    )
