#!/usr/bin/env python3
"""Tries to break Stick Jump. Uses the helpers in test_game.py.

    python3 tests/test_break.py             all that should pass
    python3 tests/test_break.py tapflash    one, by name

KNOWN is for open bugs: they fail until someone fixes them, so they only run by name. None right now.
PAGE=/path/to/other.html runs them against another copy of the game.
"""
import random
import sys

from playwright.sync_api import sync_playwright

from test_game import (HEROES, SAVED_VOICE, SEED, SPY, TONE, WORLDS, check, game, live_tracks, lobby_open, mic_on, selected)

PHONE = dict(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, device_scale_factor=2)
SIDEWAYS = dict(viewport={'width': 667, 'height': 375}, has_touch=True, is_mobile=True, device_scale_factor=2)

# Like ASK in test_game.py, but each mic request can be answered on its own, in any order.
ASK_ONE = """(() => { const real = navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);
  window.__streams = []; window.__asks = [];
  navigator.mediaDevices.getUserMedia = c => new Promise((ok, no) => window.__asks.push({ c, ok, no }));
  window.__answer = async (i, yes) => { const a = window.__asks.splice(i, 1)[0];
    if (yes) { const s = await real(a.c); window.__streams.push(s); a.ok(s); } else a.no(new DOMException('no', 'NotAllowedError'));
    await new Promise(r => setTimeout(r, 10)); };
})();"""

# A tone mic that can be "unplugged".
LOOSE_MIC = TONE.replace('return d.stream;', """window.__unplug = () => { const k = d.stream.getTracks()[0]; k.stop(); k.dispatchEvent(new Event('ended')); };
    return d.stream;""")


def click(page, i):
    page.evaluate(f"document.getElementById('{i}').click()")


def test_fuzzmic(pw):
    """Random clicks on Tap, Voice, 2 Player, PLAY and MENU while mic answers come late, out of order, yes or no."""
    rounds = 0
    for seed in range(6):
        rnd = random.Random(seed)
        with game(pw, init=[ASK_ONE]) as page:
            for _ in range(15):
                log, last, refused = [], None, False

                def answer():
                    nonlocal refused
                    n = page.evaluate('__asks.length')
                    if not n:
                        return False
                    i, yes = rnd.randrange(n), rnd.random() < .75
                    log.append(f'answer {i} {"yes" if yes else "no"}')
                    page.evaluate(f'__answer({i}, {str(yes).lower()})')
                    refused = refused or not yes
                    return True

                for _ in range(rnd.randint(3, 10)):
                    if rnd.random() < .35:
                        answer()
                    elif lobby_open(page):
                        what = rnd.choice(['ctl-tap', 'ctl-voice', 'ctl-duo', 'ctl-voice', 'play'])
                        log.append(what)
                        click(page, what)
                        last = what
                    else:
                        log.append('menu')
                        click(page, 'menu')
                while answer():
                    pass
                sel, live, is_open = selected(page), live_tracks(page), lobby_open(page)
                mode = page.evaluate('mode')
                check(live == (1 if sel == 'voice' and page.evaluate('an !== null') else 0), f'{live} mics live with {sel} picked: {log}')
                check(is_open or mode == page.evaluate('prefs.ctl'), f'playing {mode} but the choice is {sel}: {log}')
                check(not page.inner_text('#note').startswith('asking'), f'note stuck on asking: {log}')
                if last in ('ctl-tap', 'ctl-duo'):
                    check(sel == last[4:], f'last click was {last}, but {sel} is picked: {log}')
                if last == 'ctl-voice' and not refused:
                    check(sel == 'voice' and live == 1, f'last click was Voice, but {sel} is picked: {log}')
                rounds += 1
                if not is_open:
                    click(page, 'menu')
                click(page, 'ctl-tap')
    print(f'  fuzzmic: {rounds} rounds')


