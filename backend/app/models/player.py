import enum
import uuid

from sqlalchemy import Enum, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin


class Position(str, enum.Enum):
    PG = "PG"
    SG = "SG"
    SF = "SF"
    PF = "PF"
    C = "C"


class Player(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "players"

    first_name: Mapped[str] = mapped_column(String(80), nullable=False)
    last_name: Mapped[str] = mapped_column(String(80), nullable=False)
    position: Mapped[Position] = mapped_column(
        Enum(Position, name="player_position"), nullable=False
    )
    jersey_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # Equipo actual — nullable para jugadores sin equipo (free agents, históricos)
    team_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("teams.id", ondelete="SET NULL"), nullable=True
    )

    team: Mapped["Team | None"] = relationship(  # noqa: F821
        "Team", back_populates="players", foreign_keys=[team_id]
    )
    match_stats: Mapped[list["PlayerMatchStats"]] = relationship(  # noqa: F821
        "PlayerMatchStats", back_populates="player"
    )
    analysis_reports: Mapped[list["AnalysisReport"]] = relationship(  # noqa: F821
        "AnalysisReport", back_populates="player"
    )
