import uuid

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin


class AnalysisReport(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "analysis_reports"

    match_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("matches.id", ondelete="RESTRICT"), nullable=True
    )
    player_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("players.id", ondelete="RESTRICT"), nullable=True
    )
    team_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("teams.id", ondelete="RESTRICT"), nullable=True
    )
    created_by_user_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    subject_type: Mapped[str] = mapped_column(String(10), nullable=False)
    agent_name: Mapped[str] = mapped_column(String(80), nullable=False)
    analysis_text: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(10), nullable=False)

    match: Mapped["Match | None"] = relationship("Match", back_populates="analysis_reports")  # noqa: F821
    player: Mapped["Player | None"] = relationship("Player", back_populates="analysis_reports")  # noqa: F821
    team: Mapped["Team | None"] = relationship("Team", back_populates="analysis_reports")  # noqa: F821
    created_by: Mapped["User | None"] = relationship("User", back_populates="analysis_reports")  # noqa: F821
