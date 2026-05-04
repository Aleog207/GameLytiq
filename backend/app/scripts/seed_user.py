"""
Crea el usuario administrador de prueba si no existe.
Si ya existe pero no tiene role=admin, lo actualiza.

Uso:
    cd backend
    python -m app.scripts.seed_user

Credenciales del usuario seed:
    Email   : admin@gamelytiq.com
    Password: gamelytiq2024
    Role    : admin
"""

import asyncio

from app.core.database import AsyncSessionLocal
from app.core.security import hash_password
from app.models.user import User
from app.services.user import get_by_email


async def main() -> None:
    async with AsyncSessionLocal() as db:
        email = "admin@gamelytiq.com"
        existing = await get_by_email(db, email)

        if existing:
            changed = False
            if existing.role != "admin":
                existing.role = "admin"
                changed = True
            if existing.plan != "pro":
                existing.plan = "pro"
                changed = True
            if changed:
                await db.commit()
                print(f"Usuario actualizado (role=admin, plan=pro): {email}")
            else:
                print(f"Usuario ya existe con role=admin, plan=pro: {email}")
            return

        user = User(
            email=email,
            full_name="Admin GameLytiq",
            hashed_password=hash_password("gamelytiq2024"),
            is_active=True,
            role="admin",
            plan="pro",
        )
        db.add(user)
        await db.commit()
        print(f"Usuario creado: {email} / gamelytiq2024 (admin, pro)")


if __name__ == "__main__":
    asyncio.run(main())
