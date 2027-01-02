import colorsys
import random
import pygame as pg
import systems.particle as particle
from core.settings import WIDTH, HEIGHT, LANE_CENTERS
from entities.coin import Coin
from entities.player import Player

COMMANDS = (
    "disco", "speed", "slow", "coins", "fling", "fog",
    "shield", "heal", "boost", "jackpot", "shake", "dark", "traffic",
)

RISKY = {"speed", "fling", "traffic", "dark", "fog"}

NAMES = {
    "disco": ";disco all  (coins x2)",
    "speed": ";speed all 140",
    "slow": ";slow all 60",
    "coins": ";give coins all",
    "fling": ";fling me",
    "fog": ";fog all",
    "shield": ";god me",
    "heal": ";heal me",
    "boost": ";boost me",
    "jackpot": ";give score me 100",
    "shake": ";shake all",
    "dark": ";blind all",
    "traffic": ";spawn traffic",
}

SENDERS = ("[ADMIN] TheM1ddleM1n", "[OWNER] VIDAKHOSHPEY22")

LINES = {
    "disco": (
        "party time, enjoy the double coins",
        "who turned on the lights",
        "this one is on the house",
        "everybody dance",
    ),
    "speed": (
        "traffic is in a hurry today",
        "hold on tight",
        "you wanted a challenge right",
        "vroom vroom",
    ),
    "slow": (
        "fine, I'll go easy on you",
        "take a breather",
        "free win, you're welcome",
        "slow motion traffic, how kind of me",
    ),
    "coins": (
        "it's raining coins, grab them",
        "don't say I never give you anything",
        "payday",
        "who wants some coins",
    ),
    "fling": (
        "sorry, my finger slipped",
        "have a nice trip",
        "abusing my powers, oops",
        "wheee",
    ),
    "fog": (
        "can anyone see the road",
        "spooky season",
        "good luck out there",
        "weather report says cloudy with a chance of crashes",
    ),
    "shield": (
        "you're untouchable, go wild",
        "god mode for a few seconds",
        "consider this a gift",
        "try to crash, I dare you",
    ),
    "heal": (
        "here, have a life",
        "you looked like you needed that",
        "patched you up",
        "free repairs, no receipt",
    ),
    "boost": (
        "nitro on the house",
        "punch it",
        "go go go",
        "skipping the line for you",
    ),
    "jackpot": (
        "bonus points, don't spend them all at once",
        "ding ding ding",
        "a little something for the scoreboard",
        "you earned it, probably",
    ),
    "shake": (
        "earthquake",
        "did the road just move",
        "is this thing on",
        "hope you're not carsick",
    ),
    "dark": (
        "who turned off the sun",
        "lights out",
        "dim the lights, set the mood",
        "hope you memorized the road",
    ),
    "traffic": (
        "rush hour just started",
        "more cars, more fun",
        "the roads are a little empty, let me fix that",
        "surprise guests",
    ),
}


