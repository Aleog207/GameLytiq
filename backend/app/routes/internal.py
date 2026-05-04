import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.internal import (
    MatchSummaryResponse,
    PlayerMatchHistoryResponse,
    PlayerPerformanceResponse,
    TeamMatchHistoryResponse,
    TeamPerformanceResponse,
)
from app.services import internal as internal_service

router = APIRouter(prefix="/internal/tools", tags=["internal-tools"])


@router.get("/match-summary/{match_id}", response_model=MatchSummaryResponse)
async def match_summary(
    match_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> MatchSummaryResponse:
    result = await internal_service.get_match_summary(db, match_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Match not found")
    return result


@router.get("/player-performance/{player_id}", response_model=PlayerPerformanceResponse)
async def player_performance(
    player_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> PlayerPerformanceResponse:
    result = await internal_service.get_player_performance(db, player_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Player not found")
    return result


@router.get("/team-performance/{team_id}", response_model=TeamPerformanceResponse)
async def team_performance(
    team_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> TeamPerformanceResponse:
    result = await internal_service.get_team_performance(db, team_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Team not found")
    return result


@router.get("/player-match-history/{player_id}", response_model=PlayerMatchHistoryResponse)
async def player_match_history(
    player_id: uuid.UUID,
    limit: int = 10,
    db: AsyncSession = Depends(get_db),
) -> PlayerMatchHistoryResponse:
    result = await internal_service.get_player_match_history(db, player_id, limit=limit)
    if result is None:
        raise HTTPException(status_code=404, detail="Player not found")
    return result


@router.get("/team-match-history/{team_id}", response_model=TeamMatchHistoryResponse)
async def team_match_history(
    team_id: uuid.UUID,
    limit: int = 10,
    db: AsyncSession = Depends(get_db),
) -> TeamMatchHistoryResponse:
    result = await internal_service.get_team_match_history(db, team_id, limit=limit)
    if result is None:
        raise HTTPException(status_code=404, detail="Team not found")
    return result
