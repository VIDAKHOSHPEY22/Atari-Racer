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

LINES = {
    "disco": (
        "party time, enjoy the double coins",
        "who turned on the lights, and why are they all colors",
        "this one is on the house, dance like nobody is crashing",
        "everybody dance, the road is now a nightclub",
        "my finger slipped onto the disco button, totally an accident",
        "double coins for everyone, I am basically a hero",
    ),
    "speed": (
        "traffic is in a hurry today, they have places to be",
        "hold on tight, I fed the cars some espresso",
        "you wanted a challenge right, say hello to speed",
        "vroom vroom, the other drivers got a software update",
        "turning up the traffic, I hope you stretched first",
        "the cars just heard there is free pizza at the finish line",
    ),
    "slow": (
        "fine, I will go easy on you this time",
        "take a breather, the traffic is on a coffee break",
        "free win, you are welcome, tips are appreciated",
        "slow motion traffic, how kind of me",
        "the cars are out for a Sunday drive, enjoy it",
        "I pressed slow, everyone relax, it is a spa day",
    ),
    "coins": (
        "it is raining coins, grab them before I change my mind",
        "do not say I never give you anything",
        "payday, and yes I am the bank",
        "who wants some coins, everyone, good",
        "I found a coin fountain, please hold your applause",
        "free money, no strings attached, okay maybe a few strings",
    ),
    "fling": (
        "sorry, my finger slipped, totally unintentional",
        "have a nice trip, see you on the other side of the road",
        "abusing my powers, oops, not sorry",
        "wheee, you have been launched",
        "I just wanted to see how far you would go",
        "fling activated, please keep your hands inside the car",
    ),
    "fog": (
        "can anyone see the road, asking for a friend",
        "spooky season came early this year",
        "good luck out there, I believe in your guesswork",
        "weather report says cloudy with a chance of crashes",
        "I rented a fog machine and I am using it",
        "visibility is a state of mind, enjoy the mystery",
    ),
    "shield": (
        "you are untouchable, go wild",
        "god mode for a few seconds, do something brave",
        "consider this a gift, wrapped and everything",
        "try to crash, I dare you",
        "I am feeling generous, shields up",
        "bumper cars mode is live, ram everything",
    ),
    "heal": (
        "here, have a life, try to keep this one",
        "you looked like you needed that",
        "patched you up, no receipt required",
        "free repairs, the mechanic is me and I am very qualified",
        "one fresh life, gently used by nobody",
        "healing beam engaged, please stop crashing",
    ),
    "boost": (
        "nitro on the house, do not tell the other players",
        "punch it, I will cover the fuel",
        "go go go, the finish line is imaginary but still",
        "skipping the line for you, VIP treatment",
        "free boost, because you have been so polite",
        "the car just got a rocket, please enjoy responsibly",
    ),
    "jackpot": (
        "bonus points, do not spend them all at once",
        "ding ding ding, we have a winner",
        "a little something for the scoreboard",
        "you earned it, probably, I did not check",
        "jackpot, and I did not even rig it, much",
        "adding 100 points, do not ask where they came from",
    ),
    "shake": (
        "earthquake, everyone remain calm and steer",
        "did the road just move, or is it me",
        "is this thing on, testing the vibration",
        "hope you are not carsick, I did warn nobody",
        "someone let the toddler in the server room",
        "shaking things up, it is called leadership",
    ),
    "dark": (
        "who turned off the sun",
        "lights out, enjoy the mystery drive",
        "dim the lights, set the mood, drive slowly",
        "hope you memorized the road, I did not",
        "night mode activated, no refunds",
        "I blinded everyone, I regret nothing",
    ),
    "traffic": (
        "rush hour just started, sorry about that",
        "more cars, more fun, that is the motto",
        "the road looked a little empty, let me fix that",
        "surprise guests, they are all very fast",
        "spawning traffic, consider it a pop quiz",
        "the DMV called, everyone got their license at once",
    ),
}

FOLLOW_OTHER = {
    "disco": (
        "my eyes, my poor eyes, turn it down",
        "okay the disco is actually pretty good",
        "you just wanted to see the rainbow",
        "where is the DJ, I have requests",
    ),
    "speed": (
        "you are going to get someone killed",
        "bold, the players are sweating already",
        "I love it, do it again",
        "that is not fair and I am here for it",
    ),
    "slow": (
        "why so generous today",
        "now it is too easy, put it back",
        "you are going soft on them",
        "accepting this as a bribe, thanks",
    ),
    "coins": (
        "you are going to wreck the economy",
        "save some for me, I am broke",
        "coin inflation incoming",
        "who gave you access to the vault",
    ),
    "fling": (
        "that was not an accident and you know it",
        "poor driver, they never saw it coming",
        "ten out of ten for distance",
        "you are banned from the fling button",
    ),
    "fog": (
        "I cannot see my own cursor",
        "spooky, I am into it",
        "somebody get the headlights",
        "driving blind is a skill, let them learn",
    ),
    "shield": (
        "now nobody can lose, where is the fun",
        "free godmode, I am so jealous",
        "that is cheating and I approve",
        "try not to get used to it, player",
    ),
    "heal": (
        "you are too nice, it is suspicious",
        "I was about to do that",
        "someone got a little soft",
        "medical bill is on you, by the way",
    ),
    "boost": (
        "give me one too",
        "zoom zoom, I am jealous",
        "do not break the sound barrier please",
        "the car is literally on fire now",
    ),
    "jackpot": (
        "hey, that is my points budget",
        "you did not even check the balance",
        "I said to keep the scoreboard fair",
        "fine, but I get the next one",
    ),
    "shake": (
        "my screen is vibrating, stop it",
        "earthquake drill, everyone hide",
        "this is why we cannot have nice servers",
        "the bass dropped, I felt that",
    ),
    "dark": (
        "you turned off the monitor, I swear",
        "who is steering, I cannot see anything",
        "spooky vibes, but not helpful",
        "flashlight, anyone",
    ),
    "traffic": (
        "that is a lot of cars for one road",
        "you are evil and I respect it",
        "someone will rage quit over this",
        "add a few more, make it interesting",
    ),
}

