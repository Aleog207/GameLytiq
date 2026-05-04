"""
Aggregation services for internal agent-facing tool endpoints.
Combines data from multiple models into context-rich responses for Astromesh agents.
"""

import uuid
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.metrics import player_derived, safe_pct, team_derived
from app.models.competition import Competition
from app.models.match import Match
from app.models.player import Player
from app.models.player_match_stats import PlayerMatchStats
from app.models.season import Season
from app.models.team import Team
from app.models.team_match_stats import TeamMatchStats
from app.schemas.internal import (
    MatchSide,
    MatchSummaryResponse,
    PlayerAverages,
    PlayerBrief,
    PlayerMatchEntry,
    PlayerMatchHistoryResponse,
    PlayerPerformanceResponse,
    TeamAverages,
    TeamBrief,
    TeamMatchEntry,
    TeamMatchHistoryResponse,
    TeamPerformanceResponse,
    TeamRecord,
    TeamStatsContext,
    TopPerformer,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _team_brief(team: Team) -> TeamBrief:
    return TeamBrief(
        id=team.id,
        name=team.name,
        abbreviation=team.abbreviation,
        city=team.city,
    )


def _player_brief(player: Player) -> PlayerBrief:
    return PlayerBrief(
        id=player.id,
        full_name=f"{player.first_name} {player.last_name}",
        position=player.position,
        jersey_number=player.jersey_number,
    )


def _round1(value: float) -> float:
    return round(value, 1)


# ---------------------------------------------------------------------------
# match-summary
# ---------------------------------------------------------------------------

async def get_match_summary(
    db: AsyncSession, match_id: uuid.UUID
) -> MatchSummaryResponse | None:
    match_result = await db.execute(
        select(Match)
        .options(
            selectinload(Match.home_team),
            selectinload(Match.away_team),
            selectinload(Match.competition).selectinload(Competition.season),
        )
        .where(Match.id == match_id)
    )
    match = match_result.scalar_one_or_none()
    if match is None:
        return None

    team_stats_result = await db.execute(
        select(TeamMatchStats)
        .options(selectinload(TeamMatchStats.team))
        .where(TeamMatchStats.match_id == match_id)
    )
    team_stats_rows = list(team_stats_result.scalars().all())

    player_stats_result = await db.execute(
        select(PlayerMatchStats)
        .options(
            selectinload(PlayerMatchStats.player),
            selectinload(PlayerMatchStats.team),
        )
        .where(PlayerMatchStats.match_id == match_id)
    )
    player_stats_rows = list(player_stats_result.scalars().all())

    team_stats_context = [
        TeamStatsContext(
            team=_team_brief(row.team),
            points=row.points,
            rebounds=row.rebounds,
            assists=row.assists,
            steals=row.steals,
            blocks=row.blocks,
            turnovers=row.turnovers,
            **team_derived(row),
        )
        for row in team_stats_rows
    ]

    sorted_by_efficiency = sorted(
        player_stats_rows,
        key=lambda r: player_derived(r)["simple_efficiency"],
        reverse=True,
    )
    top_performers = [
        TopPerformer(
            player=_player_brief(row.player),
            team=_team_brief(row.team),
            points=row.points,
            rebounds=row.rebounds,
            assists=row.assists,
            steals=row.steals,
            blocks=row.blocks,
            efficiency=player_derived(row)["simple_efficiency"],
        )
        for row in sorted_by_efficiency[:3]
    ]

    return MatchSummaryResponse(
        match_id=match.id,
        played_at=match.played_at,
        status=match.status,
        competition=match.competition.name,
        season=match.competition.season.name,
        home=MatchSide(team=_team_brief(match.home_team), score=match.home_score),
        away=MatchSide(team=_team_brief(match.away_team), score=match.away_score),
        team_stats=team_stats_context,
        top_performers=top_performers,
    )


# ---------------------------------------------------------------------------
# player-performance
# ---------------------------------------------------------------------------

async def get_player_performance(
    db: AsyncSession, player_id: uuid.UUID
) -> PlayerPerformanceResponse | None:
    player_result = await db.execute(
        select(Player)
        .options(selectinload(Player.team))
        .where(Player.id == player_id)
    )
    player = player_result.scalar_one_or_none()
    if player is None:
        return None

    stats_result = await db.execute(
        select(PlayerMatchStats).where(PlayerMatchStats.player_id == player_id)
    )
    rows = list(stats_result.scalars().all())
    n = len(rows)

    if n == 0:
        averages = PlayerAverages(
            matches_played=0,
            points=0.0, rebounds=0.0, assists=0.0,
            steals=0.0, blocks=0.0, turnovers=0.0,
            minutes_played=0.0,
            field_goal_percentage=None,
            three_point_percentage=None,
            free_throw_percentage=None,
            simple_efficiency=0.0,
        )
    else:
        totals = {
            "points": sum(r.points for r in rows),
            "rebounds": sum(r.rebounds for r in rows),
            "assists": sum(r.assists for r in rows),
            "steals": sum(r.steals for r in rows),
            "blocks": sum(r.blocks for r in rows),
            "turnovers": sum(r.turnovers for r in rows),
            "minutes_played": float(sum(r.minutes_played for r in rows)),
            "fg_made": sum(r.field_goals_made for r in rows),
            "fg_att": sum(r.field_goals_attempted for r in rows),
            "3p_made": sum(r.three_points_made for r in rows),
            "3p_att": sum(r.three_points_attempted for r in rows),
            "ft_made": sum(r.free_throws_made for r in rows),
            "ft_att": sum(r.free_throws_attempted for r in rows),
        }
        eff_total = (
            totals["points"] + totals["rebounds"] + totals["assists"]
            + totals["steals"] + totals["blocks"] - totals["turnovers"]
        )
        averages = PlayerAverages(
            matches_played=n,
            points=_round1(totals["points"] / n),
            rebounds=_round1(totals["rebounds"] / n),
            assists=_round1(totals["assists"] / n),
            steals=_round1(totals["steals"] / n),
            blocks=_round1(totals["blocks"] / n),
            turnovers=_round1(totals["turnovers"] / n),
            minutes_played=_round1(totals["minutes_played"] / n),
            field_goal_percentage=safe_pct(totals["fg_made"], totals["fg_att"]),
            three_point_percentage=safe_pct(totals["3p_made"], totals["3p_att"]),
            free_throw_percentage=safe_pct(totals["ft_made"], totals["ft_att"]),
            simple_efficiency=_round1(eff_total / n),
        )

    return PlayerPerformanceResponse(
        player=_player_brief(player),
        current_team=_team_brief(player.team) if player.team else None,
        averages=averages,
    )


# ---------------------------------------------------------------------------
# team-performance
# ---------------------------------------------------------------------------

async def get_team_performance(
    db: AsyncSession, team_id: uuid.UUID
) -> TeamPerformanceResponse | None:
    team_result = await db.execute(select(Team).where(Team.id == team_id))
    team = team_result.scalar_one_or_none()
    if team is None:
        return None

    stats_result = await db.execute(
        select(TeamMatchStats)
        .options(selectinload(TeamMatchStats.match))
        .where(TeamMatchStats.team_id == team_id)
    )
    rows = list(stats_result.scalars().all())
    n = len(rows)

    wins = 0
    losses = 0
    for row in rows:
        m = row.match
        if m.home_score is None or m.away_score is None:
            continue
        if m.home_team_id == team_id:
            if m.home_score > m.away_score:
                wins += 1
            else:
                losses += 1
        else:
            if m.away_score > m.home_score:
                wins += 1
            else:
                losses += 1

    if n == 0:
        averages = TeamAverages(
            matches_played=0,
            points=0.0, rebounds=0.0, assists=0.0,
            steals=0.0, blocks=0.0, turnovers=0.0,
            field_goal_percentage=None,
            three_point_percentage=None,
            free_throw_percentage=None,
            assist_to_turnover_ratio=None,
        )
    else:
        totals = {
            "points": sum(r.points for r in rows),
            "rebounds": sum(r.rebounds for r in rows),
            "assists": sum(r.assists for r in rows),
            "steals": sum(r.steals for r in rows),
            "blocks": sum(r.blocks for r in rows),
            "turnovers": sum(r.turnovers for r in rows),
            "fg_made": sum(r.field_goals_made for r in rows),
            "fg_att": sum(r.field_goals_attempted for r in rows),
            "3p_made": sum(r.three_points_made for r in rows),
            "3p_att": sum(r.three_points_attempted for r in rows),
            "ft_made": sum(r.free_throws_made for r in rows),
            "ft_att": sum(r.free_throws_attempted for r in rows),
        }
        ast_avg = totals["assists"] / n
        tov_avg = totals["turnovers"] / n
        averages = TeamAverages(
            matches_played=n,
            points=_round1(totals["points"] / n),
            rebounds=_round1(totals["rebounds"] / n),
            assists=_round1(ast_avg),
            steals=_round1(totals["steals"] / n),
            blocks=_round1(totals["blocks"] / n),
            turnovers=_round1(tov_avg),
            field_goal_percentage=safe_pct(totals["fg_made"], totals["fg_att"]),
            three_point_percentage=safe_pct(totals["3p_made"], totals["3p_att"]),
            free_throw_percentage=safe_pct(totals["ft_made"], totals["ft_att"]),
            assist_to_turnover_ratio=round(ast_avg / tov_avg, 2) if tov_avg > 0 else None,
        )

    return TeamPerformanceResponse(
        team=_team_brief(team),
        record=TeamRecord(wins=wins, losses=losses),
        averages=averages,
    )


# ---------------------------------------------------------------------------
# player-match-history
# ---------------------------------------------------------------------------

async def get_player_match_history(
    db: AsyncSession, player_id: uuid.UUID, limit: int = 10
) -> PlayerMatchHistoryResponse | None:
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
        .order_by(PlayerMatchStats.match_id)
        .limit(limit)
    )
    rows = list(stats_result.scalars().all())

    entries: list[PlayerMatchEntry] = []
    for row in rows:
        m = row.match
        # Determine opponent: the team that is not the player's team in this match
        if m.home_team_id == row.team_id:
            opponent_id = m.away_team_id
        else:
            opponent_id = m.home_team_id

        opponent_result = await db.execute(select(Team).where(Team.id == opponent_id))
        opponent = opponent_result.scalar_one_or_none()

        is_home = m.home_team_id == row.team_id
        team_score = m.home_score if is_home else m.away_score
        opp_score = m.away_score if is_home else m.home_score
        if team_score is not None and opp_score is not None:
            result = "W" if team_score > opp_score else "L"
        else:
            result = None

        derived = player_derived(row)
        entries.append(PlayerMatchEntry(
            match_id=m.id,
            played_at=m.played_at,
            opponent=_team_brief(opponent) if opponent else TeamBrief(
                id=opponent_id, name="Desconocido", abbreviation="???", city="???"
            ),
            result=result,
            team_score=team_score,
            opponent_score=opp_score,
            points=row.points,
            rebounds=row.rebounds,
            assists=row.assists,
            steals=row.steals,
            blocks=row.blocks,
            turnovers=row.turnovers,
            minutes_played=float(row.minutes_played),
            field_goal_percentage=safe_pct(row.field_goals_made, row.field_goals_attempted),
            three_point_percentage=safe_pct(row.three_points_made, row.three_points_attempted),
            free_throw_percentage=safe_pct(row.free_throws_made, row.free_throws_attempted),
            simple_efficiency=derived["simple_efficiency"],
        ))

    # Sort by played_at descending (most recent first)
    entries.sort(key=lambda e: e.played_at, reverse=True)

    return PlayerMatchHistoryResponse(
        player=_player_brief(player),
        current_team=_team_brief(player.team) if player.team else None,
        matches=entries,
    )


