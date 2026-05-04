from datetime import date, datetime, time, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.plans import PLAN_LABELS, PLAN_LIMITS, count_user_reports_today, get_daily_limit
from app.schemas.base import AppSchema
from app.schemas.user import UserRead

router = APIRouter(prefix="/billing", tags=["billing"])


class UsageSummary(AppSchema):
    plan: str
    plan_label: str
    daily_limit: int  # -1 means unlimited
    used_today: int
    remaining_today: int  # -1 means unlimited
    reset_at: datetime


class PlanLimitsResponse(AppSchema):
    plans: dict[str, int]


def _next_midnight_utc() -> datetime:
    tomorrow = date.today() + timedelta(days=1)
    return datetime.combine(tomorrow, time.min, tzinfo=timezone.utc)


@router.get("/usage", response_model=UsageSummary)
async def get_usage(
    db: AsyncSession = Depends(get_db),
    current_user: UserRead = Depends(get_current_user),
) -> UsageSummary:
    limit = get_daily_limit(current_user.plan)
    used = await count_user_reports_today(db, current_user.id)

    if current_user.role == "admin" or limit == -1:
        remaining = -1
    else:
        remaining = max(0, limit - used)

    return UsageSummary(
        plan=current_user.plan,
        plan_label=PLAN_LABELS.get(current_user.plan, current_user.plan),
        daily_limit=limit,
        used_today=used,
        remaining_today=remaining,
        reset_at=_next_midnight_utc(),
    )


@router.get("/limits", response_model=PlanLimitsResponse)
async def get_limits() -> PlanLimitsResponse:
    return PlanLimitsResponse(plans=PLAN_LIMITS)
