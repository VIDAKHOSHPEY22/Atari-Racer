<p align="center">
  <img src="https://img.shields.io/github/stars/VIDAKHOSHPEY22/Atari-Racer?style=for-the-badge&logo=github&color=ff6b6b" alt="Stars" />
  <img src="https://img.shields.io/github/license/VIDAKHOSHPEY22/Atari-Racer?style=for-the-badge&color=95e1d3" alt="License" />
  <img src="https://img.shields.io/github/last-commit/VIDAKHOSHPEY22/Atari-Racer?style=for-the-badge&color=a8e6cf" alt="Last Commit" />
  <img src="https://img.shields.io/github/v/release/VIDAKHOSHPEY22/Atari-Racer?style=for-the-badge&color=ffd93d" alt="Latest Release" />
</p>

<h1 align="center">ATARI RACER</h1>

<p align="center">
  <b>A 2D endless arcade racing game built with Python and Pygame CE</b>
  <br />
  Dodge traffic, collect coins, upgrade your car, and survive as the road gets faster
</p>

---

## About the Project

ATARI RACER is a modular 2D endless racing game made with Python and Pygame CE. Choose from five cars, steer through traffic, avoid road hazards, collect coins, and use nitro to extend your run.

The game includes a garage with permanent upgrades, a survival-based scoring multiplier, combo rewards for clean passes, unlockable achievements, random Admin Abuse events, sound effects, and persistent high scores and progress.

The game uses an 800 × 600 logical canvas. Its resizable window scales the original 4:3 game view proportionally, without stretching the gameplay.

---

## Gameplay Preview

<p align="center">
  <img src="screenshots/car.gif" width="90%" alt="ATARI RACER gameplay preview">
</p>

---

## Screenshots

### Menu

<p align="center">
  <img src="screenshots/ci/menu.png" width="90%" alt="ATARI RACER main menu">
</p>

### Garage

<p align="center">
  <img src="screenshots/ci/garage.png" width="90%" alt="ATARI RACER garage">
</p>

### Gameplay

<p align="center">
  <img src="screenshots/ci/gameplay.png" width="90%" alt="ATARI RACER gameplay">
</p>

### Admin Abuse

<p align="center">
  <img src="screenshots/ci/admin.png" width="90%" alt="ATARI RACER admin abuse event started by the admin">
</p>

<p align="center">
  <img src="screenshots/ci/admin_owner.png" width="90%" alt="ATARI RACER admin abuse event started by the owner">
</p>

### Paused

<p align="center">
  <img src="screenshots/ci/paused.png" width="90%" alt="ATARI RACER pause screen">
</p>

### Game Over

<p align="center">
  <img src="screenshots/ci/gameover.png" width="90%" alt="ATARI RACER game over screen">
</p>

---

## Quick Start

```bash
git clone https://github.com/VIDAKHOSHPEY22/Atari-Racer.git
cd Atari-Racer

python -m pip install -r requirements.txt
python atari.py
```

**Requirements:** Python 3.13

---

## Features

