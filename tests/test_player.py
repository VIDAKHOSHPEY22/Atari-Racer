import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest
import pygame
from entities.player import Player
from data.skins import Skin
from core.settings import ROAD_LEFT, ROAD_RIGHT

class MockKeys:
    def __init__(self, left=False, right=False):
        self._data = {
            pygame.K_LEFT: 1 if left else 0,
            pygame.K_RIGHT: 1 if right else 0,
        }
    def __getitem__(self, key):
        return self._data.get(key, 0)

@pytest.fixture
def skin():
    return Skin("Test", (255, 0, 0), (180, 0, 0), (100, 140, 160), (20, 20, 20), (255, 100, 0), "sedan")

@pytest.fixture
def player(skin):
    return Player(skin, speed_level=0)

def test_player_initial_position(player):
    expected_x = (800 // 2 - player.WIDTH // 2)
    assert player.x == expected_x
    assert player.y == (600 - player.HEIGHT - 30)

def test_player_movement_left(player):
    keys = MockKeys(left=True)
    player.update(0.1, keys)
    assert player.vel_x < 0
    assert player.x > ROAD_LEFT

def test_player_movement_right(player):
    keys = MockKeys(right=True)
    player.update(0.1, keys)
    assert player.vel_x > 0

def test_player_boost_application(player):
    player.apply_boost()
    assert player.boost_timer == 1.5
    assert player.boost_multiplier == 1.8

def test_player_speed_factor(player):
    assert player.get_speed_factor() == 1.0
    player.apply_boost()
    assert player.get_speed_factor() == 1.8
    skin2 = Skin("Test2", (0, 255, 0), (0, 180, 0), (100, 160, 120), (20, 20, 20), (0, 255, 100), "sedan")
    player2 = Player(skin2, speed_level=1)
    assert player2.get_speed_factor() == 1.0 + 0.04

def test_player_clamp_within_road(player):
    player.x = ROAD_LEFT - 10
    keys = MockKeys()
    player.update(0.1, keys)
    assert player.x >= ROAD_LEFT
    player.x = ROAD_RIGHT + 10
    player.update(0.1, keys)
    assert player.x <= ROAD_RIGHT - player.WIDTH

def test_boost_timer_decrements(player):
    player.apply_boost()
    player.update(0.5, MockKeys())
    assert player.boost_timer < 1.5

def test_boost_expires(player):
    player.apply_boost()
    player.update(2.0, MockKeys())
    assert player.boost_timer == 0
    assert player.boost_multiplier == 1.0

def test_no_boost_speed_factor_level_0(player):
    assert player.get_speed_factor() == 1.0

def test_speed_factor_with_level(skin):
    p = Player(skin, speed_level=3)
    assert abs(p.get_speed_factor() - (1.0 + 3 * 0.04)) < 1e-9

def test_speed_factor_during_boost(player):
    player.apply_boost()
    assert player.get_speed_factor() == 1.0 * 1.8

def test_apply_oil_sets_slide(player):
    player.apply_oil()
    assert player.slide_timer > 0
    assert player.slide_vel != 0

def test_apply_oil_lockout_prevents_reapplication(player):
    player.apply_oil()
    vel_after_first = player.slide_vel
    player.apply_oil()
    assert player.slide_vel == vel_after_first

def test_player_clamped_left(player):
    player.x = ROAD_LEFT - 100
    player.update(0.016, MockKeys())
    assert player.x >= ROAD_LEFT

def test_player_clamped_right(player):
    player.x = ROAD_RIGHT + 100
    player.update(0.016, MockKeys())
    assert player.x <= ROAD_RIGHT - player.WIDTH

def test_player_get_rect_smaller_than_sprite(player):
    rect = player.get_rect()
    assert rect.width < player.WIDTH
    assert rect.height < player.HEIGHT

def test_player_no_movement_vel_decays(player):
    player.vel_x = 400.0
    for _ in range(60):
        player.update(0.016, MockKeys())
    assert abs(player.vel_x) < 1.0

def test_rain_grip_penalty_reduces_acceleration(skin):
    p1 = Player(skin, speed_level=0)
    p2 = Player(skin, speed_level=0)
    keys = MockKeys(right=True)
    p1.update(0.1, keys, rain_grip_penalty=0.0)
    p2.update(0.1, keys, rain_grip_penalty=0.5)
    assert abs(p1.vel_x) > abs(p2.vel_x)
