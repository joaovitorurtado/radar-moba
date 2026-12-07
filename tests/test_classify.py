from radar_moba.classify import classify_content, classify_item


def test_classifies_gameplay():
    result = classify_content(
        title="League of Legends Ranked Gameplay Highlights"
    )
    assert result["category"] == "gameplay"
    assert result["relevance"] == "core"


def test_classifies_esports():
    result = classify_content(
        title="DreamLeague Season 30 - Day 6 - Full Show"
    )
    assert result["category"] == "esports"


def test_classifies_guides():
    result = classify_content(
        title="Dota 2 Beginner Guide and Tips"
    )
    assert result["category"] == "guides"


def test_classifies_peripheral_content():
    result = classify_content(
        title="TOP 5 Gaming Laptops for League of Legends"
    )
    assert result["category"] == "peripheral"
    assert result["relevance"] == "peripheral"
    assert result["relevant"] is False


def test_classifies_community_cover():
    result = classify_content(
        title="K/DA Firestarter Cover Español Latino League of Legends"
    )
    assert result["category"] == "community"


def test_classifies_news():
    result = classify_content(
        title="League of Legends Is Officially Coming to Roblox"
    )
    assert result["category"] == "news"


def test_classifies_meta_counter():
    result = classify_content(
        title="Is This the Best Nasus Counter in League of Legends?"
    )
    assert result["category"] == "meta"


def test_detects_live_format():
    result = classify_content(
        title="LIVE League of Legends Ranked Gameplay"
    )
    assert result["format"] == "live"
    assert result["category"] == "gameplay"


def test_detects_short_format():
    result = classify_content(
        title="Locke Solo Kills Morgana #shorts"
    )
    assert result["format"] == "short"


def test_detects_english_language():
    result = classify_content(
        title="The best gameplay highlights"
    )
    assert result["language"] == "en"


def test_detects_spanish_language():
    result = classify_content(
        title="Cómo SALÍ del BLOQUEO MENTAL"
    )
    assert result["language"] == "es"


def test_detects_korean_language():
    result = classify_content(
        title="2026 게이밍 노트북 추천 TOP5"
    )
    assert result["language"] == "ko"


def test_detects_russian_language():
    result = classify_content(
        title="Как запустить игру в соло"
    )
    assert result["language"] == "ru"


def test_preserves_existing_metadata():
    item = {
        "title": "Dota 2 Gameplay Highlights",
        "metadata": {
            "description": "Amazing match",
            "tags": ["Dota 2", "Gameplay"],
            "thumbnail": "https://example.com/image.jpg",
        },
    }

    result = classify_item(item)

    assert result["description"] == "Amazing match"
    assert result["tags"] == ["Dota 2", "Gameplay"]
    assert result["thumbnail"] == "https://example.com/image.jpg"
    assert "editorial" in result


def test_classifies_spanish_tournament():
    result = classify_content(
        title="RANK 1 YI de LAN en TORNEO Maestro Yi"
    )
    assert result["category"] == "esports"


def test_classifies_spanish_patch_news():
    result = classify_content(
        title="Todos los Nuevos Cambios del Parche 26.24"
    )
    assert result["category"] == "news"


def test_classifies_russian_guide():
    result = classify_content(
        title="обучение в дота 2"
    )
    assert result["category"] == "guides"


def test_classifies_russian_funny_moments():
    result = classify_content(
        title="САМЫЕ СМЕШНЫЕ МОМЕНТЫ ПО DOTA 2"
    )
    assert result["category"] == "community"


def test_classifies_gameplay_matchup():
    result = classify_content(
        title="Riven vs Renekton - League Of Legends #shorts"
    )
    assert result["category"] == "gameplay"
    assert result["format"] == "short"


def test_classifies_deadlock_patch():
    result = classify_content(
        title="Most recent deadlock patch update"
    )
    assert result["category"] == "news"


def test_classifies_deadlock_dubbing():
    result = classify_content(
        title="Teaser de Dublagem do Bebop Deadlock"
    )
    assert result["category"] == "community"


def test_classifies_esports_players():
    result = classify_content(
        title="Keria Peyz T1 League of Legends"
    )
    assert result["category"] == "esports"

def test_tournament_title_takes_priority_over_guides():
    result = classify_content(
        title="RANK 1 YI de LAN en TORNEO",
        description="Guide and tutorial for Master Yi",
    )
    assert result["category"] == "esports"


def test_nasus_counter_is_meta():
    result = classify_content(
        title="IS THIS THE BEST NASUS COUNTER IN LEAGUE OF LEGENDS?"
    )
    assert result["category"] == "meta"

