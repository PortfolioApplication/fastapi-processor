from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from portfolio_backend.db.db import Base


class ContactModel(Base):
    __tablename__ = "contacts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    userId: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=False, unique=True
    )

    email: Mapped[str] = mapped_column(String(255), nullable=False)

    linkedIn: Mapped[str | None] = mapped_column(String(500), nullable=True)

    github: Mapped[str | None] = mapped_column(String(500), nullable=True)

    phone: Mapped[str] = mapped_column(String(10), nullable=False)

    users = relationship("UserModel", back_populates="contact")
