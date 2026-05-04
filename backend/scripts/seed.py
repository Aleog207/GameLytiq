"""
Seed script — inserts minimum test data.
Idempotent at every level:
  - Skips base entities if season '2024-25' already exists.
  - Skips stats if PlayerMatchStats for the seed match already exist.

Usage (from backend/):
    python scripts/seed.py
"""

import asyncio
import sys
import uuid
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import select

from app.core.database import AsyncSessionLocal
from app.models.competition import Competition, CompetitionType
from app.models.match import Match, MatchStatus
from app.models.player import Player, Position
from app.models.player_match_stats import PlayerMatchStats
from app.models.season import Season
from app.models.team import Team
from app.models.team_match_stats import TeamMatchStats

# ---------------------------------------------------------------------------
# IDs — fixed UUIDs so they're stable across re-seeds and usable in tests
# ---------------------------------------------------------------------------

SEASON_ID       = uuid.UUID("00000000-0000-0000-0000-000000000001")
COMPETITION_ID  = uuid.UUID("00000000-0000-0000-0000-000000000010")
TRO_ID          = uuid.UUID("00000000-0000-0000-0000-000000000100")
GAI_ID          = uuid.UUID("00000000-0000-0000-0000-000000000101")
MATCH_ID        = uuid.UUID("00000000-0000-0000-0000-000000001000")

# Trotamundos players
TRO_P1 = uuid.UUID("00000000-0000-0000-0001-000000000001")  # Medina  PG
TRO_P2 = uuid.UUID("00000000-0000-0000-0001-000000000002")  # Torres  SG
TRO_P3 = uuid.UUID("00000000-0000-0000-0001-000000000003")  # Romero  SF
TRO_P4 = uuid.UUID("00000000-0000-0000-0001-000000000004")  # Pérez   PF
TRO_P5 = uuid.UUID("00000000-0000-0000-0001-000000000005")  # Hernández C

# Gaiteros players
GAI_P1 = uuid.UUID("00000000-0000-0000-0002-000000000001")  # González PG
GAI_P2 = uuid.UUID("00000000-0000-0000-0002-000000000002")  # Vargas   SF
GAI_P3 = uuid.UUID("00000000-0000-0000-0002-000000000003")  # Castillo PF
GAI_P4 = uuid.UUID("00000000-0000-0000-0002-000000000004")  # Morales  C

# ---------------------------------------------------------------------------
# Base entities
# ---------------------------------------------------------------------------

SEASON = dict(
    id=SEASON_ID,
    name="2024-25",
    start_date=date(2024, 10, 1),
    end_date=date(2025, 5, 31),
    is_active=True,
)

COMPETITION = dict(
    id=COMPETITION_ID,
    name="Liga Profesional de Baloncesto 2024-25",
    competition_type=CompetitionType.league,
    season_id=SEASON_ID,
)

TEAM_TROTAMUNDOS = dict(id=TRO_ID, name="Trotamundos de Caracas", city="Caracas",    abbreviation="TRO")
TEAM_GAITEROS    = dict(id=GAI_ID, name="Gaiteros del Zulia",      city="Maracaibo",  abbreviation="GAI")

PLAYERS = [
    dict(id=TRO_P1, first_name="Carlos",   last_name="Medina",    position=Position.PG, jersey_number=3,  team_id=TRO_ID),
    dict(id=TRO_P2, first_name="Javier",   last_name="Torres",    position=Position.SG, jersey_number=11, team_id=TRO_ID),
    dict(id=TRO_P3, first_name="Andrés",   last_name="Romero",    position=Position.SF, jersey_number=23, team_id=TRO_ID),
    dict(id=TRO_P4, first_name="Luis",     last_name="Pérez",     position=Position.PF, jersey_number=34, team_id=TRO_ID),
    dict(id=TRO_P5, first_name="Miguel",   last_name="Hernández", position=Position.C,  jersey_number=50, team_id=TRO_ID),
    dict(id=GAI_P1, first_name="Ricardo",  last_name="González",  position=Position.PG, jersey_number=5,  team_id=GAI_ID),
    dict(id=GAI_P2, first_name="Pablo",    last_name="Vargas",    position=Position.SF, jersey_number=21, team_id=GAI_ID),
    dict(id=GAI_P3, first_name="Diego",    last_name="Castillo",  position=Position.PF, jersey_number=32, team_id=GAI_ID),
    dict(id=GAI_P4, first_name="Fernando", last_name="Morales",   position=Position.C,  jersey_number=44, team_id=GAI_ID),
]

