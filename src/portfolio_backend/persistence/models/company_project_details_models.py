from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from portfolio_backend.db.db import Base


class CompanyProjectDetailModel(Base):
    __tablename__ = "companyprojectdetails"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    companyprojectId: Mapped[int] = mapped_column(
        Integer, ForeignKey("companyproject.id"), nullable=False
    )
    sortDescription: Mapped[str] = mapped_column(String, nullable=False)
    # relation
    companyproject = relationship(
        "CompanyProjectModel", back_populates="companyprojectdetail"
    )
