from __future__ import annotations

import json
from pathlib import Path

CONFIG_PATH = Path(__file__).resolve().parents[2] / "config" / "games.json"


def load_config() -> dict:
    with CONFIG_PATH.open(encoding="utf-8") as file:
        config = json.load(file)

    frequency = config.get("collection", {}).get("frequency_hours")

    if frequency != 12:
        raise ValueError("A coleta deve estar configurada para 12 horas.")

    games = config.get("games", [])

    if not games:
        raise ValueError("Nenhum jogo configurado.")

    slugs = [game.get("slug") for game in games]

    if len(slugs) != len(set(slugs)) or any(not slug for slug in slugs):
        raise ValueError("Os slugs dos jogos devem existir e ser únicos.")

    return config


if __name__ == "__main__":
    loaded = load_config()
    enabled = [
        game["name"]
        for game in loaded["games"]
        if game.get("enabled")
    ]

    print(f"Configuração válida. Jogos ativos: {', '.join(enabled)}")
    print("Frequência de coleta: 12 horas.")


