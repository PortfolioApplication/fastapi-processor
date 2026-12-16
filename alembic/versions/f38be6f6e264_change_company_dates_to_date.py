"""Change company dates to date.

Revision ID: f38be6f6e264
Revises: 66e8f1f18dae
Create Date: 2026-12-01 21:31:29.745570
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "f38be6f6e264"
down_revision: str | Sequence[str] | None = "66e8f1f18dae"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.alter_column(
        "certificates",
        "issueDate",
        new_column_name="issue_date",
        existing_type=sa.Date(),
        existing_nullable=False,
    )
    op.alter_column(
        "certificates",
        "expire_date",
        existing_type=sa.Date(),
        existing_nullable=False,
        nullable=True,
    )
    op.alter_column(
        "company",
        "startDate",
        existing_type=postgresql.TIMESTAMP(),
        type_=sa.Date(),
        existing_nullable=False,
    )
    op.alter_column(
        "company",
        "endDate",
        existing_type=postgresql.TIMESTAMP(),
        type_=sa.Date(),
        existing_nullable=True,
    )
    op.create_unique_constraint("uq_landingpage_user_id", "landingpage", ["userId"])


def downgrade() -> None:
    op.drop_constraint("uq_landingpage_user_id", "landingpage", type_="unique")
    op.alter_column(
        "company",
        "endDate",
        existing_type=sa.Date(),
        type_=postgresql.TIMESTAMP(),
        existing_nullable=True,
    )
    op.alter_column(
        "company",
        "startDate",
        existing_type=sa.Date(),
        type_=postgresql.TIMESTAMP(),
        existing_nullable=False,
    )
    op.alter_column(
        "certificates",
        "expire_date",
        existing_type=sa.Date(),
        existing_nullable=True,
        nullable=False,
    )
    op.alter_column(
        "certificates",
        "issue_date",
        new_column_name="issueDate",
        existing_type=sa.Date(),
        existing_nullable=False,
    )
