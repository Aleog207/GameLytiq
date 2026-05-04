"""add analysis_reports table

Revision ID: 0003
Revises: 0002
Create Date: 2026-04-18
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import UUID

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "analysis_reports",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "match_id",
            UUID(as_uuid=True),
            sa.ForeignKey("matches.id", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column(
            "player_id",
            UUID(as_uuid=True),
            sa.ForeignKey("players.id", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column("subject_type", sa.String(10), nullable=False),
        sa.Column("agent_name", sa.String(80), nullable=False),
        sa.Column("analysis_text", sa.Text, nullable=False),
        sa.Column("status", sa.String(10), nullable=False),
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
    )
    op.create_index("ix_analysis_reports_match_id", "analysis_reports", ["match_id"])
    op.create_index("ix_analysis_reports_player_id", "analysis_reports", ["player_id"])


def downgrade() -> None:
    op.drop_index("ix_analysis_reports_player_id", table_name="analysis_reports")
    op.drop_index("ix_analysis_reports_match_id", table_name="analysis_reports")
    op.drop_table("analysis_reports")
