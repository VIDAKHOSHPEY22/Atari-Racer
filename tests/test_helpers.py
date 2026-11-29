import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.helpers import clamp, clamp_color, level_threshold, get_time_multiplier, lerp_color, distance

def test_clamp():
    assert clamp(5, 0, 10) == 5
    assert clamp(-1, 0, 10) == 0
    assert clamp(11, 0, 10) == 10
    assert clamp(0, 0, 10) == 0
    assert clamp(10, 0, 10) == 10

def test_clamp_boundary_exact_lo():
    assert clamp(0, 0, 10) == 0

def test_clamp_boundary_exact_hi():
    assert clamp(10, 0, 10) == 10

def test_clamp_color():
    assert clamp_color(300, -10, 150) == (255, 0, 150)
    assert clamp_color(100, 200, 50) == (100, 200, 50)
    assert clamp_color(-5, 256, 0) == (0, 255, 0)

def test_level_threshold():
    assert level_threshold(1) == 750
    assert level_threshold(2) == 1500
    assert level_threshold(3) == 2250
    assert level_threshold(4) == 3000
    assert level_threshold(5) == 3750

def test_get_time_multiplier():
    assert get_time_multiplier(0) == 1.0
    assert get_time_multiplier(29) == 1.0
    assert get_time_multiplier(30) == 1.5
    assert get_time_multiplier(59) == 1.5
    assert get_time_multiplier(60) == 2.0
    assert get_time_multiplier(89) == 2.0
    assert get_time_multiplier(90) == 2.5
    assert get_time_multiplier(119) == 2.5
    assert get_time_multiplier(120) == 3.0
    assert get_time_multiplier(149) == 3.0
    assert get_time_multiplier(150) == 4.0
    assert get_time_multiplier(999) == 4.0

def test_get_time_multiplier_boundary_30():
    assert get_time_multiplier(30) == 1.5

def test_get_time_multiplier_boundary_150():
    assert get_time_multiplier(150) == 4.0

def test_get_time_multiplier_large_value():
    assert get_time_multiplier(10000) == 4.0

def test_lerp_color_at_zero():
    result = lerp_color((0, 0, 0), (255, 255, 255), 0)
    assert result == (0, 0, 0)

def test_lerp_color_at_one():
    result = lerp_color((0, 0, 0), (255, 255, 255), 1)
    assert result == (255, 255, 255)

def test_lerp_color_at_half():
    result = lerp_color((0, 0, 0), (100, 200, 50), 0.5)
    assert result == (50, 100, 25)

def test_distance_same_point():
    assert distance(0, 0, 0, 0) == 0.0

def test_distance_horizontal():
    assert distance(0, 0, 3, 0) == 3.0

def test_distance_vertical():
    assert distance(0, 0, 0, 4) == 4.0

def test_distance_pythagorean():
    assert distance(0, 0, 3, 4) == 5.0

def test_distance_negative_coords():
    assert distance(-1, -1, 2, 3) == 5.0
