"""
Plan definitions and daily usage enforcement.

Limits are defined here — not in the database — so they can be adjusted
without migrations. -1 means unlimited.
"""

from datetime import date, datetime, time, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.analysis_report import AnalysisReport
from app.schemas.user import UserRead

PLAN_LIMITS: dict[str, int] = {
    "free": 5,
    "pro": 100,
    "enterprise": -1,  # unlimited
}

PLAN_LABELS: dict[str, str] = {
    "free": "Free",
    "pro": "Pro",
    "enterprise": "Enterprise",
}


def get_daily_limit(plan: str) -> int:
    return PLAN_LIMITS.get(plan, 5)


def _today_utc_start() -> datetime:
    return datetime.combine(date.today(), time.min, tzinfo=timezone.utc)


async def count_user_reports_today(db: AsyncSession, user_id: UUID) -> int:
    result = await db.execute(
        select(func.count())
        .select_from(AnalysisReport)
        .where(
            AnalysisReport.created_by_user_id == user_id,
            AnalysisReport.created_at >= _today_utc_start(),
        )
    )
    return result.scalar_one()


async def check_plan_limit(db: AsyncSession, user: UserRead) -> None:
    """Raise HTTP 429 if the user has exhausted their daily analysis quota."""
    if user.role == "admin":
        return

    limit = get_daily_limit(user.plan)
    if limit == -1:
        return

    used = await count_user_reports_today(db, user.id)
    if used >= limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=(
                f"Límite diario alcanzado ({limit}/día en plan {PLAN_LABELS.get(user.plan, user.plan)}). "
                "Actualiza a Pro para continuar."
            ),
        )