def test_micagain(pw):
    """Voice game, Tap game, Voice game...: every new mic session still lifts the hero, and no mic is left on."""
    with game(pw, init=[TONE]) as page:
        for _ in range(3):
            mic_on(page)
            page.click('#play')
            page.evaluate('__volume(.8)')
            page.wait_for_function('P1().y < H / 3')
            page.click('#menu')
            page.click('#ctl-tap')
            page.click('#play')
            page.keyboard.press('Space')
            check(page.evaluate("mode === 'tap' && state === 'playing' && level === 0"), 'Tap game wrong after Voice')
            page.click('#menu')
    with game(pw, init=[SPY]) as page:
        for _ in range(40):
            click(page, 'ctl-voice')
            page.wait_for_function('an !== null', polling=10)
            click(page, 'ctl-tap')
        check(live_tracks(page) == 0, 'mics left on after 40 times on and off')


def test_saves(pw):
    """Blocked or broken saved data must not stop the game."""
    everything = "for (const k of ['prefs', 'stats', 'best', 'ghost']) localStorage.setItem('stickjump.' + k, %s);"
    prefs = "localStorage.setItem('stickjump.prefs', JSON.stringify(%s));"
    for name, script in {
            'blocked': "Object.defineProperty(window, 'localStorage', { get() { throw new DOMException('no', 'SecurityError'); } });",
            'bad JSON': everything % "'{oops'", 'null': everything % "'null'",
            'unknown heroes': prefs % "{ hero: 'nope', hero2: 'zzz' }", 'unknown control': prefs % "{ ctl: 'eyes' }",
            'junk ghost': "localStorage.setItem('stickjump.ghost', JSON.stringify(['a', null, {}, 1e99]));"}.items():
        with game(pw, init=[script]) as page:
            check_plays(page, name)


def check_plays(page, name):
    page.click('#play')
    page.keyboard.press('Space')
    before = page.evaluate('t')
    page.wait_for_timeout(300)
    check(page.evaluate('t') > before, f'game frozen: {name}')


# Ten minutes of play in a few seconds. Players can't die, so the run keeps going.
LONG = """(m) => { const lists = () => [pipes, parts, waves, pops].map(l => l.length); let most = 0, bosses = 0, supers = 0, fevers = 0, was = 0, wasF = 0;
  if (m === 'voice') readLevel = () => {}; else die = () => {};
  for (let i = 0; i < 120 * 60 * 10; i++) {
    const next = p => pipes.find(q => q.x + PW > p.x - R);
    if (m === 'voice') { const q = next(P1()); level = Math.floor(t / 7) % 3 === 0 ? .9 : P1().y > (q ? q.gy : H / 2) ? .75 : 0; }
    else for (const p of players) { const q = next(p); if (state === 'ready' || (p.vy > 0 && p.y > (q ? q.gy + Math.min(30, q.g / 2 - 45) : H / 2))) flap(p); }
    step(STEP);
    if (P1().superT > 0 && !was) supers++; was = P1().superT > 0;
    if (fever > 0 && !wasF) fevers++; wasF = fever > 0;
    most = Math.max(most, ...lists());
    for (const p of players) for (const k in p) if (typeof p[k] === 'number' && !Number.isFinite(p[k])) return { bad: k };
    if (i % 600 === 0) render(1);
  }
  bosses = players[0].st.bosses;
  return { passed, most, bosses, supers, fevers, state }; }"""


def test_long(pw):
    for m in ('tap', 'voice', 'duo'):
        with game(pw, init=[SEED, TONE]) as page:
            if m == 'voice':
                mic_on(page)
            else:
                page.click('#ctl-' + m)
            page.click('#play')
            r = page.evaluate(LONG, m)
            print(f'  long {m}: {r}')
            check('bad' not in r and r['state'] == 'playing', f'{m}: {r}')
            check(r['passed'] > 100 and r['bosses'] > 5 and r['supers'] > 0, f'{m}: not a real run {r}')
            check(m != 'voice' or r['fevers'] > 0, 'no FEVER in Voice')
            check(r['most'] < 400, f'{m}: a list keeps growing {r}')
            before = page.evaluate('t')
            page.wait_for_timeout(300)
            check(page.evaluate('t') > before, f'{m}: frozen after 10 minutes')


