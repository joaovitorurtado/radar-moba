from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GAMES_FILE = ROOT / "config" / "games.json"


def load_games() -> list[dict]:
    """Load enabled game definitions from config/games.json."""
    data = json.loads(GAMES_FILE.read_text(encoding="utf-8"))
    return [game for game in data["games"] if game.get("enabled", False)]


if __name__ == "__main__":
    for game in load_games():
        print(f'{game["slug"]}: {game["name"]}')
