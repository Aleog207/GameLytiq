"""
Puebla la base de datos con datos de prueba realistas del baloncesto venezolano.

Crea:
  - 1 temporada activa (SuperLiga 2024-25)
  - 1 competencia
  - 4 equipos históricos venezolanos
  - 5 jugadores por equipo (20 total)
  - 6 partidos jugados con estadísticas completas

Uso:
    cd backend
    python -m app.scripts.seed_data
"""

import asyncio
import random
import uuid
from datetime import datetime, timedelta, timezone

import app.models  # noqa: F401 — registra todos los modelos con SQLAlchemy

from app.core.database import AsyncSessionLocal
from app.models.competition import Competition, CompetitionType
from app.models.match import Match, MatchStatus
from app.models.player import Player, Position
from app.models.player_match_stats import PlayerMatchStats
from app.models.season import Season
from app.models.team import Team
from app.models.team_match_stats import TeamMatchStats

random.seed(42)


# ---------------------------------------------------------------------------
# Datos base
# ---------------------------------------------------------------------------

TEAMS = [
    {"name": "Trotamundos de Carabobo", "city": "Valencia",    "abbreviation": "TRO"},
    {"name": "Gaiteros del Zulia",       "city": "Maracaibo",   "abbreviation": "GAI"},
    {"name": "Cocodrilos de Caracas",    "city": "Caracas",     "abbreviation": "COC"},
    {"name": "Guaros de Lara",           "city": "Barquisimeto","abbreviation": "GUA"},
]

PLAYERS = {
    "TRO": [
        {"first_name": "Carlos",   "last_name": "Morales",   "position": Position.PG, "jersey_number": 3},
        {"first_name": "Luis",     "last_name": "Hernández", "position": Position.SG, "jersey_number": 11},
        {"first_name": "Miguel",   "last_name": "Torres",    "position": Position.SF, "jersey_number": 22},
        {"first_name": "Andrés",   "last_name": "Pérez",     "position": Position.PF, "jersey_number": 35},
        {"first_name": "Roberto",  "last_name": "Díaz",      "position": Position.C,  "jersey_number": 50},
    ],
    "GAI": [
        {"first_name": "Josué",    "last_name": "Medina",    "position": Position.PG, "jersey_number": 5},
        {"first_name": "Samuel",   "last_name": "Vargas",    "position": Position.SG, "jersey_number": 14},
        {"first_name": "Diego",    "last_name": "Ramos",     "position": Position.SF, "jersey_number": 23},
        {"first_name": "Ernesto",  "last_name": "Castillo",  "position": Position.PF, "jersey_number": 33},
        {"first_name": "Freddy",   "last_name": "Gutiérrez", "position": Position.C,  "jersey_number": 44},
    ],
    "COC": [
        {"first_name": "Ramón",    "last_name": "Jiménez",   "position": Position.PG, "jersey_number": 7},
        {"first_name": "Héctor",   "last_name": "Flores",    "position": Position.SG, "jersey_number": 10},
        {"first_name": "Gabriel",  "last_name": "Sánchez",   "position": Position.SF, "jersey_number": 21},
        {"first_name": "Marcos",   "last_name": "Rojas",     "position": Position.PF, "jersey_number": 31},
        {"first_name": "Nicolás",  "last_name": "Vega",      "position": Position.C,  "jersey_number": 55},
    ],
    "GUA": [
        {"first_name": "Adrián",   "last_name": "Mendoza",   "position": Position.PG, "jersey_number": 4},
        {"first_name": "Jesús",    "last_name": "Ortega",    "position": Position.SG, "jersey_number": 12},
        {"first_name": "Pablo",    "last_name": "Núñez",     "position": Position.SF, "jersey_number": 24},
        {"first_name": "Simón",    "last_name": "Delgado",   "position": Position.PF, "jersey_number": 34},
        {"first_name": "Víctor",   "last_name": "Álvarez",   "position": Position.C,  "jersey_number": 42},
    ],
}


# ---------------------------------------------------------------------------
# Helpers para generar stats realistas
# ---------------------------------------------------------------------------

def gen_player_stats(position: Position, is_star: bool = False) -> dict:
    """Genera estadísticas realistas según posición."""
    base = {
        Position.PG: dict(pts=(8,24), reb=(2,6),  ast=(4,10), stl=(0,3), blk=(0,1), tov=(1,4), fga=(8,18), fgm_ratio=0.42, tpa=(2,7), tpm_ratio=0.36, fta=(1,5), ftm_ratio=0.80),
        Position.SG: dict(pts=(8,22), reb=(2,6),  ast=(2,6),  stl=(0,3), blk=(0,1), tov=(1,3), fga=(8,18), fgm_ratio=0.43, tpa=(3,8), tpm_ratio=0.35, fta=(1,5), ftm_ratio=0.79),
        Position.SF: dict(pts=(8,20), reb=(4,9),  ast=(1,5),  stl=(0,2), blk=(0,2), tov=(1,3), fga=(7,16), fgm_ratio=0.45, tpa=(1,5), tpm_ratio=0.33, fta=(2,6), ftm_ratio=0.75),
        Position.PF: dict(pts=(6,18), reb=(5,11), ast=(1,4),  stl=(0,2), blk=(0,3), tov=(1,3), fga=(6,14), fgm_ratio=0.48, tpa=(0,3), tpm_ratio=0.30, fta=(2,7), ftm_ratio=0.70),
        Position.C:  dict(pts=(6,18), reb=(7,14), ast=(0,3),  stl=(0,2), blk=(1,4), tov=(1,3), fga=(5,13), fgm_ratio=0.52, tpa=(0,1), tpm_ratio=0.25, fta=(2,8), ftm_ratio=0.65),
    }[position]

    mult = 1.3 if is_star else 1.0
    pts_lo, pts_hi = base["pts"]
    pts = int(random.randint(int(pts_lo * mult), int(pts_hi * mult)))

    fga = random.randint(*base["fga"])
    fgm = min(fga, int(fga * (base["fgm_ratio"] + random.uniform(-0.08, 0.08))))

    tpa = random.randint(*base["tpa"])
    tpm = min(tpa, int(tpa * (base["tpm_ratio"] + random.uniform(-0.10, 0.10))))

    fta = random.randint(*base["fta"])
    ftm = min(fta, int(fta * (base["ftm_ratio"] + random.uniform(-0.10, 0.10))))

    return dict(
        minutes_played=round(random.uniform(18, 36), 1),
        points=pts,
        rebounds=random.randint(*base["reb"]),
        assists=random.randint(*base["ast"]),
        steals=random.randint(*base["stl"]),
        blocks=random.randint(*base["blk"]),
        turnovers=random.randint(*base["tov"]),
        fouls=random.randint(1, 4),
        field_goals_made=fgm,
        field_goals_attempted=fga,
        three_points_made=tpm,
        three_points_attempted=tpa,
        free_throws_made=ftm,
        free_throws_attempted=fta,
    )


