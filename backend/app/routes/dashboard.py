from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.analysis_report import AnalysisReport
from app.models.match import Match
from app.models.player import Player
from app.models.team import Team
from app.schemas.base import AppSchema

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


class DashboardSummary(AppSchema):
    teams: int
    players: int
    matches: int
    analysis_reports: int


@router.get("/summary", response_model=DashboardSummary)
async def summary(db: AsyncSession = Depends(get_db)) -> DashboardSummary:
    teams = await db.scalar(select(func.count()).select_from(Team))
    players = await db.scalar(select(func.count()).select_from(Player))
    matches = await db.scalar(select(func.count()).select_from(Match))
    reports = await db.scalar(select(func.count()).select_from(AnalysisReport))
    return DashboardSummary(
        teams=teams or 0,
        players=players or 0,
        matches=matches or 0,
        analysis_reports=reports or 0,
    )
