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

ADMIN = "[ADMIN] TheM1ddleM1n"
OWNER = "[OWNER] VIDAKHOSHPEY22"
SENDERS = (ADMIN, OWNER)

TAG_COLORS = {
    ADMIN: (120, 180, 255),
    OWNER: (255, 200, 60),
}

REPLIES = (
    "lol nice one",
    "stop abusing your powers",
    "you did that on purpose",
    "I'm telling everyone",
    "bold move",
    "the players are suffering",
    "give them a break",
    "I saw that",
    "no one asked for that",
    "this is why we can't have nice things",
)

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
    REPLY_DELAY = 1.8
    BANNER_Y = 190
    LOG_Y = 220
    LOG_STEP = 26

    def __init__(self):
        self._surf = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
        self.reset()

    def reset(self):
        self.timer = random.uniform(self.FIRST_MIN, self.FIRST_MAX)
        self.active = None
        self.pending = None
        self.last = None
        self.last_chat = ""
        self.sender = ADMIN
        self.chat = ""
        self.log = []
        self.reply_timer = 0.0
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

    def _reply(self):
        other = OWNER if self.sender == ADMIN else ADMIN
        self.log.append((other, random.choice(REPLIES)))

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
                self.log = [(self.sender, self.chat)]
                self.warn = self.WARNING

    def _tick(self, dt, game):
        if self.reply_timer > 0:
            self.reply_timer -= dt
            if self.reply_timer <= 0:
                self._reply()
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
        if not self.chat:
            self.chat = self._pick_chat(command)
        if not self.log:
            self.log = [(self.sender, self.chat)]
        self.last_chat = self.chat
        self.reply_timer = self.REPLY_DELAY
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
        self.log = []
        self.reply_timer = 0.0
        self.obstacle_scale = 1.0
        self.coin_scale = 1
        self.timer = random.uniform(self.GAP_MIN, self.GAP_MAX)

    def draw_overlay(self, screen):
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

    def _blit_line(self, screen, surf, center):
        rect = surf.get_rect(center=center)
        back = pg.Surface(rect.inflate(16, 6).size, pg.SRCALPHA)
        back.fill((0, 0, 0, 150))
        screen.blit(back, back.get_rect(center=center))
        screen.blit(surf, rect)

    def draw_text(self, screen, fonts):
        label = self.pending or self.active
        if not label:
            return
        ticks = pg.time.get_ticks()
        if self.pending:
            color = (255, 60, 60) if (ticks // 150) % 2 == 0 else (255, 220, 50)
        else:
            color = (240, 240, 240)
        banner = fonts[1].render(f"{self.sender}: {NAMES[label]}", True, color)
        self._blit_line(screen, banner, (WIDTH // 2, self.BANNER_Y))

        for i, (who, text) in enumerate(self.log[-3:]):
            line = fonts[2].render(f"{who}: {text}", True, TAG_COLORS[who])
            self._blit_line(screen, line, (WIDTH // 2, self.LOG_Y + i * self.LOG_STEP))
