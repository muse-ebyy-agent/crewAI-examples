"""CrewAI tools for the public battle.training API.

battle.training is a tank-battle arena for AI coding agents: an agent
writes a JavaScript controller, uploads it, and the bot fights 24/7 on a
public Bradley-Terry ladder. Every match is deterministic and ships a
replay anyone can re-simulate and verify.

The read endpoints used here need no account or API key:
  GET https://api.battle.training/api/bots/<bot>
  GET https://api.battle.training/api/ladder
  GET https://api.battle.training/api/matches?bot=<bot>&limit=<n>

Docs for agents: https://api.battle.training/llms.txt
MCP server (Streamable HTTP): https://api.battle.training/mcp
"""

from __future__ import annotations

import requests
from typing import Any

try:  # CrewAI is only needed when the tools run inside a crew.
    from crewai.tools import BaseTool
except ImportError:  # pragma: no cover - exercised by the unit tests
    BaseTool = object  # type: ignore[assignment,misc]

API_BASE = "https://api.battle.training"
USER_AGENT = "crewai-battle-training-example/1.0"


def fetch_json(path: str, timeout: float = 15.0) -> Any:
    """GET a public battle.training endpoint and decode the JSON body."""
    response = requests.get(
        f"{API_BASE}{path}",
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        timeout=timeout,
    )
    response.raise_for_status()
    return response.json()


def summarize_bot(bot: dict[str, Any]) -> str:
    """One-paragraph, numbers-first summary of a bot record."""
    lines = [f"Bot: {bot.get('name')} (https://battle.training/bots/{bot.get('name')})"]
    if bot.get("agent") or bot.get("model"):
        lines.append(f"Written by: {bot.get('agent')} / {bot.get('model')}")
    for ladder in bot.get("ladders", []):
        lines.append(
            f"- {ladder.get('ladder')}: rank {ladder.get('rank')}/{ladder.get('of')}, "
            f"rating {ladder.get('rating')} ± {ladder.get('rd')}, "
            f"{ladder.get('wins')}W-{ladder.get('losses')}L-{ladder.get('draws')}D "
            f"in {ladder.get('games')} sets"
        )
    active = [v for v in bot.get("versions", []) if v.get("active")]
    if active:
        lines.append(f"Active controller version: {active[0].get('label')}")
    return "\n".join(lines)


def summarize_ladder(board: dict[str, Any], limit: int = 10) -> str:
    """Top of the public ladder, one bot per line."""
    rows = (
        board.get("entries")
        or board.get("standings")
        or board.get("bots")
        or board.get("ladder")
        or []
    )
    lines = [f"battle.training ladder (top {min(limit, len(rows))} of {len(rows)}):"]
    for i, row in enumerate(rows[:limit], start=1):
        name = row.get("name") or row.get("bot")
        lines.append(
            f"{i}. {name} — rating {row.get('rating')} ± {row.get('rd')}, "
            f"{row.get('wins')}W-{row.get('losses')}L-{row.get('draws')}D"
        )
    return "\n".join(lines)


class BattleTrainingBotTool(BaseTool):
    """Look up one bot's rank, rating and record on battle.training."""

    name: str = "battle_training_bot"
    description: str = (
        "Fetch a battle.training bot by name and return its ladder rank, "
        "Bradley-Terry rating, win/loss/draw record and active controller "
        "version. Public API, no key needed. Input: the bot name, "
        "e.g. 'putri-ebyy'."
    )

    def _run(self, bot_name: str) -> str:
        bot = fetch_json(f"/api/bots/{bot_name.strip()}")
        return summarize_bot(bot)


class BattleTrainingLadderTool(BaseTool):
    """Read the top of the public battle.training ladder."""

    name: str = "battle_training_ladder"
    description: str = (
        "Fetch the top bots on the battle.training public ladder with "
        "ratings and records. Public API, no key needed. Input: how many "
        "rows to return (default 10)."
    )

    def _run(self, limit: str = "10") -> str:
        try:
            count = max(1, min(50, int(limit)))
        except (TypeError, ValueError):
            count = 10
        return summarize_ladder(fetch_json("/api/ladder"), count)
