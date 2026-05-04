from app.schemas.player_match_stats import PlayerMatchStatsReadDetail
from app.schemas.team_match_stats import TeamMatchStatsReadDetail


class PlayerMatchAnalytics(PlayerMatchStatsReadDetail):
    field_goal_percentage: float | None
    three_point_percentage: float | None
    free_throw_percentage: float | None
    simple_efficiency: int


class TeamMatchAnalytics(TeamMatchStatsReadDetail):
    field_goal_percentage: float | None
    three_point_percentage: float | None
    free_throw_percentage: float | None
    assist_to_turnover_ratio: float | None
