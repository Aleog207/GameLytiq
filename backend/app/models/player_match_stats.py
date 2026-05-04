import uuid

from sqlalchemy import ForeignKey, Integer, Numeric, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin


class PlayerMatchStats(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "player_match_stats"
    __table_args__ = (UniqueConstraint("match_id", "player_id", name="uq_player_match"),)

    match_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("matches.id", ondelete="CASCADE"), nullable=False
    )
    player_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("players.id", ondelete="RESTRICT"), nullable=False
    )
    # Team the player represented in this specific match (may differ from current team)
    team_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("teams.id", ondelete="RESTRICT"), nullable=False
    )

    minutes_played: Mapped[float] = mapped_column(
        Numeric(5, 2), nullable=False, default=0
    )

    points: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    rebounds: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    assists: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    steals: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    blocks: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    turnovers: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    fouls: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")

    field_goals_made: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    field_goals_attempted: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    three_points_made: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    three_points_attempted: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    free_throws_made: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    free_throws_attempted: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")

    match: Mapped["Match"] = relationship("Match", back_populates="player_stats")  # noqa: F821
    player: Mapped["Player"] = relationship("Player", back_populates="match_stats")  # noqa: F821
    team: Mapped["Team"] = relationship("Team", back_populates="player_match_stats")  # noqa: F821
