
from __future__ import annotations

import os
from collections import Counter

import requests


def get_headers():
    key = os.environ["SUPABASE_SECRET_KEY"]

    return {
        "apikey": key,
        "Authorization": f"Bearer {key}",
    }


def fetch_editorial_content():
    supabase_url = os.environ["SUPABASE_URL"].rstrip("/")
    headers = get_headers()

    response = requests.get(
        f"{supabase_url}/rest/v1/content_classifications",
        headers=headers,
        params={
            "select": (
                "content_item_id,relevance,category,"
                "language,confidence,"
                "content_items("
                "id,title,url,content_type,published_at,"
                "game_id,games(slug,name)"
                ")"
            ),
            "relevance": "eq.core",
            "limit": "1000",
        },
        timeout=30,
    )

    response.raise_for_status()
    return response.json()


def fetch_latest_metrics(content_ids):
    if not content_ids:
        return {}

    supabase_url = os.environ["SUPABASE_URL"].rstrip("/")
    headers = get_headers()

    response = requests.get(
        f"{supabase_url}/rest/v1/metric_snapshots",
        headers=headers,
        params={
            "select": (
                "content_item_id,captured_at,"
                "views,likes,comments"
            ),
            "content_item_id": (
                f"in.({','.join(content_ids)})"
            ),
            "order": "captured_at.desc",
            "limit": "10000",
        },
        timeout=30,
    )

    response.raise_for_status()

    latest = {}

    for metric in response.json():
        content_id = metric["content_item_id"]

        if content_id not in latest:
            latest[content_id] = metric

    return latest


def build_editorial_report():
    classifications = fetch_editorial_content()

    content = [
        item["content_items"]
        for item in classifications
        if item.get("content_items")
    ]

    content_ids = [item["id"] for item in content]

    metrics = fetch_latest_metrics(content_ids)

    report = []
    categories = Counter()
    games = Counter()

    for classification in classifications:
        item = classification.get("content_items")

        if not item:
            continue

        game = item.get("games") or {}
        metric = metrics.get(item["id"], {})

        entry = {
            "content_id": item["id"],
            "title": item["title"],
            "url": item["url"],
            "game": game.get("slug", "unknown"),
            "game_name": game.get("name", "Unknown"),
            "category": classification["category"],
            "language": classification["language"],
            "confidence": classification["confidence"],
            "published_at": item["published_at"],
            "views": metric.get("views", 0),
            "likes": metric.get("likes", 0),
            "comments": metric.get("comments", 0),
            "metrics_captured_at": metric.get("captured_at"),
        }

        report.append(entry)

        categories[entry["category"]] += 1
        games[entry["game"]] += 1

    return {
        "total": len(report),
        "games": dict(games),
        "categories": dict(categories),
        "content": report,
    }


def main():
    print("Consultando conteúdos editoriais...")

    report = build_editorial_report()

    print(f"\nConteúdos core encontrados: {report['total']}")

    print("\nDistribuição por jogo:")
    for game, total in report["games"].items():
        print(f"- {game}: {total}")

    print("\nDistribuição por categoria:")
    for category, total in report["categories"].items():
        print(f"- {category}: {total}")

    print("\nPrimeiros conteúdos:")
    for item in report["content"][:10]:
        print(
            f"- [{item['game']}] "
            f"{item['title']} | "
            f"{item['category']} | "
            f"{item['views']} views"
        )


if __name__ == "__main__":
    main()