def test_bigmoments(pw):
    """Boss + SUPER + FEVER + wind + lightning + death + recap at once, for all 24 combos."""
    with game(pw, init=[SEED]) as page:
        for hero in HEROES:
            for world in WORLDS:
                page.evaluate(f"prefs.hero = '{hero}'; prefs.world = '{world}'; prefs.ctl = 'tap'; mark()")
                click(page, 'play')
                page.keyboard.press('Space')
                state = page.evaluate("""() => { goSuper(P1()); fever = 6; gust = 1.8; gustDir = 1; bolt = .35; spawned = 9; spawn(300);
                  for (let i = 0; i < 480 && state !== 'over'; i++) { step(STEP); if (i % 80 === 0) flap(P1()); if (i % 20 === 0) render(.5); }
                  die(P1()); for (let i = 0; i < 150; i++) step(STEP); render(1); return state; }""")
                check(state == 'over', f'{hero}/{world}: no recap')
                click(page, 'menu')


def test_mash(pw):
    keys = ['Space', 'Enter', 'ArrowUp', 'ArrowDown', 'w', 'p', 'Escape', 'Tab', 'Shift', 'a', 'Backspace', 'End']
    rnd = random.Random(4)
    for m in ('tap', 'duo', 'voice'):
        with game(pw, init=[TONE]) as page:
            if m == 'voice':
                mic_on(page)
            else:
                page.click('#ctl-' + m)
            page.click('#play')
            for i in range(300):
                page.keyboard.press(rnd.choice(keys))
                if i % 40 == 39 and lobby_open(page):
                    click(page, 'play')
            for size in ((844, 390), (200, 200), (1920, 1080), (320, 480), (1280, 720)):
                page.set_viewport_size({'width': size[0], 'height': size[1]})
                page.wait_for_timeout(30)
            if not lobby_open(page):
                click(page, 'menu')
            check_plays(page, f'after mashing in {m}')
    with game(pw) as page:
        page.click('#play')
        for _ in range(40):
            page.keyboard.down('Space')
        check(page.evaluate('P1().flaps') == 1, 'holding Space boosts more than once')


def test_sideways(pw):
    with game(pw, **SIDEWAYS) as page:
        page.tap('#play')
        c = page.locator('#c').bounding_box()
        check(c['x'] >= 0 and c['y'] >= 0 and c['x'] + c['width'] <= 667 and c['y'] + c['height'] <= 375, f'game cut off: {c}')
        page.tap('#c')
        page.tap('#pause')
        check(page.evaluate('state') == 'paused', 'PAUSE does nothing')
        page.wait_for_timeout(100)
        page.touchscreen.tap(c['x'] + c['width'] / 2, c['y'] + c['height'] * 304 / 640)
        check(page.evaluate('state') == 'playing', 'RESUME does nothing')


# ---------------- bugs that were in v6, fixed in round 2 ----------------
def test_tapflash(pw):
    with game(pw, **PHONE) as page:
        colour = page.evaluate("getComputedStyle(document.getElementById('c')).webkitTapHighlightColor")
        check(colour == 'rgba(0, 0, 0, 0)', f'every tap on a phone flashes the whole game in {colour}')


def test_yellowspace(pw):
    with game(pw, **SIDEWAYS) as page:
        page.tap('#ctl-duo')
        page.tap('#play')
        page.touchscreen.tap(60, 220)
        page.touchscreen.tap(607, 220)
        flaps = page.evaluate('players.map(p => p.flaps)')
        check(flaps == [1, 1], f'taps on the left and right half of the screen: flaps {flaps}, wanted [1, 1]')


def test_deadmic(pw):
    with game(pw, init=[LOOSE_MIC]) as page:
        mic_on(page)
        page.evaluate('__unplug()')
        page.click('#ctl-voice')
        page.wait_for_timeout(200)
        page.evaluate('__volume(.8)')
        page.wait_for_timeout(500)
        check(page.evaluate('level') > .3, f'Voice clicked after the mic was unplugged and is back: note says "{page.inner_text("#note")[:7]}", level is 0')


