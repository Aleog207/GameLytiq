"""
Trend and comparison analytics services.
All calculations are deterministic — no LLM involvement.
"""

import uuid
from typing import Literal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.metrics import player_derived, safe_pct
from app.models.match import Match
from app.models.player import Player
from app.models.player_match_stats import PlayerMatchStats
from app.models.team import Team
from app.models.team_match_stats import TeamMatchStats
from app.schemas.internal import PlayerBrief, TeamBrief
from app.schemas.trends import (
    ComparisonStat,
    MatchComparisonResponse,
    PlayerRecentGame,
    PlayerTrendsResponse,
    TeamRecentGame,
    TeamTrendsResponse,
    TrendMetric,
)

_FLAT_THRESHOLD = 0.05  # within 5% of average → "flat"


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

def _trend(values: list[float], last: float | None) -> TrendMetric:
    if not values:
        return TrendMetric(last_game=None, recent_avg=0.0, delta=None, direction="no_data")
    avg = sum(values) / len(values)
    if last is None:
        return TrendMetric(last_game=None, recent_avg=round(avg, 1), delta=None, direction="no_data")
    delta = last - avg
    if avg == 0:
        direction: Literal["up", "down", "flat", "no_data"] = "flat"
    elif abs(delta / avg) < _FLAT_THRESHOLD:
        direction = "flat"
    else:
        direction = "up" if delta > 0 else "down"
    return TrendMetric(
        last_game=round(last, 1),
        recent_avg=round(avg, 1),
        delta=round(delta, 1),
        direction=direction,
    )


def _comparison(
    home_val: float | None,
    away_val: float | None,
    lower_is_better: bool = False,
) -> ComparisonStat:
    if home_val is None or away_val is None:
        return ComparisonStat(home=home_val, away=away_val, advantage="no_data")
    if abs(home_val - away_val) < 0.001:
        return ComparisonStat(home=round(home_val, 1), away=round(away_val, 1), advantage="equal")
    if lower_is_better:
        adv: Literal["home", "away", "equal", "no_data"] = "home" if home_val < away_val else "away"
    else:
        adv = "home" if home_val > away_val else "away"
    return ComparisonStat(home=round(home_val, 1), away=round(away_val, 1), advantage=adv)


def _team_brief(team: Team) -> TeamBrief:
    return TeamBrief(id=team.id, name=team.name, abbreviation=team.abbreviation, city=team.city)


def _player_brief(player: Player) -> PlayerBrief:
    return PlayerBrief(
        id=player.id,
        full_name=f"{player.first_name} {player.last_name}",
        position=player.position,
        jersey_number=player.jersey_number,
    )


async def _fetch_team(db: AsyncSession, team_id: uuid.UUID) -> Team | None:
    result = await db.execute(select(Team).where(Team.id == team_id))
    return result.scalar_one_or_none()


# ---------------------------------------------------------------------------
# Player trends
# ---------------------------------------------------------------------------

async def get_player_trends(
    db: AsyncSession, player_id: uuid.UUID, limit: int = 5
) -> PlayerTrendsResponse | None:
    player_result = await db.execute(
        select(Player)
        .options(selectinload(Player.team))
        .where(Player.id == player_id)
    )
    player = player_result.scalar_one_or_none()
    if player is None:
        return None

    stats_result = await db.execute(
        select(PlayerMatchStats)
        .options(
            selectinload(PlayerMatchStats.match),
            selectinload(PlayerMatchStats.team),
        )
        .where(PlayerMatchStats.player_id == player_id)
    )
    all_rows = sorted(stats_result.scalars().all(), key=lambda r: r.match.played_at)
    rows = all_rows[-limit:]

    # Fetch unique opponents
    opp_ids = {
        (r.match.away_team_id if r.match.home_team_id == r.team_id else r.match.home_team_id)
        for r in rows
    }
    opp_map: dict[uuid.UUID, Team] = {}
    for opp_id in opp_ids:
        opp = await _fetch_team(db, opp_id)
        if opp:
            opp_map[opp_id] = opp

    # Metric value lists (oldest → newest)
    pts = [float(r.points) for r in rows]
    reb = [float(r.rebounds) for r in rows]
    ast = [float(r.assists) for r in rows]
    eff = [float(player_derived(r)["simple_efficiency"]) for r in rows]

    recent_games: list[PlayerRecentGame] = []
    for i, row in enumerate(rows):
        m = row.match
        opp_id = m.away_team_id if m.home_team_id == row.team_id else m.home_team_id
        opp = opp_map.get(opp_id)
        recent_games.append(PlayerRecentGame(
            match_id=m.id,
            played_at=m.played_at,
            opponent=_team_brief(opp) if opp else TeamBrief(
                id=opp_id, name="Desconocido", abbreviation="???", city="???"
            ),
            points=row.points,
            rebounds=row.rebounds,
            assists=row.assists,
            simple_efficiency=eff[i],
        ))

    recent_games.reverse()  # most recent first in response

    return PlayerTrendsResponse(
        player=_player_brief(player),
        current_team=_team_brief(player.team) if player.team else None,
        games_analyzed=len(rows),
        points=_trend(pts, pts[-1] if pts else None),
        rebounds=_trend(reb, reb[-1] if reb else None),
        assists=_trend(ast, ast[-1] if ast else None),
        simple_efficiency=_trend(eff, eff[-1] if eff else None),
        recent_games=recent_games,
    )


