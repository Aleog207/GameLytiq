import uuid

from app.models.player import Position
from app.schemas.base import AppSchema, TimestampSchema, UUIDSchema
from app.schemas.team import TeamRead


class PlayerCreate(AppSchema):
    first_name: str
    last_name: str
    position: Position
    jersey_number: int | None = None
    team_id: uuid.UUID | None = None


class PlayerUpdate(AppSchema):
    first_name: str | None = None
    last_name: str | None = None
    position: Position | None = None
    jersey_number: int | None = None
    team_id: uuid.UUID | None = None


class PlayerRead(UUIDSchema, TimestampSchema):
    first_name: str
    last_name: str
    position: Position
    jersey_number: int | None
    team_id: uuid.UUID | None


class PlayerReadDetail(PlayerRead):
    team: TeamRead | None
