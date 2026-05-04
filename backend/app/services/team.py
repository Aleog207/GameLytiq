import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.team import Team


async def list_teams(db: AsyncSession, skip: int = 0, limit: int = 50) -> list[Team]:
    result = await db.execute(select(Team).offset(skip).limit(limit).order_by(Team.name))
    return list(result.scalars().all())


async def get_team(db: AsyncSession, team_id: uuid.UUID) -> Team | None:
    result = await db.execute(select(Team).where(Team.id == team_id))
    return result.scalar_one_or_none()
