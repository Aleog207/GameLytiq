"""
Async ReAct loop for Astromesh agents.
Loads agent YAML, calls Claude via Anthropic async client, executes tool calls
by dispatching to internal service functions directly (no HTTP self-call).
"""

import json
import uuid
from pathlib import Path

import anthropic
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
    with open(path) as f:
        return yaml.safe_load(f)


def load_provider_yaml(provider_name: str) -> dict:
    path = _providers_dir() / f"{provider_name}.provider.yaml"
    if not path.exists():
        raise FileNotFoundError(f"Provider not found: {path}")
    with open(path) as f:
        return yaml.safe_load(f)


# ---------------------------------------------------------------------------
# Tool dispatcher — calls internal service functions directly
# ---------------------------------------------------------------------------

async def _dispatch_tool(
    tool_name: str,
    tool_input: dict,
    db: AsyncSession,
) -> str:
    """Execute a tool call by routing to the matching internal service function."""

    async def _serialize(result) -> str:
        if result is None:
            return json.dumps({"error": "not_found"})
        return result.model_dump_json(indent=2)

    if tool_name == "get_match_summary":
        result = await internal_service.get_match_summary(
            db, uuid.UUID(tool_input["match_id"])
        )
        return await _serialize(result)

    if tool_name == "get_player_performance":
        result = await internal_service.get_player_performance(
            db, uuid.UUID(tool_input["player_id"])
        )
        return await _serialize(result)

    if tool_name == "get_team_performance":
        result = await internal_service.get_team_performance(
            db, uuid.UUID(tool_input["team_id"])
        )
        return await _serialize(result)

    if tool_name == "get_player_match_history":
        limit = int(tool_input.get("limit", 10))
        result = await internal_service.get_player_match_history(
            db, uuid.UUID(tool_input["player_id"]), limit=limit
        )
        return await _serialize(result)

    if tool_name == "get_team_match_history":
        limit = int(tool_input.get("limit", 10))
        result = await internal_service.get_team_match_history(
            db, uuid.UUID(tool_input["team_id"]), limit=limit
        )
        return await _serialize(result)

    return json.dumps({"error": f"unknown_tool: {tool_name}"})


# ---------------------------------------------------------------------------
# ReAct loop
# ---------------------------------------------------------------------------

def _build_anthropic_tools(agent_tools: list[dict]) -> list[dict]:
    return [
        {
            "name": t["name"],
            "description": t["description"].strip(),
            "input_schema": t["input_schema"],
        }
        for t in agent_tools
    ]


async def run_agent(
    agent_name: str,
    user_message: str,
    db: AsyncSession,
) -> str:
    """
    Run an agent against a user message. Returns the final text response.
    Raises ValueError if ANTHROPIC_API_KEY is not configured.
    """
    if not settings.ANTHROPIC_API_KEY:
        raise ValueError("ANTHROPIC_API_KEY is not configured in .env")

    agent = load_agent_yaml(agent_name)
    provider = load_provider_yaml(agent.get("provider", "anthropic"))

    model = provider["config"]["model"]
    max_tokens = provider["config"].get("max_tokens", 4096)

    client = anthropic.AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
    anthropic_tools = _build_anthropic_tools(agent.get("tools", []))

    messages: list[dict] = [{"role": "user", "content": user_message}]

    for _ in range(MAX_ITERATIONS):
        response = await client.messages.create(
            model=model,
            max_tokens=max_tokens,
            system=agent["system_prompt"],
            tools=anthropic_tools,
            messages=messages,
        )

        tool_uses = [b for b in response.content if b.type == "tool_use"]
        text_parts = [b.text for b in response.content if b.type == "text"]

        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason == "end_turn" or not tool_uses:
            return "\n".join(text_parts)

        tool_results = []
        for tool_use in tool_uses:
            result_content = await _dispatch_tool(tool_use.name, tool_use.input, db)
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": tool_use.id,
                "content": result_content,
            })

        messages.append({"role": "user", "content": tool_results})

    return "Error: el agente no produjo una respuesta final tras el límite de iteraciones."
