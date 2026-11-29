import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest
from utils.persistence import load_high_score, save_high_score, load_progress, save_progress, load_stats, save_stats, load_achievements, save_achievements

@pytest.fixture
def isolated_cwd(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    yield tmp_path

def test_high_score_save_load(isolated_cwd):
    save_high_score(250)
    assert load_high_score() == 250

def test_high_score_load_missing_file(isolated_cwd):
    assert load_high_score() == 0

def test_high_score_load_negative_is_clamped(isolated_cwd):
    with open("highscore.txt", "w") as f:
        f.write("-50")
    assert load_high_score() == 0

def test_high_score_load_invalid_contents(isolated_cwd):
    with open("highscore.txt", "w") as f:
        f.write("not a number")
    assert load_high_score() == 0

def test_progress_save_load(isolated_cwd):
    upgrades = {"speed": 3, "life": 1}
    save_progress(120, upgrades)
    wallet, loaded = load_progress()
    assert wallet == 120
    assert loaded == upgrades

def test_progress_load_missing_file(isolated_cwd):
    wallet, upgrades = load_progress()
    assert wallet == 0
    assert upgrades == {"speed": 0, "life": 0}

def test_progress_load_clamps_out_of_range_levels(isolated_cwd):
    with open("progress.txt", "w") as f:
        f.write("50,99,99")
    wallet, upgrades = load_progress()
    assert wallet == 50
    assert upgrades == {"speed": 5, "life": 2}

def test_progress_load_malformed_contents(isolated_cwd):
    with open("progress.txt", "w") as f:
        f.write("garbage")
    wallet, upgrades = load_progress()
    assert wallet == 0
    assert upgrades == {"speed": 0, "life": 0}

def test_save_and_load_stats(isolated_cwd):
    stats = {"coins_collected": 42, "runs_played": 7}
    save_stats(stats)
    loaded = load_stats()
    assert loaded == stats

def test_load_stats_missing_file(isolated_cwd):
    result = load_stats()
    assert result == {}

def test_load_stats_ignores_invalid_lines(isolated_cwd):
    with open("stats.txt", "w") as f:
        f.write("coins_collected=10\nbad_line\nruns_played=3\n")
    result = load_stats()
    assert result["coins_collected"] == 10
    assert result["runs_played"] == 3
    assert len(result) == 2

def test_load_stats_ignores_non_integer_values(isolated_cwd):
    with open("stats.txt", "w") as f:
        f.write("coins_collected=abc\nruns_played=5\n")
    result = load_stats()
    assert "coins_collected" not in result
    assert result["runs_played"] == 5

def test_save_and_load_achievements(isolated_cwd):
    unlocked = {"first_coin", "coin_100"}
    save_achievements(unlocked)
    loaded = load_achievements()
    assert loaded == unlocked

def test_load_achievements_missing_file(isolated_cwd):
    result = load_achievements()
    assert result == set()

def test_load_achievements_empty_file(isolated_cwd):
    with open("achievements.txt", "w") as f:
        f.write("")
    result = load_achievements()
    assert result == set()

def test_save_achievements_sorted(isolated_cwd):
    unlocked = {"zzz", "aaa", "mmm"}
    save_achievements(unlocked)
    with open("achievements.txt") as f:
        content = f.read()
    assert content == "aaa,mmm,zzz"

def test_stats_multiple_save_overwrites(isolated_cwd):
    save_stats({"coins_collected": 10})
    save_stats({"coins_collected": 99})
    loaded = load_stats()
    assert loaded["coins_collected"] == 99

def test_achievements_multiple_save_overwrites(isolated_cwd):
    save_achievements({"first_coin"})
    save_achievements({"first_coin", "coin_100"})
    loaded = load_achievements()
    assert "coin_100" in loaded
