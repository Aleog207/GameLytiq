"""
Response schemas for internal agent-facing tool endpoints.
Optimized for readability and completeness — designed to be consumed by Astromesh agents.
"""

import uuid
from datetime import datetime

from app.models.match import MatchStatus
from app.models.player import Position
from app.schemas.base import AppSchema


# ---------------------------------------------------------------------------
# Shared building blocks
# ---------------------------------------------------------------------------

class TeamBrief(AppSchema):
    id: uuid.UUID
    name: str
    abbreviation: str
    city: str


class PlayerBrief(AppSchema):
    id: uuid.UUID
    full_name: str
    position: Position
    jersey_number: int | None


# ---------------------------------------------------------------------------
# match-summary
# ---------------------------------------------------------------------------

class MatchSide(AppSchema):
    team: TeamBrief
    score: int | None


class TeamStatsContext(AppSchema):
    team: TeamBrief
    points: int
    rebounds: int
    assists: int
    steals: int
    blocks: int
    turnovers: int
    field_goal_percentage: float | None
    three_point_percentage: float | None
    free_throw_percentage: float | None
    assist_to_turnover_ratio: float | None


class TopPerformer(AppSchema):
    player: PlayerBrief
    team: TeamBrief
    points: int
    rebounds: int
    assists: int
    steals: int
    blocks: int
    efficiency: int


class MatchSummaryResponse(AppSchema):
    match_id: uuid.UUID
    played_at: datetime
    status: MatchStatus
    competition: str
    season: str
    home: MatchSide
    away: MatchSide
    team_stats: list[TeamStatsContext]
    top_performers: list[TopPerformer]


# ---------------------------------------------------------------------------
# player-performance
# ---------------------------------------------------------------------------

class PlayerAverages(AppSchema):
    matches_played: int
    points: float
    rebounds: float
    assists: float
    steals: float
    blocks: float
    turnovers: float
    minutes_played: float
    field_goal_percentage: float | None
    three_point_percentage: float | None
    free_throw_percentage: float | None
    simple_efficiency: float


class PlayerPerformanceResponse(AppSchema):
    player: PlayerBrief
    current_team: TeamBrief | None
    averages: PlayerAverages


# ---------------------------------------------------------------------------
# team-performance
# ---------------------------------------------------------------------------

class TeamRecord(AppSchema):
    wins: int
    losses: int


class TeamAverages(AppSchema):
    matches_played: int
    points: float
    rebounds: float
    assists: float
    steals: float
    blocks: float
    turnovers: float
    field_goal_percentage: float | None
    three_point_percentage: float | None
    free_throw_percentage: float | None
    assist_to_turnover_ratio: float | None


class TeamPerformanceResponse(AppSchema):
    team: TeamBrief
    record: TeamRecord
    averages: TeamAverages


# ---------------------------------------------------------------------------
# player-match-history
# ---------------------------------------------------------------------------

class PlayerMatchEntry(AppSchema):
    match_id: uuid.UUID
    played_at: datetime
    opponent: TeamBrief
    result: str | None  # "W", "L", or None if no scores recorded
    team_score: int | None
    opponent_score: int | None
    points: int
    rebounds: int
    assists: int
    steals: int
    blocks: int
    turnovers: int
    minutes_played: float
    field_goal_percentage: float | None
    three_point_percentage: float | None
    free_throw_percentage: float | None
    simple_efficiency: float


class PlayerMatchHistoryResponse(AppSchema):
    player: PlayerBrief
    current_team: TeamBrief | None
    matches: list[PlayerMatchEntry]


# ---------------------------------------------------------------------------
# team-match-history
# ---------------------------------------------------------------------------

class TeamMatchEntry(AppSchema):
    match_id: uuid.UUID
    played_at: datetime
    opponent: TeamBrief
    is_home: bool
    team_score: int | None
    opponent_score: int | None
    result: str | None  # "W", "L", or None if no scores
    points: int
    rebounds: int
    assists: int
    steals: int
    blocks: int
    turnovers: int
    field_goal_percentage: float | None
    three_point_percentage: float | None
    free_throw_percentage: float | None
    assist_to_turnover_ratio: float | None


class TeamMatchHistoryResponse(AppSchema):
    team: TeamBrief
    matches: list[TeamMatchEntry]