def test_badworld(pw):
    with game(pw, init=["localStorage.setItem('stickjump.prefs', JSON.stringify({ world: 'moon' }));"]) as page:
        check_plays(page, 'saved world that does not exist')


# ---------------- round 2: whole-screen taps, losing the mic ----------------
def on_game(page, x, y):
    b = page.evaluate('(() => { const r = cv.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()')
    return b[0] + b[2] * x / 400, b[1] + b[3] * y / 640


def test_taps(pw):
    """One tap = one boost anywhere, buttons never boost, pause and recap buttons work, by mouse and by touch."""
    for screen, touch, duo in ((dict(viewport={'width': 1280, 'height': 720}), 0, 0), (PHONE, 1, 0), (SIDEWAYS, 1, 0), (PHONE, 1, 1)):
        with game(pw, init=[SEED], **screen) as page:
            hit = page.tap if touch else page.click
            press = page.touchscreen.tap if touch else page.mouse.click
            w, h = page.evaluate('[innerWidth, innerHeight]')
            state = lambda: page.evaluate('state')
            flaps = lambda: page.evaluate('players.reduce((n, p) => n + p.flaps, 0)')
            page.evaluate("prefs.hero = 'jet'; prefs.world = 'sky'; mark(); step = (s => dt => { if (!window.__hold) s(dt); })(step)")
            if duo:
                hit('#ctl-duo')
            hit('#play')
            page.evaluate('window.__hold = 1')
            for n, (x, y) in enumerate(((w / 2, h / 2), (4, h - 4), (w - 4, h - 4), (w - 4, 4))):
                press(x, y)
                check(flaps() == n + 1, f'{n + 1} taps gave {flaps()} boosts')
            hit('#pause')
            check(state() == 'paused', 'PAUSE does nothing')
            page.wait_for_timeout(60)
            press(3, h - 3)
            check(state() == 'paused', 'a tap beside the pause menu resumed the game')
            press(*on_game(page, 200, 304))
            check(state() == 'playing' and flaps() == 4, 'RESUME wrong, or a button boosted')
            hit('#pause')
            page.wait_for_timeout(60)
            press(*on_game(page, 200, 360))
            check(state() == 'over', 'END RUN does nothing')
            page.evaluate('window.__hold = 0')
            for spot in (on_game(page, 129, 433), (3, h - 3)):      # RETRY, then the yellow space
                page.wait_for_function('state === "over" && t - overAt > .8')
                page.wait_for_timeout(60)
                press(*spot)
                check(state() == 'ready' and flaps() == 0, 'retry wrong')
                press(w / 2, h / 2)
                page.evaluate('players.forEach(p => die(p))')
            page.wait_for_function('state === "over" && t - overAt > .8')
            page.wait_for_timeout(60)
            press(*on_game(page, 271, 433))
            page.wait_for_timeout(300)
            check(lobby_open(page), 'recap MENU does nothing')
            check(page.evaluate('prefs.hero + prefs.world') == 'jetsky', 'recap MENU also clicked something in the lobby')


def test_twofingers(pw):
    with game(pw, **SIDEWAYS) as page:
        page.tap('#ctl-duo')
        page.tap('#play')
        cdp = page.context.new_cdp_session(page)
        for n in (1, 2, 3):
            cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': 60, 'y': 220, 'id': 0}, {'x': 600, 'y': 220, 'id': 1}]})
            cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
            check(page.evaluate('players.map(p => p.flaps)') == [n, n], 'both players tapping at once is not one boost each')


