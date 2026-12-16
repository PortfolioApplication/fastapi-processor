from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from portfolio_backend.db.db import Base


class CompanyProjectModel(Base):
    __tablename__ = "companyproject"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    company_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("company.id"), nullable=False
    )
    projectName: Mapped[str] = mapped_column(String, nullable=False)
    # relation
    company = relationship("CompanyModel", back_populates="companyproject")
    companyprojectdetail = relationship(
        "CompanyProjectDetailModel",
        uselist=True,
        back_populates="companyproject",
        cascade="all, delete-orphan",
    )
