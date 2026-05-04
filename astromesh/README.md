# GameLytiq — Astromesh

Agentes YAML para análisis e interpretación de estadísticas de baloncesto venezolano.

## Estructura

```
astromesh/
├── config/
│   ├── agents/
│   │   ├── postgame-analyst.agent.yaml   ← análisis de partido
│   │   ├── player-analyst.agent.yaml     ← análisis de jugador
│   │   └── team-analyst.agent.yaml       ← análisis de equipo
│   └── providers/
│       └── anthropic.provider.yaml
├── scripts/
│   └── run_agent.py                      # Runner local con loop ReAct
├── tools/
├── .env.example
└── requirements.txt
```

## Principios

- Los agentes **interpretan** métricas; el backend las **calcula**.
- Cada agente declara `tools` con `endpoint` que apuntan a FastAPI.
- El loop ReAct ejecuta: prompt → tool_use → httpx → tool_result → respuesta.

---

## Setup

```bash
cd astromesh
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env        # completar OPENAI_API_KEY y BACKEND_URL
```

---

## Probar agentes localmente

### Requisito: backend corriendo

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

### `postgame-analyst` — análisis de partido

```bash
cd astromesh
python scripts/run_agent.py \
  --agent postgame-analyst \
  --match-id 00000000-0000-0000-0000-000000001000
```

### `player-analyst` — análisis de jugador

```bash
python scripts/run_agent.py \
  --agent player-analyst \
  --query "Analiza el rendimiento del jugador con player_id=<uuid>"
```

### `team-analyst` — análisis de equipo

```bash
python scripts/run_agent.py \
  --agent team-analyst \
  --query "Analiza el rendimiento del equipo con team_id=<uuid>"
```

### Consulta libre

```bash
python scripts/run_agent.py \
  --agent postgame-analyst \
  --query "Analiza el partido entre Trotamundos y Gaiteros con match_id=00000000-0000-0000-0000-000000001000"
```

### Salida esperada

```
============================================================
  Agent    : postgame-analyst
  Provider : openai
  Model    : gpt-4.1-nano
  Query    : Analiza el partido con match_id=...
============================================================

  → Tool call : get_match_summary({"match_id": "..."})
  ← Result    : {"match_id": "...", "home": {...}, ...

============================================================
  ANÁLISIS FINAL
============================================================

## Resumen del partido
...
```

---

## Estructura de un agente

```yaml
name: nombre-del-agente
pattern: react
provider: anthropic
system_prompt: |
  ...
tools:
  - name: get_match_summary
    description: ...
    endpoint: "GET ${BACKEND_URL}/api/v1/internal/tools/match-summary/{match_id}"
    input_schema:
      type: object
      properties:
        match_id: { type: string }
      required: [match_id]
```

El campo `endpoint` sigue el patrón `METHOD ${BACKEND_URL}/ruta/{param}`.
Los `{param}` son reemplazados con los valores del `input` del tool call.

## Añadir un agente nuevo

1. Crear `config/agents/<nombre>.agent.yaml`
2. Asegurarse de que los endpoints referenciados existen en el backend
3. Probar con `python scripts/run_agent.py --agent <nombre> --query "..."`

## Variables de entorno

| Variable | Descripción |
|---|---|
| `OPENAI_API_KEY` | API key de OpenAI (provider activo por defecto) |
| `ANTHROPIC_API_KEY` | API key de Anthropic (alternativo — cambiar `provider` en el `.agent.yaml`) |
| `BACKEND_URL` | URL base del backend (default: `http://localhost:8000`) |

## Cambiar de provider

Para volver a Anthropic en un agente específico, edita su `.agent.yaml`:

```yaml
provider: anthropic   # o: openai
```

Y ajusta el model en `config/providers/anthropic.provider.yaml`.
