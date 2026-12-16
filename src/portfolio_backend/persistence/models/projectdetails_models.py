from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from portfolio_backend.db.db import Base


class ProjectDetailsModels(Base):
    __tablename__ = "projectdetails"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    projectId: Mapped[int] = mapped_column(
        Integer, ForeignKey("project.id", ondelete="CASCADE"), nullable=False
    )
    Title: Mapped[str] = mapped_column(String(50), nullable=False)
    detailsdescription: Mapped[str] = mapped_column(String(5000), nullable=False)
    # relationship:
    projects = relationship("ProjectModel", back_populates="projectdetail")
