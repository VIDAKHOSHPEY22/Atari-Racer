import pygame as pg
import random
import math
from core.settings import *
from utils.drawing import draw_car
from utils.helpers import clamp
from collections import namedtuple

_ObsSkin = namedtuple("_ObsSkin", "name body roof window wheel accent type")

_OBS_SKINS = [
    _ObsSkin("", (220, 70, 70), (160, 40, 40), (100, 130, 150), (25, 25, 25), (255, 120, 50), "sedan"),
    _ObsSkin("", (70, 200, 90), (40, 130, 55), (120, 180, 140), (25, 25, 25), (50, 255, 100), "sedan"),
    _ObsSkin("", (240, 170, 40), (170, 110, 20), (160, 180, 100), (25, 25, 25), (255, 220, 80), "suv"),
    _ObsSkin("", (160, 70, 220), (100, 40, 160), (120, 100, 180), (25, 25, 25), (200, 100, 255), "sedan"),
    _ObsSkin("", (60, 130, 240), (30, 80, 180), (140, 180, 220), (25, 25, 25), (80, 180, 255), "suv"),
    _ObsSkin("", (230, 210, 50), (160, 150, 20), (180, 200, 120), (25, 25, 25), (255, 240, 100), "sedan"),
]

class ObstacleCar:
    _cache = {}
    _MAX_CACHE = 32

    def __init__(self, lane, speed):
        self.width = 48
        self.height = random.choice([82, 88, 94])
        self.x = float(LANE_CENTERS[lane] - self.width // 2)
        self.y = float(-self.height - 10)
        self.speed = speed
        self.lane = lane
        self._skin = random.choice(_OBS_SKINS)

        key = (self._skin.body, self._skin.type, self.width, self.height)
        if key not in ObstacleCar._cache:
            if len(ObstacleCar._cache) >= ObstacleCar._MAX_CACHE:
                ObstacleCar._cache.pop(next(iter(ObstacleCar._cache)))
            s = pg.Surface((self.width + 8, self.height + 8), pg.SRCALPHA)
            draw_car(s, 4, 4, self.width, self.height, self._skin)
            ObstacleCar._cache[key] = s
        self._surf = ObstacleCar._cache[key]

    def update(self, dt):
        self.y += self.speed * dt
        return self.y > HEIGHT

    def draw(self, surface):
        surface.blit(self._surf, (int(self.x) - 4, int(self.y) - 4))

    def get_rect(self):
        return pg.Rect(int(self.x) + 4, int(self.y) + 4, self.width - 8, self.height - 8)


class Barrier:
    WIDTH, HEIGHT = 60, 20
    _surf = None

    def __init__(self, x, speed, lane=None):
        self.x = x
        self.y = float(-self.HEIGHT)
        self.speed = speed
        self.lane = lane
        if Barrier._surf is None:
            Barrier._surf = self._build_surf()

    @classmethod
    def _build_surf(cls):
        s = pg.Surface((cls.WIDTH, cls.HEIGHT), pg.SRCALPHA)
        pg.draw.rect(s, (200, 200, 210), (0, 0, cls.WIDTH, cls.HEIGHT), border_radius=3)
        for i in range(3):
            pg.draw.rect(s, ORANGE, (i * 20 + 2, 2, 14, cls.HEIGHT - 4), border_radius=2)
        return s

    def update(self, dt):
        self.y += self.speed * dt
        return self.y > HEIGHT

    def draw(self, surface):
        surface.blit(self.__class__._surf, (self.x, int(self.y)))

    def get_rect(self):
        return pg.Rect(self.x, self.y, self.WIDTH, self.HEIGHT)


class OilSlick:
    WIDTH, HEIGHT = 54, 28
    _surf_outer = None
    _surf_inner = None

    def __init__(self, x, speed, lane=None):
        self.x = x
        self.y = float(-self.HEIGHT)
        self.speed = speed
        self.lane = lane
        self.angle = 0.0
        if OilSlick._surf_outer is None:
            OilSlick._surf_outer = pg.Surface((self.WIDTH, self.HEIGHT), pg.SRCALPHA)
            OilSlick._surf_inner = pg.Surface((self.WIDTH - 10, self.HEIGHT - 6), pg.SRCALPHA)

    def update(self, dt):
        self.y += self.speed * dt
        self.angle += dt * 2.0
        return self.y > HEIGHT

    def draw(self, surface):
        t = self.angle
        c0 = (
            clamp(int(100 + 80 * math.sin(t)), 0, 255),
            clamp(int(50 + 80 * math.sin(t + 2.1)), 0, 255),
            clamp(int(150 + 80 * math.sin(t + 4.2)), 0, 255),
            200,
        )
        c1 = (
            clamp(int(200 + 80 * math.sin(t + 1.0)), 0, 255),
            clamp(int(100 + 80 * math.sin(t + 3.1)), 0, 255),
            clamp(int(50 + 80 * math.sin(t + 5.2)), 0, 255),
            180,
        )
        OilSlick._surf_outer.fill((0, 0, 0, 0))
        pg.draw.ellipse(OilSlick._surf_outer, c0, OilSlick._surf_outer.get_rect())
        surface.blit(OilSlick._surf_outer, (self.x, self.y))
        OilSlick._surf_inner.fill((0, 0, 0, 0))
        pg.draw.ellipse(OilSlick._surf_inner, c1, OilSlick._surf_inner.get_rect())
        surface.blit(OilSlick._surf_inner, (self.x + 5, self.y + 3))

    def get_rect(self):
        return pg.Rect(self.x, self.y, self.WIDTH, self.HEIGHT)


class Cone:
    WIDTH, HEIGHT = 24, 34
    _surf = None

    def __init__(self, x, speed, lane=None):
        self.x = float(x)
        self.y = float(-self.HEIGHT - 4)
        self.speed = speed
        self.lane = lane
        if Cone._surf is None:
            s = pg.Surface((self.WIDTH + 8, self.HEIGHT + 8), pg.SRCALPHA)
            pg.draw.polygon(s, (245, 105, 25), [(16, 2), (27, 37), (5, 37)])
            pg.draw.polygon(s, (255, 230, 190), [(13, 20), (22, 20), (24, 27), (11, 27)])
            pg.draw.ellipse(s, (35, 35, 35), (3, 35, 27, 7))
            Cone._surf = s

    def update(self, dt):
        self.y += self.speed * dt
        return self.y > HEIGHT

    def draw(self, surface):
        surface.blit(Cone._surf, (int(self.x) - 4, int(self.y) - 4))

    def get_rect(self):
        return pg.Rect(int(self.x) + 4, int(self.y) + 5, self.WIDTH - 8, self.HEIGHT - 7)


class SpeedBump:
    WIDTH, HEIGHT = 68, 18
    _surf = None

    def __init__(self, x, speed, lane=None):
        self.x = float(x)
        self.y = float(-self.HEIGHT - 4)
        self.speed = speed
        self.lane = lane
        self.phase = random.random() * math.tau
        if SpeedBump._surf is None:
            s = pg.Surface((self.WIDTH, self.HEIGHT + 8), pg.SRCALPHA)
            pg.draw.rect(s, (30, 30, 34), (0, 4, self.WIDTH, self.HEIGHT), border_radius=5)
            for i in range(6):
                x0 = 4 + i * 11
                pg.draw.polygon(s, (245, 190, 45), [(x0, 5), (x0 + 7, 5), (x0 + 1, 17), (x0 - 6, 17)])
            SpeedBump._surf = s

    def update(self, dt):
        self.y += self.speed * dt
        self.phase += dt * 5
        return self.y > HEIGHT

    def draw(self, surface):
        surface.blit(SpeedBump._surf, (int(self.x), int(self.y)))

    def get_rect(self):
        return pg.Rect(int(self.x) + 3, int(self.y) + 5, self.WIDTH - 6, self.HEIGHT - 3)
