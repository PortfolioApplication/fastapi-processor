from sqlalchemy import ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from portfolio_backend.db.db import Base


class ProjectTechStackModel(Base):
    __tablename__ = "projecttechstack"

    __table_args__ = (
        UniqueConstraint("projectId", "techStack", name="uq_project_techstack"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    projectId: Mapped[int] = mapped_column(
        Integer, ForeignKey("project.id", ondelete="CASCADE"), nullable=False
    )

    techStack: Mapped[str] = mapped_column(String(100), nullable=False)

    projects = relationship("ProjectModel", back_populates="projectTechStack")
