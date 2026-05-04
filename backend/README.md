# GameLytiq — Backend

FastAPI + PostgreSQL + Alembic

## Estructura

```
app/
├── core/        # config.py, database.py
├── models/      # SQLAlchemy models (base.py + dominio)
├── schemas/     # Pydantic schemas
├── routes/      # Routers FastAPI
└── services/    # Lógica de negocio
alembic/
└── versions/    # Migraciones versionadas
scripts/
└── seed.py      # Datos de prueba
```

## Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env        # editar con tus credenciales de PostgreSQL
```

## Base de datos

Asegúrate de tener PostgreSQL corriendo y una base de datos creada:

```sql
CREATE DATABASE gamelytiq;
```

## Migraciones

La migración inicial ya está escrita en `alembic/versions/0001_initial.py`.
Para aplicarla:

```bash
alembic upgrade head
```

Para crear una nueva migración después de modificar modelos:

```bash
alembic revision --autogenerate -m "descripcion del cambio"
alembic upgrade head
```

## Seed de datos de prueba

Carga datos mínimos para poder probar los endpoints GET:

```bash
python scripts/seed.py
```

Inserta: 1 temporada · 1 competencia · 2 equipos · 9 jugadores · 1 partido.
Es idempotente — si la temporada "2024-25" ya existe, no hace nada.

## Correr en desarrollo

```bash
uvicorn app.main:app --reload --port 8000
```

Docs en: http://localhost:8000/docs

## Endpoints disponibles

```
GET /api/v1/health
GET /api/v1/teams
GET /api/v1/teams/{id}
GET /api/v1/players               ?team_id=
GET /api/v1/players/{id}
GET /api/v1/matches               ?competition_id=  &status=
GET /api/v1/matches/{id}
```

## Convenciones

- Un archivo por entidad de dominio en `models/` y `schemas/`
- Rutas en `routes/<dominio>.py`, lógica en `services/<dominio>.py`
- Sin secretos en código — sólo `.env` (no commitear)