def test_miclost(pw):
    """Lose the mic at every moment of a voice game: back to the lobby with a note, and PLAY brings Voice back."""
    for when in ('lobby', 'ready', 'warmup', 'paused', 'playing', 'over'):
        with game(pw, init=[LOOSE_MIC]) as page:
            mic_on(page)
            if when != 'lobby':
                page.click('#play')
            if when not in ('lobby', 'ready'):
                page.evaluate('__volume(.8)')
                page.wait_for_function("state === 'warmup'")
            if when == 'playing':
                page.wait_for_function("state === 'playing'")
            if when == 'paused':
                page.keyboard.press('p')
            if when == 'over':
                page.evaluate("state = 'playing'; players[0].alive = false; endRun()")
            page.evaluate('__unplug()')
            page.wait_for_timeout(100)
            check(lobby_open(page) and page.evaluate('an === null'), f'mic lost in {when}: not back in the lobby')
            check(page.inner_text('#note').startswith('The mic stopped'), f'mic lost in {when}: no note')
            page.click('#play')
            page.wait_for_function('an !== null')
            page.evaluate('__volume(.8)')
            page.wait_for_function("mode === 'voice' && P1().y < H / 3")


def test_micfail(pw):
    """Mic allowed, then the sound setup throws: the mic goes off and the note does not blame the mic."""
    for name, script in {
            'ac()': "window.AudioContext = window.webkitAudioContext = class { constructor() { throw new Error('no sound'); } };",
            'createAnalyser': "AudioContext.prototype.createAnalyser = () => { throw new Error('no'); };",
            'createMediaStreamSource': "AudioContext.prototype.createMediaStreamSource = () => { throw new Error('no'); };"}.items():
        for button, saved in (('#ctl-voice', []), ('#play', [SAVED_VOICE])):
            with game(pw, init=saved + [SPY, script]) as page:
                page.click(button)
                page.wait_for_function('window.__streams.length === 1')
                page.wait_for_timeout(200)
                check(live_tracks(page) == 0, f'{name} failed after {button}: mic still on')
                check(page.evaluate('an === null'), f'{name} failed after {button}: analyser left behind')
                if button == '#ctl-voice':
                    note = page.inner_text('#note')
                    check(selected(page) == 'tap' and 'blocked' not in note and "couldn't start" in note, f'{name}: note says "{note}"')
                    page.click('#play')
                check(page.evaluate('mode') == 'tap', f'{name}: did not fall back to Tap')
                page.keyboard.press('Space')
                check(page.evaluate("state === 'playing'"), f'{name}: Tap does not play')


def test_badsens(pw):
    """A saved mic sensitivity that is not a number from 0.5 to 2.5 becomes 1."""
    for saved, want in (('"abc"', 1), ('0', 1), ('99', 1), ('-1', 1), ('null', 1), ('{}', 1), ('0.5', .5), ('2.5', 2.5)):
        script = f"localStorage.setItem('stickjump.prefs', '{{\"sens\": ' + {saved!r} + '}}');"
        with game(pw, init=[script, TONE]) as page:
            got = page.evaluate('[prefs.sens, +document.getElementById("sens").value]')
            check(got == [want, want], f'saved sensitivity {saved}: game uses {got[0]}, wanted {want}')
            mic_on(page)
            page.evaluate('__volume(.8)')
            page.wait_for_timeout(200)
            check(page.evaluate('Number.isFinite(level) && level > 0'), f'saved sensitivity {saved}: mic level is broken')


TESTS = ['fuzzmic', 'micagain', 'saves', 'long', 'bigmoments', 'mash', 'sideways', 'tapflash', 'yellowspace', 'deadmic', 'badworld', 'micfail', 'badsens',
         'taps', 'twofingers', 'miclost']
KNOWN = []


def main(names):
    unknown = [n for n in names if n not in TESTS + KNOWN]
    if unknown:
        print(f'unknown test: {unknown[0]} (pick from {", ".join(TESTS + KNOWN)})')
        return 2
    failed = 0
    with sync_playwright() as pw:
        for name in names or TESTS:
            try:
                globals()['test_' + name](pw)
                print(f'PASS {name}')
            except Exception as e:
                failed += 1
                print(f'FAIL {name}: {(str(e).strip().splitlines() or [type(e).__name__])[0]}')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
