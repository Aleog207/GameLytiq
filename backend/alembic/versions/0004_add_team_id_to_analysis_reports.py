"""add team_id to analysis_reports

Revision ID: 0004
Revises: 0003
Create Date: 2026-04-19
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import UUID

revision: str = "0004"
down_revision: str | None = "0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "analysis_reports",
        sa.Column(
            "team_id",
            UUID(as_uuid=True),
            sa.ForeignKey("teams.id", ondelete="RESTRICT"),
            nullable=True,
        ),
    )
    op.create_index("ix_analysis_reports_team_id", "analysis_reports", ["team_id"])


def downgrade() -> None:
    op.drop_index("ix_analysis_reports_team_id", table_name="analysis_reports")
    op.drop_column("analysis_reports", "team_id")
