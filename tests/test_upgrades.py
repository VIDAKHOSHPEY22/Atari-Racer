import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from data.upgrades import (
    upgrade_speed_cost,
    upgrade_life_cost,
    UPGRADE_SPEED_MAX_LEVEL,
    UPGRADE_SPEED_COST_BASE,
    UPGRADE_SPEED_COST_STEP,
    UPGRADE_LIFE_MAX_LEVEL,
    UPGRADE_LIFE_COST_BASE,
    UPGRADE_LIFE_COST_STEP,
)

def test_upgrade_speed_cost_level_0():
    assert upgrade_speed_cost(0) == UPGRADE_SPEED_COST_BASE

def test_upgrade_speed_cost_level_1():
    assert upgrade_speed_cost(1) == UPGRADE_SPEED_COST_BASE + UPGRADE_SPEED_COST_STEP

def test_upgrade_speed_cost_all_levels():
    for level in range(UPGRADE_SPEED_MAX_LEVEL):
        expected = UPGRADE_SPEED_COST_BASE + level * UPGRADE_SPEED_COST_STEP
        assert upgrade_speed_cost(level) == expected

def test_upgrade_life_cost_level_0():
    assert upgrade_life_cost(0) == UPGRADE_LIFE_COST_BASE

def test_upgrade_life_cost_level_1():
    assert upgrade_life_cost(1) == UPGRADE_LIFE_COST_BASE + UPGRADE_LIFE_COST_STEP

def test_upgrade_life_cost_all_levels():
    for level in range(UPGRADE_LIFE_MAX_LEVEL):
        expected = UPGRADE_LIFE_COST_BASE + level * UPGRADE_LIFE_COST_STEP
        assert upgrade_life_cost(level) == expected

def test_upgrade_speed_max_level_value():
    assert UPGRADE_SPEED_MAX_LEVEL == 5

def test_upgrade_life_max_level_value():
    assert UPGRADE_LIFE_MAX_LEVEL == 2
