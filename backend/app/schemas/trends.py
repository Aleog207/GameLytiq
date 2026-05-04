import uuid
from datetime import datetime
from typing import Literal

from app.schemas.base import AppSchema
from app.schemas.internal import PlayerBrief, TeamBrief


class TrendMetric(AppSchema):
    last_game: float | None
    recent_avg: float
    delta: float | None
    direction: Literal["up", "down", "flat", "no_data"]


# ---------------------------------------------------------------------------
# Player trends
# ---------------------------------------------------------------------------

class PlayerRecentGame(AppSchema):
    match_id: uuid.UUID
    played_at: datetime
    opponent: TeamBrief
    points: int
    rebounds: int
    assists: int
    simple_efficiency: float


class PlayerTrendsResponse(AppSchema):
    player: PlayerBrief
    current_team: TeamBrief | None
    games_analyzed: int
    points: TrendMetric
    rebounds: TrendMetric
    assists: TrendMetric
    simple_efficiency: TrendMetric
    recent_games: list[PlayerRecentGame]


# ---------------------------------------------------------------------------
# Team trends
# ---------------------------------------------------------------------------

class TeamRecentGame(AppSchema):
    match_id: uuid.UUID
    played_at: datetime
    opponent: TeamBrief
    is_home: bool
    result: str | None  # "W", "L", or None
    team_score: int | None
    opponent_score: int | None
    points: int
    rebounds: int
    assists: int


class TeamTrendsResponse(AppSchema):
    team: TeamBrief
    games_analyzed: int
    points: TrendMetric
    rebounds: TrendMetric
    assists: TrendMetric
    assist_to_turnover_ratio: TrendMetric
    recent_games: list[TeamRecentGame]


# ---------------------------------------------------------------------------
# Match comparison
# ---------------------------------------------------------------------------

class ComparisonStat(AppSchema):
    home: float | None
    away: float | None
    advantage: Literal["home", "away", "equal", "no_data"]


class MatchComparisonResponse(AppSchema):
    match_id: uuid.UUID
    home_team: TeamBrief
    away_team: TeamBrief
    home_score: int | None
    away_score: int | None
    points: ComparisonStat
    rebounds: ComparisonStat
    assists: ComparisonStat
    steals: ComparisonStat
    turnovers: ComparisonStat
    field_goal_percentage: ComparisonStat
    three_point_percentage: ComparisonStat
    free_throw_percentage: ComparisonStat
    assist_to_turnover_ratio: ComparisonStat
