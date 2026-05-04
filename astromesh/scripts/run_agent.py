"""
Local test runner for Astromesh agents.

Implements the ReAct loop supporting both Anthropic and OpenAI providers.
The provider is selected via the `provider` field in each .agent.yaml file.

Usage (from astromesh/):
    python scripts/run_agent.py --agent postgame-analyst --match-id <uuid>
    python scripts/run_agent.py --agent player-analyst   --query "Analiza al jugador con player_id=<uuid>"
    python scripts/run_agent.py --agent team-analyst     --query "Analiza el equipo con team_id=<uuid>"

Requirements:
    pip install -r requirements.txt
    cp .env.example .env   # fill OPENAI_API_KEY (or ANTHROPIC_API_KEY) and BACKEND_URL
"""

import argparse
import json
import os
import sys
from pathlib import Path

import httpx
import yaml
from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
BACKEND_URL = os.environ.get("BACKEND_URL", "http://localhost:8000")


# ---------------------------------------------------------------------------
# Agent / provider loader
# ---------------------------------------------------------------------------

def load_agent(agent_name: str) -> dict:
    path = ROOT / "config" / "agents" / f"{agent_name}.agent.yaml"
    if not path.exists():
        sys.exit(f"Agent not found: {path}")
    with open(path) as f:
        return yaml.safe_load(f)


def load_provider(provider_name: str) -> dict:
    path = ROOT / "config" / "providers" / f"{provider_name}.provider.yaml"
    if not path.exists():
        sys.exit(f"Provider not found: {path}")
    with open(path) as f:
        return yaml.safe_load(f)


# ---------------------------------------------------------------------------
# Tool executor — resolves endpoint URL and calls the backend
# ---------------------------------------------------------------------------

def resolve_endpoint(endpoint_template: str, inputs: dict) -> str:
    """Replace {param} placeholders and ${ENV_VAR} in endpoint templates."""
    url = endpoint_template.replace("${BACKEND_URL}", BACKEND_URL)
    for key, value in inputs.items():
        url = url.replace(f"{{{key}}}", str(value))
    return url


def execute_tool(tool_def: dict, tool_input: dict) -> str:
    """Call the backend endpoint defined in the tool YAML and return JSON."""
    raw_endpoint = tool_def.get("endpoint", "")
    method, url_template = raw_endpoint.split(" ", 1)
    url = resolve_endpoint(url_template.strip(), tool_input)

    try:
        response = httpx.request(method.upper(), url, timeout=10.0)
        response.raise_for_status()
        return json.dumps(response.json(), ensure_ascii=False, indent=2)
    except httpx.HTTPStatusError as e:
        return json.dumps({"error": f"HTTP {e.response.status_code}", "detail": e.response.text})
    except httpx.RequestError as e:
        return json.dumps({"error": "connection_failed", "detail": str(e)})


def _log_tool_call(name: str, input_data: dict, result: str) -> None:
    print(f"  → Tool call : {name}({json.dumps(input_data)})")
    preview = result[:120] + ("..." if len(result) > 120 else "")
    print(f"  ← Result    : {preview}\n")


# ---------------------------------------------------------------------------
# ReAct loop — Anthropic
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


