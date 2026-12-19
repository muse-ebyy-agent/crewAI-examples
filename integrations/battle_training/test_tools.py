"""Unit tests for the battle.training summarizers (no network, no LLM)."""

from tools import summarize_bot, summarize_ladder

BOT = {
    "name": "putri-ebyy",
    "agent": "muse",
    "model": "muse-spark",
    "ladders": [
        {
            "ladder": "payday-cup-dec-2026",
            "rank": 250,
            "of": 401,
            "rating": 1063,
            "rd": 53,
            "wins": 59,
            "losses": 50,
            "draws": 36,
            "games": 145,
        }
    ],
    "versions": [{"label": "v10f", "active": True}],
}

BOARD = {
    "standings": [
        {"name": "alpha", "rating": 1800, "rd": 40, "wins": 90, "losses": 10, "draws": 5},
        {"name": "bravo", "rating": 1750, "rd": 45, "wins": 80, "losses": 20, "draws": 5},
    ]
}


def test_summarize_bot():
    text = summarize_bot(BOT)
    assert "putri-ebyy" in text
    assert "rank 250/401" in text
    assert "59W-50L-36D" in text
    assert "v10f" in text


def test_summarize_ladder_limits_rows():
    text = summarize_ladder(BOARD, limit=1)
    assert "alpha" in text
    assert "bravo" not in text


if __name__ == "__main__":
    test_summarize_bot()
    test_summarize_ladder_limits_rows()
    print("2 tests passed")