# ---------------------------------------------------------------------------
# Team trends
# ---------------------------------------------------------------------------

async def get_team_trends(
    db: AsyncSession, team_id: uuid.UUID, limit: int = 5
) -> TeamTrendsResponse | None:
    team = await _fetch_team(db, team_id)
    if team is None:
        return None

    stats_result = await db.execute(
        select(TeamMatchStats)
        .options(selectinload(TeamMatchStats.match))
        .where(TeamMatchStats.team_id == team_id)
    )
    all_rows = sorted(stats_result.scalars().all(), key=lambda r: r.match.played_at)
    rows = all_rows[-limit:]

    opp_ids = {
        (r.match.away_team_id if r.match.home_team_id == team_id else r.match.home_team_id)
        for r in rows
    }
    opp_map: dict[uuid.UUID, Team] = {}
    for opp_id in opp_ids:
        opp = await _fetch_team(db, opp_id)
        if opp:
            opp_map[opp_id] = opp

    pts = [float(r.points) for r in rows]
    reb = [float(r.rebounds) for r in rows]
    ast = [float(r.assists) for r in rows]
    # AST/TOV ratio per game (for trend) — 0 when no turnovers
    atr = [
        round(r.assists / r.turnovers, 2) if r.turnovers > 0 else 0.0
        for r in rows
    ]

    recent_games: list[TeamRecentGame] = []
    for row in rows:
        m = row.match
        is_home = m.home_team_id == team_id
        opp_id = m.away_team_id if is_home else m.home_team_id
        opp = opp_map.get(opp_id)
        team_score = m.home_score if is_home else m.away_score
        opp_score = m.away_score if is_home else m.home_score
        result = None
        if team_score is not None and opp_score is not None:
            result = "W" if team_score > opp_score else "L"
        recent_games.append(TeamRecentGame(
            match_id=m.id,
            played_at=m.played_at,
            opponent=_team_brief(opp) if opp else TeamBrief(
                id=opp_id, name="Desconocido", abbreviation="???", city="???"
            ),
            is_home=is_home,
            result=result,
            team_score=team_score,
            opponent_score=opp_score,
            points=row.points,
            rebounds=row.rebounds,
            assists=row.assists,
        ))

    recent_games.reverse()

    return TeamTrendsResponse(
        team=_team_brief(team),
        games_analyzed=len(rows),
        points=_trend(pts, pts[-1] if pts else None),
        rebounds=_trend(reb, reb[-1] if reb else None),
        assists=_trend(ast, ast[-1] if ast else None),
        assist_to_turnover_ratio=_trend(atr, atr[-1] if atr else None),
        recent_games=recent_games,
    )


# ---------------------------------------------------------------------------
# Match comparison
# ---------------------------------------------------------------------------

async def get_match_comparison(
    db: AsyncSession, match_id: uuid.UUID
) -> MatchComparisonResponse | None:
    match_result = await db.execute(
        select(Match)
        .options(selectinload(Match.home_team), selectinload(Match.away_team))
        .where(Match.id == match_id)
    )
    match = match_result.scalar_one_or_none()
    if match is None:
        return None

    stats_result = await db.execute(
        select(TeamMatchStats).where(TeamMatchStats.match_id == match_id)
    )
    stats_by_team = {row.team_id: row for row in stats_result.scalars().all()}

    h = stats_by_team.get(match.home_team_id)
    a = stats_by_team.get(match.away_team_id)

    def _v(row: TeamMatchStats | None, attr: str) -> float | None:
        return float(getattr(row, attr)) if row is not None else None

    home_atr = round(h.assists / h.turnovers, 2) if h and h.turnovers > 0 else None
    away_atr = round(a.assists / a.turnovers, 2) if a and a.turnovers > 0 else None

    return MatchComparisonResponse(
        match_id=match.id,
        home_team=_team_brief(match.home_team),
        away_team=_team_brief(match.away_team),
        home_score=match.home_score,
        away_score=match.away_score,
        points=_comparison(_v(h, "points"), _v(a, "points")),
        rebounds=_comparison(_v(h, "rebounds"), _v(a, "rebounds")),
        assists=_comparison(_v(h, "assists"), _v(a, "assists")),
        steals=_comparison(_v(h, "steals"), _v(a, "steals")),
        turnovers=_comparison(_v(h, "turnovers"), _v(a, "turnovers"), lower_is_better=True),
        field_goal_percentage=_comparison(
            safe_pct(h.field_goals_made, h.field_goals_attempted) if h else None,
            safe_pct(a.field_goals_made, a.field_goals_attempted) if a else None,
        ),
        three_point_percentage=_comparison(
            safe_pct(h.three_points_made, h.three_points_attempted) if h else None,
            safe_pct(a.three_points_made, a.three_points_attempted) if a else None,
        ),
        free_throw_percentage=_comparison(
            safe_pct(h.free_throws_made, h.free_throws_attempted) if h else None,
            safe_pct(a.free_throws_made, a.free_throws_attempted) if a else None,
        ),
        assist_to_turnover_ratio=_comparison(home_atr, away_atr),
    )
