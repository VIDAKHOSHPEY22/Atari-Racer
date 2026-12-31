import math
import pygame as pg
from core.settings import *
from data.skins import CAR_SKINS
from data.upgrades import (
    UPGRADE_SPEED_MAX_LEVEL, UPGRADE_SPEED_STEP, UPGRADE_LIFE_MAX_LEVEL,
    upgrade_speed_cost, upgrade_life_cost,
)
from ui.button import Button
from utils.drawing import draw_car, draw_arrow

class MenuRenderer:
    BG_COLOR = (30, 32, 36)
    CARD_W = 480
    CARD_H = 140
    CARD_Y = (140, 300)
    PANEL_Y = 70
    PANEL_W = 580
    PANEL_PAD = 18
    GAP = 18
    PREVIEW_W = 110
    PREVIEW_H = 120
    SLIDE_MS = 120
    TEXT_CACHE_MAX = 160

    def __init__(self, fonts):
        self.fonts = fonts
        self.selected_skin = 0
        self._text_cache = {}
        self._target = 0
        self._from = 0.0
        self.dot_from = 0.0
        self.slide_start = -1000
        self._init_layout()
        self._init_buttons()
        self._init_surfaces()

    def _init_layout(self):
        f_main, f_small, f_tiny = self.fonts
        heights = [
            f_small.get_height(), 1, self.PREVIEW_H, f_small.get_height(), 10,
            1, f_small.get_height(), 1, 48, 38, f_tiny.get_height(),
        ]
        self.panel_h = self.PANEL_PAD * 2 + sum(heights) + self.GAP * (len(heights) - 1)
        y = self.PANEL_Y + self.PANEL_PAD
        ys = []
        for h in heights:
            ys.append(y)
            y += h + self.GAP
        (self.label_y, self.div1_y, self.preview_y, self.name_y, dots_top,
         self.div2_y, self.stats_y, self.div3_y, self.play_y, self.garage_y,
         self.hint_y) = ys
        self.dots_y = dots_top + 5

    def _init_buttons(self):
        btn_w = min(200, max(160, WIDTH // 5))
        cx = WIDTH // 2

        self.btn_play = Button(cx - 110, self.play_y, 220, 48, "START RACE")
        self.btn_garage = Button(cx - 70, self.garage_y, 140, 38, "GARAGE", (60, 60, 110))
        self.btn_garage_back = Button(cx - btn_w // 2, 490, btn_w, 44, "BACK")

        self.btn_upgrade_speed = Button(cx - 220, self.CARD_Y[0] + 76, 440, 48, "")
        self.btn_upgrade_life = Button(cx - 220, self.CARD_Y[1] + 76, 440, 48, "")

        arrow_y = self.preview_y + self.PREVIEW_H // 2 - 22
        self._arrow_left_rect = pg.Rect(cx - 150, arrow_y, 44, 44)
        self._arrow_right_rect = pg.Rect(cx + 106, arrow_y, 44, 44)

    def _init_surfaces(self):
        self._menu_panel = pg.Surface((self.PANEL_W, self.panel_h), pg.SRCALPHA)
        self._menu_panel.fill((0, 0, 0, 190))
        pg.draw.rect(self._menu_panel, (255, 255, 255, 40), self._menu_panel.get_rect(), 2, border_radius=15)

        self._preview_bg = pg.Surface((self.PREVIEW_W, self.PREVIEW_H), pg.SRCALPHA)
        self._preview_bg.fill((25, 25, 35, 220))
        pg.draw.rect(self._preview_bg, (255, 255, 255, 40), self._preview_bg.get_rect(), 1, border_radius=8)

        self._card = pg.Surface((self.CARD_W, self.CARD_H), pg.SRCALPHA)
        self._card.fill((0, 0, 0, 190))
        pg.draw.rect(self._card, (255, 255, 255, 40), self._card.get_rect(), 2, border_radius=12)

        self._arrow_glow = pg.Surface(self._arrow_left_rect.inflate(8, 8).size, pg.SRCALPHA)
        pg.draw.rect(self._arrow_glow, (0, 200, 0, 60), self._arrow_glow.get_rect(), border_radius=8)

    def _text(self, font, text, color):
        key = (id(font), text, color)
        if key not in self._text_cache:
            if len(self._text_cache) >= self.TEXT_CACHE_MAX:
                self._text_cache.pop(next(iter(self._text_cache)))
            self._text_cache[key] = font.render(text, True, color)
        return self._text_cache[key]

    def _draw_bg(self, screen):
        screen.fill(self.BG_COLOR)

    def _draw_divider(self, screen, y):
        pg.draw.line(screen, (80, 80, 100), (WIDTH // 2 - 260, y), (WIDTH // 2 + 260, y), 1)

    def _slide_progress(self):
        t = max(0.0, min(1.0, (pg.time.get_ticks() - self.slide_start) / self.SLIDE_MS))
        return 1 - (1 - t) ** 3

    def _pos(self):
        return self._from + (self._target - self._from) * self._slide_progress()

    def _dot_index(self):
        return self.dot_from + (self.selected_skin - self.dot_from) * self._slide_progress()

    def _sync(self):
        count = len(CAR_SKINS)
        if self.selected_skin != self._target % count:
            self._target = self.selected_skin
            self._from = float(self.selected_skin)
            self.dot_from = float(self.selected_skin)
            self.slide_start = -1000

    def change_skin(self, step):
        self._sync()
        dot = self._dot_index()
        pos = self._pos()
        self.dot_from = dot
        self._from = pos
        self._target += step
        self.selected_skin = self._target % len(CAR_SKINS)
        self.slide_start = pg.time.get_ticks()

    def draw_menu(self, screen, high_score, wallet):
        f_main, f_small, f_tiny = self.fonts
        cx = WIDTH // 2
        count = len(CAR_SKINS)

        self._sync()
        self._draw_bg(screen)

        title = self._text(f_main, "ATARI RACER", YELLOW)
        tx = cx - title.get_width() // 2
        for offset in range(3):
            glow = self._text(f_main, "ATARI RACER", (100, 70 + offset * 20, 0))
            screen.blit(glow, (tx - offset, 18 - offset))
        screen.blit(title, (tx, 15))

        screen.blit(self._menu_panel, (cx - self.PANEL_W // 2, self.PANEL_Y))

        lbl = self._text(f_small, "SELECT CAR", WHITE)
        screen.blit(lbl, (cx - lbl.get_width() // 2, self.label_y))
        self._draw_divider(screen, self.div1_y)

        box_rect = pg.Rect(cx - self.PREVIEW_W // 2, self.preview_y, self.PREVIEW_W, self.PREVIEW_H)
        screen.blit(self._preview_bg, box_rect.topleft)

        pos = self._pos()
        base = math.floor(pos)
        old_clip = screen.get_clip()
        screen.set_clip(box_rect)
        car_y = self.preview_y + (self.PREVIEW_H - 88) // 2
        for i in (base, base + 1):
            d = i - pos
            if abs(d) < 1:
                draw_car(screen, cx - 24 + round(d * self.PREVIEW_W), car_y, 48, 88, CAR_SKINS[i % count], player=True)
        screen.set_clip(old_clip)

        name_surf = self._text(f_small, CAR_SKINS[self.selected_skin].name, WHITE)
        screen.blit(name_surf, (cx - name_surf.get_width() // 2, self.name_y))

        mouse = Button._window_to_logical(pg.mouse.get_pos())
        for rect, direction in [(self._arrow_left_rect, "left"), (self._arrow_right_rect, "right")]:
            hovered = rect.collidepoint(mouse)
            if hovered:
                screen.blit(self._arrow_glow, rect.inflate(8, 8).topleft)
            pg.draw.rect(screen, GREEN if hovered else (70, 70, 75), rect, border_radius=6)
            pg.draw.rect(screen, WHITE, rect, 1, border_radius=6)
            draw_arrow(screen, rect.centerx, rect.centery, 18, WHITE, direction)

        first_dot_x = cx - (count * 14) // 2 + 7
        for i in range(count):
            pg.draw.circle(screen, (90, 90, 90), (first_dot_x + i * 14, self.dots_y), 5)
        pg.draw.circle(screen, WHITE, (round(first_dot_x + self._dot_index() * 14), self.dots_y), 5)

        self._draw_divider(screen, self.div2_y)

        hs_text = self._text(f_small, f"BEST  {high_score}", YELLOW)
        coins_text = self._text(f_small, f"COINS  {wallet}", (200, 200, 60))
        stats_gap = 30
        stats_x = cx - (hs_text.get_width() + stats_gap + coins_text.get_width()) // 2
        screen.blit(hs_text, (stats_x, self.stats_y))
        screen.blit(coins_text, (stats_x + hs_text.get_width() + stats_gap, self.stats_y))

        self._draw_divider(screen, self.div3_y)
        self.btn_play.draw(screen, f_small)
        self.btn_garage.draw(screen, f_tiny)

        hint = self._text(f_tiny, "ARROWS to steer   SPACE boost   P pause", GRAY)
        screen.blit(hint, (cx - hint.get_width() // 2, self.hint_y))

    def _draw_upgrade_card(self, screen, y, label, label_color, detail, level, max_level, button, cost, wallet):
        f_main, f_small, f_tiny = self.fonts
        cx = WIDTH // 2
        x = cx - self.CARD_W // 2

        screen.blit(self._card, (x, y))

        screen.blit(self._text(f_small, label, label_color), (x + 20, y + 14))

        for i in range(max_level):
            px = x + self.CARD_W - 20 - 7 - (max_level - 1 - i) * 20
            pg.draw.circle(screen, label_color if i < level else (70, 70, 80), (px, y + 24), 7)
            pg.draw.circle(screen, WHITE, (px, y + 24), 7, 1)

        screen.blit(self._text(f_tiny, detail, GRAY), (x + 20, y + 44))

        if level >= max_level:
            button.text = "MAXED OUT"
            button.enabled = False
        else:
            button.text = f"UPGRADE   {cost} coins"
            button.enabled = wallet >= cost
        button.draw(screen, f_small)

    def draw_garage(self, screen, wallet, upgrades):
        f_main, f_small, f_tiny = self.fonts
        cx = WIDTH // 2

        self._draw_bg(screen)

        title = self._text(f_main, "GARAGE", YELLOW)
        screen.blit(title, (cx - title.get_width() // 2, 25))

        self._draw_divider(screen, 80)

        coin_surf = self._text(f_small, f"COINS  {wallet}", YELLOW)
        screen.blit(coin_surf, (cx - coin_surf.get_width() // 2, 96))

        speed_level = upgrades["speed"]
        speed_pct = int(round(speed_level * UPGRADE_SPEED_STEP * 100))
        speed_cost = upgrade_speed_cost(speed_level) if speed_level < UPGRADE_SPEED_MAX_LEVEL else 0
        self._draw_upgrade_card(
            screen, self.CARD_Y[0], "TOP SPEED", CYAN,
            f"Current: +{speed_pct}%   (+4% per level)",
            speed_level, UPGRADE_SPEED_MAX_LEVEL,
            self.btn_upgrade_speed, speed_cost, wallet
        )

        life_level = upgrades["life"]
        life_cost = upgrade_life_cost(life_level) if life_level < UPGRADE_LIFE_MAX_LEVEL else 0
        self._draw_upgrade_card(
            screen, self.CARD_Y[1], "EXTRA LIFE", RED,
            f"Current: +{life_level} life   (+1 per level)",
            life_level, UPGRADE_LIFE_MAX_LEVEL,
            self.btn_upgrade_life, life_cost, wallet
        )

        self.btn_garage_back.draw(screen, f_small)

    def handle_menu_click(self, pos):
        if self._arrow_left_rect.collidepoint(pos):
            self.change_skin(-1)
            return "skin_changed"
        if self._arrow_right_rect.collidepoint(pos):
            self.change_skin(1)
            return "skin_changed"
        if self.btn_play.clicked(pos):
            return "play"
        if self.btn_garage.clicked(pos):
            return "garage"
        return None

    def handle_garage_click(self, pos, wallet, upgrades):
        if self.btn_garage_back.clicked(pos):
            return "back", wallet, upgrades

        speed_level = upgrades["speed"]
        if speed_level < UPGRADE_SPEED_MAX_LEVEL and self.btn_upgrade_speed.clicked(pos):
            cost = upgrade_speed_cost(speed_level)
            if wallet >= cost:
                wallet -= cost
                upgrades["speed"] += 1
                return "upgrade", wallet, upgrades
            return None, wallet, upgrades

        life_level = upgrades["life"]
        if life_level < UPGRADE_LIFE_MAX_LEVEL and self.btn_upgrade_life.clicked(pos):
            cost = upgrade_life_cost(life_level)
            if wallet >= cost:
                wallet -= cost
                upgrades["life"] += 1
                return "upgrade", wallet, upgrades
            return None, wallet, upgrades

        return None, wallet, upgrades
