import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.player import PlayerRead, PlayerReadDetail
from app.schemas.trends import PlayerTrendsResponse
from app.services import player as player_service
from app.services import trends as trends_service

router = APIRouter(prefix="/players", tags=["players"])


@router.get("", response_model=list[PlayerRead])
async def list_players(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    team_id: uuid.UUID | None = Query(None),
    db: AsyncSession = Depends(get_db),
) -> list[PlayerRead]:
    return await player_service.list_players(db, skip=skip, limit=limit, team_id=team_id)


@router.get("/{player_id}", response_model=PlayerReadDetail)
async def get_player(
    player_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> PlayerReadDetail:
    player = await player_service.get_player(db, player_id)
    if player is None:
        raise HTTPException(status_code=404, detail="Player not found")
    return player


@router.get("/{player_id}/trends", response_model=PlayerTrendsResponse)
async def player_trends(
    player_id: uuid.UUID,
    limit: int = Query(5, ge=1, le=20),
    db: AsyncSession = Depends(get_db),
) -> PlayerTrendsResponse:
    result = await trends_service.get_player_trends(db, player_id, limit=limit)
    if result is None:
        raise HTTPException(status_code=404, detail="Player not found")
    return result
