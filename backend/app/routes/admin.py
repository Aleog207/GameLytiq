import uuid
from datetime import date, datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import require_admin
from app.models.analysis_report import AnalysisReport
from app.models.user import User
from app.schemas.base import AppSchema
from app.schemas.user import UserRead
from app.services import user as user_service

router = APIRouter(prefix="/admin", tags=["admin"])


class AdminStats(AppSchema):
    total_users: int
    active_users: int
    total_reports: int
    reports_today: int


@router.get("/users", response_model=list[UserRead])
async def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    _: UserRead = Depends(require_admin),
) -> list[UserRead]:
    users = await user_service.list_users(db, skip=skip, limit=limit)
    return [UserRead.model_validate(u) for u in users]


@router.patch("/users/{user_id}/activate", response_model=UserRead)
async def activate_user(
    user_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: UserRead = Depends(require_admin),
) -> UserRead:
    user = await user_service.set_active(db, user_id, active=True)
    if user is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return UserRead.model_validate(user)


@router.patch("/users/{user_id}/deactivate", response_model=UserRead)
async def deactivate_user(
    user_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_admin: UserRead = Depends(require_admin),
) -> UserRead:
    if user_id == current_admin.id:
        raise HTTPException(
            status_code=400, detail="No puedes desactivar tu propia cuenta"
        )
    user = await user_service.set_active(db, user_id, active=False)
    if user is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return UserRead.model_validate(user)


@router.get("/reports", response_model=list[dict])
async def list_all_reports(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    _: UserRead = Depends(require_admin),
) -> list[dict]:
    from app.schemas.analysis import AnalysisReportRead

    result = await db.execute(
        select(AnalysisReport)
        .order_by(AnalysisReport.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    reports = result.scalars().all()
    return [AnalysisReportRead.model_validate(r).model_dump() for r in reports]


@router.get("/stats", response_model=AdminStats)
async def admin_stats(
    db: AsyncSession = Depends(get_db),
    _: UserRead = Depends(require_admin),
) -> AdminStats:
    total_users = (await db.execute(select(func.count()).select_from(User))).scalar_one()
    active_users = (
        await db.execute(
            select(func.count()).select_from(User).where(User.is_active == True)  # noqa: E712
        )
    ).scalar_one()
    total_reports = (
        await db.execute(select(func.count()).select_from(AnalysisReport))
    ).scalar_one()

    today_start = datetime.combine(date.today(), datetime.min.time()).replace(
        tzinfo=timezone.utc
    )
    reports_today = (
        await db.execute(
            select(func.count())
            .select_from(AnalysisReport)
            .where(AnalysisReport.created_at >= today_start)
        )
    ).scalar_one()

    return AdminStats(
        total_users=total_users,
        active_users=active_users,
        total_reports=total_reports,
        reports_today=reports_today,
    )
