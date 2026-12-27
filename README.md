# Stick Jump

A comic-book flying game in your browser. Pick a stick figure, pick a world, and get through the gaps by tapping or by yelling.

## ▶ [Play it: buttaadem.github.io/stick-jump](https://buttaadem.github.io/stick-jump/)

One HTML file. No libraries. No installs.

<p align="center"><img src="pictures/gameplay.gif" width="300" alt="Lil Bean flying through rainy Night City, then Captain Cape in Pop City, then Lasso Lou swinging through Sky High"></p>

## What you can do

**Pick 1 of 6 heroes and 1 of 4 worlds.** Every hero works in every world.

<p align="center">
<img src="pictures/lobby.jpg" width="44%" alt="The lobby: a yellow comic page with cards for the six heroes and the start of the world picker">
<img src="pictures/lil-bean.png" width="38%" alt="Lil Bean with a propeller hat flying through Night City in the rain, score 11">
</p>

![The 6 heroes: Ink, Red, Captain Cape, Jet Jo, Lasso Lou and Lil Bean](pictures/heroes-lineup.png)

| Hero | Power |
|---|---|
| Ink | Shout waves push you up |
| Red | Angry shout waves |
| Captain Cape | Flies |
| Jet Jo | Jetpack pilot |
| Lasso Lou | Swings on a lasso |
| Lil Bean | Propeller hat |

![The 4 worlds side by side: Ink, Pop City, Night City and Sky High](pictures/worlds-lineup.png)

| World | What happens |
|---|---|
| Ink | Black ink on notebook paper |
| Pop City | Bright comic day |
| Night City | Rain and lightning |
| Sky High | Wind gusts push you around |

<p align="center">
<img src="pictures/world-ink.jpg" width="24%" alt="Ink world in play: a black stick figure between striped pillars on dotted paper">
<img src="pictures/world-pop.jpg" width="24%" alt="Pop City in play: Captain Cape flying between purple and green buildings">
<img src="pictures/world-night.jpg" width="24%" alt="Night City in play: Jet Jo next to a red boss building under the moon">
<img src="pictures/world-sky.jpg" width="24%" alt="Sky High in play: Lasso Lou swinging from a cloud column during a wind gust">
</p>

**Go SUPER, yell your way through, or race a friend.**

<p align="center">
<img src="pictures/super.jpg" width="32%" alt="SUPER mode: Lil Bean inside a protective bubble in Night City">
<img src="pictures/voice.jpg" width="32%" alt="Voice mode: Ink flying in Pop City with a volume meter on the left, driven by a test tone">
<img src="pictures/phone.jpg" width="24%" alt="The game on a phone screen, with a CLOSE CALL burst and the MENU and PAUSE buttons">
</p>

<p align="center"><img src="pictures/two-player.png" width="320" alt="Two players racing in Sky High: Lasso Lou as P1 and Jet Jo as P2"></p>

## How to play

Pick a hero, a world and how you play. Hit PLAY.

**Tap**

- Space, W, click or tap to boost.
- Don't hit the buildings or the ground.
- Lasso Lou is different: he swings, and a tap reels the rope in.

**Voice**

- Allow the mic. Try the mic test in the lobby first.
- Louder = higher.
- You get 3 seconds to practice.
- No dying. You get stuck on a wall until you line up with the gap.
- Music is off here, so the mic doesn't hear it.

The mic sound stays in your browser. It is never recorded and never sent anywhere. The game only reads how loud you are. Pick Tap or 2 Player and the mic turns off.

**2 Player**

One screen, one race.

- Player 1: Space, W or the left half of the screen.
- Player 2: Up arrow, Enter or the right half.

P = pause. Esc = menu.

### Scoring

| What you do | Points | Adds to combo |
|---|---|---|
| Get past a building | 1 | no |
| CLOSE CALL: scrape past an edge | 2 | 1 |
| Grab a star | 3 | 1 |
| Get past a BOSS (every 10th building, its gap slides) | 3 | 2 |

- **Combo.** Every 3 combo adds one to your multiplier, up to x4. A combo runs out after 4 seconds with nothing new.
- **SUPER.** 3 stars. You fly through everything for 5 seconds.
- **FEVER.** Voice mode only. Stay loud for 3 seconds to get double points for 6 seconds.
- **BEST ghost.** A faded figure flies your best run next to you (not in 2 Player).

### Badges

| Badge | How you get it |
|---|---|
| First Flight | Score a point |
| Ten Club | Score 10 in a run |
| Boss Breaker | Get past a boss |
| Star Collector | 5 stars in a run |
| Screamer | Trigger FEVER |
| Super Hero | Fill the super meter |
| Daredevil | 5 close calls in a run |
| Duo Duel | Finish a 2-player race |

## Run it yourself

```bash
git clone https://github.com/ButtaAdem/stick-jump.git
cd stick-jump
python3 -m http.server 8000 --bind 127.0.0.1
```