| Feature | Description |
|---|---|
| Five Car Skins | Choose between Rally, Retro, Viper, Arctic, and Phantom |
| Resizable Window | Resize the window while preserving the 4:3 gameplay aspect ratio |
| Five Obstacle Types | Avoid traffic cars, barriers, oil slicks, cones, and speed bumps |
| Nitro Boost | Spend 50 score points to activate a 1.5-second speed boost |
| Survival Multiplier | The score multiplier increases with survival time, from ×1.0 up to ×4.0 |
| Combo Rewards | Consecutive clean passes build a combo multiplier up to ×4.0 |
| Combined Scoring | Survival and combo multipliers are combined, with a maximum multiplier of ×5.0 |
| Coin Collection | Collect coins for points; the base coin value is 5 points before multipliers |
| Progressive Difficulty | Obstacle speed and spawn frequency increase as the run continues |
| Level Progression | Reach score thresholds to advance through levels |
| Garage Upgrades | Buy permanent top-speed and starting-life upgrades with earned coins |
| Admin Abuse | An Admin and a Owner randomly run chat commands that help or hurt you, with a chat log between them (events will become longer, and more fun messages!) |
| Collision Feedback | Impacts trigger screen shake, sparks, particles, a red impact flash, and brief slow motion |
| Nitro Visuals | Boost activates animated exhaust flames and a glow around the player car |
| Smooth Menus | Car selection slides between skins and screens fade during transitions |
| Procedural Audio | Game sounds are generated at runtime for coins, boost, level-ups, hits, explosions, and power-ups |
| Achievements | Unlock 16 achievements for scores, survival, coins, boosts, levels, and clean runs |
| Persistent Progress | High score, wallet, upgrades, statistics, and unlocked achievements are saved locally |
| Game States | Separate menu, garage, playing, pause, and game-over states |
| Automated Screenshots | CI captures the menu, garage, gameplay, admin abuse, pause, and game-over screens on every code change |

---

## Controls

| Input | Action |
|---|---|
| ← / → | Steer left and right |
| SPACE | Activate nitro boost (costs 50 score points) |
| P | Pause or resume |
| Mouse click | Navigate menus, select cars, use garage upgrades, and interact with pause/game-over buttons |
| R | Restart from the Game Over screen |

The game window can be resized. The 800 × 600 logical canvas is scaled proportionally, and mouse positions are converted back to the game canvas for button interaction.

---

## Scoring

There are two scoring multipliers:

### Survival-Time Multiplier

| Time Survived | Multiplier |
|---|---|
| 0–29 seconds | ×1.0 |
| 30–59 seconds | ×1.5 |
| 60–89 seconds | ×2.0 |
| 90–119 seconds | ×2.5 |
| 120–149 seconds | ×3.0 |
| 150 seconds or more | ×4.0 |

### Clean-Pass Combo

Passing an obstacle without colliding increases the combo count. The combo remains active for 2.4 seconds between clean passes. A collision resets the combo.

| Consecutive Clean Passes | Combo Multiplier |
|---|---|
| 1–2 | ×1.0 |
| 3–6 | ×1.5 |
| 7–11 | ×2.0 |
| 12–17 | ×2.5 |
| 18–24 | ×3.0 |
| 25 or more | ×4.0 |

The survival-time and combo multipliers are combined. The final multiplier is capped at ×5.0.

- Passing a traffic car awards 2 base points.
- Passing a barrier, cone, or speed bump awards 1 base point.
- Collecting a coin awards 5 base points before multipliers.
- Oil slicks affect steering; they do not award clean-pass points.

---

## Obstacles & Collision Effects

The road contains five obstacle types:

- **Traffic cars:** moving vehicles that must be avoided.
- **Barriers:** solid road obstacles.
- **Oil slicks:** cause the player car to slide temporarily.
- **Cones:** additional road hazards.
- **Speed bumps:** obstacles that must be avoided to prevent a crash.

When a collision occurs, the game applies several effects:

- The player loses one life.
- Sparks and particle bursts appear around the impact point.
- The screen shakes and a red impact flash appears.
- Gameplay briefly slows down to emphasize the collision.
- The player receives a short invincibility period after a non-fatal hit.

The player starts with three lives. Garage life upgrades can increase the starting number of lives.

---

## Admin Abuse

During a run, one admin and a owner, `[ADMIN] TheM1ddleM1n` and `[OWNER] VIDAKHOSHPEY22`, take turns running chat commands on the game. A flashing banner warns you for 1.5 seconds, then the command runs for 6 seconds. The other admin replies in a small chat log under the HUD.

- The first event happens 30 to 45 seconds into a run, then every 35 to 55 seconds after each event ends.
- The same command is never picked twice in a row.
- Events wait until you are not invincible and the crash flash has ended.
- At 1 life, risky commands are removed from the pool.
- Timers only run while you are racing, so pausing freezes them.

