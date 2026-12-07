from __future__ import annotations

import re
from datetime import datetime, timezone


CATEGORIES = {
    "peripheral": [
        "gaming laptop", "gaming laptops",
        "gaming mouse", "gaming mice",
        "gaming keyboard", "gaming keyboards",
        "headset review", "pc build", "hardware review",
    ],
    "community": [
        "cover", "fan made", "fanmade", "cosplay",
        "meme", "reaction", "community",
        "music video", "song", "parody",
    ],
    "news": [
        "patch notes", "new patch", "game update",
        "dev update", "announced", "announcement",
        "revealed", "release date", "coming to",
        "officially coming", "new champion",
        "new hero", "new season",
    ],
    "meta": [
        "tier list", "build", "counter",
        "best champions", "best heroes",
        "win rate", "pick rate", "ban rate",
        "meta", "strongest champion",
        "strongest hero",
    ],
    "guides": [
        "guide", "tutorial", "how to",
        "tips", "beginner", "explained",
        "learn", "strategy", "how to play",
    ],
    "gameplay": [
        "gameplay", "highlight", "highlights",
        "ranked", "solo queue", "soloq",
        "match", "clutch", "montage",
        "funny moments", "plays", "solo kill",
        "solo kills", "kills", "game moment",
        "support gameplay", "road to master",
    ],
    "esports": [
        "esports", "e sports",
        "tournament", "championship",
        "competitive", "worlds",
        "dreamleague", "major",
        "roster", "pro player",
        "lcs", "lec", "lpl", "lck",
        "world championship",
        "group stage", "grand final",
        "playoffs",
    ],
}

CATEGORY_PRIORITY = [
    "community",
    "news",
    "meta",
    "guides",
    "gameplay",
    "esports",
]


CATEGORIES = {
    "peripheral": [
        "gaming laptop", "gaming laptops",
        "gaming mouse", "gaming mice",
        "gaming keyboard", "gaming keyboards",
        "headset review", "pc build", "hardware review",
    ],

    "community": [
        "cover", "fan made", "fanmade", "cosplay",
        "meme", "memes", "reaction", "community",
        "music video", "song", "parody",
        "funny moments", "most funny moments",
        "momentos engraçados", "momentos mas divertidos",
        "смешные моменты",
        "dublagem", "fandublagem",
        "história completa", "historia completa",
        "lore", "characters i would want to see",
        "personagens que eu gostaria",
        "soundtrack", "composer",
        "plagios", "plagios de sus juegos",
        "comedy", "couple",
        "what if", "wishlist",
    ],

    "news": [
        "patch notes", "patch update", "new patch",
        "game update", "dev update",
        "update broke", "recent patch",
        "announced", "announcement", "revealed",
        "release date", "coming to",
        "officially coming", "new champion",
        "new hero", "new season",
        "parche", "parche nuevo",
        "cambios del parche",
        "actualización", "actualizacion",
        "nueva actualización", "nuevo parche",
        "atualização", "atualizacao",
        "mudanças do patch", "novo patch",
        "обновление", "патч",
    ],

    "meta": [
        "tier list", "build", "counter",
        "best champions", "best heroes",
        "win rate", "pick rate", "ban rate",
        "meta", "strongest champion",
        "strongest hero",
    ],

    "guides": [
        "guide", "tutorial", "how to",
        "tips", "beginner", "explained",
        "learn", "strategy", "how to play",
        "bloqueo mental", "mental block",
        "cómo salir", "como salir",
        "cómo jugar", "como jogar",
        "como jogar", "dicas",
        "обучение", "гайд",
        "как запустить", "как играть",
        "abilities", "what abilities",
        "how to use",
    ],

    "gameplay": [
        "gameplay", "highlight", "highlights",
        "ranked", "solo queue", "soloq",
        "match", "clutch", "montage",
        "plays", "solo kill", "solo kills",
        "kills", "game moment", "game moments",
        "support gameplay", "road to master",
        "triple kill", "quadra kill", "penta kill",
        "mechanics", "fight", "teamfight",
        "vs", "versus", "clips",
        "gameplay clips", "moments",
        "im loving", "estou amando",
        "meu shiv", "ficou imortal",
        "ela esperou", "se vingar",
        "staying alive",
    ],

    "esports": [
        "esports", "e sports",
        "tournament", "championship",
        "competitive", "worlds",
        "dreamleague", "major",
        "roster", "pro player",
        "lcs", "lec", "lpl", "lck",
        "world championship",
        "group stage", "grand final",
        "playoffs", "torneo", "torneio",
        "campeonato", "cblol",
        "lolesports", "pro team",
        "t1", "keria", "peyz",
    ],
}


