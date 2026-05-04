# Proyecto: GameLytiq — Plataforma de Analítica Deportiva

## Objetivo
Plataforma web de analítica del baloncesto venezolano.

## Stack
- **Frontend**: Next.js 14 + React + TypeScript + Tailwind + ECharts
- **Backend**: FastAPI + PostgreSQL + Alembic (async SQLAlchemy)
- **Agentes**: Astromesh con agentes YAML
- **Control de versiones**: Git + GitHub

## Arquitectura
- FastAPI expone el API REST principal (`/api/v1/`).
- Astromesh maneja los agentes de análisis con YAML.
- Los agentes consumen tools que apuntan a endpoints de FastAPI.
- El frontend consume FastAPI y muestra resultados de agentes.

## Reglas críticas
- No usar n8n.
- Los cálculos estadísticos van en el backend (determinísticos), no en el LLM.
- La IA interpreta métricas; no las calcula.
- Sin secretos en código. Usar `.env.example` / `.env.local.example`.
- TypeScript estricto en frontend; tipado fuerte (Pydantic) en backend.

## Convenciones de código

### Backend
```
backend/app/
├── core/       # config.py, database.py
├── models/     # SQLAlchemy — un archivo por entidad
├── schemas/    # Pydantic — un archivo por entidad
├── routes/     # FastAPI routers — un archivo por dominio
└── services/   # Lógica de negocio — un archivo por dominio
```

### Frontend
```
frontend/src/
├── app/           # Next.js App Router
├── components/ui/ # Primitivos reutilizables
├── lib/api.ts     # Cliente HTTP centralizado
└── types/         # Tipos TypeScript de dominio
```

### Astromesh
```
astromesh/config/agents/   # *.agent.yaml
astromesh/config/providers/ # *.provider.yaml
```

## Variables de entorno requeridas
- `DATABASE_URL` — PostgreSQL async
- `SECRET_KEY` — clave de app
- `NEXT_PUBLIC_API_URL` — URL del backend desde el frontend
- `ANTHROPIC_API_KEY` — para los agentes
