# GameLytiq

Plataforma de analítica deportiva para el baloncesto venezolano.

## Stack

| Capa | Tecnología |
|---|---|
| Frontend | Next.js 14, TypeScript, Tailwind CSS, ECharts |
| Backend | FastAPI, PostgreSQL, Alembic, async SQLAlchemy |
| Agentes IA | Astromesh (YAML), Anthropic Claude |

---

## Inicio rápido con Docker

```bash
cp .env.example .env          # rellenar SECRET_KEY y ANTHROPIC_API_KEY
docker compose up --build -d
```

Luego ejecutar las migraciones y el seed:

```bash
docker compose exec backend alembic upgrade head
docker compose exec backend python -m app.scripts.seed_user
```

Usuario de prueba creado por el seed:

| Campo | Valor |
|---|---|
| Email | `admin@gamelytiq.com` |
| Password | `gamelytiq2024` |

Servicios disponibles:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/api/v1
- Docs (solo dev): http://localhost:8000/docs

---

## Desarrollo local

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env        # completar variables

# Levantar PostgreSQL (o usar docker compose up db -d)
alembic upgrade head
python -m app.scripts.seed_user   # crea admin@gamelytiq.com / gamelytiq2024
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install

cp .env.local.example .env.local   # si existe
# o crear .env.local con:
# NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1

npm run dev
```

---

## Variables de entorno

### Docker (`.env` en raíz)

| Variable | Descripción |
|---|---|
| `POSTGRES_USER` | Usuario de PostgreSQL |
| `POSTGRES_PASSWORD` | Contraseña de PostgreSQL |
| `POSTGRES_DB` | Nombre de la base de datos |
| `SECRET_KEY` | Clave secreta del backend |
| `ANTHROPIC_API_KEY` | API key de Anthropic |
| `ENVIRONMENT` | `development` \| `staging` \| `production` |
| `NEXT_PUBLIC_API_URL` | URL del backend desde el navegador |

### Backend (`backend/.env`)

Ver [`backend/.env.example`](backend/.env.example) para la lista completa.

Generar `SECRET_KEY`:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

---

## Migraciones

```bash
cd backend

# Aplicar todas las migraciones
alembic upgrade head

# Crear una nueva migración
alembic revision --autogenerate -m "descripcion"

# Revertir la última
alembic downgrade -1
```

---

## Agentes IA

Ver [`astromesh/README.md`](astromesh/README.md) para instrucciones de ejecución y creación de agentes.

Agentes disponibles:

| Agente | Descripción |
|---|---|
| `postgame-analyst` | Análisis completo de un partido |
| `player-analyst` | Rendimiento y tendencias de un jugador |
| `team-analyst` | Rendimiento y tendencias de un equipo |

---

## API

Documentación interactiva disponible en `/docs` (solo en entornos no-producción).

Endpoints principales:

```
GET  /api/v1/dashboard/summary
GET  /api/v1/teams
GET  /api/v1/teams/{id}/trends
GET  /api/v1/players
GET  /api/v1/players/{id}/trends
GET  /api/v1/matches
GET  /api/v1/matches/{id}/comparison
POST /api/v1/analysis/match/{id}
POST /api/v1/analysis/player/{id}
POST /api/v1/analysis/team/{id}
```

---

## Estructura del proyecto

```
GameLytiq/
├── backend/          # FastAPI + SQLAlchemy
│   ├── app/
│   │   ├── core/     # config, database
│   │   ├── models/   # SQLAlchemy models
│   │   ├── schemas/  # Pydantic schemas
│   │   ├── routes/   # FastAPI routers
│   │   └── services/ # business logic
│   └── alembic/      # migraciones
├── frontend/         # Next.js 14
│   └── src/
│       ├── app/      # App Router pages
│       ├── components/
│       ├── hooks/
│       ├── lib/      # API client
│       └── types/
├── astromesh/        # agentes YAML
│   ├── config/agents/
│   └── scripts/
└── docker-compose.yml
```