LIVE_MARKERS = [
    "live", "stream", "livestream",
    "live stream", "ao vivo",
]

SHORT_MARKERS = [
    "#shorts", "shorts", "short video",
]

LANGUAGE_MARKERS = {
    "pt": [
        "como", "melhor", "novo",
        "jogando", "partida", "dicas",
        "campeonato", "ao vivo",
    ],
    "es": [
        "cómo", "mejor", "nuevo",
        "jugando", "partida", "consejos",
        "campeonato", "español", "día",
    ],
    "en": [
        "the", "best", "new",
        "gameplay", "how to", "guide",
        "highlights", "ranked",
    ],
    "de": [
        "deutsch", "neues", "beste",
        "wie", "spiel", "spielen",
    ],
}


def normalize(text: str) -> str:
    text = text.lower()
    text = re.sub(
        r"[^a-záàâãéèêíïóôõöúçñüßа-яё가-힣0-9\s]",
        " ",
        text,
    )
    return f" {re.sub(r'\s+', ' ', text).strip()} "


def detect_language(text: str) -> str:
    raw = text.lower()

    if re.search(r"[\uac00-\ud7af]", raw):
        return "ko"

    if re.search(r"[\u0400-\u04ff]", raw):
        return "ru"

    normalized = normalize(raw)

    if any(word in normalized for word in [
        " español ", " cómo ", " jugando ",
        " consejos ", " día ",
    ]):
        return "es"

    if any(word in normalized for word in [
        " português ", " brasileiro ",
        " jogando ", " campeonato ",
        " dicas ", " melhor ",
    ]):
        return "pt"

    if " deutsch " in normalized:
        return "de"

    scores = {
        language: sum(
            f" {marker} " in normalized
            for marker in markers
        )
        for language, markers in LANGUAGE_MARKERS.items()
    }

    best_language = max(scores, key=scores.get)

    if scores[best_language] == 0:
        return "unknown"

    return best_language


def detect_format(text: str) -> str:
    normalized = normalize(text)

    if any(
        f" {marker} " in normalized
        for marker in LIVE_MARKERS
    ):
        return "live"

    if any(
        marker in normalized
        for marker in SHORT_MARKERS
    ):
        return "short"

    return "video"



def classify_content(
    title: str,
    description: str = "",
    tags: list[str] | None = None,
) -> dict:
    tags = tags or []

    normalized_title = normalize(title)
    text = normalize(
        f"{title} {description} {' '.join(tags)}"
    )

    peripheral_score = sum(
        f" {term} " in text
        for term in CATEGORIES["peripheral"]
    )

    scores = {
        category: sum(
            f" {term} " in text
            for term in terms
        )
        for category, terms in CATEGORIES.items()
        if category != "peripheral"
    }

    # Evidências fortes no título têm prioridade.
    esports_title_markers = [
        "tournament", "torneo", "torneio",
        "championship", "campeonato",
        "grand final", "playoffs",
        "dreamleague", "worlds",
        "cblol", "lolesports",
    ]

    if any(
        f" {term} " in normalized_title
        for term in esports_title_markers
    ):
        scores["esports"] += 3

    # Evidências de meta no título.
    meta_title_markers = [
        "counter", "tier list", "win rate",
        "pick rate", "ban rate",
    ]

    if any(
        f" {term} " in normalized_title
        for term in meta_title_markers
    ):
        scores["meta"] += 3

    best_category = max(
        CATEGORY_PRIORITY,
        key=lambda category: (
            scores[category],
            -CATEGORY_PRIORITY.index(category),
        ),
    )

    best_score = scores[best_category]

    if peripheral_score > 0 and peripheral_score >= best_score:
        relevance = "peripheral"
        category = "peripheral"
        confidence = 0.85

    elif best_score > 0:
        relevance = "core"
        category = best_category
        confidence = min(0.95, 0.65 + best_score * 0.10)

    else:
        relevance = "review"
        category = "uncategorized"
        confidence = 0.40

    return {
        "relevant": relevance == "core",
        "relevance": relevance,
        "category": category,
        "format": detect_format(
            f"{title} {description} {' '.join(tags)}"
        ),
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
