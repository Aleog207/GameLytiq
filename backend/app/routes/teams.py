import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.team import TeamRead
from app.schemas.trends import TeamTrendsResponse
from app.services import team as team_service
from app.services import trends as trends_service

router = APIRouter(prefix="/teams", tags=["teams"])


@router.get("", response_model=list[TeamRead])
async def list_teams(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
) -> list[TeamRead]:
    return await team_service.list_teams(db, skip=skip, limit=limit)


@router.get("/{team_id}", response_model=TeamRead)
async def get_team(
    team_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> TeamRead:
    team = await team_service.get_team(db, team_id)
    if team is None:
        raise HTTPException(status_code=404, detail="Team not found")
    return team


@router.get("/{team_id}/trends", response_model=TeamTrendsResponse)
async def team_trends(
    team_id: uuid.UUID,
    limit: int = Query(5, ge=1, le=20),
    db: AsyncSession = Depends(get_db),
) -> TeamTrendsResponse:
    result = await trends_service.get_team_trends(db, team_id, limit=limit)
    if result is None:
        raise HTTPException(status_code=404, detail="Team not found")
    return result
