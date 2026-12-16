from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from portfolio_backend.db.db import Base


class MultimediaModel(Base):
    __tablename__ = "multimedia"

    __table_args__ = (
        # File size validation
        CheckConstraint(
            "file_size > 0",
            name="ck_multimedia_file_size",
        ),
        # Category validation
        CheckConstraint(
            "category IN ('img', 'files')",
            name="ck_multimedia_category",
        ),
        # Lifecycle status validation
        CheckConstraint(
            "status IN ('pending', 'ready', 'failed', 'deleting')",
            name="ck_multimedia_status",
        ),
        # Module validation
        CheckConstraint(
            """
            module IN (
                'landingpage',
                'about',
                'project',
                'company',
                'document',
                'certificate',
                'domain',
                'technical'
            )
            """,
            name="ck_multimedia_module",
        ),
        # Content type and category validation
        CheckConstraint(
            """
            (
                category = 'img'
                AND content_type IN (
                    'image/jpeg',
                    'image/png',
                    'image/webp'
                )
            )
            OR
            (
                category = 'files'
                AND content_type = 'application/pdf'
            )
            """,
            name="ck_multimedia_content_type",
        ),
        # Module and category validation
        CheckConstraint(
            """
            (
                module IN (
                    'landingpage',
                    'about',
                    'project',
                    'company',
                    'domain',
                    'technical'
                )
                AND category = 'img'
            )
            OR
            (
                module = 'document'
                AND category = 'files'
            )
            OR
            (
                module = 'certificate'
                AND category IN ('img', 'files')
            )
            """,
            name="ck_multimedia_module_category",
        ),
    )

    # Primary key
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    # User ownership
    userId: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Portfolio module ownership
    module: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        index=True,
    )

    # Original uploaded filename
    original_filename: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    # Unique S3 object key
    object_key: Mapped[str] = mapped_column(
        String(1024),
        unique=True,
        nullable=False,
    )

    # Validated MIME type
    content_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    # File size in bytes
    file_size: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
    )

    # Multimedia category
    category: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
    )

    # Multimedia lifecycle status
    status: Mapped[str] = mapped_column(
        String(20),
        default="pending",
        server_default="pending",
        nullable=False,
    )

    # Creation timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # Last modification timestamp
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Relationship with UserModel
    users = relationship(
        "UserModel",
        back_populates="multimedia",
    )
