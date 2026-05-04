from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin


class Team(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "teams"

    name: Mapped[str] = mapped_column(String(120), nullable=False)
    city: Mapped[str] = mapped_column(String(80), nullable=False)
    abbreviation: Mapped[str] = mapped_column(String(5), unique=True, nullable=False)
    logo_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

    players: Mapped[list["Player"]] = relationship(  # noqa: F821
        "Player", back_populates="team", foreign_keys="Player.team_id"
    )
    home_matches: Mapped[list["Match"]] = relationship(  # noqa: F821
        "Match", back_populates="home_team", foreign_keys="Match.home_team_id"
    )
    away_matches: Mapped[list["Match"]] = relationship(  # noqa: F821
        "Match", back_populates="away_team", foreign_keys="Match.away_team_id"
    )
    player_match_stats: Mapped[list["PlayerMatchStats"]] = relationship(  # noqa: F821
        "PlayerMatchStats", back_populates="team"
    )
    team_match_stats: Mapped[list["TeamMatchStats"]] = relationship(  # noqa: F821
        "TeamMatchStats", back_populates="team"
    )
    analysis_reports: Mapped[list["AnalysisReport"]] = relationship(  # noqa: F821
        "AnalysisReport", back_populates="team"
    )