Then open http://localhost:8000. You can also just double-click `index.html`. `--bind 127.0.0.1` keeps it on your own computer.

The font comes from Google Fonts, so offline it looks a bit different.

## How it works

Everything is in `index.html`. The lobby is normal HTML on top. The game is drawn on a canvas.

```mermaid
flowchart LR
  A["Input<br>tap, keys or mic"] --> B["Step<br>120 times a second"]
  B --> C["Draw<br>once per screen frame"]
  B --> D["Sound<br>made in code"]
  B --> E[("Saved in your browser<br>best, badges, settings")]
```

Voice mode turns your mic into one number:

```mermaid
flowchart LR
  M["Mic"] --> L["How loud<br>is it?"]
  L --> N["Take away<br>room noise"]
  N --> S["Smooth it<br>0 to 1"]
  S --> U["Lift on<br>your hero"]
```

The ideas you have to get:

**1. Fixed timestep.** The game always moves in steps of 1/120 of a second. The screen only draws it, and blends between the last two steps so it looks smooth. So it plays the same speed on a slow or fast screen. Without this, a fast screen means a fast game.

**2. The world moves, not the hero.** Your hero stays at the same spot from left to right and only goes up and down. The buildings slide toward you.

**3. Random but fair gaps.** Every gap is random, but the next one can only be so far above or below the last one. So there is no impossible jump. It gets harder slowly: smaller gaps, more speed.

**4. Circle against rectangle.** To the game your hero is just a circle. A building is rectangles. Find the point on the rectangle closest to the circle's middle. If it is closer than the radius, that's a hit.

**5. Stuck on the wall.** In voice mode, the game moves the world one step, checks if you are inside a building, and if you are, moves the world back. So it waits for you until you find the gap.

<p align="center"><img src="pictures/voice-stuck.jpg" width="300" alt="Voice mode while quiet: Ink is on the ground against a building, BONK and the words stuck, get into the gap"></p>

## Make it yours

Open `index.html` and search for these names.

| You want to change | Look for |
|---|---|
| A hero's name, power or shout word | `HEROES` |
| What a hero looks like, colors too | `drawHero()` |
| How a hero flies | `POW` |
| A world's colors, buildings and ground | `THEMES` (`bg`, `pillar`, `cap`, `ground`) |
| Music | `SONGS` and `LEAD` |
| Gap size, how far gaps jump, how often stars show up | `spawn()` |
| Speed | `SPEED` and `spd()` |
| Warm-up, SUPER and FEVER times | `WARM`, `SUPER_TIME`, `FEVER_NEED`, `FEVER_TIME` |
| Badges | `ACH`, and the `unlock()` calls |

Refresh the page and you see your change. Made something cool? Fork it and send a pull request, or open an issue.

### Hero physics

This is the `POW` table. Ink and Red both use `shout`. The units are pixels and seconds on a 400 x 640 game screen. Up is negative.

| Power | Hero | `g` | `lift` | `drag` | `up` | `down` | `tg` | `tv` |
|---|---|---|---|---|---|---|---|---|
| `shout` | Ink, Red | 1150 | 3000 | 1.6 | -380 | 420 | 1900 | -560 |
| `fly` | Captain Cape | 900 | 2450 | 2.4 | -340 | 360 | 1700 | -520 |
| `jet` | Jet Jo | 1300 | 3500 | 1.2 | -430 | 460 | 1900 | -560 |
| `prop` | Lil Bean | 1000 | 2750 | 2.0 | -360 | 380 | 1750 | -530 |
| `rope` | Lasso Lou | 1500 | | | | | 1500 | |

- Voice mode: `g` is gravity, `lift` is how hard your voice pushes, `drag` slows you down, `up` and `down` are speed limits.
- Tap and 2 Player: `tg` is gravity, `tv` is the speed a tap gives you.
- Lasso Lou has his own rope code in `stepPlayer()` and `throwLasso()`. He always falls with `g`, so his `tg` does nothing.
- `g` divided by `lift` is how loud you have to be to hover. It is about 0.37 for every hero with a `lift`, so voice feels fair.

## Tests

You need Python, Playwright and Chrome.

```bash
pip install playwright
python3 tests/test_game.py          # everything
python3 tests/test_game.py micoff   # one test
python3 tests/test_break.py         # tries to break it (takes a few minutes)
```

A bot opens the game in Chrome and checks it: the mic turns off, all 24 hero and world pairs play, voice, 2 player, phone screen. The second file mashes buttons, unplugs the mic, feeds it broken saves and plays long runs.

If Chrome is not at `/usr/bin/google-chrome`, set `CHROME=/path/to/chrome`.

## Known limits

- Scores and badges stay in one browser. No online leaderboard.
- Voice needs a real page. It is blocked inside a preview window.
- Not tried on an iPhone or Safari yet.

## Credits and license

Built with Claude. The letters are the Bangers font from Google Fonts, which has its own open license.

MIT. See [LICENSE](LICENSE). Download it, change it, share it.
