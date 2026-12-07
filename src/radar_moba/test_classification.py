
from __future__ import annotations

import json
import os
from collections import Counter

import requests

from radar_moba.classify import classify_item


def main():
    supabase_url = os.environ["SUPABASE_URL"].rstrip("/")
    supabase_key = os.environ["SUPABASE_SECRET_KEY"]

    response = requests.get(
        f"{supabase_url}/rest/v1/content_items",
        headers={
            "apikey": supabase_key,
            "Authorization": f"Bearer {supabase_key}",
        },
        params={
            "select": "id,title,metadata",
            "limit": "1000",
            "order": "published_at.desc",
        },
        timeout=30,
    )

    response.raise_for_status()
    items = response.json()

    categories = Counter()
    relevance = Counter()
    results = []

    for item in items:
        classified = classify_item(item)
        editorial = classified["editorial"]

        categories[editorial["category"]] += 1
        relevance[editorial["relevance"]] += 1

        results.append({
            "title": item.get("title"),
            "category": editorial["category"],
            "relevance": editorial["relevance"],
            "language": editorial["language"],
            "confidence": editorial["confidence"],
        })

    print(f"\nTotal de vídeos analisados: {len(items)}")

    print("\nCategorias:")
    print(json.dumps(categories, indent=2, ensure_ascii=False))

    print("\nRelevância:")
    print(json.dumps(relevance, indent=2, ensure_ascii=False))

    print("\nExemplos classificados:")
    for item in results[:20]:
        print(json.dumps(item, ensure_ascii=False))

    print("\nVídeos que precisam de revisão:")

    review_items = [
        item for item in results
        if item["relevance"] == "review"
    ]

    for item in review_items:
        print(f"- {item['title']}")

    print(f"\nTotal para revisão: {len(review_items)}")


if __name__ == "__main__":
    main()
