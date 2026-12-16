"""add multimedia table and portfolio foreign keys

Revision ID: d77257401679
Revises: a692ce03b3f8
Create Date: 2026-12-14 19:58:57.870670

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "d77257401679"
down_revision: str | Sequence[str] | None = "a692ce03b3f8"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


MEDIA_COLUMNS = (
    ("about", "abtimage", sa.VARCHAR(length=5000)),
    ("certificates", "certificate_url", sa.VARCHAR()),
    ("company", "company_logo", sa.VARCHAR()),
    ("documents", "document", sa.VARCHAR(length=2048)),
    ("domain", "coverimg", sa.VARCHAR()),
    ("landingpage", "profile", sa.VARCHAR(length=500)),
    ("project", "coverimg", sa.VARCHAR(length=500)),
    ("skills", "coverimg", sa.VARCHAR()),
)


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "multimedia",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("userId", sa.Integer(), nullable=False),
        sa.Column("module", sa.String(length=30), nullable=False),
        sa.Column("original_filename", sa.String(length=255), nullable=False),
        sa.Column("object_key", sa.String(length=1024), nullable=False),
        sa.Column("content_type", sa.String(length=100), nullable=False),
        sa.Column("file_size", sa.BigInteger(), nullable=False),
        sa.Column("category", sa.String(length=10), nullable=False),
        sa.Column(
            "status",
            sa.String(length=20),
            server_default="pending",
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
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
        sa.CheckConstraint(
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
        sa.CheckConstraint(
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
        sa.CheckConstraint(
            "category IN ('img', 'files')",
            name="ck_multimedia_category",
        ),
        sa.CheckConstraint(
            "status IN ('pending', 'ready', 'failed', 'deleting')",
            name="ck_multimedia_status",
        ),
        sa.CheckConstraint("file_size > 0", name="ck_multimedia_file_size"),
        sa.ForeignKeyConstraint(["userId"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("object_key"),
    )
    op.create_index(
        op.f("ix_multimedia_module"),
        "multimedia",
        ["module"],
        unique=False,
    )
    op.create_index(
        op.f("ix_multimedia_userId"),
        "multimedia",
        ["userId"],
        unique=False,
    )

    for table, column, old_type in MEDIA_COLUMNS:
        op.alter_column(
            table,
            column,
            existing_type=old_type,
            type_=sa.Integer(),
            existing_nullable=True,
            postgresql_using=f'"{column}"::integer',
        )
        op.create_unique_constraint(
            f"uq_{table}_{column}",
            table,
            [column],
        )
        op.create_foreign_key(
            f"fk_{table}_{column}_multimedia",
            table,
            "multimedia",
            [column],
            ["id"],
            ondelete="RESTRICT",
        )


def downgrade() -> None:
    """Downgrade schema with multimedia data safety checks."""
    if op.get_context().as_sql:
        raise RuntimeError(
            "Offline downgrade is not supported because "
            "multimedia data safety must be verified."
        )

    connection = op.get_bind()
    connection.execute(sa.text("LOCK TABLE multimedia IN ACCESS EXCLUSIVE MODE"))

    media_count = connection.execute(
        sa.text("SELECT COUNT(*) FROM multimedia")
    ).scalar_one()
    if media_count > 0:
        raise RuntimeError(
            "Cannot downgrade while multimedia records exist. "
            "Multimedia data must be safely migrated or removed first."
        )

    for table, column, old_type in reversed(MEDIA_COLUMNS):
        op.drop_constraint(
            f"fk_{table}_{column}_multimedia",
            table,
            type_="foreignkey",
        )
        op.drop_constraint(
            f"uq_{table}_{column}",
            table,
            type_="unique",
        )
        op.alter_column(
            table,
            column,
            existing_type=sa.Integer(),
            type_=old_type,
            existing_nullable=True,
            postgresql_using=f'"{column}"::varchar',
        )

    op.drop_index(
        op.f("ix_multimedia_userId"),
        table_name="multimedia",
    )
    op.drop_index(
        op.f("ix_multimedia_module"),
        table_name="multimedia",
    )
    op.drop_table("multimedia")
