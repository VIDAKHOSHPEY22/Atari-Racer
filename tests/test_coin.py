import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest
import pygame
from entities.coin import Coin
from core.settings import HEIGHT

def test_coin_initial_position():
    coin = Coin(300, 200)
    assert coin.x == 300
    assert coin.y < 0

def test_coin_update_moves_down():
    coin = Coin(300, 200)
    y_before = coin.y
    coin.update(0.1)
    assert coin.y > y_before

def test_coin_update_returns_false_when_on_screen():
    coin = Coin(300, 200)
    result = coin.update(0.01)
    assert result is False

def test_coin_update_returns_true_when_off_screen():
    coin = Coin(300, 200)
    coin.y = HEIGHT + 1
    result = coin.update(0.01)
    assert result is True

def test_coin_get_rect_centered_on_x():
    coin = Coin(300, 200)
    rect = coin.get_rect()
    assert rect.centerx == 300

def test_coin_get_rect_size():
    coin = Coin(300, 200)
    rect = coin.get_rect()
    assert rect.width == Coin.RADIUS * 2
    assert rect.height == Coin.RADIUS * 2

def test_coin_angle_changes_on_update():
    coin = Coin(300, 200)
    angle_before = coin.angle
    coin.update(0.1)
    assert coin.angle != angle_before

def test_coin_speed_affects_movement():
    coin_slow = Coin(300, 100)
    coin_fast = Coin(300, 500)
    coin_slow.update(0.1)
    coin_fast.update(0.1)
    assert coin_fast.y > coin_slow.y
