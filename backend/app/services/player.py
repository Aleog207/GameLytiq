import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.player import Player


async def list_players(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 50,
    team_id: uuid.UUID | None = None,
) -> list[Player]:
    stmt = select(Player).order_by(Player.last_name, Player.first_name)
    if team_id is not None:
        stmt = stmt.where(Player.team_id == team_id)
    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_player(db: AsyncSession, player_id: uuid.UUID) -> Player | None:
    result = await db.execute(
        select(Player)
        .options(selectinload(Player.team))
        .where(Player.id == player_id)
    )
    return result.scalar_one_or_none()
