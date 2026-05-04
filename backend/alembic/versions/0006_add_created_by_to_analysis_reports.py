"""add created_by_user_id to analysis_reports

Revision ID: 0006
Revises: 0005
Create Date: 2026-04-19
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import UUID

revision: str = "0006"
down_revision: str | None = "0005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "analysis_reports",
        sa.Column(
            "created_by_user_id",
            UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
    )
    op.create_index(
        "ix_analysis_reports_created_by_user_id",
        "analysis_reports",
        ["created_by_user_id"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_analysis_reports_created_by_user_id",
        table_name="analysis_reports",
    )
    op.drop_column("analysis_reports", "created_by_user_id")
