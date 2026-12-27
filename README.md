# Stick Jump

A comic-book flying game in your browser. Pick a stick figure, pick a world, and get through the gaps by tapping or by yelling.

## ▶ [Play it: buttaadem.github.io/stick-jump](https://buttaadem.github.io/stick-jump/)

**One HTML file. No libraries. No installs.** 6 heroes, 4 worlds, voice control, 2 players on one screen.
<p align="center">
<img src="pictures/hero-jet.gif" width="32%" alt="Jet Jo flying with a jetpack through Night City in the rain">
<img src="pictures/duo.gif" width="32%" alt="Two players racing in Sky High, Lasso Lou and Jet Jo">
<img src="pictures/boss.gif" width="32%" alt="A boss building with a sliding gap in Pop City">
</p>
This page is the whole project: what I wanted, what was hard, how it works, and how to make it your own.

## Contents

- [The goal](#the-goal)
- [What made it hard](#what-made-it-hard)
- [The lobby](#the-lobby)
- [The heroes](#the-heroes)
- [The worlds](#the-worlds)
- [Three ways to play](#three-ways-to-play)
- [Stars, bosses and powers](#stars-bosses-and-powers)
- [Menus and screens](#menus-and-screens)
- [How it was built](#how-it-was-built)
- [Problems and fixes](#problems-and-fixes)
- [How it works](#how-it-works)
- [Key numbers](#key-numbers)
- [Run it yourself](#run-it-yourself)
- [Make it yours](#make-it-yours)
- [Tests](#tests)
- [Known limits](#known-limits)
- [What I learned](#what-i-learned)
- [Credits and license](#credits-and-license)

## The goal

I started with a small idea: a Flappy Bird style game with a stick figure, black and white, with random gaps.

Every time I played it, I wanted one more thing:

1. Make it work: tap to fly.
2. Make it different: play it with your **voice**. Louder = higher.
3. Make voice fair: practice time, softer physics, no dying.
4. Make it fun: boss buildings, stars, a ghost of your best run.
5. Make it look like a real game: comic style, heroes, worlds, a lobby.
6. Make it feel good: smooth engine, combos, super powers, music, 2 players.
7. Make it public: fix what a stranger would trip on.

I built it with Claude. I brought the ideas, played it and made the calls.

## What made it hard

| Hard part | Why | What I did |
|---|---|---|
| Random gaps can be impossible | A gap at the top and then one at the bottom can't be reached | Each gap can only move so far from the last one |
| Screens run at different speeds | A fast screen would mean a fast game | The game moves in fixed steps |
| Voice is noisy | Fans, music, echo | Learn the room noise and take it away, then smooth |
| Voice is hard to control | You can't yell as exactly as you can tap | Air drag, warm-up, and no dying |
| Browsers block mics | Some places never allow it | Clear messages, and it goes back to the lobby |
| Fair hits on a thin figure | A stick figure is mostly empty space | One small circle around every hero |

## The lobby

Everything you pick is on one page. The little pictures are drawn by the game itself.
<table>
<tr>
<td align="center" width="50%"><img src="pictures/lobby-heroes.jpg" width="100%" alt="Step 1, pick your hero: six cards, Lasso Lou selected"></td>
<td align="center" width="50%"><img src="pictures/lobby-worlds.jpg" width="100%" alt="Step 2, pick your world: Ink, Pop City, Night City and Sky High"></td>
</tr>
</table>
<table>
<tr>
<td align="center" width="33%"><img src="pictures/lobby-play-tap.jpg" width="100%" alt="Step 3 with Tap selected"></td>
<td align="center" width="33%"><img src="pictures/lobby-play-voice.jpg" width="100%" alt="Step 3 with Voice selected, showing the mic test bar and sensitivity slider"></td>
<td align="center" width="33%"><img src="pictures/lobby-play-duo.jpg" width="100%" alt="Step 3 with 2 Player selected, showing the second hero picker"></td>
</tr>
</table>
<table>
<tr>
<td align="center" width="50%"><img src="pictures/lobby-settings.jpg" width="100%" alt="Settings: music and sound effects"></td>
<td align="center" width="50%"><img src="pictures/lobby-badges.jpg" width="100%" alt="Badges: First Flight, Ten Club and Boss Breaker unlocked, five still grey"></td>
</tr>
</table>
## The heroes

Six heroes. Every one works in every world.

![The 6 heroes: Ink, Red, Captain Cape, Jet Jo, Lasso Lou and Lil Bean](pictures/heroes-lineup.png)
<table>
<tr>
<td align="center" width="33%"><b>Ink</b><br><img src="pictures/hero-ink.gif" width="100%" alt="Ink in play: The original. Mouth opens when you shout, sound waves push you up."><br>The original. Mouth opens when you shout, sound waves push you up.<br><i>SUPER: INK STORM</i></td>
<td align="center" width="33%"><b>Red</b><br><img src="pictures/hero-red.gif" width="100%" alt="Red in play: Black headband, angry eye, red shout waves."><br>Black headband, angry eye, red shout waves.<br><i>SUPER: RAGE MODE</i></td>
<td align="center" width="33%"><b>Captain Cape</b><br><img src="pictures/hero-cape.gif" width="100%" alt="Captain Cape in play: The floatiest one. The cape flaps harder as you rise."><br>The floatiest one. The cape flaps harder as you rise.<br><i>SUPER: SUPER FLIGHT</i></td>
</tr>
<tr>
<td align="center" width="33%"><b>Jet Jo</b><br><img src="pictures/hero-jet.gif" width="100%" alt="Jet Jo in play: Jetpack. Punchy, and louder means a bigger flame."><br>Jetpack. Punchy, and louder means a bigger flame.<br><i>SUPER: TURBO</i></td>
<td align="center" width="33%"><b>Lasso Lou</b><br><img src="pictures/hero-lasso.gif" width="100%" alt="Lasso Lou in play: Throws a lasso at the next building and swings."><br>Throws a lasso at the next building and swings.<br><i>SUPER: ROUND UP</i></td>
<td align="center" width="33%"><b>Lil Bean</b><br><img src="pictures/hero-bean.gif" width="100%" alt="Lil Bean in play: Propeller hat. Louder means a faster spin."><br>Propeller hat. Louder means a faster spin.<br><i>SUPER: BUBBLE</i></td>
</tr>
</table>
## The worlds

![The 4 worlds side by side: Ink, Pop City, Night City and Sky High](pictures/worlds-lineup.png)
<table>
<tr>
<td align="center" width="25%"><b>Ink</b><br><img src="pictures/world-ink.jpg" width="100%" alt="Ink world in play: striped pillars on dotted notebook paper"><br>Black ink on notebook paper</td>
<td align="center" width="25%"><b>Pop City</b><br><img src="pictures/world-pop.jpg" width="100%" alt="Pop City in play: bright buildings, sun and clouds"><br>Bright comic day</td>
<td align="center" width="25%"><b>Night City</b><br><img src="pictures/world-night.jpg" width="100%" alt="Night City in play: lit towers, moon and rain"><br>Rain and lightning</td>
<td align="center" width="25%"><b>Sky High</b><br><img src="pictures/world-sky.jpg" width="100%" alt="Sky High in play: stone columns above the clouds"><br>Wind gusts push you</td>
</tr>
</table>
Two worlds do something to you, not just look different:

<p align="center">
<img src="pictures/gust.gif" width="40%" alt="A wind gust in Sky High pushing Captain Cape, with white wind lines">
<img src="pictures/lightning.jpg" width="40%" alt="Lightning lighting up Night City">
</p>
Far layers move slower than near ones. That is what makes flat drawings feel deep. Each world also has its own song, made live in code.

## Three ways to play

Pick a hero, a world and how you play. Hit PLAY.

### Tap

- Space, W, click or tap to boost.
- Don't hit the buildings or the ground.
- Lasso Lou is different: he swings, and a tap reels the rope in.

<p align="center">
<img src="pictures/screen-ready.jpg" width="40%" alt="Start card in Pop City with the controls">
<img src="pictures/close-call.jpg" width="40%" alt="Red scraping past a building with a CLOSE CALL burst">
</p>
### Voice

- Allow the mic. Try the mic test in the lobby first.
- Louder = higher.
- You get 3 seconds to practice.
- No dying. You get stuck on a wall until you line up with the gap.
- Music is off here, so the mic doesn't hear it.

The mic sound stays in your browser. It is never recorded and never sent anywhere. The game only reads how loud you are. Pick Tap or 2 Player and the mic turns off.

<table>
<tr>
<td align="center" width="33%"><img src="pictures/screen-warmup.jpg" width="100%" alt="Voice warm-up: countdown and the words find your volume, the ground is safe"><br>Warm-up</td>
<td align="center" width="33%"><img src="pictures/voice.gif" width="100%" alt="Voice mode: Red hovering with red shout waves and a volume meter on the left"><br>Flying by voice</td>
<td align="center" width="33%"><img src="pictures/voice-stuck.jpg" width="100%" alt="Voice mode while quiet: Ink on the ground against a building, stuck, get into the gap"><br>Stuck, not dead</td>
</tr>
</table>
The voice pictures use a scripted loudness, so a bot could "shout" for the camera.

### 2 Player

One screen, one race.

- Player 1: Space, W or the left half of the screen.
- Player 2: Up arrow, Enter or the right half.

<p align="center">
<img src="pictures/duo.gif" width="40%" alt="Two players racing with separate scores in Sky High">
<img src="pictures/screen-duo-over.jpg" width="40%" alt="End of a 2-player race: P2 WINS, with both scores">
</p>
### On a phone

The whole screen is the button, so you don't have to aim.

<table>
<tr>
<td align="center" width="33%"><img src="pictures/phone-lobby.jpg" width="100%" alt="The lobby on a phone screen"><br>Lobby</td>
<td align="center" width="33%"><img src="pictures/phone.jpg" width="100%" alt="Playing on a phone held upright, with MENU and PAUSE buttons"><br>Upright</td>
<td align="center" width="33%"><img src="pictures/phone-wide.jpg" width="100%" alt="A 2-player race on a phone held sideways"><br>Sideways, 2 players</td>
</tr>
</table>
These are Chrome's phone mode on a computer, not a real phone.

## Stars, bosses and powers

<table>
<tr>
<td align="center" width="33%"><img src="pictures/star.jpg" width="100%" alt="Red grabbing a star with a ZAP burst"><br><b>Star</b><br>Sits in a tighter gap. 3 of them = SUPER</td>
<td align="center" width="33%"><img src="pictures/super.gif" width="100%" alt="Red in SUPER mode in Night City, inside a glowing shield"><br><b>SUPER</b><br>5 seconds of flying through everything</td>
<td align="center" width="33%"><img src="pictures/boss.gif" width="100%" alt="Red BOSS building with a gap that slides up and down"><br><b>BOSS</b><br>Every 10th building. Its gap slides</td>
</tr>
</table>
<table>
<tr>
<td align="center" width="50%"><img src="pictures/fever.jpg" width="100%" alt="FEVER in voice mode: the colors flip and points are doubled"><br><b>FEVER</b><br>Voice only. Stay loud 3 seconds for double points</td>
<td align="center" width="50%"><img src="pictures/ghost.jpg" width="100%" alt="A faded BEST figure flying next to Ink"><br><b>Ghost</b><br>Your best run flies next to you</td>
</tr>
</table>
### Scoring

| What you do | Points | Adds to combo |
|---|---|---|
| Get past a building | 1 | no |
| CLOSE CALL: scrape past an edge | 2 | 1 |
| Grab a star | 3 | 1 |
| Get past a BOSS (every 10th building, its gap slides) | 3 | 2 |

- **Combo.** Every 3 combo adds one to your multiplier, up to x4. A combo runs out after 4 seconds with nothing new.
- There is no ghost in 2 Player.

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

## Menus and screens

`P` = pause. `Esc` = menu.

<p align="center">
<img src="pictures/screen-pause.jpg" width="40%" alt="Pause box with RESUME and END RUN">
<img src="pictures/screen-over.jpg" width="40%" alt="Game over card made like a comic cover: score, best, stats, NEW BEST stamp, badges">
</p>
## How it was built

Versions 1 to 6 took one day. Version 7, a few days later, made it ready for strangers.

| Version | Date | The big idea | What it added |
|---|---|---|---|
| v1 | 2026-12-16 | Make it work | Stick figure, gravity, pillars, fair random gaps |
| v2 | 2026-12-16 | Make it different | Voice mode and an "ouch" on every tap |
| v3 | 2026-12-16 | Make voice fair | Practice countdown, softer physics, no dying |
| v4 | 2026-12-16 | Make it fun | Boss, FEVER, ghost, stars |
| v5 | 2026-12-16 | Make it look real | Lobby, 6 heroes, 4 worlds, comic bursts |
| v6 | 2026-12-16 | Make it feel good | Fixed timestep, combos, SUPER, 2 players, music, badges, weather |
| v7 | 2026-12-24 to 26 | Make it public | Mic turns off, phone fixes, 3 heroes redrawn, tests, license |

The repo starts at v7, so there are no screenshots of the older versions here.

For v7, three heroes got a new look, because they were too close to famous superheroes for a project with my name on it. Only the looks changed, not the physics.

## Problems and fixes

### The building caps didn't count

The caps were drawn 6 pixels wider than the part that could hit you. So you could fly through a black bar. I added the caps to the hit check.

Below, the colored lines are drawn on for this page: pink is what could hit you, green is what was added.

<p align="center">
<img src="pictures/bug-caps-before.jpg" width="40%" alt="Before: the hero circle overlaps the black cap but not the pink hit box">
<img src="pictures/bug-caps-after.jpg" width="40%" alt="After: a green hit box covers the cap, so it counts">
</p>
### Mic settings showed in Tap mode

The page hid them, but a style rule showed them again. One line of CSS fixed it: `.row[hidden]{display:none}`. The "before" picture is the bug made again by switching that line off.

<table>
<tr>
<td align="center" width="50%"><img src="pictures/bug-mic-before.jpg" width="100%" alt="Before: Tap is selected but the mic test and slider still show"><br>Before</td>
<td align="center" width="50%"><img src="pictures/bug-mic-after.jpg" width="100%" alt="After: Tap is selected and no mic rows show"><br>After</td>
</tr>
</table>
### The rest

| Problem | Why | Fix |
|---|---|---|
| Voice didn't work in a preview window | The preview blocked the mic, even though Chrome allowed it | Play from the file or a real web page |
| Voice was too hard | You can't stop shouting as fast as you can stop tapping | Practice time, air drag, no dying |
| A silent player jumped into the gap | The "inside the gap" check started 6 pixels early | Check against the real building width |
| Lasso Lou snapped into buildings | A hard rope yanks when it runs out | A springy rope with damping |
| One hero clipped the caps | His jump was a bit stronger than the rest | Made the jumps match |
| Pop-ups covered the game | "CLOSE CALL!" fired on almost every building | It now needs a closer scrape, and bursts got smaller |
| The mic never turned off | The game didn't keep hold of the mic, so it couldn't stop it | Keep it, stop it when you leave Voice |
| A late "Allow" switched you back to Voice | The browser answered after you had picked Tap | Only the newest request counts |
| Phones flashed blue on every tap | The browser tints what you tap, and here that is everything | One line of CSS |
| Taps beside the game did nothing | Only the game box listened | The whole screen plays |
| An unplugged mic still said "Mic on" | Nothing watched for it | Watch for it and ask again |
| A broken save froze the game | It trusted what it read | Fall back to the defaults |

## How it works

Everything is in `index.html`. The lobby is normal HTML on top. The game is drawn on a canvas.

```mermaid
flowchart LR
  A["Input<br>tap, keys or mic"] --> B["Step<br>120 times a second"]
  B --> C["Draw<br>once per screen frame"]
  B --> D["Sound<br>made in code"]
  B --> E[("Saved in your browser<br>best, badges, settings")]
```

### The game loop

```mermaid
flowchart TD
  F["New screen frame"] --> T["Add the time that passed<br>to a bucket"]
  T --> Q{"1/120 s<br>in the bucket?"}
  Q -- yes --> S["One step:<br>move, check hits, score"]
  S --> Q
  Q -- no --> R["Draw between the<br>last two steps"]
  R --> F
```

### The game's states

```mermaid
stateDiagram-v2
  [*] --> Ready
  Ready --> Warmup: voice, you make noise
  Ready --> Playing: tap
  Warmup --> Playing: after 3 seconds
  Playing --> Paused: P
  Paused --> Playing: resume
  Playing --> Over: hit something or end run
  Over --> Ready: retry
```

### Hits

```mermaid
flowchart LR
  H["Your hero is a circle<br>radius 12"] --> P["Find the nearest point<br>on each box"]
  P --> D{"Closer than 12?"}
  D -- no --> OK["Fly on"]
  D -- yes --> M{"Mode?"}
  M -- "tap or 2 player" --> X["Knocked out"]
  M -- voice --> W["The world waits for you"]
```

Each building is 4 boxes: top, bottom and two caps. Here they are drawn over the real game:

<p align="center">
<img src="pictures/diagram-hitbox.jpg" width="40%" alt="Hit boxes drawn over the game: pink boxes on the buildings, green on the caps, a circle on the hero">
<img src="pictures/diagram-reach.jpg" width="40%" alt="A blue line on the next building showing how far up or down its gap is allowed to be">
</p>
On the right, the blue line shows where the next gap was allowed to be, measured from the gap before it.

### From your voice to lift

```mermaid
flowchart LR
  M["Mic"] --> L["How loud<br>is it?"]
  L --> N["Take away<br>room noise"]
  N --> S["Times your<br>sensitivity"]
  S --> K["Smooth it<br>0 to 1"]
  K --> U["Lift on your hero"]
  K --> FX["Mouth, flame,<br>cape, propeller"]
```

Gravity pulls down, your voice pushes up. At about 37% loudness the two are equal and you hover. It is the same for every hero with a `lift`, so voice feels fair.

### The ideas you have to get

**1. Fixed timestep.** The game always moves in steps of 1/120 of a second. The screen only draws it, and blends between the last two steps so it looks smooth. Without this, a fast screen means a fast game.

**2. The world moves, not the hero.** Your hero stays at the same spot from left to right and only goes up and down. The buildings slide toward you.

**3. Random but fair gaps.** Every gap is random, but the next one can only be so far above or below the last one. It gets harder slowly: smaller gaps, more speed.

**4. Circle against rectangle.** A detailed drawing, a very simple hit shape. Simple is fair and easy to debug.

**5. Stuck on the wall.** In voice mode the game moves the world one step, checks if you are inside a building, and if you are, moves the world back.

**6. A rope is a spring.** Lasso Lou's rope pulls harder the more it stretches. Your voice reels it in (up) or lets it out (down).

## Key numbers

Units are pixels and seconds on a 400 x 640 game screen.

| Thing | Number |
|---|---|
| Physics steps | 120 per second |
| Scroll speed, tap | 170, up to 210 |
| Scroll speed, voice | 115, up to 175 |
| Gap size | from 185 down to 135, give or take 12 |
| Gap extras | +35 voice, +12 two players, +15 boss, -22 with a star |
| How far the next gap can move | 140, up to 230 |
| Space between buildings | 185 to 255 (+45 in voice) |
| Stars | 40% of normal buildings |
| Boss | every 10th, slides 70 up and down |
| Hit circle | radius 12 |
| Close call | less than 4 from an edge |
| SUPER | 3 stars, lasts 5 s |
| FEVER | 3 s loud, lasts 6 s |

## Run it yourself

```bash
git clone https://github.com/ButtaAdem/stick-jump.git
cd stick-jump
python3 -m http.server 8000 --bind 127.0.0.1
```

Then open http://localhost:8000. You can also just double-click `index.html`. `--bind 127.0.0.1` keeps it on your own computer.

The font comes from Google Fonts, so offline it looks a bit different.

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
- 2 players must share one screen.
- Voice needs a real page. It is blocked inside a preview window.
- A loud room makes voice harder.
- SUPER, FEVER and lightning flash the screen. Careful if flashing lights bother you.
- In the Ink world, one line on the start card is wider than its box.
- The font comes from Google, so Google sees your IP address.
- Not tried on a real phone, an iPhone or Safari yet.

## What I learned

- Every game is the same loop: input, update, draw. A fixed timestep makes it feel solid.
- A tap is a moment, a voice is constant. Constant controls need drag.
- "Random" in games is really controlled random.
- Small things (tiny freezes, shake, sound words) change the feel more than big features.
- "Works for me" and "ready for strangers" are different jobs.
- A test only counts if it fails on the broken version.

## Credits and license

Built with Claude. The idea comes from Flappy Bird. The fixed timestep follows Glenn Fiedler's [Fix Your Timestep](https://gafferongames.com/post/fix_your_timestep/). The letters are the Bangers font from Google Fonts, which has its own open license.

MIT. See [LICENSE](LICENSE). Download it, change it, share it.
