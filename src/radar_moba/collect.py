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
    return response.json()


def youtube_get(endpoint, params):
    response = requests.get(
        f"{YOUTUBE_URL}/{endpoint}",
        params={"key": YOUTUBE_KEY, **params},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def collect_game(game, game_id, platform_id):
    video_ids = set()

    for term in game.get("search_terms", []):
        result = youtube_get("search", {
            "part": "snippet",
            "type": "video",
            "order": "date",
            "maxResults": 10,
            "publishedAfter": (
                datetime.now(timezone.utc) - timedelta(days=30)
            ).isoformat(),
            "q": term,
        })

        for item in result.get("items", []):
            video_id = item.get("id", {}).get("videoId")
            if video_id:
                video_ids.add(video_id)

    if not video_ids:
        print(f"Nenhum vídeo encontrado para {game['name']}.")
        return 0

    processed = 0
    ids = list(video_ids)

    for start in range(0, len(ids), 50):
        batch = ids[start:start + 50]

        details = youtube_get("videos", {
            "part": "snippet,statistics,contentDetails",
            "id": ",".join(batch),
        })

        for video in details.get("items", []):
            snippet = video["snippet"]
            statistics = video.get("statistics", {})
            channel_external_id = snippet["channelId"]

            channel = supabase_upsert(
                "channels",
                [{
                    "game_id": game_id,
                    "platform_id": platform_id,
                    "external_id": channel_external_id,
                    "name": snippet["channelTitle"],
                    "url": f"https://www.youtube.com/channel/{channel_external_id}",
                    "metadata": {},
                }],
                "platform_id,external_id",
            )[0]

            item = supabase_upsert(
                "content_items",
                [{
                    "game_id": game_id,
                    "platform_id": platform_id,
                    "channel_id": channel["id"],
                    "external_id": video["id"],
                    "title": snippet["title"],
                    "url": f"https://www.youtube.com/watch?v={video['id']}",
                    "content_type": "video",
                    "published_at": snippet["publishedAt"],
                    "metadata": {
                        "description": snippet.get("description", ""),
                        "thumbnail": snippet.get("thumbnails", {}).get("high", {}).get("url"),
                        "tags": snippet.get("tags", []),
                        "duration": video.get("contentDetails", {}).get("duration"),
                    },
                }],
                "platform_id,external_id",
            )[0]

            requests.post(
                f"{SUPABASE_URL}/rest/v1/metric_snapshots",
                headers=HEADERS,
                json={
                    "content_item_id": item["id"],
                    "views": int(statistics.get("viewCount", 0)),
                    "likes": int(statistics.get("likeCount", 0)),
                    "comments": int(statistics.get("commentCount", 0)),
                    "raw_metrics": statistics,
                },
                timeout=30,
            ).raise_for_status()

            processed += 1

    return processed


def main():
    with GAMES_FILE.open(encoding="utf-8") as file:
        config = json.load(file)

    games = [game for game in config["games"] if game.get("enabled")]

    platforms = supabase_get(
        "platforms",
        {"select": "id,slug", "slug": "eq.youtube"},
    )
    if not platforms:
        raise RuntimeError("Plataforma YouTube não encontrada no Supabase.")

    games_db = supabase_get("games", {"select": "id,slug"})
    game_ids = {game["slug"]: game["id"] for game in games_db}

    run = supabase_upsert(
        "collection_runs",
        [{"source": "youtube", "status": "running"}],
        "source",
    ) if False else None

    run_response = requests.post(
        f"{SUPABASE_URL}/rest/v1/collection_runs",
        headers={**HEADERS, "Prefer": "return=representation"},
        json={"source": "youtube", "status": "running"},
        timeout=30,
    )
    run_response.raise_for_status()
    run_id = run_response.json()[0]["id"]

    total = 0

    try:
        for game in games:
            if game["slug"] not in game_ids:
                raise RuntimeError(f"Jogo não encontrado: {game['slug']}")

            count = collect_game(
                game,
                game_ids[game["slug"]],
                platforms[0]["id"],
            )
            total += count
            print(f"{game['name']}: {count} vídeos processados.")

        status = "success"
        error = None

    except Exception as exc:
        status = "failed"
        error = str(exc)
        raise

    finally:
        requests.patch(
            f"{SUPABASE_URL}/rest/v1/collection_runs",
            headers=HEADERS,
            params={"id": f"eq.{run_id}"},
            json={
                "status": status if 'status' in locals() else "failed",
                "finished_at": datetime.now(timezone.utc).isoformat(),
                "records_processed": total,
                "error_message": error if 'error' in locals() else "Falha na coleta",
            },
            timeout=30,
        ).raise_for_status()

    print(f"Coleta concluída. Total: {total} vídeos.")


if __name__ == "__main__":
    main()
