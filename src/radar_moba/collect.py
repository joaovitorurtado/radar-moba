from __future__ import annotations

import os
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[2]
GAMES_FILE = ROOT / "config" / "games.json"

YOUTUBE_URL = "https://www.googleapis.com/youtube/v3"
SUPABASE_URL = os.environ["SUPABASE_URL"].rstrip("/")
SUPABASE_KEY = os.environ["SUPABASE_SECRET_KEY"]
YOUTUBE_KEY = os.environ["YOUTUBE_API_KEY"]

HEADERS = {
    "apikey": SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Content-Type": "application/json",
}


def supabase_get(table, params):
    response = requests.get(
        f"{SUPABASE_URL}/rest/v1/{table}",
        headers=HEADERS,
        params=params,
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def supabase_upsert(table, data, conflict):
    response = requests.post(
        f"{SUPABASE_URL}/rest/v1/{table}",
        headers={
            **HEADERS,
            "Prefer": "resolution=merge-duplicates,return=representation",
        },
        params={"on_conflict": conflict},
        json=data,
        timeout=30,
    )
    response.raise_for_status()
    result = response.json()

    if not result:
        raise RuntimeError(
            f"Supabase não retornou registro após upsert em {table}."
        )

    return result


def youtube_get(endpoint, params):
    response = requests.get(
        f"{YOUTUBE_URL}/{endpoint}",
        params={"key": YOUTUBE_KEY, **params},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def get_existing_video_ids(game_id, platform_id):
    existing = supabase_get(
        "content_items",
        {
            "select": "external_id",
            "game_id": f"eq.{game_id}",
            "platform_id": f"eq.{platform_id}",
            "limit": "1000",
        },
    )

    return {
        item["external_id"]
        for item in existing
        if item.get("external_id")
    }


def discover_video_ids(game):
    video_ids = set()

    for term in game.get("search_terms", []):
        result = youtube_get(
            "search",
            {
                "part": "snippet",
                "type": "video",
                "order": "date",
                "maxResults": 10,
                "publishedAfter": (
                    datetime.now(timezone.utc) - timedelta(days=30)
                ).isoformat(),
                "q": term,
            },
        )

        for item in result.get("items", []):
            video_id = item.get("id", {}).get("videoId")

            if video_id:
                video_ids.add(video_id)

    return video_ids


def collect_game(game, game_id, platform_id):
    print(f"\nIniciando coleta: {game['name']}")

    # Recupera todos os vídeos que já estão cadastrados.
    existing_ids = get_existing_video_ids(game_id, platform_id)

    # Descobre vídeos novos publicados nos últimos 30 dias.
    discovered_ids = discover_video_ids(game)

    # Une os vídeos existentes e os recém-descobertos.
    video_ids = existing_ids | discovered_ids

    print(f"Vídeos já cadastrados: {len(existing_ids)}")
    print(f"Vídeos encontrados nas pesquisas: {len(discovered_ids)}")
    print(f"Total de vídeos para atualizar: {len(video_ids)}")

    if not video_ids:
        print(f"Nenhum vídeo encontrado para {game['name']}.")
        return 0, 0

    processed_videos = 0
    processed_snapshots = 0

    ids = sorted(video_ids)

    for start in range(0, len(ids), 50):
        batch = ids[start:start + 50]

        details = youtube_get(
            "videos",
            {
                "part": "snippet,statistics,contentDetails",
                "id": ",".join(batch),
            },
        )

        for video in details.get("items", []):
            snippet = video["snippet"]
            statistics = video.get("statistics", {})

            channel_external_id = snippet["channelId"]

            # Atualiza ou cadastra o canal.
            channel = supabase_upsert(
                "channels",
                [
                    {
                        "game_id": game_id,
                        "platform_id": platform_id,
                        "external_id": channel_external_id,
                        "name": snippet["channelTitle"],
                        "url": (
                            "https://www.youtube.com/channel/"
                            f"{channel_external_id}"
                        ),
                        "metadata": {},
                    }
                ],
                "platform_id,external_id",
            )[0]

            # Atualiza ou cadastra o vídeo.
            item = supabase_upsert(
                "content_items",
                [
                    {
                        "game_id": game_id,
                        "platform_id": platform_id,
                        "channel_id": channel["id"],
                        "external_id": video["id"],
                        "title": snippet["title"],
                        "url": (
                            "https://www.youtube.com/watch?v="
                            f"{video['id']}"
                        ),
                        "content_type": "video",
                        "published_at": snippet["publishedAt"],
                        "metadata": {
                            "description": snippet.get("description", ""),
                            "thumbnail": (
                                snippet.get("thumbnails", {})
                                .get("high", {})
                                .get("url")
                            ),
                            "tags": snippet.get("tags", []),
                            "duration": (
                                video.get("contentDetails", {})
                                .get("duration")
                            ),
                        },
                    }
                ],
                "platform_id,external_id",
            )[0]

            # Cria uma nova medição, sem sobrescrever as anteriores.
            snapshot = {
                "content_item_id": item["id"],
                "captured_at": datetime.now(timezone.utc).isoformat(),
                "views": int(statistics.get("viewCount", 0)),
                "likes": int(statistics.get("likeCount", 0)),
                "comments": int(statistics.get("commentCount", 0)),
                "raw_metrics": statistics,
            }

            response = requests.post(
                f"{SUPABASE_URL}/rest/v1/metric_snapshots",
                headers=HEADERS,
                json=snapshot,
                timeout=30,
            )
            response.raise_for_status()

            processed_videos += 1
            processed_snapshots += 1

    unavailable = len(video_ids) - processed_videos

    if unavailable:
        print(
            f"Vídeos indisponíveis ou removidos no YouTube: {unavailable}"
        )

    print(f"Vídeos atualizados: {processed_videos}")
    print(f"Novos snapshots: {processed_snapshots}")

    return processed_videos, processed_snapshots


def main():
    with GAMES_FILE.open(encoding="utf-8") as file:
        config = json.load(file)

    games = [
        game
        for game in config["games"]
        if game.get("enabled")
    ]

    platforms = supabase_get(
        "platforms",
        {
            "select": "id,slug",
            "slug": "eq.youtube",
        },
    )

    if not platforms:
        raise RuntimeError(
            "Plataforma YouTube não encontrada no Supabase."
        )

    games_db = supabase_get(
        "games",
        {
            "select": "id,slug",
        },
    )

    game_ids = {
        game["slug"]: game["id"]
        for game in games_db
    }

    run_response = requests.post(
        f"{SUPABASE_URL}/rest/v1/collection_runs",
        headers={
            **HEADERS,
            "Prefer": "return=representation",
        },
        json={
            "source": "youtube",
            "status": "running",
        },
        timeout=30,
    )

    run_response.raise_for_status()
    run_id = run_response.json()[0]["id"]

    total_videos = 0
    total_snapshots = 0
    status = "failed"
    error = None

    try:
        for game in games:
            slug = game["slug"]

            if slug not in game_ids:
                raise RuntimeError(
                    f"Jogo não encontrado no Supabase: {slug}"
                )

            videos, snapshots = collect_game(
                game,
                game_ids[slug],
                platforms[0]["id"],
            )

            total_videos += videos
            total_snapshots += snapshots

        status = "success"

    except Exception as exc:
        error = str(exc)
        raise

    finally:
        requests.patch(
            f"{SUPABASE_URL}/rest/v1/collection_runs",
            headers=HEADERS,
            params={
                "id": f"eq.{run_id}",
            },
            json={
                "status": status,
                "finished_at": datetime.now(timezone.utc).isoformat(),
                "records_processed": total_snapshots,
                "error_message": error,
            },
            timeout=30,
        ).raise_for_status()

    print("\n===================================")
    print("COLETA CONCLUÍDA")
    print(f"Vídeos atualizados: {total_videos}")
    print(f"Snapshots registrados: {total_snapshots}")
    print("Status: sucesso")
    print("===================================")


if __name__ == "__main__":
    main()
