import pygame as pg
import math

_particles = []
_surf_cache = {}

def _get_surf(size, r, g, b, alpha):
    key = (size, r, g, b, alpha)
    if key not in _surf_cache:
        s = pg.Surface((size * 2, size * 2), pg.SRCALPHA)
        pg.draw.circle(s, (r, g, b, alpha), (size, size), size)
        _surf_cache[key] = s
    return _surf_cache[key]

def spawn(x, y, vx, vy, color, lifetime):
    _particles.append([x, y, vx, vy, color, lifetime, lifetime])

def spawn_burst(x, y, color, count, speed, lifetime):
    import random
    for _ in range(count):
        angle = random.uniform(0, math.pi * 2)
        spd = random.uniform(speed * 0.4, speed)
        spawn(x, y, math.cos(angle) * spd, math.sin(angle) * spd, color, lifetime)

def update_and_draw(surface, dt):
    keep = []
    for p in _particles:
        p[0] += p[2] * dt
        p[1] += p[3] * dt
        p[5] -= dt
        if p[5] > 0:
            ratio = p[5] / p[6]
            size = max(2, int(5 * ratio))
            alpha = int(255 * ratio)
            r, g, b = p[4]
            s = _get_surf(size, r, g, b, alpha)
            surface.blit(s, (int(p[0]) - size, int(p[1]) - size))
            keep.append(p)
    _particles.clear()
    _particles.extend(keep)

def spawn_sparks(x, y, count=24):
    """Bright, short-lived sparks used by collisions and near misses."""
    import random
    palette = ((255, 220, 90), (255, 145, 35), (235, 235, 245), (255, 70, 45))
    for _ in range(count):
        angle = random.uniform(0, math.tau)
        speed = random.uniform(130, 520)
        lifetime = random.uniform(0.18, 0.55)
        color = random.choice(palette)
        spawn(x, y, math.cos(angle) * speed, math.sin(angle) * speed, color, lifetime)

def clear():
    _particles.clear()
    _surf_cache.clear()
