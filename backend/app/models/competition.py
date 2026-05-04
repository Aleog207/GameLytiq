import enum
import uuid

from sqlalchemy import Enum, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin


class CompetitionType(str, enum.Enum):
    league = "league"
    cup = "cup"
    tournament = "tournament"
    friendly = "friendly"


class Competition(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "competitions"

    name: Mapped[str] = mapped_column(String(120), nullable=False)
    competition_type: Mapped[CompetitionType] = mapped_column(
        Enum(CompetitionType, name="competitiontype"), nullable=False
    )
    season_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("seasons.id", ondelete="RESTRICT"), nullable=False
    )

    season: Mapped["Season"] = relationship("Season", back_populates="competitions")  # noqa: F821
    matches: Mapped[list["Match"]] = relationship("Match", back_populates="competition")  # noqa: F821
