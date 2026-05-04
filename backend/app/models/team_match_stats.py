import uuid

from sqlalchemy import ForeignKey, Integer, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin


class TeamMatchStats(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "team_match_stats"
    __table_args__ = (UniqueConstraint("match_id", "team_id", name="uq_team_match"),)

    match_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("matches.id", ondelete="CASCADE"), nullable=False
    )
    team_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("teams.id", ondelete="RESTRICT"), nullable=False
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

    match: Mapped["Match"] = relationship("Match", back_populates="team_stats")  # noqa: F821
    team: Mapped["Team"] = relationship("Team", back_populates="team_match_stats")  # noqa: F821
