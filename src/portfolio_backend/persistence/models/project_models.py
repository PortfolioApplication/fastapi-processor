from datetime import date

from sqlalchemy import Boolean, Date, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from portfolio_backend.db.db import Base


class ProjectModel(Base):
    __tablename__ = "project"
    __table_args__ = (
        UniqueConstraint(
            "user_id", "projectname", "gitlink", name="eq_user_project_gitlink"
        ),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=False
    )
    projectname: Mapped[str] = mapped_column(String(150), nullable=False)
    coverimg: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("multimedia.id", ondelete="RESTRICT"),
        unique=True,
        nullable=True,
    )
    Sortdesc: Mapped[str] = mapped_column(String(800), nullable=False)
    gitlink: Mapped[str | None] = mapped_column(String(800), nullable=True)
    startMonth: Mapped[date] = mapped_column(Date, nullable=False)
    endMonth: Mapped[date] = mapped_column(Date, nullable=False)

    isactive: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # relation
    users = relationship("UserModel", back_populates="projects")
    projectdetail = relationship(
        "ProjectDetailsModels", back_populates="projects", cascade="all,delete-orphan"
    )
    projectOverview = relationship(
        "ProjectOverviewModel", back_populates="projects", cascade="all, delete-orphan"
    )
    projectTechStack = relationship(
        "ProjectTechStackModel", back_populates="projects", cascade="all, delete-orphan"
    )
    coverimg_media = relationship(
        "MultimediaModel",
        foreign_keys=[coverimg],
    )
