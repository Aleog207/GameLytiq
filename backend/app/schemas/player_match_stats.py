import uuid
from decimal import Decimal

from pydantic import Field

from app.schemas.base import AppSchema, TimestampSchema, UUIDSchema
from app.schemas.player import PlayerRead
from app.schemas.team import TeamRead


class PlayerMatchStatsCreate(AppSchema):
    match_id: uuid.UUID
    player_id: uuid.UUID
    team_id: uuid.UUID

    minutes_played: Decimal = Field(default=Decimal("0"), ge=0, le=60)

    points: int = Field(default=0, ge=0)
    rebounds: int = Field(default=0, ge=0)
    assists: int = Field(default=0, ge=0)
    steals: int = Field(default=0, ge=0)
    blocks: int = Field(default=0, ge=0)
    turnovers: int = Field(default=0, ge=0)
    fouls: int = Field(default=0, ge=0, le=6)

    field_goals_made: int = Field(default=0, ge=0)
    field_goals_attempted: int = Field(default=0, ge=0)
    three_points_made: int = Field(default=0, ge=0)
    three_points_attempted: int = Field(default=0, ge=0)
    free_throws_made: int = Field(default=0, ge=0)
    free_throws_attempted: int = Field(default=0, ge=0)


class PlayerMatchStatsUpdate(AppSchema):
    minutes_played: Decimal | None = Field(default=None, ge=0, le=60)

    points: int | None = Field(default=None, ge=0)
    rebounds: int | None = Field(default=None, ge=0)
    assists: int | None = Field(default=None, ge=0)
    steals: int | None = Field(default=None, ge=0)
    blocks: int | None = Field(default=None, ge=0)
    turnovers: int | None = Field(default=None, ge=0)
    fouls: int | None = Field(default=None, ge=0, le=6)

    field_goals_made: int | None = Field(default=None, ge=0)
    field_goals_attempted: int | None = Field(default=None, ge=0)
    three_points_made: int | None = Field(default=None, ge=0)
    three_points_attempted: int | None = Field(default=None, ge=0)
    free_throws_made: int | None = Field(default=None, ge=0)
    free_throws_attempted: int | None = Field(default=None, ge=0)


class PlayerMatchStatsRead(UUIDSchema, TimestampSchema):
    match_id: uuid.UUID
    player_id: uuid.UUID
    team_id: uuid.UUID

    minutes_played: Decimal

    points: int
    rebounds: int
    assists: int
    steals: int
    blocks: int
    turnovers: int
    fouls: int

    field_goals_made: int
    field_goals_attempted: int
    three_points_made: int
    three_points_attempted: int
    free_throws_made: int
    free_throws_attempted: int


class PlayerMatchStatsReadDetail(PlayerMatchStatsRead):
    player: PlayerRead
    team: TeamRead
