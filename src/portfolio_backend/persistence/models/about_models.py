from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from portfolio_backend.db.db import Base


class AboutModel(Base):
    __tablename__ = "about"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    userId: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), unique=True, nullable=False
    )
    profintro: Mapped[str] = mapped_column(String(1000), nullable=False)
    yearofexp: Mapped[int] = mapped_column(Integer, nullable=False)
    devintrest: Mapped[str] = mapped_column(String(255), nullable=False)
    abtimage: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("multimedia.id", ondelete="RESTRICT"),
        unique=True,
        nullable=True,
    )
    users = relationship("UserModel", back_populates="aboutSection")
    abtimage_media = relationship(
        "MultimediaModel",
        foreign_keys=[abtimage],
    )
