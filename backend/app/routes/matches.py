import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.match import MatchStatus
from app.schemas.analytics import PlayerMatchAnalytics, TeamMatchAnalytics
from app.schemas.match import MatchReadDetail
from app.schemas.player_match_stats import PlayerMatchStatsReadDetail
from app.schemas.team_match_stats import TeamMatchStatsReadDetail
from app.schemas.trends import MatchComparisonResponse
from app.services import match as match_service
from app.services import stats as stats_service
from app.services import trends as trends_service

router = APIRouter(prefix="/matches", tags=["matches"])


@router.get("", response_model=list[MatchReadDetail])
async def list_matches(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    competition_id: uuid.UUID | None = Query(None),
    status: MatchStatus | None = Query(None),
    db: AsyncSession = Depends(get_db),
) -> list[MatchReadDetail]:
    return await match_service.list_matches(
        db, skip=skip, limit=limit, competition_id=competition_id, status=status
    )


@router.get("/{match_id}", response_model=MatchReadDetail)
async def get_match(
    match_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> MatchReadDetail:
    match = await match_service.get_match(db, match_id)
    if match is None:
        raise HTTPException(status_code=404, detail="Match not found")
    return match


@router.get("/{match_id}/comparison", response_model=MatchComparisonResponse)
async def match_comparison(
    match_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> MatchComparisonResponse:
    result = await trends_service.get_match_comparison(db, match_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Match not found")
    return result


@router.get("/{match_id}/player-stats", response_model=list[PlayerMatchStatsReadDetail])
async def list_player_stats(
    match_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> list[PlayerMatchStatsReadDetail]:
    match = await match_service.get_match(db, match_id)
    if match is None:
        raise HTTPException(status_code=404, detail="Match not found")
    return await stats_service.list_player_match_stats(db, match_id)


@router.get("/{match_id}/team-stats", response_model=list[TeamMatchStatsReadDetail])
async def list_team_stats(
    match_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> list[TeamMatchStatsReadDetail]:
    match = await match_service.get_match(db, match_id)
    if match is None:
        raise HTTPException(status_code=404, detail="Match not found")
    return await stats_service.list_team_match_stats(db, match_id)


@router.get("/{match_id}/player-stats/analytics", response_model=list[PlayerMatchAnalytics])
async def list_player_stats_analytics(
    match_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> list[PlayerMatchAnalytics]:
    match = await match_service.get_match(db, match_id)
    if match is None:
        raise HTTPException(status_code=404, detail="Match not found")
    return await stats_service.list_player_match_analytics(db, match_id)


@router.get("/{match_id}/team-stats/analytics", response_model=list[TeamMatchAnalytics])
async def list_team_stats_analytics(
    match_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> list[TeamMatchAnalytics]:
    match = await match_service.get_match(db, match_id)
    if match is None:
        raise HTTPException(status_code=404, detail="Match not found")
    return await stats_service.list_team_match_analytics(db, match_id)
