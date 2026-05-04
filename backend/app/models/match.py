import enum
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin


class MatchStatus(str, enum.Enum):
    scheduled = "scheduled"
    live = "live"
    finished = "finished"
    cancelled = "cancelled"


class Match(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "matches"

    competition_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("competitions.id", ondelete="RESTRICT"), nullable=False
    )
    home_team_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("teams.id", ondelete="RESTRICT"), nullable=False
    )
    away_team_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("teams.id", ondelete="RESTRICT"), nullable=False
    )
    home_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    away_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    played_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[MatchStatus] = mapped_column(
        Enum(MatchStatus, name="matchstatus"),
        default=MatchStatus.scheduled,
        nullable=False,
    )

    competition: Mapped["Competition"] = relationship(  # noqa: F821
        "Competition", back_populates="matches"
    )
    home_team: Mapped["Team"] = relationship(  # noqa: F821
        "Team", back_populates="home_matches", foreign_keys=[home_team_id]
    )
    away_team: Mapped["Team"] = relationship(  # noqa: F821
        "Team", back_populates="away_matches", foreign_keys=[away_team_id]
    )
    player_stats: Mapped[list["PlayerMatchStats"]] = relationship(  # noqa: F821
        "PlayerMatchStats", back_populates="match"
    )
    team_stats: Mapped[list["TeamMatchStats"]] = relationship(  # noqa: F821
        "TeamMatchStats", back_populates="match"
    )
    analysis_reports: Mapped[list["AnalysisReport"]] = relationship(  # noqa: F821
        "AnalysisReport", back_populates="match"
    )
