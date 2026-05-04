"""
ReAct loop para agentes Astromesh usando OpenAI.
Carga el YAML del agente, llama a OpenAI con tool_calling,
y ejecuta las herramientas directamente contra los servicios internos.
"""

import json
import uuid
from pathlib import Path

import openai
import yaml
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.services import internal as internal_service

MAX_ITERATIONS = 8


# ---------------------------------------------------------------------------
# YAML loaders
# ---------------------------------------------------------------------------

def _agents_dir() -> Path:
    return Path(settings.ASTROMESH_AGENTS_DIR)


def _providers_dir() -> Path:
    return Path(settings.ASTROMESH_PROVIDERS_DIR)


def load_agent_yaml(agent_name: str) -> dict:
    path = _agents_dir() / f"{agent_name}.agent.yaml"
    if not path.exists():
        raise FileNotFoundError(f"Agent not found: {path}")
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_provider_yaml(provider_name: str) -> dict:
    path = _providers_dir() / f"{provider_name}.provider.yaml"
    if not path.exists():
        raise FileNotFoundError(f"Provider not found: {path}")
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


# ---------------------------------------------------------------------------
# Tool dispatcher
# ---------------------------------------------------------------------------

async def _dispatch_tool(tool_name: str, tool_input: dict, db: AsyncSession) -> str:
    async def _serialize(result) -> str:
        if result is None:
            return json.dumps({"error": "not_found"})
        return result.model_dump_json(indent=2)

    if tool_name == "get_match_summary":
        result = await internal_service.get_match_summary(db, uuid.UUID(tool_input["match_id"]))
        return await _serialize(result)

    if tool_name == "get_player_performance":
        result = await internal_service.get_player_performance(db, uuid.UUID(tool_input["player_id"]))
        return await _serialize(result)

    if tool_name == "get_team_performance":
        result = await internal_service.get_team_performance(db, uuid.UUID(tool_input["team_id"]))
        return await _serialize(result)

    if tool_name == "get_player_match_history":
        limit = int(tool_input.get("limit", 10))
        result = await internal_service.get_player_match_history(db, uuid.UUID(tool_input["player_id"]), limit=limit)
        return await _serialize(result)

    if tool_name == "get_team_match_history":
        limit = int(tool_input.get("limit", 10))
        result = await internal_service.get_team_match_history(db, uuid.UUID(tool_input["team_id"]), limit=limit)
        return await _serialize(result)

    return json.dumps({"error": f"unknown_tool: {tool_name}"})


# ---------------------------------------------------------------------------
# Convertir tools de formato YAML → formato OpenAI
# ---------------------------------------------------------------------------

def _build_openai_tools(agent_tools: list[dict]) -> list[dict]:
    return [
        {
            "type": "function",
            "function": {
                "name": t["name"],
                "description": t["description"].strip(),
                "parameters": t["input_schema"],
            },
        }
        for t in agent_tools
    ]


# ---------------------------------------------------------------------------
# ReAct loop — OpenAI
# ---------------------------------------------------------------------------

async def run_agent(agent_name: str, user_message: str, db: AsyncSession) -> str:
    """
    Ejecuta un agente con OpenAI tool calling.
    Retorna el texto final del análisis.
    """
    if not settings.OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY no está configurada en .env")

    agent = load_agent_yaml(agent_name)
    provider_name = agent.get("provider", "openai")
    provider = load_provider_yaml(provider_name)

    model      = provider["config"].get("model", "gpt-4.1-nano")
    max_tokens = provider["config"].get("max_tokens", 4096)
    temperature = provider["config"].get("temperature", 0.3)

    client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    openai_tools = _build_openai_tools(agent.get("tools", []))

    messages: list[dict] = [
        {"role": "system", "content": agent["system_prompt"]},
        {"role": "user",   "content": user_message},
    ]

    for _ in range(MAX_ITERATIONS):
        response = await client.chat.completions.create(
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            tools=openai_tools if openai_tools else openai.NOT_GIVEN,
            messages=messages,
        )

        choice = response.choices[0]
        msg = choice.message

        # Agrega la respuesta del asistente al historial
        messages.append(msg.model_dump(exclude_none=True))

        # Sin tool calls → respuesta final
        if not msg.tool_calls:
            return msg.content or ""

        # Ejecutar cada tool call
        for tool_call in msg.tool_calls:
            try:
                tool_input = json.loads(tool_call.function.arguments)
            except json.JSONDecodeError:
                tool_input = {}

            result = await _dispatch_tool(tool_call.function.name, tool_input, db)

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result,
            })

        # Si el modelo quiere parar sin más tool calls
        if choice.finish_reason == "stop":
            return msg.content or ""

    return "Error: el agente no produjo una respuesta final tras el límite de iteraciones."
