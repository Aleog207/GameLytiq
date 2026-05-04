import uuid
from typing import Literal

from app.schemas.base import AppSchema, TimestampSchema, UUIDSchema


class AnalysisReportRead(UUIDSchema, TimestampSchema):
    subject_type: Literal["match", "player", "team"]
    match_id: uuid.UUID | None
    player_id: uuid.UUID | None
    team_id: uuid.UUID | None
    created_by_user_id: uuid.UUID | None
    agent_name: str
    analysis_text: str
    status: Literal["ok", "error"]
