import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest
from entities.obstacles import ObstacleCar, Barrier, OilSlick
from core.settings import HEIGHT, LANE_CENTERS

def test_obstacle_car_initial_y_above_screen():
    car = ObstacleCar(0, 300)
    assert car.y < 0

def test_obstacle_car_lane_x_position():
    for lane in range(4):
        car = ObstacleCar(lane, 300)
        expected_x = LANE_CENTERS[lane] - car.width // 2
        assert car.x == expected_x

def test_obstacle_car_update_moves_down():
    car = ObstacleCar(0, 300)
    y_before = car.y
    car.update(0.1)
    assert car.y > y_before

def test_obstacle_car_update_returns_false_on_screen():
    car = ObstacleCar(0, 300)
    result = car.update(0.01)
    assert result is False

def test_obstacle_car_update_returns_true_off_screen():
    car = ObstacleCar(0, 300)
    car.y = HEIGHT + 1
    result = car.update(0.01)
    assert result is True

def test_obstacle_car_get_rect():
    car = ObstacleCar(0, 300)
    rect = car.get_rect()
    assert rect.width > 0
    assert rect.height > 0

def test_barrier_initial_y_above_screen():
    barrier = Barrier(200, 300)
    assert barrier.y < 0

def test_barrier_update_moves_down():
    barrier = Barrier(200, 300)
    y_before = barrier.y
    barrier.update(0.1)
    assert barrier.y > y_before

def test_barrier_update_returns_true_off_screen():
    barrier = Barrier(200, 300)
    barrier.y = HEIGHT + 1
    result = barrier.update(0.01)
    assert result is True

def test_barrier_get_rect_dimensions():
    barrier = Barrier(200, 300)
    rect = barrier.get_rect()
    assert rect.width == Barrier.WIDTH
    assert rect.height == Barrier.HEIGHT

def test_oil_slick_initial_y_above_screen():
    oil = OilSlick(200, 200)
    assert oil.y < 0

def test_oil_slick_update_moves_down():
    oil = OilSlick(200, 200)
    y_before = oil.y
    oil.update(0.1)
    assert oil.y > y_before

def test_oil_slick_update_returns_true_off_screen():
    oil = OilSlick(200, 200)
    oil.y = HEIGHT + 1
    result = oil.update(0.01)
    assert result is True

def test_oil_slick_get_rect_dimensions():
    oil = OilSlick(200, 200)
    rect = oil.get_rect()
    assert rect.width == OilSlick.WIDTH
    assert rect.height == OilSlick.HEIGHT

def test_oil_slick_angle_changes_on_update():
    oil = OilSlick(200, 200)
    angle_before = oil.angle
    oil.update(0.1)
    assert oil.angle != angle_before


def test_cone_moves_and_has_collision_rect():
    from entities.obstacles import Cone
    cone = Cone(200, 300)
    before = cone.y
    assert cone.update(0.1) is False
    assert cone.y > before
    assert cone.get_rect().width > 0
    assert cone.get_rect().height > 0


def test_speed_bump_moves_and_has_collision_rect():
    from entities.obstacles import SpeedBump
    bump = SpeedBump(200, 300)
    before = bump.y
    assert bump.update(0.1) is False
    assert bump.y > before
    assert bump.get_rect().width > 0
    assert bump.get_rect().height > 0
