# Stick Jump

A comic-book flying game in your browser.
Pick a stick figure. Pick a world. Get through the gaps by tapping or by yelling.

**Play it: https://buttaadem.github.io/stick-jump/**

![Lil Bean flying through Night City in the rain](pictures/lil-bean.png)

One HTML file. No libraries. No installs.

## How to play

Pick a hero, a world and how you play. Hit PLAY.

**Tap**

- Space, W, click or tap to boost.
- Don't hit the buildings.
- Stars give points. 3 stars = SUPER, you fly through everything.
- Scrape past an edge for a CLOSE CALL.

**Voice**

- Allow the mic. Try the mic test in the lobby first.
- Louder = higher.
- You get 3 seconds to practice.
- No dying. You get stuck on a wall until you line up with the gap.
- Scream for 3 seconds = FEVER, double points.
- Music is off here, so the mic doesn't hear it.

The mic sound stays in your browser.
It is never recorded and never sent anywhere.
The game only reads how loud you are.
Pick Tap or 2 Player and the mic turns off.

**2 Player**

One screen, one race.

- Player 1: Space, W or the left half of the screen.
- Player 2: Up arrow, Enter or the right half.

P = pause. Esc = menu.

![Two players racing in Sky High](pictures/two-player.png)

## Heroes

![The 6 heroes](pictures/heroes-lineup.png)

| Hero | Power |
|---|---|
| Ink | Shout waves push you up |
| Red | Angry shout waves |
| Captain Cape | Flies |
| Jet Jo | Jetpack pilot |
| Lasso Lou | Swings on a lasso |
| Lil Bean | Propeller hat |

## Worlds

![The 4 worlds](pictures/worlds-lineup.png)

| World | What happens |
|---|---|
| Ink | Black ink on notebook paper |
| Pop City | Bright comic day |
| Night City | Rain and lightning |
| Sky High | Wind gusts push you around |

## Run it yourself

1. Download this repo.
2. Open `index.html` in your browser.

That's it. The font comes from Google Fonts, so offline it looks a bit different.

## How it works

- **The loop.** Every frame: read your input, move the game, draw it.
- **Fixed timestep.** The game always moves in steps of 1/120 of a second. The screen only draws it. So it plays the same speed on a slow or fast screen.
- **Mic to lift.** The browser gives the mic sound to an analyser. The game reads how loud it is, takes away the room noise, and turns that into a number from 0 to 1. That number pushes your hero up.
- **The lobby** is normal HTML on top. The game is drawn on a canvas.
- **Saving.** Best scores and badges stay in your browser.

## Testing

A bot opens the game in Chrome and checks it: the mic turns off, all 24 hero and world pairs play, voice, 2 player, phone screen.

You need Python, Playwright and Chrome.

```
pip install playwright
python3 tests/test_game.py          # everything
python3 tests/test_game.py micoff   # one test
```

## Built with

Built with Claude.

## License

MIT. See [LICENSE](LICENSE).