def aggregate_team_stats(player_stats_list: list[dict]) -> dict:
    keys = ["points","rebounds","assists","steals","blocks","turnovers","fouls",
            "field_goals_made","field_goals_attempted","three_points_made",
            "three_points_attempted","free_throws_made","free_throws_attempted"]
    return {k: sum(p[k] for p in player_stats_list) for k in keys}


# ---------------------------------------------------------------------------
# Seed principal
# ---------------------------------------------------------------------------

async def main() -> None:
    async with AsyncSessionLocal() as db:

        # --- Temporada ---
        season = Season(
            id=uuid.uuid4(),
            name="2024-25",
            start_date=datetime(2024, 10, 1).date(),
            end_date=datetime(2025, 4, 30).date(),
            is_active=True,
        )
        db.add(season)
        await db.flush()
        print(f"✓ Temporada: {season.name}")

        # --- Competencia ---
        competition = Competition(
            id=uuid.uuid4(),
            name="SuperLiga Venezuela",
            competition_type=CompetitionType.league,
            season_id=season.id,
        )
        db.add(competition)
        await db.flush()
        print(f"✓ Competencia: {competition.name}")

        # --- Equipos ---
        teams: dict[str, Team] = {}
        for t in TEAMS:
            team = Team(id=uuid.uuid4(), **t)
            db.add(team)
            teams[t["abbreviation"]] = team
        await db.flush()
        print(f"✓ Equipos: {', '.join(teams.keys())}")

        # --- Jugadores ---
        players: dict[str, list[Player]] = {}
        for abbr, roster in PLAYERS.items():
            players[abbr] = []
            for p in roster:
                player = Player(id=uuid.uuid4(), team_id=teams[abbr].id, **p)
                db.add(player)
                players[abbr].append(player)
        await db.flush()
        print(f"✓ Jugadores: 20 creados")

        # --- Partidos con stats ---
        now = datetime.now(timezone.utc)
        matchups = [
            ("TRO", "GAI", -20),
            ("COC", "GUA", -17),
            ("GAI", "COC", -14),
            ("GUA", "TRO", -11),
            ("TRO", "COC", -7),
            ("GAI", "GUA", -3),
        ]

        for home_abbr, away_abbr, days_ago in matchups:
            home_team = teams[home_abbr]
            away_team = teams[away_abbr]
            played_at = now + timedelta(days=days_ago)

            # Generar stats de jugadores
            home_player_stats = []
            away_player_stats = []

            for i, player in enumerate(players[home_abbr]):
                stats = gen_player_stats(player.position, is_star=(i == 0))
                home_player_stats.append(stats)

            for i, player in enumerate(players[away_abbr]):
                stats = gen_player_stats(player.position, is_star=(i == 0))
                away_player_stats.append(stats)

            home_agg = aggregate_team_stats(home_player_stats)
            away_agg = aggregate_team_stats(away_player_stats)

            home_score = home_agg["points"]
            away_score = away_agg["points"]

            match = Match(
                id=uuid.uuid4(),
                competition_id=competition.id,
                home_team_id=home_team.id,
                away_team_id=away_team.id,
                home_score=home_score,
                away_score=away_score,
                played_at=played_at,
                status=MatchStatus.finished,
            )
            db.add(match)
            await db.flush()

            # Stats por jugador
            for i, player in enumerate(players[home_abbr]):
                db.add(PlayerMatchStats(
                    id=uuid.uuid4(),
                    match_id=match.id,
                    player_id=player.id,
                    team_id=home_team.id,
                    **home_player_stats[i],
                ))

            for i, player in enumerate(players[away_abbr]):
                db.add(PlayerMatchStats(
                    id=uuid.uuid4(),
                    match_id=match.id,
                    player_id=player.id,
                    team_id=away_team.id,
                    **away_player_stats[i],
                ))

            # Stats por equipo
            db.add(TeamMatchStats(id=uuid.uuid4(), match_id=match.id, team_id=home_team.id, **home_agg))
            db.add(TeamMatchStats(id=uuid.uuid4(), match_id=match.id, team_id=away_team.id, **away_agg))

            result = "✓" if home_score > away_score else " "
            print(f"  Partido: {home_abbr} {home_score} - {away_score} {away_abbr} ({days_ago} días)")

        await db.commit()
        print("\n✅ Datos de prueba cargados exitosamente.")


if __name__ == "__main__":
    asyncio.run(main())