MATCH = dict(
    id=MATCH_ID,
    competition_id=COMPETITION_ID,
    home_team_id=TRO_ID,
    away_team_id=GAI_ID,
    home_score=88,
    away_score=82,
    played_at=datetime(2024, 11, 15, 20, 0, tzinfo=timezone.utc),
    status=MatchStatus.finished,
)

# ---------------------------------------------------------------------------
# Player match stats  (TRO total = 88 pts, GAI total = 82 pts)
# ---------------------------------------------------------------------------
# fmt: off
PLAYER_STATS = [
    # --- Trotamundos ---
    dict(
        id=uuid.UUID("00000000-0000-0000-0010-000000000001"),
        match_id=MATCH_ID, player_id=TRO_P1, team_id=TRO_ID,
        minutes_played=Decimal("32.00"),
        points=22, rebounds=4,  assists=8, steals=2, blocks=0, turnovers=3, fouls=2,
        field_goals_made=7,  field_goals_attempted=14,
        three_points_made=2, three_points_attempted=5,
        free_throws_made=2,  free_throws_attempted=2,
    ),
    dict(
        id=uuid.UUID("00000000-0000-0000-0010-000000000002"),
        match_id=MATCH_ID, player_id=TRO_P2, team_id=TRO_ID,
        minutes_played=Decimal("28.00"),
        points=18, rebounds=3,  assists=4, steals=1, blocks=0, turnovers=2, fouls=3,
        field_goals_made=6,  field_goals_attempted=12,
        three_points_made=3, three_points_attempted=6,
        free_throws_made=0,  free_throws_attempted=0,
    ),
    dict(
        id=uuid.UUID("00000000-0000-0000-0010-000000000003"),
        match_id=MATCH_ID, player_id=TRO_P3, team_id=TRO_ID,
        minutes_played=Decimal("30.00"),
        points=20, rebounds=6,  assists=3, steals=2, blocks=1, turnovers=1, fouls=2,
        field_goals_made=8,  field_goals_attempted=15,
        three_points_made=1, three_points_attempted=3,
        free_throws_made=2,  free_throws_attempted=3,
    ),
    dict(
        id=uuid.UUID("00000000-0000-0000-0010-000000000004"),
        match_id=MATCH_ID, player_id=TRO_P4, team_id=TRO_ID,
        minutes_played=Decimal("25.00"),
        points=15, rebounds=7,  assists=2, steals=1, blocks=2, turnovers=2, fouls=4,
        field_goals_made=5,  field_goals_attempted=9,
        three_points_made=0, three_points_attempted=1,
        free_throws_made=5,  free_throws_attempted=6,
    ),
    dict(
        id=uuid.UUID("00000000-0000-0000-0010-000000000005"),
        match_id=MATCH_ID, player_id=TRO_P5, team_id=TRO_ID,
        minutes_played=Decimal("22.00"),
        points=13, rebounds=10, assists=1, steals=0, blocks=3, turnovers=1, fouls=3,
        field_goals_made=5,  field_goals_attempted=8,
        three_points_made=0, three_points_attempted=0,
        free_throws_made=3,  free_throws_attempted=4,
    ),
    # --- Gaiteros ---
    dict(
        id=uuid.UUID("00000000-0000-0000-0020-000000000001"),
        match_id=MATCH_ID, player_id=GAI_P1, team_id=GAI_ID,
        minutes_played=Decimal("34.00"),
        points=24, rebounds=3,  assists=9, steals=3, blocks=0, turnovers=4, fouls=2,
        field_goals_made=8,  field_goals_attempted=16,
        three_points_made=3, three_points_attempted=7,
        free_throws_made=1,  free_throws_attempted=2,
    ),
    dict(
        id=uuid.UUID("00000000-0000-0000-0020-000000000002"),
        match_id=MATCH_ID, player_id=GAI_P2, team_id=GAI_ID,
        minutes_played=Decimal("29.00"),
        points=19, rebounds=5,  assists=2, steals=1, blocks=1, turnovers=2, fouls=3,
        field_goals_made=7,  field_goals_attempted=13,
        three_points_made=2, three_points_attempted=4,
        free_throws_made=1,  free_throws_attempted=1,
    ),
    dict(
        id=uuid.UUID("00000000-0000-0000-0020-000000000003"),
        match_id=MATCH_ID, player_id=GAI_P3, team_id=GAI_ID,
        minutes_played=Decimal("27.00"),
        points=21, rebounds=8,  assists=1, steals=0, blocks=2, turnovers=3, fouls=4,
        field_goals_made=8,  field_goals_attempted=14,
        three_points_made=0, three_points_attempted=2,
        free_throws_made=5,  free_throws_attempted=6,
    ),
    dict(
        id=uuid.UUID("00000000-0000-0000-0020-000000000004"),
        match_id=MATCH_ID, player_id=GAI_P4, team_id=GAI_ID,
        minutes_played=Decimal("24.00"),
        points=18, rebounds=11, assists=0, steals=0, blocks=4, turnovers=1, fouls=3,
        field_goals_made=7,  field_goals_attempted=11,
        three_points_made=0, three_points_attempted=0,
        free_throws_made=4,  free_throws_attempted=5,
    ),
]
# fmt: on

