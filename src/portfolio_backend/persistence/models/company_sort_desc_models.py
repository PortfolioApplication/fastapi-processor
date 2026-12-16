from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from portfolio_backend.db.db import Base


class CompanySrtDescModel(Base):
    __tablename__ = "companysortdescription"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    company_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("company.id"), nullable=False
    )
    sortDesc: Mapped[str] = mapped_column(String, nullable=False)
    # relation
    company = relationship("CompanyModel", back_populates="companydesc")
