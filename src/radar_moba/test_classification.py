
from __future__ import annotations

import json
import os
from collections import Counter

import requests

from radar_moba.classify import classify_item


CLASSIFIER_VERSION = "rules-v1"
BATCH_SIZE = 100


def get_headers(supabase_key: str) -> dict:
    return {
        "apikey": supabase_key,
        "Authorization": f"Bearer {supabase_key}",
        "Content-Type": "application/json",
    }


def fetch_content_items(
    supabase_url: str,
    headers: dict,
) -> list[dict]:
    items = []
    offset = 0
    limit = 1000

    while True:
        response = requests.get(
            f"{supabase_url}/rest/v1/content_items",
            headers=headers,
            params={
                "select": "id,title,metadata",
                "limit": limit,
                "offset": offset,
                "order": "published_at.desc",
            },
            timeout=30,
        )

        response.raise_for_status()
        batch = response.json()

        items.extend(batch)

        if len(batch) < limit:
            break

        offset += limit

    return items


def save_classifications(
    supabase_url: str,
    headers: dict,
    classifications: list[dict],
) -> int:
    saved = 0

    for start in range(0, len(classifications), BATCH_SIZE):
        batch = classifications[start:start + BATCH_SIZE]

        response = requests.post(
            f"{supabase_url}/rest/v1/content_classifications",
            headers={
                **headers,
                "Prefer": "resolution=merge-duplicates,return=minimal",
            },
            params={
                "on_conflict": "content_item_id",
            },
            json=batch,
            timeout=30,
        )

        response.raise_for_status()
        saved += len(batch)

    return saved


def main():
    supabase_url = os.environ["SUPABASE_URL"].rstrip("/")
    supabase_key = os.environ["SUPABASE_SECRET_KEY"]

    headers = get_headers(supabase_key)

    print("Buscando vídeos no Supabase...")

    items = fetch_content_items(
        supabase_url,
        headers,
    )

    print(f"Vídeos encontrados: {len(items)}")

    categories = Counter()
    relevance = Counter()
    results = []
    classifications = []

    print("\nClassificando vídeos...")

    for item in items:
        classified = classify_item(item)
        editorial = classified["editorial"]

        categories[editorial["category"]] += 1
        relevance[editorial["relevance"]] += 1

        classifications.append({
            "content_item_id": item["id"],
            "relevant": editorial["relevant"],
            "relevance": editorial["relevance"],
            "category": editorial["category"],
            "format": editorial["format"],
            "language": editorial["language"],
            "confidence": editorial["confidence"],
            "classifier_version": CLASSIFIER_VERSION,
            "classified_at": editorial["classified_at"],
            "raw_result": editorial,
        })

        results.append({
            "title": item.get("title"),
            "category": editorial["category"],
            "relevance": editorial["relevance"],
            "language": editorial["language"],
            "confidence": editorial["confidence"],
        })

    print("\nSalvando classificações no Supabase...")

    saved = save_classifications(
        supabase_url,
        headers,
        classifications,
    )

    print(f"Classificações gravadas/atualizadas: {saved}")

    print(f"\nTotal de vídeos analisados: {len(items)}")

    print("\nCategorias:")
    print(json.dumps(
        categories,
        indent=2,
        ensure_ascii=False,
    ))

    print("\nRelevância:")
    print(json.dumps(
        relevance,
        indent=2,
        ensure_ascii=False,
    ))

    print("\nExemplos classificados:")

    for item in results[:20]:
        print(json.dumps(item, ensure_ascii=False))

    review_items = [
        item for item in results
        if item["relevance"] == "review"
    ]

    print("\nVídeos que precisam de revisão:")

    for item in review_items:
        print(f"- {item['title']}")

    print(f"\nTotal para revisão: {len(review_items)}")
    print("\nProcesso de classificação concluído!")


if __name__ == "__main__":
    main()
