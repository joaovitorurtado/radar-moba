from __future__ import annotations

import json
from pathlib import Path

CONFIG_PATH = Path(__file__).resolve().parents[2] / "config" / "games.json"


def load_config() -> dict:
    with CONFIG_PATH.open(encoding="utf-8") as file:
        config = json.load(file)

    if config.get("collection_interval_hours") != 12:
        raise ValueError("A coleta deve estar configurada para 12 horas.")

    games = config.get("games", [])

    if not games:
        raise ValueError("Nenhum jogo configurado.")

    keys = [game.get("key") for game in games]

    if len(keys) != len(set(keys)) or any(not key for key in keys):
        raise ValueError("As chaves dos jogos devem existir e ser únicas.")

    return config


if __name__ == "__main__":
    loaded = load_config()
    enabled = [
        game["name"]
        for game in loaded["games"]
        if game.get("enabled")
    ]
    print(
        f"Configuração válida. Jogos ativos: {', '.join(enabled)}"
    )