| Command | Effect |
|---|---|
| `;disco all` | Rainbow tint and coins are worth double |
| `;speed all 140` | Obstacles move 1.4x faster |
| `;slow all 60` | Obstacles move 0.6x as fast |
| `;give coins all` | A coin spawns in a random lane every 0.2 seconds |
| `;fling me` | Your car slides sideways like an oil slick hit |
| `;fog all` | A gray haze covers the road |
| `;god me` | About 5 seconds of invincibility |
| `;heal me` | +1 life, or +50 score at full lives |
| `;boost me` | A free nitro boost |
| `;give score me 100` | +100 score |
| `;shake all` | Constant mild screen shake |
| `;blind all` | A dark overlay covers the screen |
| `;spawn traffic` | Extra obstacles spawn every 0.9 seconds |

---

## Cars & Garage Upgrades

### Available Cars

| Skin | Appearance |
|---|---|
| Rally | White with a yellow roof and blue accents |
| Retro | Cream body with a brown roof |
| Viper | Deep red with orange accents |
| Arctic | Ice blue with cyan accents |
| Phantom | Dark purple with pink accents |

### Permanent Upgrades

| Upgrade | Effect | Maximum Level |
|---|---|---|
| Top Speed | Adds 4% player speed per level | 5 |
| Extra Life | Adds one starting life per level | 2 |

Upgrades are purchased with coins earned during runs. The wallet and upgrade levels are saved between sessions.

---

## Achievements

The game includes 16 unlockable achievements:

| Achievement | Condition |
|---|---|
| Pocket Change | Collect your first coin |
| Coin Collector | Collect 100 coins over time |
| Coin Hoarder | Collect 1,000 coins over time |
| Rookie Racer | Score 500 in one run |
| Road Legend | Score 2,000 in one run |
| Apex Racer | Score 5,000 in one run |
| Dedicated Driver | Play 25 runs |
| Minute Man | Survive 60 seconds in one run |
| Endurance | Survive 180 seconds in one run |
| Immortal | Survive 300 seconds in one run |
| Nitro Junkie | Use boost 10 times |
| Getting Serious | Reach level 5 |
| Elite | Reach level 10 |
| Unlucky | Get eliminated at level 1 |
| Untouchable | Survive 60 seconds without being hit, then restart, return to the menu, or close the window |
| Big Spender | Spend 500 coins in the garage |

---

## Installation

### Dependencies

The project requirements are listed in `requirements.txt`:

- **pygame-ce** — the Pygame Community Edition runtime.
- **numpy** — used to generate procedural sound effects; the sound system has a silent fallback if NumPy is unavailable.
- **pytest** — used for the project's automated tests.

### Install

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Run

```bash
python atari.py
```

### Run Tests

```bash
python -m pytest
```

---

## Automated Screenshots

On every push to `main` that touches `.py` files, `requirements.txt`, or `.github/workflows/CI.yml`, the CI workflow runs the game headlessly and captures the menu, garage, gameplay, admin abuse, pause, and game-over screens into `screenshots/ci/`.

- Runs use a frozen animation clock and a fixed random seed, so the screenshots only change when the game's visuals change. The garage screenshot uses a wallet of 1000 coins.
- The admin screenshots (`admin.png` and `admin_owner.png`) show a scripted event from each admin with a sample chat log.
- If any image changes, the bot commits the updated files to `main` with the message `Update CI screenshots`.
- On pull requests, the screenshots are not committed; download them from the `screenshots` artifact on the workflow run.
- **Do not edit the files in `screenshots/ci/` by hand; they are overwritten by CI.**

---

## Project Structure

