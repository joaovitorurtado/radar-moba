from radar_moba.validate_config import load_config


def test_config_has_three_initial_games():
    config = load_config()

    assert {game["slug"] for game in config["games"]} == {
        "dota-2",
        "deadlock",
        "league-of-legends",
    }


def test_collection_runs_every_12_hours():
    config = load_config()

    assert config["collection"]["frequency_hours"] == 12
