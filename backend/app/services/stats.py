import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.metrics import player_derived, team_derived
from app.models.player_match_stats import PlayerMatchStats
from app.models.team_match_stats import TeamMatchStats
from app.schemas.analytics import PlayerMatchAnalytics, TeamMatchAnalytics


async def list_player_match_stats(
    db: AsyncSession, match_id: uuid.UUID
) -> list[PlayerMatchStats]:
    result = await db.execute(
        select(PlayerMatchStats)
        .options(
            selectinload(PlayerMatchStats.player),
            selectinload(PlayerMatchStats.team),
        )
        .where(PlayerMatchStats.match_id == match_id)
        .order_by(PlayerMatchStats.points.desc())
    )
    return list(result.scalars().all())


async def list_team_match_stats(
    db: AsyncSession, match_id: uuid.UUID
) -> list[TeamMatchStats]:
    result = await db.execute(
        select(TeamMatchStats)
        .options(selectinload(TeamMatchStats.team))
        .where(TeamMatchStats.match_id == match_id)
    )
    return list(result.scalars().all())


async def list_player_match_analytics(
    db: AsyncSession, match_id: uuid.UUID
) -> list[PlayerMatchAnalytics]:
    from app.schemas.player_match_stats import PlayerMatchStatsReadDetail

    rows = await list_player_match_stats(db, match_id)
    return [
        PlayerMatchAnalytics(
            **PlayerMatchStatsReadDetail.model_validate(row).model_dump(),
            **player_derived(row),
        )
        for row in rows
    ]


async def list_team_match_analytics(
    db: AsyncSession, match_id: uuid.UUID
) -> list[TeamMatchAnalytics]:
    from app.schemas.team_match_stats import TeamMatchStatsReadDetail

    rows = await list_team_match_stats(db, match_id)
    return [
        TeamMatchAnalytics(
            **TeamMatchStatsReadDetail.model_validate(row).model_dump(),
            **team_derived(row),
        )
        for row in rows
    ]
