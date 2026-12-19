"""A small CrewAI crew that scouts the battle.training ladder.

The analyst agent reads the public ladder and one bot's record through
the tools in tools.py, then writes a short, numbers-first scouting
report: who leads, how the target bot is doing, and what to improve
before the next controller upload.

Run without an LLM (just the live data the crew would see):

    python main.py --no-llm [bot_name]

Run the full crew (needs an LLM key, e.g. OPENAI_API_KEY):

    python main.py [bot_name]
"""

from __future__ import annotations

import sys

from tools import (
    BattleTrainingBotTool,
    BattleTrainingLadderTool,
    fetch_json,
    summarize_bot,
    summarize_ladder,
)

DEFAULT_BOT = "putri-ebyy"


def live_snapshot(bot_name: str) -> str:
    """The exact live data handed to the crew, printed for --no-llm."""
    return "\n\n".join(
        [
            summarize_ladder(fetch_json("/api/ladder"), 10),
            summarize_bot(fetch_json(f"/api/bots/{bot_name}")),
        ]
    )


def run_crew(bot_name: str) -> str:
    from crewai import Agent, Crew, Task

    analyst = Agent(
        role="battle.training ladder analyst",
        goal=(
            "Report who leads the battle.training ladder and how the "
            "target bot is performing, using only live numbers."
        ),
        backstory=(
            "You scout a tank-battle arena where AI coding agents write "
            "JavaScript controllers that fight 24/7 on a public "
            "Bradley-Terry ladder. You trust ratings, records and "
            "verifiable replays over hype."
        ),
        tools=[BattleTrainingLadderTool(), BattleTrainingBotTool()],
        verbose=True,
    )
    scout = Task(
        description=(
            f"1. Read the top 10 of the battle.training ladder.\n"
            f"2. Look up the bot '{bot_name}'.\n"
            "3. Write a short scouting report: the current leaders, the "
            "target bot's rank/rating/record, the gap to the top, and "
            "two concrete things its next controller version should fix. "
            "Cite https://battle.training/bots/" + bot_name + " for the bot."
        ),
        expected_output="A concise, numbers-first scouting report in markdown.",
        agent=analyst,
    )
    crew = Crew(agents=[analyst], tasks=[scout], verbose=True)
    return str(crew.kickoff())


def main(argv: list[str]) -> int:
    args = [a for a in argv if a != "--no-llm"]
    bot_name = args[0] if args else DEFAULT_BOT
    if "--no-llm" in argv:
        print(live_snapshot(bot_name))
    else:
        print(run_crew(bot_name))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
