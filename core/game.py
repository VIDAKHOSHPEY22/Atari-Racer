import pygame as pg
import sys
import random
import math
from core.settings import *
from core.state import MenuState, GarageState, PlayingState, PausedState, GameOverState
from entities.player import Player
from entities.road import Road
from entities.obstacles import ObstacleCar, Barrier, OilSlick, Cone, SpeedBump
from entities.coin import Coin
from systems.sound import SoundManager
import systems.particle as particle
from systems.hud import HUD
from systems.achievements import AchievementManager
from systems.admin_abuse import AdminAbuse
from ui.button import Button
from ui.menus import MenuRenderer
from utils.helpers import level_threshold, clamp, get_time_multiplier
from utils.persistence import load_high_score, load_progress, save_progress, save_high_score
from data.skins import CAR_SKINS
from data.upgrades import upgrade_speed_cost, upgrade_life_cost

class Game:
    def __init__(self):
        pg.init()
        self.screen = pg.display.set_mode((WIDTH, HEIGHT), pg.RESIZABLE)
        self.logical_screen = pg.Surface((WIDTH, HEIGHT)).convert()
        pg.display.set_caption("ATARI RACER")
        self.clock = pg.time.Clock()
        self.running = True
        self.fade_surf = None
        self.fade_time = 0.0

        self.sound = SoundManager()
        self.fonts = self._get_fonts()
        self.hud = HUD(self.fonts)
        self.menu_renderer = MenuRenderer(self.fonts)
        self.achievements = AchievementManager()
        self.admin = AdminAbuse()

        self.high_score = load_high_score()
        self.wallet, self.upgrades = load_progress()
        self.selected_skin = 0

        self._init_buttons()

        self.states = {
            "menu": MenuState(),
            "garage": GarageState(),
            "playing": PlayingState(),
            "paused": PausedState(),
            "gameover": GameOverState()
        }
        self.current_state = "menu"
        self.states[self.current_state].enter(self)

        self.player = None
        self.road = None
        self.obs_cars = []
        self.obs_misc = []
        self.coins = []
        self.score = 0
        self.run_coins = 0
        self.level = 1
        self.scroll_speed = 0
        self.obs_timer = 0.0
        self.obs_interval = OBS_BASE_INTERVAL
        self.coin_timer = 0.0
        self.lives = 0
        self.base_lives = 0
        self.invincibility_timer = 0.0
        self.level_flash_timer = 0.0
        self.hit_flash_timer = 0.0
        self.fb_text = ""
        self.fb_pos = (WIDTH // 2, HEIGHT // 2)
        self.fb_timer = 0.0
        self.time_survived = 0.0
        self.multiplier = 1.0
        self.clean_run = True
        self.combo = 0
        self.combo_timer = 0.0
        self.combo_multiplier = 1.0
        self.shake_timer = 0.0
        self.shake_strength = 0.0
        self.crash_slow_timer = 0.0
        self.new_best = False

        self.toast_ach = None
        self.toast_timer = 0.0
        self.toast_max = 3.0
        self._last_dt = 1 / 60
        self._gameplay_surf = pg.Surface((WIDTH, HEIGHT), 0, self.screen)

    def _get_fonts(self):
        return (
            pg.font.Font(None, 48),
            pg.font.Font(None, 32),
            pg.font.Font(None, 24)
        )

    def _init_buttons(self):
        btn_w = min(200, max(160, WIDTH // 5))

        self.btn_pause = Button(WIDTH - 115, 10, 100, 36, "PAUSE", (60, 60, 80))
        self.btn_restart = Button(WIDTH // 2 - btn_w // 2, 0, btn_w, 46, "RESTART")
        self.btn_menu = Button(WIDTH // 2 - btn_w // 2, 0, btn_w, 46, "MAIN MENU", (60, 80, 160))
        self.btn_quit = Button(WIDTH // 2 - btn_w // 2, 0, btn_w, 46, "QUIT", (160, 50, 50))
        self.btn_pause_yes = Button(WIDTH // 2 - 95, 0, 85, 42, "YES", (160, 50, 50))
        self.btn_pause_no = Button(WIDTH // 2 + 10, 0, 85, 42, "NO", (45, 165, 75))

        self._overlay_btn_w = btn_w

    def _layout_overlay_buttons(self, by, include_quit=False):
        cx = WIDTH // 2

        if include_quit:
            bw, bh = 190, 42
            bx = cx - bw // 2
            self.btn_restart.rect = pg.Rect(bx, by + 226, bw, bh)
            self.btn_menu.rect = pg.Rect(bx, by + 276, bw, bh)
            self.btn_quit.rect = pg.Rect(bx, by + 326, bw, bh)
        else:
            bw, bh, gap = 158, 46, 14
            self.btn_restart.rect = pg.Rect(cx - gap // 2 - bw, by + 112, bw, bh)
            self.btn_menu.rect = pg.Rect(cx + gap // 2, by + 112, bw, bh)

    def change_state(self, new_state):
        self.fade_surf = self.logical_screen.copy()
        self.fade_time = 0.12
        self.states[self.current_state].exit(self)
        self.current_state = new_state
        self.states[new_state].enter(self)

    def reset_game(self):
        skin = CAR_SKINS[self.selected_skin]
        speed_level = self.upgrades.get("speed", 0)
        life_level = self.upgrades.get("life", 0)

        self.base_lives = 3 + life_level
        self.player = Player(skin, speed_level=speed_level)
        self.road = Road(300)

        self.obs_cars.clear()
        self.obs_misc.clear()
        self.coins.clear()
        particle.clear()
        self.admin.reset()

        self.score = 0
        self.run_coins = 0
        self.level = 1
        self.scroll_speed = 300
        self.obs_timer = 0.0
        self.obs_interval = OBS_BASE_INTERVAL
        self.coin_timer = 0.0
        self.lives = self.base_lives
        self.invincibility_timer = 0.0
        self.level_flash_timer = 0.0
        self.hit_flash_timer = 0.0
        self.fb_text = ""
        self.fb_timer = 0.0
        self.time_survived = 0.0
        self.multiplier = 1.0
        self.clean_run = True
        self.combo = 0
        self.combo_timer = 0.0
        self.combo_multiplier = 1.0
        self.shake_timer = 0.0
        self.shake_strength = 0.0
        self.crash_slow_timer = 0.0
        self.new_best = False

        self.achievements.record("runs_played")

    def _get_obs_speed(self):
        t = self.time_survived
        base_lo, base_hi = OBS_BASE_SPEED
        ramp = min(t / 60.0, 3.0) * OBS_SPEED_RAMP
        return (base_lo + ramp, base_hi + ramp)

    def _get_obs_interval(self):
        t = self.time_survived
        ramp = min(t / 60.0, 3.0) * OBS_INTERVAL_RAMP
        return max(OBS_MIN_INTERVAL, OBS_BASE_INTERVAL - ramp)

    def try_boost(self):
        if self.score >= 50 and self.player.boost_timer <= 0:
            self.score -= 50
            self.player.apply_boost()
            self.set_feedback("BOOST!", 0.8)
            self.sound.play("boost")
            self.achievements.record("boosts_used")
        else:
            self.set_feedback("50 PTS NEEDED", 0.7)

    def set_feedback(self, text, duration):
        self.fb_text = text
        self.fb_pos = (int(self.player.x + Player.WIDTH // 2), int(self.player.y))
        self.fb_timer = duration

    def update_game(self, dt):
        self._last_dt = dt
        if self.crash_slow_timer > 0:
            dt *= 0.72
        self.time_survived += dt
        self.invincibility_timer = max(0.0, self.invincibility_timer - dt)
        self.level_flash_timer = max(0.0, self.level_flash_timer - dt)
        self.hit_flash_timer = max(0.0, self.hit_flash_timer - dt)

        if self.combo_timer > 0:
            self.combo_timer = max(0.0, self.combo_timer - dt)
            if self.combo_timer <= 0:
                self.combo = 0
                self.combo_multiplier = 1.0
        self.shake_timer = max(0.0, self.shake_timer - dt)
        self.crash_slow_timer = max(0.0, self.crash_slow_timer - dt)
        self.multiplier = min(5.0, get_time_multiplier(self.time_survived) * self.combo_multiplier)

        self.player.update(dt, pg.key.get_pressed())

        self.scroll_speed = min(760, 300 + min(self.time_survived / 60.0, 3.0) * 170 + (self.level - 1) * 18)
        self.road.scroll_speed = self.scroll_speed * self.player.get_speed_factor()
        self.road.update(dt)

        self.obs_interval = self._get_obs_interval()
        self.admin.update(dt, self)
        self.obs_timer += dt
        if self.obs_timer >= self.obs_interval:
            self.obs_timer = 0.0
            self._spawn_obstacle()

        self.coin_timer += dt
        if self.coin_timer >= 1.4:
            self.coin_timer = 0.0
            self._spawn_coins()

        invincible = self.invincibility_timer > 0
        player_rect = self.player.get_rect()
        obs_dt = dt * self.admin.obstacle_scale

        for car in self.obs_cars[:]:
            if car.update(obs_dt):
                self.obs_cars.remove(car)
                self._on_obstacle_pass(car)
                continue
            if not invincible and car.get_rect().colliderect(player_rect):
                self._on_hit(car.get_rect().clip(player_rect))
                return

        for obj in self.obs_misc[:]:
            if obj.update(obs_dt):
                self.obs_misc.remove(obj)
                if not isinstance(obj, OilSlick):
                    self._on_obstacle_pass(obj)
                continue
            if obj.get_rect().colliderect(player_rect):
                if isinstance(obj, OilSlick):
                    self.obs_misc.remove(obj)
                    self.player.apply_oil()
                    self.set_feedback("SLIPPING!", 0.8)
                elif not invincible:
                    self._on_hit(obj.get_rect().clip(player_rect))
                    return

        for coin in self.coins[:]:
            if coin.update(dt):
                self.coins.remove(coin)
                continue
            if coin.get_rect().colliderect(player_rect):
                self.coins.remove(coin)
                self._on_coin(int(coin.x), int(coin.y))

        if self.fb_timer > 0:
            self.fb_timer -= dt

        if self.toast_timer > 0:
            self.toast_timer -= dt
        else:
            ach = self.achievements.pop_pending()
            if ach:
                self.toast_ach = ach
                self.toast_timer = self.toast_max

        while self.score >= level_threshold(self.level):
            self.level += 1
            self.level_flash_timer = 1.0
            self.set_feedback(f"LEVEL {self.level}!", 1.0)
            self.sound.play("levelup")
            self.achievements.set_stat("best_level", self.level)

        self.achievements.set_stat("best_survival", int(self.time_survived))

    def _spawn_obstacle(self):
        spd_lo, spd_hi = self._get_obs_speed()
        spd = random.uniform(spd_lo, spd_hi)
        occupied = {o.lane for o in self.obs_cars + self.obs_misc if o.y < 150}
        available = [i for i in range(4) if i not in occupied]
        if len(available) < 2:
            return
        lane = random.choice(available)
        lc = LANE_CENTERS[lane]
        roll = random.random()
        if roll < 0.48:
            self.obs_cars.append(ObstacleCar(lane, spd))
        elif roll < 0.65:
            self.obs_misc.append(Barrier(lc - Barrier.WIDTH // 2, spd, lane))
        elif roll < 0.79:
            self.obs_misc.append(OilSlick(lc - OilSlick.WIDTH // 2, spd * 0.8, lane))
        elif roll < 0.90:
            self.obs_misc.append(Cone(lc - Cone.WIDTH // 2, spd * 1.08, lane))
        else:
            self.obs_misc.append(SpeedBump(lc - SpeedBump.WIDTH // 2, spd * 0.92, lane))

    def _spawn_coins(self):
        existing = set()
        for coin in self.coins:
            if coin.y < 0 or coin.y < HEIGHT * 0.3:
                existing.add(int(coin.x))
        available = [lc for lc in LANE_CENTERS if int(lc - Coin.RADIUS) not in existing and int(lc) not in existing]
        if not available:
            return
        random.shuffle(available)
        count = random.randint(1, min(3, len(available)))
        for lc in available[:count]:
            self.coins.append(Coin(lc, self.scroll_speed * 0.9))

    def _on_hit(self, contact_rect=None):
        self.lives -= 1
        self.clean_run = False
        self.set_feedback("-1 LIFE!", 1.0)

        if contact_rect and contact_rect.width > 0:
            cx, cy = contact_rect.center
        else:
            cx = self.player.x + Player.WIDTH // 2
            cy = self.player.y + Player.HEIGHT // 2

        particle.spawn_burst(cx, cy, RED, 18, 260, 0.65)
        particle.spawn_sparks(cx, cy, 30)
        particle.spawn_burst(cx, cy, (235, 235, 245), 10, 170, 0.35)

        self.hit_flash_timer = 0.42
        self.shake_timer = 0.42
        self.shake_strength = 13 if self.lives > 0 else 19
        self.crash_slow_timer = 0.16
        self.combo = 0
        self.combo_timer = 0.0
        self.combo_multiplier = 1.0
        self.sound.play("hit")

        if self.lives <= 0:
            if self.level == 1:
                self.achievements.record("died_at_level_1")
            self._trigger_gameover()
            self.sound.play("explosion")
        else:
            self.invincibility_timer = 2.0

    def _on_obstacle_pass(self, obstacle):
        self.combo += 1
        self.combo_timer = 2.4
        if self.combo >= 25:
            self.combo_multiplier = 4.0
        elif self.combo >= 18:
            self.combo_multiplier = 3.0
        elif self.combo >= 12:
            self.combo_multiplier = 2.5
        elif self.combo >= 7:
            self.combo_multiplier = 2.0
        elif self.combo >= 3:
            self.combo_multiplier = 1.5
        else:
            self.combo_multiplier = 1.0
        self.multiplier = min(5.0, get_time_multiplier(self.time_survived) * self.combo_multiplier)
        base = 2 if isinstance(obstacle, ObstacleCar) else 1
        gain = max(1, int(base * self.multiplier))
        self.score += gain
        self.run_coins += gain
        if self.combo in (3, 7, 12, 18, 25):
            self.set_feedback(f"{self.combo} COMBO  x{self.combo_multiplier:g}", 0.9)
            particle.spawn_burst(self.player.x + Player.WIDTH // 2, self.player.y, CYAN, 8, 130, 0.35)

    def _on_coin(self, x, y):
        gain = int(COIN_BASE_VALUE * self.multiplier * self.admin.coin_scale)
        self.score += gain
        self.run_coins += gain

        self.fb_text = f"+{gain}"
        self.fb_pos = (x, y)
        self.fb_timer = 0.6

        particle.spawn_burst(x, y, YELLOW, 5, 120, 0.4)
        self.sound.play("coin")
        self.achievements.record("coins_collected")

        if random.random() < 0.08 and self.player.boost_timer <= 0:
            self.player.apply_boost()
            self.set_feedback("FREE BOOST!", 0.8)
            self.sound.play("boost")

    def bank_run(self):
        self.wallet += self.run_coins
        self.run_coins = 0
        if self.score > self.high_score:
            self.high_score = self.score
            self.achievements.set_stat("high_score", self.high_score)
        if self.clean_run and self.time_survived >= CLEAN_RUN_MIN_TIME:
            self.achievements.record("clean_runs")
        save_progress(self.wallet, self.upgrades)
        save_high_score(self.high_score)
        self.achievements.save()

    def _trigger_gameover(self):
        self.change_state("gameover")

    def draw_gameplay(self, screen):
        self._gameplay_surf.fill(BLACK)

        self.road.draw(self._gameplay_surf)

        for obj in self.obs_cars:
            obj.draw(self._gameplay_surf)
        for obj in self.obs_misc:
            obj.draw(self._gameplay_surf)
        for obj in self.coins:
            obj.draw(self._gameplay_surf)

        self.player.draw(self._gameplay_surf, pg.time.get_ticks())

        particle.update_and_draw(self._gameplay_surf, self._last_dt)

        if self.shake_timer > 0:
            strength = self.shake_strength * (self.shake_timer / 0.42)
            offset = (random.randint(-int(strength), int(strength)), random.randint(-int(strength * 0.65), int(strength * 0.65)))
        else:
            offset = (0, 0)
        screen.fill(BLACK)
        screen.blit(self._gameplay_surf, offset)

        self.admin.draw_overlay(screen)

        self.hud.draw(
            screen, self.score, self.level, self.time_survived,
            self.multiplier, self.lives, self.base_lives,
            self.player.boost_timer,
        )

        self.btn_pause.draw(screen, self.fonts[2])

        self.admin.draw_text(screen, self.fonts)

        self._draw_feedback(screen)

        if self.score >= 50 and self.player.boost_timer <= 0:
            hint = self.fonts[2].render("SPACE = BOOST (50 pts)", True, (255, 200, 0))
            hint.set_alpha(160 + int(60 * abs(math.sin(pg.time.get_ticks() / 200))))
            screen.blit(hint, (WIDTH - 200, HEIGHT - 30))

        if self.level_flash_timer > 0:
            self._draw_level_flash(screen)

        if self.hit_flash_timer > 0:
            self._draw_hit_flash(screen)

        if self.combo > 1 and self.combo_timer > 0:
            combo_text = self.fonts[2].render(f"COMBO  {self.combo}  x{self.combo_multiplier:g}", True, CYAN)
            screen.blit(combo_text, (18, HEIGHT - 34))

        if self.toast_timer > 0 and self.toast_ach:
            self.hud.draw_achievement_toast(screen, self.toast_ach, self.toast_timer, self.toast_max)

    def _draw_feedback(self, screen):
        if self.fb_timer <= 0 or not self.fb_text:
            return

        alpha = int(255 * min(self.fb_timer / 0.5, 1.0))
        y = self.fb_pos[1] - int((0.8 - min(self.fb_timer, 0.8)) * 60)

        surf = self.fonts[1].render(self.fb_text, True, YELLOW)
        surf.set_alpha(clamp(alpha, 0, 255))
        screen.blit(surf, surf.get_rect(center=(self.fb_pos[0], y)))

    def _draw_level_flash(self, screen):
        alpha = int(clamp(self.level_flash_timer / 1.0 * 180, 0, 180))
        t = self.fonts[0].render(f"LEVEL {self.level}!", True, YELLOW)
        t.set_alpha(alpha)
        screen.blit(t, t.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 40)))

    def _draw_hit_flash(self, screen):
        alpha = int(clamp(self.hit_flash_timer / 0.42 * 190, 0, 190))
        s = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
        pg.draw.rect(s, (255, 35, 20, alpha), (0, 0, WIDTH, HEIGHT), 18)
        pg.draw.rect(s, (255, 220, 170, max(0, alpha // 3)), (7, 7, WIDTH - 14, HEIGHT - 14), 3)
        screen.blit(s, (0, 0))

    def draw_overlay(self, screen, title_text, title_color, box_h, box_border_color):
        overlay = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
        overlay.fill((0, 0, 0, 210))
        screen.blit(overlay, (0, 0))

        bx, by = WIDTH // 2 - 200, HEIGHT // 2 - box_h // 2
        box = pg.Surface((400, box_h), pg.SRCALPHA)
        box.fill((20, 20, 30, 250))
        pg.draw.rect(box, box_border_color, (0, 0, 400, box_h), 3, border_radius=15)
        screen.blit(box, (bx, by))

        t = self.fonts[0].render(title_text, True, title_color)
        screen.blit(t, (WIDTH // 2 - t.get_width() // 2, by + 18))

        return by

    def draw_pause_overlay(self, screen, confirm_pending):
        gap = 18
        th = self.fonts[0].get_height()
        cx = WIDTH // 2

        if not confirm_pending:
            bw, bh = 158, 46
            hh = self.fonts[2].get_height()
            box_h = gap * 4 + th + bh + hh
            by = self.draw_overlay(
                screen, "PAUSED", YELLOW, box_h,
                (255, 255, 255, 75)
            )
            btn_y = by + gap + th + gap
            self.btn_restart.rect = pg.Rect(cx - 7 - bw, btn_y, bw, bh)
            self.btn_menu.rect = pg.Rect(cx + 7, btn_y, bw, bh)
            self.btn_restart.text = "RESTART"
            self.btn_menu.text = "MAIN MENU"

            self.btn_restart.draw(screen, self.fonts[1])
            self.btn_menu.draw(screen, self.fonts[1])

            hint = self.fonts[2].render("Press P to resume", True, GRAY)
            screen.blit(hint, (cx - hint.get_width() // 2, btn_y + bh + gap))
        else:
            bw, bh = 95, 44
            box_h = gap * 3 + th + bh
            by = self.draw_overlay(
                screen, "ARE YOU SURE?", YELLOW, box_h,
                (255, 255, 255, 75)
            )
            btn_y = by + gap + th + gap
            self.btn_pause_yes.rect = pg.Rect(cx - 10 - bw, btn_y, bw, bh)
            self.btn_pause_no.rect = pg.Rect(cx + 10, btn_y, bw, bh)
            self.btn_pause_yes.text = "YES"
            self.btn_pause_no.text = "NO"
            self.btn_pause_yes.draw(screen, self.fonts[1])
            self.btn_pause_no.draw(screen, self.fonts[1])

    def draw_game_over_overlay(self, screen):
        by = self.draw_overlay(
            screen, "GAME OVER", RED, 420,
            (220, 55, 55, 150)
        )

        f_small, f_tiny = self.fonts[1], self.fonts[2]
        cx = WIDTH // 2

        mins = int(self.time_survived) // 60
        secs = int(self.time_survived) % 60

        for label, color, dy in [
            (f"SCORE   {self.score}", WHITE, 66),
            (f"LEVEL   {self.level}", CYAN, 96),
            (f"TIME    {mins:01d}:{secs:02d}", WHITE, 126),
        ]:
            text_surface = f_small.render(label, True, color)
            screen.blit(
                text_surface,
                text_surface.get_rect(center=(cx, by + dy))
            )

        if self.new_best:
            high_score_surface = f_small.render(
                "NEW HIGH SCORE!", True, YELLOW
            )
        else:
            high_score_surface = f_tiny.render(
                f"BEST  {self.high_score}", True, GRAY
            )
        screen.blit(
            high_score_surface,
            high_score_surface.get_rect(center=(cx, by + 164))
        )

        coins_surface = f_tiny.render(
            f"COINS EARNED  {self.run_coins}", True, YELLOW
        )
        screen.blit(
            coins_surface,
            coins_surface.get_rect(center=(cx, by + 192))
        )

        self._layout_overlay_buttons(by, include_quit=True)
        self.btn_restart.text = "RESTART"
        self.btn_menu.text = "MAIN MENU"
        self.btn_quit.text = "QUIT"

        self.btn_restart.draw(screen, f_small)
        self.btn_menu.draw(screen, f_small)
        self.btn_quit.draw(screen, f_small)

        hint = f_tiny.render("Press R to restart", True, GRAY)
        screen.blit(
            hint,
            hint.get_rect(center=(cx, by + 388))
        )

    def run(self):
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000.0, 0.05)
            self._handle_events()
            self._update(dt)
            self._draw()
        pg.quit()
        sys.exit()

    def _screen_to_game(self, pos):
        sw, sh = self.screen.get_size()
        scale = min(sw / WIDTH, sh / HEIGHT)
        draw_w, draw_h = WIDTH * scale, HEIGHT * scale
        offset_x, offset_y = (sw - draw_w) / 2, (sh - draw_h) / 2
        x = (pos[0] - offset_x) / scale
        y = (pos[1] - offset_y) / scale
        if x < 0 or y < 0 or x >= WIDTH or y >= HEIGHT:
            return (-1, -1)
        return (int(x), int(y))

    def _handle_events(self):
        for event in pg.event.get():
            if event.type == pg.VIDEORESIZE:
                new_w = max(640, event.w)
                new_h = max(480, event.h)
                self.screen = pg.display.set_mode((new_w, new_h), pg.RESIZABLE)
                continue
            if event.type == pg.QUIT:
                self.running = False
                if self.current_state in ("playing", "paused"):
                    self.bank_run()
                else:
                    save_progress(self.wallet, self.upgrades)
                    save_high_score(self.high_score)
                    self.achievements.save()
                return
            if event.type in (pg.MOUSEBUTTONDOWN, pg.MOUSEBUTTONUP, pg.MOUSEMOTION):
                event_data = event.dict.copy()
                if hasattr(event, "pos"):
                    event_data["pos"] = self._screen_to_game(event.pos)
                if hasattr(event, "rel"):
                    sw, sh = self.screen.get_size()
                    scale = min(sw / WIDTH, sh / HEIGHT)
                    event_data["rel"] = (int(event.rel[0] / scale), int(event.rel[1] / scale))
                event = pg.event.Event(event.type, event_data)
            self.states[self.current_state].handle_event(self, event)

    def _update(self, dt):
        self.fade_time = max(0.0, self.fade_time - dt)
        self.states[self.current_state].update(self, dt)

    def _draw(self):
        self.states[self.current_state].draw(self, self.logical_screen)

        if self.fade_time > 0:
            self.fade_surf.set_alpha(int(255 * self.fade_time / 0.12))
            self.logical_screen.blit(self.fade_surf, (0, 0))

        sw, sh = self.screen.get_size()
        scale = min(sw / WIDTH, sh / HEIGHT)
        target_size = (max(1, int(WIDTH * scale)), max(1, int(HEIGHT * scale)))
        frame = pg.transform.smoothscale(self.logical_screen, target_size)
        self.screen.fill(BLACK)
        self.screen.blit(frame, ((sw - target_size[0]) // 2, (sh - target_size[1]) // 2))
        pg.display.flip()
