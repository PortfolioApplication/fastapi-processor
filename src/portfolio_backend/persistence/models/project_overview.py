from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from portfolio_backend.db.db import Base


class ProjectOverviewModel(Base):
    __tablename__ = "projectoverview"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    projectId: Mapped[int] = mapped_column(
        Integer, ForeignKey("project.id", ondelete="CASCADE"), nullable=False
    )

    desc: Mapped[str] = mapped_column(String(1000), nullable=False)

    projects = relationship("ProjectModel", back_populates="projectOverview")
