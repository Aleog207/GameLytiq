import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.analysis_report import AnalysisReport


async def create_report(
    db: AsyncSession,
    agent_name: str,
    analysis_text: str,
    subject_type: str,
    match_id: uuid.UUID | None = None,
    player_id: uuid.UUID | None = None,
    team_id: uuid.UUID | None = None,
    created_by_user_id: uuid.UUID | None = None,
) -> AnalysisReport:
    report = AnalysisReport(
        subject_type=subject_type,
        match_id=match_id,
        player_id=player_id,
        team_id=team_id,
        created_by_user_id=created_by_user_id,
        agent_name=agent_name,
        analysis_text=analysis_text,
        status="ok",
    )
    db.add(report)
    await db.commit()
    await db.refresh(report)
    return report


async def list_reports_for_match(
    db: AsyncSession, match_id: uuid.UUID
) -> list[AnalysisReport]:
    result = await db.execute(
        select(AnalysisReport)
        .where(AnalysisReport.match_id == match_id)
        .order_by(AnalysisReport.created_at.desc())
    )
    return list(result.scalars().all())


async def list_reports_for_player(
    db: AsyncSession, player_id: uuid.UUID
) -> list[AnalysisReport]:
    result = await db.execute(
        select(AnalysisReport)
        .where(AnalysisReport.player_id == player_id)
        .order_by(AnalysisReport.created_at.desc())
    )
    return list(result.scalars().all())


async def list_reports_for_team(
    db: AsyncSession, team_id: uuid.UUID
) -> list[AnalysisReport]:
    result = await db.execute(
        select(AnalysisReport)
        .where(AnalysisReport.team_id == team_id)
        .order_by(AnalysisReport.created_at.desc())
    )
    return list(result.scalars().all())


async def list_reports_for_user(
    db: AsyncSession,
    user_id: uuid.UUID,
    limit: int = 20,
    subject_type: str | None = None,
) -> list[AnalysisReport]:
    query = (
        select(AnalysisReport)
        .where(AnalysisReport.created_by_user_id == user_id)
        .order_by(AnalysisReport.created_at.desc())
        .limit(limit)
    )
    if subject_type is not None:
        query = query.where(AnalysisReport.subject_type == subject_type)
    result = await db.execute(query)
    return list(result.scalars().all())


async def get_report(
    db: AsyncSession, report_id: uuid.UUID
) -> AnalysisReport | None:
    result = await db.execute(
        select(AnalysisReport).where(AnalysisReport.id == report_id)
    )
    return result.scalar_one_or_none()
