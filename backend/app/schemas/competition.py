import uuid

from app.models.competition import CompetitionType
from app.schemas.base import AppSchema, TimestampSchema, UUIDSchema
from app.schemas.season import SeasonRead


class CompetitionCreate(AppSchema):
    name: str
    competition_type: CompetitionType
    season_id: uuid.UUID


class CompetitionUpdate(AppSchema):
    name: str | None = None
    competition_type: CompetitionType | None = None
    season_id: uuid.UUID | None = None


class CompetitionRead(UUIDSchema, TimestampSchema):
    name: str
    competition_type: CompetitionType
    season_id: uuid.UUID


class CompetitionReadDetail(CompetitionRead):
    season: SeasonRead