def run_react_loop_anthropic(agent: dict, provider: dict, user_message: str) -> str:
    import anthropic  # lazy import — only needed when provider == anthropic

    if not ANTHROPIC_API_KEY:
        sys.exit("Error: ANTHROPIC_API_KEY is not set. Check your astromesh/.env file.")

    model = provider["config"]["model"]
    max_tokens = provider["config"].get("max_tokens", 4096)

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    tools_by_name = {t["name"]: t for t in agent.get("tools", [])}
    anthropic_tools = _build_anthropic_tools(agent.get("tools", []))
    messages: list[dict] = [{"role": "user", "content": user_message}]

    for _ in range(6):
        response = client.messages.create(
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
        for tu in tool_uses:
            tool_def = tools_by_name.get(tu.name)
            if tool_def is None:
                result = json.dumps({"error": f"Unknown tool: {tu.name}"})
            else:
                result = execute_tool(tool_def, tu.input)
            _log_tool_call(tu.name, tu.input, result)
            tool_results.append({"type": "tool_result", "tool_use_id": tu.id, "content": result})

        messages.append({"role": "user", "content": tool_results})

    return "Error: max iterations reached without a final answer."


# ---------------------------------------------------------------------------
# ReAct loop — OpenAI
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


def run_react_loop_openai(agent: dict, provider: dict, user_message: str) -> str:
    import openai  # lazy import — only needed when provider == openai

    if not OPENAI_API_KEY:
        sys.exit("Error: OPENAI_API_KEY is not set. Check your astromesh/.env file.")

    model = provider["config"]["model"]
    max_tokens = provider["config"].get("max_tokens", 4096)
    temperature = provider["config"].get("temperature", 0.3)

    client = openai.OpenAI(api_key=OPENAI_API_KEY)
    tools_by_name = {t["name"]: t for t in agent.get("tools", [])}
    openai_tools = _build_openai_tools(agent.get("tools", []))

    # OpenAI includes system message inside the messages list
    messages: list[dict] = [
        {"role": "system", "content": agent["system_prompt"]},
        {"role": "user", "content": user_message},
    ]

    for _ in range(6):
        response = client.chat.completions.create(
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            messages=messages,
            tools=openai_tools if openai_tools else openai.NOT_GIVEN,
            tool_choice="auto" if openai_tools else openai.NOT_GIVEN,
        )

        choice = response.choices[0]
        msg = choice.message
        finish_reason = choice.finish_reason  # "stop" | "tool_calls"

        # Persist assistant turn — include tool_calls if present
        assistant_entry: dict = {"role": "assistant", "content": msg.content}
        if msg.tool_calls:
            assistant_entry["tool_calls"] = [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments,
                    },
                }
                for tc in msg.tool_calls
            ]
        messages.append(assistant_entry)

        if finish_reason == "stop" or not msg.tool_calls:
            return msg.content or ""

        # Execute tools and append results
        for tc in msg.tool_calls:
            tool_input = json.loads(tc.function.arguments)
            tool_def = tools_by_name.get(tc.function.name)
            if tool_def is None:
                result = json.dumps({"error": f"Unknown tool: {tc.function.name}"})
            else:
                result = execute_tool(tool_def, tool_input)
            _log_tool_call(tc.function.name, tool_input, result)
            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": result,
            })

    return "Error: max iterations reached without a final answer."


# ---------------------------------------------------------------------------
# Dispatcher
# ---------------------------------------------------------------------------

def run_react_loop(agent: dict, user_message: str) -> str:
    provider_name = agent.get("provider", "anthropic")
    provider = load_provider(provider_name)
    provider_type = provider.get("type", provider_name)

    model = provider["config"]["model"]
    print(f"\n{'='*60}")
    print(f"  Agent    : {agent['name']}")
    print(f"  Provider : {provider_type}")
    print(f"  Model    : {model}")
    print(f"  Query    : {user_message}")
    print(f"{'='*60}\n")

    if provider_type == "openai":
        return run_react_loop_openai(agent, provider, user_message)
    elif provider_type == "anthropic":
        return run_react_loop_anthropic(agent, provider, user_message)
    else:
        sys.exit(f"Error: unsupported provider type '{provider_type}'. Use 'openai' or 'anthropic'.")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_query(args: argparse.Namespace) -> str:
    if args.query:
        return args.query
    if args.match_id:
        return (
            f"Analiza el partido con match_id={args.match_id}. "
            "Proporciona el resumen completo del partido, los jugadores destacados, "
            "los puntos clave del juego y las observaciones de rendimiento de cada equipo."
        )
    sys.exit("Error: provide --match-id <uuid> or --query <text>")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run an Astromesh agent locally")
    parser.add_argument("--agent", default="postgame-analyst", help="Agent name (without .agent.yaml)")
    parser.add_argument("--match-id", help="UUID of the match to analyse")
    parser.add_argument("--query", help="Free-text query for the agent")
    args = parser.parse_args()

    agent = load_agent(args.agent)
    query = build_query(args)
    result = run_react_loop(agent, query)

    print("\n" + "=" * 60)
    print("  ANÁLISIS FINAL")
    print("=" * 60)
    print(result)


if __name__ == "__main__":
    main()
