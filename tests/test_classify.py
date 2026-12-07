from radar_moba.classify import classify_content, classify_item


def test_classifies_gameplay():
    result = classify_content(
        title="League of Legends Ranked Gameplay Highlights"
    )

    assert result["category"] == "gameplay"
    assert result["relevance"] == "core"


def test_classifies_esports():
    result = classify_content(
        title="League of Legends World Championship"
    )

    assert result["category"] == "esports"
    assert result["relevance"] == "core"


def test_classifies_guides():
    result = classify_content(
        title="Dota 2 Beginner Guide and Tips"
    )

    assert result["category"] == "guides"
    assert result["relevance"] == "core"


def test_classifies_peripheral_content():
    result = classify_content(
        title="TOP 5 Gaming Laptops for League of Legends"
    )

    assert result["category"] == "peripheral"
    assert result["relevance"] == "peripheral"
    assert result["relevant"] is False


def test_detects_english_language():
    result = classify_content(
        title="The best gameplay highlights"
    )

    assert result["language"] == "en"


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
