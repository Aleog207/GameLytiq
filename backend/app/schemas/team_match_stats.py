import uuid

from pydantic import Field

from app.schemas.base import AppSchema, TimestampSchema, UUIDSchema
from app.schemas.team import TeamRead


class TeamMatchStatsCreate(AppSchema):
    match_id: uuid.UUID
    team_id: uuid.UUID

    points: int = Field(default=0, ge=0)
    rebounds: int = Field(default=0, ge=0)
    assists: int = Field(default=0, ge=0)
    steals: int = Field(default=0, ge=0)
    blocks: int = Field(default=0, ge=0)
    turnovers: int = Field(default=0, ge=0)
    fouls: int = Field(default=0, ge=0)

    field_goals_made: int = Field(default=0, ge=0)
    field_goals_attempted: int = Field(default=0, ge=0)
    three_points_made: int = Field(default=0, ge=0)
    three_points_attempted: int = Field(default=0, ge=0)
    free_throws_made: int = Field(default=0, ge=0)
    free_throws_attempted: int = Field(default=0, ge=0)


class TeamMatchStatsUpdate(AppSchema):
    points: int | None = Field(default=None, ge=0)
    rebounds: int | None = Field(default=None, ge=0)
    assists: int | None = Field(default=None, ge=0)
    steals: int | None = Field(default=None, ge=0)
    blocks: int | None = Field(default=None, ge=0)
    turnovers: int | None = Field(default=None, ge=0)
    fouls: int | None = Field(default=None, ge=0)

    field_goals_made: int | None = Field(default=None, ge=0)
    field_goals_attempted: int | None = Field(default=None, ge=0)
    three_points_made: int | None = Field(default=None, ge=0)
    three_points_attempted: int | None = Field(default=None, ge=0)
    free_throws_made: int | None = Field(default=None, ge=0)
    free_throws_attempted: int | None = Field(default=None, ge=0)


class TeamMatchStatsRead(UUIDSchema, TimestampSchema):
    match_id: uuid.UUID
    team_id: uuid.UUID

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


class TeamMatchStatsReadDetail(TeamMatchStatsRead):
    team: TeamRead
