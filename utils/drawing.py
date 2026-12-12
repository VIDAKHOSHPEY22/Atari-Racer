import pygame as pg
from utils.helpers import clamp_color

def draw_heart(surface, cx, cy, size, color):
    r = size // 2
    pg.draw.circle(surface, color, (cx - r // 2, cy), r // 2)
    pg.draw.circle(surface, color, (cx + r // 2, cy), r // 2)
    pg.draw.polygon(surface, color, [(cx - r, cy), (cx + r, cy), (cx, cy + int(r * 1.2))])

def draw_arrow(surface, cx, cy, size, color, direction):
    h = size // 2
    if direction == "left":
        pts = [(cx + h, cy - h), (cx + h, cy + h), (cx - h, cy)]
    else:
        pts = [(cx - h, cy - h), (cx - h, cy + h), (cx + h, cy)]
    pg.draw.polygon(surface, color, pts)

def draw_car(surface, x, y, w, h, skin, player=False):
    body = skin.body
    hi = clamp_color(body[0] + 45, body[1] + 45, body[2] + 45)
    sh = clamp_color(body[0] - 45, body[1] - 45, body[2] - 45)
    suv = skin.type == "suv"

    shadow = pg.Surface((w, h), pg.SRCALPHA)
    pg.draw.rect(shadow, (0, 0, 0, 80), shadow.get_rect(), border_radius=14)
    surface.blit(shadow, (x + 3, y + 4))

    for wx in (x - 3, x + w - 5):
        for wy in (y + 12, y + h - 30):
            pg.draw.rect(surface, skin.wheel, (wx, wy, 8, 18), border_radius=3)
            pg.draw.line(surface, (90, 90, 95), (wx + 3, wy + 3), (wx + 3, wy + 14), 2)

    top = 10 if suv else 17
    bottom = 7 if suv else 12
    shape = {
        "border_top_left_radius": top,
        "border_top_right_radius": top,
        "border_bottom_left_radius": bottom,
        "border_bottom_right_radius": bottom,
    }
    pg.draw.rect(surface, body, (x, y, w, h), **shape)
    pg.draw.rect(surface, sh, (x, y, w, h), 2, **shape)

    front = y + h * (24 if suv else 28) // 100
    roof_top = y + h * (37 if suv else 43) // 100
    roof_bottom = y + h * (77 if suv else 66) // 100
    rear = y + h * (87 if suv else 78) // 100

    mirror_y = roof_top - 7
    for mx in (x - 4, x + w - 4):
        pg.draw.ellipse(surface, body, (mx, mirror_y, 8, 5))
        pg.draw.ellipse(surface, sh, (mx, mirror_y, 8, 5), 1)

    for offset in (11, w - 12):
        pg.draw.line(surface, hi, (x + offset, y + 9), (x + offset, front - 4), 2)

    windshield = [(x + 6, front), (x + w - 7, front), (x + w - 11, roof_top), (x + 10, roof_top)]
    back_glass = [(x + 10, roof_bottom), (x + w - 11, roof_bottom), (x + w - 8, rear), (x + 7, rear)]
    for glass in (windshield, back_glass):
        pg.draw.polygon(surface, skin.window, glass)
        pg.draw.polygon(surface, sh, glass, 2)

    pg.draw.line(surface, (245, 250, 255), (x + 13, front + 3), (x + 20, roof_top - 3), 2)

    for sx in (x + 5, x + w - 9):
        pg.draw.rect(surface, skin.window, (sx, roof_top, 4, roof_bottom - roof_top), border_radius=2)
        pg.draw.line(surface, sh, (sx, (roof_top + roof_bottom) // 2), (sx + 3, (roof_top + roof_bottom) // 2), 2)

    pg.draw.rect(surface, skin.roof, (x + 10, roof_top, w - 20, roof_bottom - roof_top), border_radius=4)

    if suv:
        for rx in (x + 14, x + w - 16):
            pg.draw.line(surface, skin.accent, (rx, roof_top + 4), (rx, roof_bottom - 5), 2)
    else:
        pg.draw.rect(surface, skin.accent, (x + w // 2 - 3, y + 4, 6, front - y - 6), border_radius=2)

    for lx in (x + 6, x + w - 15):
        pg.draw.ellipse(surface, (255, 245, 190), (lx, y + 2, 9, 5))
        pg.draw.rect(surface, (230, 35, 35), (lx, y + h - 5, 9, 3), border_radius=1)

    if player:
        pg.draw.rect(surface, skin.accent, (x + 8, y + h - 10, w - 16, 3), border_radius=1)
