import pygame as pg
import random
import math
from core.settings import *
from utils.helpers import clamp

class Road:
    STRIPE_W = 10
    STRIPE_H = 60
    STRIPE_GAP = 100
    LANE_DIVIDERS = [lc - 8 for lc in LANE_CENTERS]
    RUMBLE_W = 18
    RUMBLE_PERIOD = 40

    _base_surf = None

    def __init__(self, scroll_speed):
        self.scroll = 0.0
        self.scroll_speed = scroll_speed
        self._stripe_offset = 0
        self._period = self.STRIPE_H + self.STRIPE_GAP

        if Road._base_surf is None:
            Road._base_surf = self._build_base()
        self._base = Road._base_surf
        self._stripe_surf = self._build_stripe_surf()

    @classmethod
    def _build_base(cls):
        disp = pg.display.get_surface()
        grass = pg.Surface((ROAD_LEFT, HEIGHT), 0, disp)
        grass.fill(GRASS_COLOR)
        rng = random.Random(42)
        for _ in range(300):
            gx = rng.randint(0, ROAD_LEFT - 4)
            gy = rng.randint(0, HEIGHT - 6)
            shade = rng.randint(-20, 20)
            col = tuple(clamp(GRASS_COLOR[i] + shade, 0, 255) for i in range(3))
            pg.draw.rect(grass, col, (gx, gy, rng.randint(2, 6), rng.randint(3, 8)))

        s = pg.Surface((WIDTH, HEIGHT), 0, disp)
        s.blit(grass, (0, 0))
        s.blit(pg.transform.flip(grass, True, False), (ROAD_RIGHT, 0))

        pg.draw.rect(s, SHOULDER_COLOR, (ROAD_LEFT - 22, 0, 22, HEIGHT))
        pg.draw.rect(s, SHOULDER_COLOR, (ROAD_RIGHT, 0, 22, HEIGHT))

        road_w = ROAD_RIGHT - ROAD_LEFT
        road_surface = pg.Surface((road_w, HEIGHT), 0, disp)
        base_intensity = 35
        stripe_count = 10
        stripe_h = HEIGHT // stripe_count
        for i in range(stripe_count + 1):
            intensity = base_intensity + int(10 * math.sin(i / stripe_count * math.pi * 2))
            y0 = i * stripe_h
            y1 = min(y0 + stripe_h, HEIGHT)
            pg.draw.rect(road_surface, (intensity, intensity, intensity + 5),
                        (0, y0, road_w, y1 - y0))

        s.blit(road_surface, (ROAD_LEFT, 0))

        pg.draw.line(s, (255, 255, 100), (ROAD_LEFT, 0), (ROAD_LEFT, HEIGHT), 4)
        pg.draw.line(s, (255, 255, 100), (ROAD_RIGHT, 0), (ROAD_RIGHT, HEIGHT), 4)

        return s

    def _build_stripe_surf(self):
        period = self.STRIPE_H + self.STRIPE_GAP
        s = pg.Surface((WIDTH, period), pg.SRCALPHA)

        glow = pg.Surface((self.STRIPE_W + 4, self.STRIPE_H), pg.SRCALPHA)
        pg.draw.rect(glow, (100, 100, 150, 80), (0, 0, self.STRIPE_W + 4, self.STRIPE_H), border_radius=3)
        for lx in self.LANE_DIVIDERS:
            s.blit(glow, (lx - 2, 0))
            pg.draw.rect(s, (180, 180, 200), (lx, 0, self.STRIPE_W, self.STRIPE_H), border_radius=2)

        return s

    def update(self, dt):
        self.scroll = (self.scroll + self.scroll_speed * dt) % self._period
        self._stripe_offset = int(self.scroll)

    def draw(self, surface):
        surface.blit(self._base, (0, 0))

        elapsed = pg.time.get_ticks() / 1000
        pulse = abs(math.sin(elapsed * 10))
        rumble_offset = self.scroll % self.RUMBLE_PERIOD
        half = self.RUMBLE_PERIOD // 2

        col0 = (
            min(RED[0] + int(50 * pulse), 255),
            min(RED[1] + int(50 * pulse), 255),
            min(RED[2] + int(50 * pulse), 255),
        )
        col1 = (
            min(255, 255),
            min(200 + int(50 * pulse), 255),
            min(100 + int(50 * pulse), 255),
        )
        rumble_colors = (col0, col1)

        left_x = ROAD_LEFT - self.RUMBLE_W - 22
        right_x = ROAD_RIGHT + 22

        for i in range(HEIGHT // self.RUMBLE_PERIOD + 2):
            ry = int(i * self.RUMBLE_PERIOD - rumble_offset)
            col = rumble_colors[i % 2]
            pg.draw.rect(surface, col, (left_x, ry, self.RUMBLE_W, half))
            pg.draw.rect(surface, col, (right_x, ry, self.RUMBLE_W, half))

        y = -self._period + self._stripe_offset
        while y < HEIGHT:
            surface.blit(self._stripe_surf, (0, y))
            y += self._period
