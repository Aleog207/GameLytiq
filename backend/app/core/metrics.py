"""
Pure metric calculation functions.
No DB dependencies — inputs are plain values, outputs are plain values.
"""

from app.models.player_match_stats import PlayerMatchStats
from app.models.team_match_stats import TeamMatchStats


def safe_pct(made: int, attempted: int) -> float | None:
    """Return made/attempted as 0–100 percentage, or None when attempted == 0."""
    if attempted == 0:
        return None
    return round(made / attempted * 100, 1)


def player_derived(stats: PlayerMatchStats) -> dict:
    return {
        "field_goal_percentage": safe_pct(stats.field_goals_made, stats.field_goals_attempted),
        "three_point_percentage": safe_pct(stats.three_points_made, stats.three_points_attempted),
        "free_throw_percentage": safe_pct(stats.free_throws_made, stats.free_throws_attempted),
        "simple_efficiency": (
            stats.points
            + stats.rebounds
            + stats.assists
            + stats.steals
            + stats.blocks
            - stats.turnovers
        ),
    }


def team_derived(stats: TeamMatchStats) -> dict:
    ast = stats.assists
    tov = stats.turnovers
    return {
        "field_goal_percentage": safe_pct(stats.field_goals_made, stats.field_goals_attempted),
        "three_point_percentage": safe_pct(stats.three_points_made, stats.three_points_attempted),
        "free_throw_percentage": safe_pct(stats.free_throws_made, stats.free_throws_attempted),
        "assist_to_turnover_ratio": round(ast / tov, 2) if tov > 0 else None,
    }
