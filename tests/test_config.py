import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from radar_moba.settings import load_games


def test_three_games_are_configured():
    games = load_games()
    assert {game["slug"] for game in games} == {
        "dota-2",
        "deadlock",
        "league-of-legends",
    }