FOLLOW_SAME = {
    "disco": (
        "still dancing, still winning",
        "the coins are twice as shiny, trust me",
        "encore, encore",
        "I should have charged for tickets",
    ),
    "speed": (
        "no refunds on velocity",
        "cars are going fast enough to file complaints",
        "speed limit is just a suggestion today",
        "keep your eyes on the road, and your hands on the wheel",
    ),
    "slow": (
        "see, I can be nice sometimes",
        "this is my gift for surviving this long",
        "the cars are practically waving hello",
        "enjoy the scenic route",
    ),
    "coins": (
        "keep grabbing, there is more where that came from",
        "I think I overdid the coin rain",
        "your wallet is welcome",
        "make it rain, make it rain",
    ),
    "fling": (
        "I promise the next one is not my fault",
        "landing looks rough, ouch",
        "please rate your flight experience",
        "physics is just a rumor",
    ),
    "fog": (
        "the fog is not going anywhere, good luck",
        "just follow the vibes",
        "I see nothing, so everything is fine",
        "still foggy, still confident",
    ),
    "shield": (
        "enjoy it while it lasts, champion",
        "you are basically a tank right now",
        "do something cool with it",
        "shield timer is ticking, hurry",
    ),
    "heal": (
        "try to stay healthy this time",
        "that life was imported, handle with care",
        "no more favors after this",
        "take care of the car, it has feelings",
    ),
    "boost": (
        "the boost is still burning, steer safely",
        "that is some serious horsepower",
        "I would like a photo of the flames",
        "speed is cheaper when it is free",
    ),
    "jackpot": (
        "I regret nothing, the points are real",
        "you are welcome, come again",
        "the scoreboard smiled a little",
        "points printed fresh today",
    ),
    "shake": (
        "still shaking, still smiling",
        "this is a free massage for the screen",
        "I am trying to help you wake up",
        "vibration level: spicy",
    ),
    "dark": (
        "it is just a little dark, you will adjust",
        "trust your instincts, driver",
        "I can hear the cars, can you",
        "the darkness is temporary, I promise",
    ),
    "traffic": (
        "more cars are on the way, do not panic",
        "this is the best traffic simulation ever",
        "if you crash, at least it was scenic",
        "the road has never been this popular",
    ),
}

GENERIC = (
    "okay everyone, behave",
    "this is going to be in the logs",
    "I blame the intern",
    "do not tell the players it was us",
    "best admin moment of the week",
    "we should really stop doing this",
    "I am not sorry, I am just saying",
    "no one is reading this chat anyway",
    "we are very professional, I swear",
    "that was my last one, I promise",
)


class AdminAbuse:
    FIRST_MIN = 30.0
    FIRST_MAX = 45.0
    GAP_MIN = 35.0
    GAP_MAX = 55.0
    DURATION = 10.0
    WARNING = 2.0
    BANNER_Y = 190
    LOG_Y = 220
    LOG_STEP = 26
    LOG_LINES = 4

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
        self.script = []
        self.elapsed = 0.0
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

    def _build_script(self, command):
        other = OWNER if self.sender == ADMIN else ADMIN
        self.script = [
            (2.5, other, random.choice(FOLLOW_OTHER[command])),
            (5.0, self.sender, random.choice(FOLLOW_SAME[command])),
            (7.5, other, random.choice(GENERIC)),
            (9.0, self.sender, random.choice(GENERIC)),
        ]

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
        self.elapsed += dt
        while self.script and self.script[0][0] <= self.elapsed:
            _, who, text = self.script.pop(0)
            self.log.append((who, text))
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
        self.elapsed = 0.0
        self._build_script(command)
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
        self.script = []
        self.elapsed = 0.0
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

        for i, (who, text) in enumerate(self.log[-self.LOG_LINES:]):
            line = fonts[2].render(f"{who}: {text}", True, TAG_COLORS[who])
            self._blit_line(screen, line, (WIDTH // 2, self.LOG_Y + i * self.LOG_STEP))