class AdminAbuse:
    FIRST_MIN = 30.0
    FIRST_MAX = 45.0
    GAP_MIN = 35.0
    GAP_MAX = 55.0
    DURATION = 6.0
    WARNING = 1.5

    def __init__(self):
        self._surf = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
        self.reset()

    def reset(self):
        self.timer = random.uniform(self.FIRST_MIN, self.FIRST_MAX)
        self.active = None
        self.pending = None
        self.last = None
        self.last_chat = ""
        self.sender = SENDERS[0]
        self.chat = ""
        self.remaining = 0.0
        self.warn = 0.0
        self.spawn_timer = 0.0
        self.obstacle_scale = 1.0
        self.coin_scale = 1

    def _pool(self, game):
        pool = [c for c in COMMANDS if c != self.last]
        if game.lives <= 1:
            pool = [c for c in pool if c not in RISKY]
        if game.lives >= game.base_lives:
            pool = [c for c in pool if c != "heal"]
        if game.player.boost_timer > 0:
            pool = [c for c in pool if c != "boost"]
        return pool or [c for c in COMMANDS if c != self.last]

    def _pick_chat(self, command):
        options = [l for l in LINES[command] if l != self.last_chat]
        return random.choice(options or LINES[command])

    def update(self, dt, game):
        if self.pending:
            self.warn -= dt
            if self.warn <= 0:
                self._start(self.pending, game)
                self.pending = None
        elif self.active:
            self.remaining -= dt
            self._tick(dt, game)
            if self.remaining <= 0:
                self._stop()
        else:
            self.timer -= dt
            calm = game.invincibility_timer <= 0 and game.hit_flash_timer <= 0
            if self.timer <= 0 and calm:
                self.pending = random.choice(self._pool(game))
                self.sender = random.choice(SENDERS)
                self.chat = self._pick_chat(self.pending)
                self.warn = self.WARNING

    def _tick(self, dt, game):
        if self.active == "coins":
            self.spawn_timer -= dt
            if self.spawn_timer <= 0:
                self.spawn_timer = 0.2
                game.coins.append(Coin(random.choice(LANE_CENTERS), game.scroll_speed * 0.9))
        elif self.active == "traffic":
            self.spawn_timer -= dt
            if self.spawn_timer <= 0:
                self.spawn_timer = 0.9
                game._spawn_obstacle()
        elif self.active == "shake":
            game.shake_strength = 5
            game.shake_timer = 0.42

    def _start(self, command, game):
        self.active = command
        self.last = command
        self.last_chat = self.chat
        self.remaining = self.DURATION
        self.spawn_timer = 0.0
        if command == "speed":
            self.obstacle_scale = 1.4
        elif command == "slow":
            self.obstacle_scale = 0.6
        elif command == "disco":
            self.coin_scale = 2
        elif command == "fling":
            player = game.player
            if player.hazard_lockout <= 0:
                player.apply_oil()
                game.set_feedback("SLIPPING!", 0.8)
                particle.spawn_sparks(
                    player.x + Player.WIDTH // 2,
                    player.y + Player.HEIGHT // 2,
                    24,
                )
                game.sound.play("hit")
        elif command == "shield":
            game.invincibility_timer = max(game.invincibility_timer, self.DURATION - 1.0)
            game.set_feedback("GOD MODE!", 0.9)
            game.sound.play("powerup")
        elif command == "heal":
            if game.lives < game.base_lives:
                game.lives += 1
                game.set_feedback("+1 LIFE!", 0.9)
            else:
                game.score += 50
                game.set_feedback("+50", 0.9)
            game.sound.play("powerup")
        elif command == "boost":
            if game.player.boost_timer <= 0:
                game.player.apply_boost()
            game.set_feedback("FREE BOOST!", 0.8)
            game.sound.play("boost")
        elif command == "jackpot":
            game.score += 100
            game.set_feedback("+100", 0.9)
            game.sound.play("levelup")

    def _stop(self):
        self.active = None
        self.chat = ""
        self.obstacle_scale = 1.0
        self.coin_scale = 1
        self.timer = random.uniform(self.GAP_MIN, self.GAP_MAX)

    def draw(self, screen, fonts):
        ticks = pg.time.get_ticks()
        if self.active == "disco":
            r, g, b = colorsys.hsv_to_rgb((ticks / 600) % 1.0, 1.0, 1.0)
            self._surf.fill((int(r * 255), int(g * 255), int(b * 255), 70))
            screen.blit(self._surf, (0, 0))
        elif self.active == "fog":
            self._surf.fill((190, 190, 200, 120))
            screen.blit(self._surf, (0, 0))
        elif self.active == "dark":
            self._surf.fill((0, 0, 0, 150))
            screen.blit(self._surf, (0, 0))

        label = self.pending or self.active
        if not label:
            return
        if self.pending:
            color = (255, 60, 60) if (ticks // 150) % 2 == 0 else (255, 220, 50)
        else:
            color = (240, 240, 240)
        text = fonts[1].render(f"{self.sender}: {NAMES[label]}", True, color)
        screen.blit(text, text.get_rect(center=(WIDTH // 2, 100)))

        if self.chat:
            name = self.sender.split("] ", 1)[-1]
            chat = fonts[2].render(f"{name}: {self.chat}", True, (200, 200, 210))
            screen.blit(chat, chat.get_rect(center=(WIDTH // 2, 128)))
