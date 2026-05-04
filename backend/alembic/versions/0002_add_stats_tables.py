"""add stats tables

Revision ID: 0002
Revises: 0001
Create Date: 2026-04-18
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import UUID

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # --- player_match_stats ---
    op.create_table(
        "player_match_stats",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("match_id", UUID(as_uuid=True), nullable=False),
        sa.Column("player_id", UUID(as_uuid=True), nullable=False),
        sa.Column("team_id", UUID(as_uuid=True), nullable=False),
        sa.Column("minutes_played", sa.Numeric(5, 2), nullable=False, server_default="0"),
        sa.Column("points", sa.Integer, nullable=False, server_default="0"),
        sa.Column("rebounds", sa.Integer, nullable=False, server_default="0"),
        sa.Column("assists", sa.Integer, nullable=False, server_default="0"),
        sa.Column("steals", sa.Integer, nullable=False, server_default="0"),
        sa.Column("blocks", sa.Integer, nullable=False, server_default="0"),
        sa.Column("turnovers", sa.Integer, nullable=False, server_default="0"),
        sa.Column("fouls", sa.Integer, nullable=False, server_default="0"),
        sa.Column("field_goals_made", sa.Integer, nullable=False, server_default="0"),
        sa.Column("field_goals_attempted", sa.Integer, nullable=False, server_default="0"),
        sa.Column("three_points_made", sa.Integer, nullable=False, server_default="0"),
        sa.Column("three_points_attempted", sa.Integer, nullable=False, server_default="0"),
        sa.Column("free_throws_made", sa.Integer, nullable=False, server_default="0"),
        sa.Column("free_throws_attempted", sa.Integer, nullable=False, server_default="0"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.ForeignKeyConstraint(["match_id"], ["matches.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["player_id"], ["players.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["team_id"], ["teams.id"], ondelete="RESTRICT"),
        sa.UniqueConstraint("match_id", "player_id", name="uq_player_match"),
    )

    # --- team_match_stats ---
    op.create_table(
        "team_match_stats",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("match_id", UUID(as_uuid=True), nullable=False),
        sa.Column("team_id", UUID(as_uuid=True), nullable=False),
        sa.Column("points", sa.Integer, nullable=False, server_default="0"),
        sa.Column("rebounds", sa.Integer, nullable=False, server_default="0"),
        sa.Column("assists", sa.Integer, nullable=False, server_default="0"),
        sa.Column("steals", sa.Integer, nullable=False, server_default="0"),
        sa.Column("blocks", sa.Integer, nullable=False, server_default="0"),
        sa.Column("turnovers", sa.Integer, nullable=False, server_default="0"),
        sa.Column("fouls", sa.Integer, nullable=False, server_default="0"),
        sa.Column("field_goals_made", sa.Integer, nullable=False, server_default="0"),
        sa.Column("field_goals_attempted", sa.Integer, nullable=False, server_default="0"),
        sa.Column("three_points_made", sa.Integer, nullable=False, server_default="0"),
        sa.Column("three_points_attempted", sa.Integer, nullable=False, server_default="0"),
        sa.Column("free_throws_made", sa.Integer, nullable=False, server_default="0"),
        sa.Column("free_throws_attempted", sa.Integer, nullable=False, server_default="0"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.ForeignKeyConstraint(["match_id"], ["matches.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["team_id"], ["teams.id"], ondelete="RESTRICT"),
        sa.UniqueConstraint("match_id", "team_id", name="uq_team_match"),
    )


def downgrade() -> None:
    op.drop_table("team_match_stats")
    op.drop_table("player_match_stats")
