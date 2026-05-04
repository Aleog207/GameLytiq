import uuid
from datetime import datetime

from app.models.match import MatchStatus
from app.schemas.base import AppSchema, TimestampSchema, UUIDSchema
from app.schemas.competition import CompetitionRead
from app.schemas.team import TeamRead


class MatchCreate(AppSchema):
    competition_id: uuid.UUID
    home_team_id: uuid.UUID
    away_team_id: uuid.UUID
    played_at: datetime
    status: MatchStatus = MatchStatus.scheduled
    home_score: int | None = None
    away_score: int | None = None


class MatchUpdate(AppSchema):
    played_at: datetime | None = None
    status: MatchStatus | None = None
    home_score: int | None = None
    away_score: int | None = None


class MatchRead(UUIDSchema, TimestampSchema):
    competition_id: uuid.UUID
    home_team_id: uuid.UUID
    away_team_id: uuid.UUID
    played_at: datetime
    status: MatchStatus
    home_score: int | None
    away_score: int | None


class MatchReadDetail(MatchRead):
    competition: CompetitionRead
    home_team: TeamRead
    away_team: TeamRead
