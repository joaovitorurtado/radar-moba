from __future__ import annotations

import re
from datetime import datetime, timezone


CATEGORIES = {
    "gameplay": [
        "gameplay", "highlight", "highlights", "ranked",
        "solo queue", "soloq", "match", "clutch",
        "montage", "funny moments", "plays",
    ],
    "esports": [
        "esports", "tournament", "championship",
        "competitive", "worlds", "major", "league",
        "roster", "pro player", "team",
    ],
    "meta": [
        "tier list", "build", "counter", "best champions",
        "best heroes", "meta", "patch analysis",
        "win rate", "pick rate",
    ],
    "guides": [
        "guide", "tutorial", "how to", "tips",
        "beginner", "explained", "learn", "strategy",
    ],
    "news": [
        "patch notes", "update", "new patch",
        "announced", "announcement", "revealed",
        "release date", "dev update",
    ],
    "community": [
        "meme", "reaction", "funny", "community",
        "fan made", "cover", "cosplay",
    ],
    "peripheral": [
    "gaming laptop", "gaming laptops",
    "gaming mouse", "gaming mice",
    "gaming keyboard", "gaming keyboards",
    "headset review", "pc build", "hardware review",
    ],
}

LANGUAGE_MARKERS = {
    "pt": [" de ", " para ", " como ", " melhor ", " novo "],
    "es": [" de ", " para ", " cómo ", " mejor ", " nuevo "],
    "en": [" the ", " how to ", " best ", " new ", " gameplay "],
    "de": [" der ", " die ", " das ", " wie ", " neues "],
}


def normalize(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-záàâãéèêíïóôõöúçñü0-9\s]", " ", text)
    return f" {re.sub(r'\s+', ' ', text).strip()} "


def detect_language(text: str) -> str:
    normalized = normalize(text)

    scores = {
        language: sum(
            marker in normalized
            for marker in markers
        )
        for language, markers in LANGUAGE_MARKERS.items()
    }

    best_language = max(scores, key=scores.get)

    if scores[best_language] == 0:
        return "unknown"

    return best_language


def classify_content(
    title: str,
    description: str = "",
    tags: list[str] | None = None,
) -> dict:
    tags = tags or []

    text = normalize(
        f"{title} {description} {' '.join(tags)}"
    )

    peripheral_score = sum(
        term in text for term in CATEGORIES["peripheral"]
    )

    scores = {
        category: sum(
            term in text for term in terms
        )
        for category, terms in CATEGORIES.items()
        if category != "peripheral"
    }

    best_category = max(scores, key=scores.get)
    best_score = scores[best_category]

    if peripheral_score > best_score:
        relevance = "peripheral"
        category = "peripheral"
        confidence = 0.85
    elif best_score > 0:
        relevance = "core"
        category = best_category
        confidence = min(0.95, 0.60 + best_score * 0.10)
    else:
        relevance = "review"
        category = "uncategorized"
        confidence = 0.40

    return {
        "relevant": relevance == "core",
        "relevance": relevance,
        "category": category,
        "language": detect_language(
            f"{title} {description}"
        ),
        "confidence": round(confidence, 2),
        "classified_at": datetime.now(
            timezone.utc
        ).isoformat(),
    }


def classify_item(item: dict) -> dict:
    metadata = item.get("metadata") or {}

    if not isinstance(metadata, dict):
        metadata = {}

    tags = metadata.get("tags") or []
    description = metadata.get("description") or ""

    editorial = classify_content(
        title=item.get("title", ""),
        description=description,
        tags=tags,
    )

    return {
        **metadata,
        "editorial": editorial,
    }