# ---------------------------------------------------------------------------
# team-match-history
# ---------------------------------------------------------------------------

async def get_team_match_history(
    db: AsyncSession, team_id: uuid.UUID, limit: int = 10
) -> TeamMatchHistoryResponse | None:
    team_result = await db.execute(select(Team).where(Team.id == team_id))
    team = team_result.scalar_one_or_none()
    if team is None:
        return None

    stats_result = await db.execute(
        select(TeamMatchStats)
        .options(selectinload(TeamMatchStats.match))
        .where(TeamMatchStats.team_id == team_id)
        .limit(limit)
    )
    rows = list(stats_result.scalars().all())

    entries: list[TeamMatchEntry] = []
    for row in rows:
        m = row.match
        is_home = m.home_team_id == team_id
        opponent_id = m.away_team_id if is_home else m.home_team_id
        team_score = m.home_score if is_home else m.away_score
        opp_score = m.away_score if is_home else m.home_score

        if team_score is not None and opp_score is not None:
            result = "W" if team_score > opp_score else "L"
        else:
            result = None

        opponent_result = await db.execute(select(Team).where(Team.id == opponent_id))
        opponent = opponent_result.scalar_one_or_none()

        ast = float(row.assists)
        tov = float(row.turnovers)
        entries.append(TeamMatchEntry(
            match_id=m.id,
            played_at=m.played_at,
            opponent=_team_brief(opponent) if opponent else TeamBrief(
                id=opponent_id, name="Desconocido", abbreviation="???", city="???"
            ),
            is_home=is_home,
            team_score=team_score,
            opponent_score=opp_score,
            result=result,
            points=row.points,
            rebounds=row.rebounds,
            assists=row.assists,
            steals=row.steals,
            blocks=row.blocks,
            turnovers=row.turnovers,
            field_goal_percentage=safe_pct(row.field_goals_made, row.field_goals_attempted),
            three_point_percentage=safe_pct(row.three_points_made, row.three_points_attempted),
            free_throw_percentage=safe_pct(row.free_throws_made, row.free_throws_attempted),
            assist_to_turnover_ratio=round(ast / tov, 2) if tov > 0 else None,
        ))

    entries.sort(key=lambda e: e.played_at, reverse=True)

    return TeamMatchHistoryResponse(
        team=_team_brief(team),
        matches=entries,
    )