# ---------------------------------------------------------------------------
# Team match stats  (aggregated totals — match: TRO 88 - 82 GAI)
# ---------------------------------------------------------------------------

TEAM_STATS = [
    dict(
        id=uuid.UUID("00000000-0000-0000-0030-000000000001"),
        match_id=MATCH_ID, team_id=TRO_ID,
        points=88,  rebounds=30, assists=18, steals=6,  blocks=6,  turnovers=9,  fouls=14,
        field_goals_made=31, field_goals_attempted=58,
        three_points_made=6, three_points_attempted=15,
        free_throws_made=12, free_throws_attempted=15,
    ),
    dict(
        id=uuid.UUID("00000000-0000-0000-0030-000000000002"),
        match_id=MATCH_ID, team_id=GAI_ID,
        points=82,  rebounds=27, assists=12, steals=4,  blocks=7,  turnovers=10, fouls=12,
        field_goals_made=30, field_goals_attempted=54,
        three_points_made=5, three_points_attempted=13,
        free_throws_made=11, free_throws_attempted=14,
    ),
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

async def _seed_base(db) -> None:
    db.add(Season(**SEASON))
    await db.flush()

    db.add(Team(**TEAM_TROTAMUNDOS))
    db.add(Team(**TEAM_GAITEROS))
    await db.flush()

    db.add(Competition(**COMPETITION))
    await db.flush()

    for p in PLAYERS:
        db.add(Player(**p))
    await db.flush()

    db.add(Match(**MATCH))
    await db.flush()


async def _seed_stats(db) -> None:
    for row in PLAYER_STATS:
        db.add(PlayerMatchStats(**row))
    for row in TEAM_STATS:
        db.add(TeamMatchStats(**row))
    await db.flush()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

async def main() -> None:
    async with AsyncSessionLocal() as db:
        season_exists = (
            await db.execute(select(Season).where(Season.name == SEASON["name"]))
        ).scalar_one_or_none()

        stats_exist = (
            await db.execute(
                select(PlayerMatchStats).where(PlayerMatchStats.match_id == MATCH_ID).limit(1)
            )
        ).scalar_one_or_none()

        if season_exists and stats_exist:
            print("Seed data already complete — nothing to do.")
            return

        if not season_exists:
            print("Inserting base entities...")
            await _seed_base(db)

        if not stats_exist:
            print("Inserting match stats...")
            await _seed_stats(db)

        await db.commit()

        if not season_exists:
            print(f"  ✓ 1 season       — {SEASON['name']}")
            print(f"  ✓ 1 competition  — {COMPETITION['name']}")
            print(f"  ✓ 2 teams        — TRO, GAI")
            print(f"  ✓ {len(PLAYERS)} players")
            print(f"  ✓ 1 match        — TRO {MATCH['home_score']} - {MATCH['away_score']} GAI")
        if not stats_exist:
            print(f"  ✓ {len(PLAYER_STATS)} player stat rows")
            print(f"  ✓ {len(TEAM_STATS)} team stat rows")

        print("Done.")


if __name__ == "__main__":
    asyncio.run(main())