```
Atari-Racer/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   ├── workflows/
│   │   └── CI.yml
│   ├── dependabot.yml
│   └── pull_request_template.md
├── atari.py
├── core/
│   ├── game.py
│   ├── settings.py
│   └── state.py
├── data/
│   ├── achievements.py
│   ├── skins.py
│   └── upgrades.py
├── entities/
│   ├── coin.py
│   ├── obstacles.py
│   ├── player.py
│   └── road.py
├── systems/
│   ├── achievements.py
│   ├── admin_abuse.py
│   ├── hud.py
│   ├── particle.py
│   └── sound.py
├── ui/
│   ├── button.py
│   └── menus.py
├── utils/
│   ├── drawing.py
│   ├── helpers.py
│   └── persistence.py
├── tests/
├── screenshots/
│   ├── ci/
│   └── car.gif
├── achievements.txt
├── highscore.txt
├── progress.txt
├── stats.txt
├── requirements.txt
├── LICENCE
└── README.md
```

---

## Saved Data

The game stores local progress in these files:

- `highscore.txt` — your best high score.
- `progress.txt` — coin wallet and garage upgrade levels.
- `stats.txt` — achievement statistics.
- `achievements.txt` — unlocked achievement IDs.

Keep these files if you want to preserve your progress.

---

## Building an Executable

You can create a Windows executable with PyInstaller:

```bash
python -m pip install pyinstaller
pyinstaller --onefile --windowed atari.py
```

The executable is generated in the `dist` directory. Test the packaged build on the target machine and include any required runtime assets or data files when distributing it.

---

## Contributors

<table align="center">
  <tr>
    <td align="center">
      <a href="https://github.com/TheM1ddleM1n">
        <img src="https://github.com/TheM1ddleM1n.png?size=80" width="70" height="70" alt="TheM1ddleM1n" />
        <br />
        <b>TheM1ddleM1n</b>
      </a>
      <br />
      <img src="https://img.shields.io/badge/-Co--Owner-blue?style=flat-square" alt="Co-Owner" />
    </td>
    <td align="center">
      <a href="https://github.com/procopioos">
        <img src="https://github.com/procopioos.png?size=80" width="70" height="70" alt="procopioos" />
        <br />
        <b>procopioos</b>
      </a>
      <br />
      <img src="https://img.shields.io/badge/-Core%20Contributor-d4af37?style=flat-square" alt="Core Contributor" />
    </td>
    <td align="center">
      <a href="https://github.com/Esmaili963">
        <img src="https://github.com/Esmaili963.png?size=80" width="70" height="70" alt="Esmaili963" />
        <br />
        <b>Esmaili963</b>
      </a>
      <br />
      <img src="https://img.shields.io/badge/-Core%20Contributor-d4af37?style=flat-square" alt="Core Contributor" />
    </td>
  </tr>
  <tr>
    <td align="center">
      <a href="https://github.com/YALDAKHOSHPEY">
        <img src="https://github.com/YALDAKHOSHPEY.png?size=80" width="70" height="70" alt="Yalda" />
        <br />
        <b>Yalda</b>
      </a>
      <br />
      <img src="https://img.shields.io/badge/-Contributor-lightgrey?style=flat-square" alt="Contributor" />
    </td>
    <td align="center">
      <a href="https://github.com/anannyami">
        <img src="https://github.com/anannyami.png?size=80" width="70" height="70" alt="Ananya" />
        <br />
        <b>Ananya</b>
      </a>
      <br />
      <img src="https://img.shields.io/badge/-Contributor-lightgrey?style=flat-square" alt="Contributor" />
    </td>
    <td align="center">
      <a href="https://github.com/saurav714">
        <img src="https://github.com/saurav714.png?size=80" width="70" height="70" alt="Saurav" />
        <br />
        <b>Saurav</b>
      </a>
      <br />
      <img src="https://img.shields.io/badge/-Contributor-lightgrey?style=flat-square" alt="Contributor" />
    </td>
  </tr>
</table>

---

## License

This project is licensed under the MIT License. See [LICENCE](LICENCE) for details.
