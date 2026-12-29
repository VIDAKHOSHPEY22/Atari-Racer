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

    def __init__(self, fonts):
        self.fonts = fonts
        self.selected_skin = 0
        self._init_buttons()
        self.prev_skin = 0
        self.slide_dir = 1
        self.slide_start = -200
        self.dot_from = 0.0

    def _init_buttons(self):
        btn_w = min(200, max(160, WIDTH // 5))
        cx = WIDTH // 2

        self.btn_play = Button(cx - 110, 470, 220, 48, "START RACE")
        self.btn_garage = Button(cx - 70, 526, 140, 38, "GARAGE", (60, 60, 110))
        self.btn_garage_back = Button(cx - btn_w // 2, 490, btn_w, 44, "BACK")

        self.btn_upgrade_speed = Button(cx - 220, self.CARD_Y[0] + 76, 440, 48, "")
        self.btn_upgrade_life = Button(cx - 220, self.CARD_Y[1] + 76, 440, 48, "")

        self._arrow_left_rect = pg.Rect(cx - 150, 330, 44, 44)
        self._arrow_right_rect = pg.Rect(cx + 106, 330, 44, 44)

    def _draw_bg(self, screen):
        screen.fill(self.BG_COLOR)

    def _draw_divider(self, screen, y):
        pg.draw.line(screen, (80, 80, 100), (WIDTH // 2 - 260, y), (WIDTH // 2 + 260, y), 1)

    def _slide_progress(self):
        t = min(1.0, (pg.time.get_ticks() - self.slide_start) / 200)
        return 1 - (1 - t) ** 3

    def _dot_index(self):
        return self.dot_from + (self.selected_skin - self.dot_from) * self._slide_progress()

    def _change_skin(self, step):
        self.dot_from = self._dot_index()
        self.prev_skin = self.selected_skin
        self.selected_skin = (self.selected_skin + step) % len(CAR_SKINS)
        self.slide_dir = step
        self.slide_start = pg.time.get_ticks()

    def draw_menu(self, screen, high_score, wallet):
        f_main, f_small, f_tiny = self.fonts
        cx = WIDTH // 2

        self._draw_bg(screen)

        title = f_main.render("ATARI RACER", True, YELLOW)
        tx = cx - title.get_width() // 2
        for offset in range(3):
            glow = f_main.render("ATARI RACER", True, (100, 70 + offset * 20, 0))
            screen.blit(glow, (tx - offset, 18 - offset))
        screen.blit(title, (tx, 15))

        bg = pg.Surface((580, 530), pg.SRCALPHA)
        bg.fill((0, 0, 0, 190))
        pg.draw.rect(bg, (255, 255, 255, 40), (0, 0, 580, 530), 2, border_radius=15)
        screen.blit(bg, (cx - 290, 72))

        lbl = f_small.render("SELECT CAR", True, WHITE)
        screen.blit(lbl, (cx - lbl.get_width() // 2, 86))

        self._draw_divider(screen, 115)

        skin = CAR_SKINS[self.selected_skin]
        px, py = cx - 24, 190

        pbg = pg.Surface((110, 120), pg.SRCALPHA)
        pbg.fill((25, 25, 35, 220))
        pg.draw.rect(pbg, (255, 255, 255, 40), (0, 0, 110, 120), 1, border_radius=8)
        screen.blit(pbg, (px - 31, py - 10))

        progress = self._slide_progress()
        old_clip = screen.get_clip()
        screen.set_clip(pg.Rect(px - 31, py - 10, 110, 120))
        new_x = px + round((1 - progress) * 110 * self.slide_dir)
        draw_car(screen, new_x, py, 48, 88, skin, player=True)
        if progress < 1:
            old_x = new_x - 110 * self.slide_dir
            draw_car(screen, old_x, py, 48, 88, CAR_SKINS[self.prev_skin], player=True)
        screen.set_clip(old_clip)

        name_surf = f_small.render(skin.name, True, WHITE)
        screen.blit(name_surf, (cx - name_surf.get_width() // 2, 300))

        mouse = Button._window_to_logical(pg.mouse.get_pos())
        for rect, direction in [(self._arrow_left_rect, "left"), (self._arrow_right_rect, "right")]:
            col = GREEN if rect.collidepoint(mouse) else (70, 70, 75)
            if rect.collidepoint(mouse):
                pg.draw.rect(screen, (0, 200, 0, 60), rect.inflate(8, 8), border_radius=8)
            pg.draw.rect(screen, col, rect, border_radius=6)
            pg.draw.rect(screen, WHITE, rect, 1, border_radius=6)
            draw_arrow(screen, rect.centerx, rect.centery, 18, WHITE, direction)

        skin_dots_y = 368
        first_dot_x = cx - (len(CAR_SKINS) * 14) // 2 + 7
        for i in range(len(CAR_SKINS)):
            pg.draw.circle(screen, (90, 90, 90), (first_dot_x + i * 14, skin_dots_y), 5)
        pg.draw.circle(screen, WHITE, (round(first_dot_x + self._dot_index() * 14), skin_dots_y), 5)

        self._draw_divider(screen, 390)
        hs_text = f_small.render(f"BEST  {high_score}", True, YELLOW)
        coins_text = f_small.render(f"COINS  {wallet}", True, (200, 200, 60))
        screen.blit(hs_text, (cx - 120, 408))
        screen.blit(coins_text, (cx + 10, 408))
        self._draw_divider(screen, 448)
        self.btn_play.draw(screen, f_small)
        self.btn_garage.draw(screen, f_tiny)

        hint = f_tiny.render("ARROWS to steer   SPACE boost   P pause", True, GRAY)
        screen.blit(hint, (cx - hint.get_width() // 2, 578))

    def _draw_upgrade_card(self, screen, y, label, label_color, detail, level, max_level, button, cost, wallet):
        f_main, f_small, f_tiny = self.fonts
        cx = WIDTH // 2
        x = cx - self.CARD_W // 2

        card = pg.Surface((self.CARD_W, self.CARD_H), pg.SRCALPHA)
        card.fill((0, 0, 0, 190))
        pg.draw.rect(card, (255, 255, 255, 40), (0, 0, self.CARD_W, self.CARD_H), 2, border_radius=12)
        screen.blit(card, (x, y))

        lbl = f_small.render(label, True, label_color)
        screen.blit(lbl, (x + 20, y + 14))

        for i in range(max_level):
            px = x + self.CARD_W - 20 - 7 - (max_level - 1 - i) * 20
            pg.draw.circle(screen, label_color if i < level else (70, 70, 80), (px, y + 24), 7)
            pg.draw.circle(screen, WHITE, (px, y + 24), 7, 1)

        info = f_tiny.render(detail, True, GRAY)
        screen.blit(info, (x + 20, y + 44))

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

        title = f_main.render("GARAGE", True, YELLOW)
        screen.blit(title, (cx - title.get_width() // 2, 25))

        self._draw_divider(screen, 80)

        coin_surf = f_small.render(f"COINS  {wallet}", True, YELLOW)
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
            self._change_skin(-1)
            return "skin_changed"
        if self._arrow_right_rect.collidepoint(pos):
            self._change_skin(1)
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

        life_level = upgrades["life"]
        if life_level < UPGRADE_LIFE_MAX_LEVEL and self.btn_upgrade_life.clicked(pos):
            cost = upgrade_life_cost(life_level)
            if wallet >= cost:
                wallet -= cost
                upgrades["life"] += 1
                return "upgrade", wallet, upgrades

        return None, wallet, upgrades
