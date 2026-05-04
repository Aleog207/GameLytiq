import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.match import Match, MatchStatus


async def list_matches(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 50,
    competition_id: uuid.UUID | None = None,
    status: MatchStatus | None = None,
) -> list[Match]:
    from app.models.competition import Competition  # local import to avoid circular
    stmt = (
        select(Match)
        .options(
            selectinload(Match.home_team),
            selectinload(Match.away_team),
            selectinload(Match.competition),
        )
        .order_by(Match.played_at.desc())
    )
    if competition_id is not None:
        stmt = stmt.where(Match.competition_id == competition_id)
    if status is not None:
        stmt = stmt.where(Match.status == status)
    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_match(db: AsyncSession, match_id: uuid.UUID) -> Match | None:
    result = await db.execute(
        select(Match)
        .options(
            selectinload(Match.home_team),
            selectinload(Match.away_team),
            selectinload(Match.competition),
        )
        .where(Match.id == match_id)
    )
    return result.scalar_one_or_none()
