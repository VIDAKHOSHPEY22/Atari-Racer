import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import tempfile
import pytest
from unittest.mock import patch, MagicMock

def make_manager():
    with patch('systems.achievements.load_stats', return_value={}), \
         patch('systems.achievements.load_achievements', return_value=set()):
        from systems.achievements import AchievementManager
        return AchievementManager()

def test_record_increments_stat():
    mgr = make_manager()
    mgr.record("coins_collected")
    assert mgr.stats["coins_collected"] == 1

def test_record_accumulates():
    mgr = make_manager()
    mgr.record("coins_collected", 5)
    mgr.record("coins_collected", 3)
    assert mgr.stats["coins_collected"] == 8

def test_set_stat_only_increases():
    mgr = make_manager()
    mgr.set_stat("high_score", 100)
    assert mgr.stats["high_score"] == 100
    mgr.set_stat("high_score", 50)
    assert mgr.stats["high_score"] == 100

def test_set_stat_increases_when_higher():
    mgr = make_manager()
    mgr.set_stat("high_score", 100)
    mgr.set_stat("high_score", 200)
    assert mgr.stats["high_score"] == 200

def test_first_coin_achievement_unlocked():
    mgr = make_manager()
    mgr.record("coins_collected")
    assert "first_coin" in mgr.unlocked

def test_achievement_added_to_pending():
    mgr = make_manager()
    mgr.record("coins_collected")
    assert len(mgr.pending) >= 1

def test_pop_pending_returns_achievement():
    mgr = make_manager()
    mgr.record("coins_collected")
    ach = mgr.pop_pending()
    assert ach is not None
    assert "id" in ach

def test_pop_pending_returns_none_when_empty():
    mgr = make_manager()
    result = mgr.pop_pending()
    assert result is None

def test_achievement_not_duplicated():
    mgr = make_manager()
    mgr.record("coins_collected")
    count_before = len(mgr.unlocked)
    mgr.record("coins_collected")
    assert len(mgr.unlocked) == count_before

def test_coin_100_achievement():
    mgr = make_manager()
    mgr.record("coins_collected", 100)
    assert "coin_100" in mgr.unlocked

def test_score_achievement():
    mgr = make_manager()
    mgr.set_stat("high_score", 500)
    assert "score_500" in mgr.unlocked

def test_save_calls_persistence(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    mgr = make_manager()
    mgr.record("coins_collected")
    mgr.save()
    assert os.path.exists(tmp_path / "stats.txt")
    assert os.path.exists(tmp_path / "achievements.txt")
