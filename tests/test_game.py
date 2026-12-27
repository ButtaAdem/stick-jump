#!/usr/bin/env python3
"""Stick Jump tests.

    python3 tests/test_game.py              all tests
    python3 tests/test_game.py micoff       one test (or more, by name)

PAGE=/path/to/other.html runs them against another copy of the game.
CHROME=/path/to/chrome picks the browser.
"""
import os
import re
import subprocess
import sys
import threading
import urllib.parse
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.abspath(os.environ.get('PAGE') or os.path.join(ROOT, 'index.html'))
CHROME = os.environ.get('CHROME') or '/usr/bin/google-chrome'
LIVE = 'https://buttaadem.github.io/stick-jump/'
FONTS = re.compile(r'^https://fonts\.(googleapis|gstatic)\.com/')
HEROES = ['ink', 'red', 'cape', 'jet', 'lasso', 'bean']
WORLDS = ['ink', 'pop', 'night', 'sky']


def check(ok, why):
    if not ok:
        raise AssertionError(why)


# ---------------- server + browser ----------------
class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, prefix='/', **kw):
        self.prefix = prefix
        super().__init__(*a, directory=ROOT, **kw)

    def translate_path(self, path):
        p = urllib.parse.unquote(path.split('?')[0].split('#')[0])
        if not p.startswith(self.prefix):
            return os.path.join(ROOT, '__outside_the_folder__')
        rest = p[len(self.prefix):]
        if rest in ('', 'index.html'):
            return PAGE
        return super().translate_path('/' + rest)

    def log_message(self, *a):
        pass


@contextmanager
def server(prefix='/'):
    srv = ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, prefix=prefix))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        yield f'http://127.0.0.1:{srv.server_address[1]}{prefix}'
    finally:
        srv.shutdown()
        srv.server_close()


@contextmanager
def game(pw, init=(), prefix='/', **context):
    """A fresh page with the game loaded. Fails the test on any page or console error."""
    browser = pw.chromium.launch(
        executable_path=CHROME if os.path.exists(CHROME) else None,
        args=['--no-sandbox', '--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream',
              '--autoplay-policy=no-user-gesture-required'])
    try:
        with server(prefix) as url:
            ctx = browser.new_context(**context)
            ctx.grant_permissions(['microphone'])
            # The web font may be blocked here. Answer only those two hosts with an empty file.
            ctx.route(FONTS, lambda r: r.fulfill(status=200, content_type='text/css', body=''))
            for script in init:
                ctx.add_init_script(script)
            page = ctx.new_page()
            errors = []
            page.on('pageerror', lambda e: errors.append(f'page error: {e}'))
            page.on('console', lambda m: m.type == 'error' and errors.append(f'console error: {m.text}'))
            page.on('requestfailed', lambda r: errors.append(f'request failed: {r.url}'))
            page.on('response', lambda r: r.status >= 400 and errors.append(f'{r.status}: {r.url}'))
            page.set_default_timeout(10000)
            page.goto(url)
            page.wait_for_load_state('load')
            page.url_root = url
            yield page
            page.wait_for_timeout(100)
            check(not errors, errors[0] if errors else '')
    finally:
        browser.close()


# Records every mic stream the page gets.
SPY = """
(() => {
  const real = navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);
  window.__streams = []; window.__calls = 0;
  navigator.mediaDevices.getUserMedia = async c => { window.__calls++; const s = await real(c); window.__streams.push(s); return s; };
})();
"""

# The browser "is still asking": every mic request waits until the test answers it.
ASK = """
(() => {
  const real = navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);
  window.__streams = []; window.__asks = [];
  navigator.mediaDevices.getUserMedia = c => new Promise((ok, no) => window.__asks.push({ c, ok, no }));
  window.__allow = async () => { for (const a of window.__asks.splice(0)) { const s = await real(a.c); window.__streams.push(s); a.ok(s); }
    await new Promise(r => setTimeout(r, 100)); };
  window.__deny = async () => { for (const a of window.__asks.splice(0)) a.no(new DOMException('no', 'NotAllowedError'));
    await new Promise(r => setTimeout(r, 100)); };
})();
"""

# A mic whose loudness the test controls (a tone through a volume knob).
TONE = """
(() => {
  navigator.mediaDevices.getUserMedia = async () => {
    const a = new AudioContext(), o = a.createOscillator(), g = a.createGain(), d = a.createMediaStreamDestination();
    g.gain.value = 0; o.frequency.value = 220; o.connect(g).connect(d); o.start(); await a.resume();
    window.__volume = v => { g.gain.value = v; };
    return d.stream;
  };
})();
"""

SAVED_VOICE = """localStorage.setItem('stickjump.prefs', JSON.stringify({ ctl: 'voice' }));"""


def live_tracks(page):
    return page.evaluate("window.__streams.flatMap(s => s.getTracks()).filter(t => t.readyState === 'live').length")


def selected(page):
    return page.evaluate("['tap','voice','duo'].filter(k => document.getElementById('ctl-' + k).classList.contains('on')).join()")


def lobby_open(page):
    return page.evaluate("!document.getElementById('lobby').classList.contains('hide')")


def mic_on(page):
    page.click('#ctl-voice')
    page.wait_for_function("document.getElementById('note').textContent.startsWith('Mic on')")


def check_mic_off(page, when):
    check(live_tracks(page) == 0, f'mic track still live {when}')
    check(page.evaluate('an === null && level === 0'), f'analyser or level not cleared {when}')


# ---------------- tests ----------------
def test_microws(pw):
    with game(pw) as page:
        def rows(want, when):
            for sel in ('#microw', '#sensrow'):
                check(page.is_visible(sel) == want, f'{sel} {"hidden" if want else "showing"} {when}')
        rows(False, 'in Tap on load')
        page.click('#ctl-duo')
        rows(False, 'in 2 Player')
        mic_on(page)
        rows(True, 'in Voice')
        page.click('#ctl-tap')
        rows(False, 'in Tap after Voice')


def test_micoff(pw):
    with game(pw, init=[SPY]) as page:
        for other in ('tap', 'duo', 'tap'):
            mic_on(page)
            check(live_tracks(page) == 1, 'mic did not turn on')
            page.click('#ctl-' + other)
            check_mic_off(page, f'after picking {other}')
        # voice game, back to the lobby, then leave Voice
        mic_on(page)
        page.click('#play')
        page.wait_for_function("mode === 'voice'")
        page.click('#menu')
        check(selected(page) == 'voice', 'Voice not selected after a voice game')
        page.click('#ctl-tap')
        check_mic_off(page, 'after voice game then Tap')
        page.click('#play')
        check(page.evaluate('mode') == 'tap', 'PLAY did not start Tap')
        check_mic_off(page, 'in a Tap game')
    # Voice saved from last visit: mic stays off until PLAY or Voice
    for button in ('#play', '#ctl-voice'):
        with game(pw, init=[SAVED_VOICE, SPY]) as page:
            page.wait_for_timeout(200)
            check(page.evaluate('window.__calls') == 0, 'mic asked for on page load')
            page.click(button)
            page.wait_for_function('an !== null')
            check(live_tracks(page) == 1, f'mic not on after {button} with Voice saved')
            if button == '#play':
                check(page.evaluate('mode') == 'voice', 'PLAY with Voice saved did not start Voice')


def test_race(pw):
    def run(clicks, answer, saved_voice=False):
        with game(pw, init=([SAVED_VOICE] if saved_voice else []) + [ASK]) as page:
            for sel in clicks:
                page.click(sel)
            check(page.evaluate('window.__asks.length') > 0, f'{clicks}: the mic was never asked for')
            page.evaluate(f'window.__{answer}()')
            yield page

    for other in ('tap', 'duo'):
        for page in run(['#ctl-voice', '#ctl-' + other], 'allow'):
            check(selected(page) == other, f'clicked {other} while asking, but {selected(page)} is selected')
            check_mic_off(page, f'after a late allow ({other})')
            check(page.inner_text('#note') == '', 'mic note left behind')
        for page in run(['#ctl-voice', '#ctl-' + other], 'deny'):
            check(selected(page) == other, f'late deny changed the choice from {other}')
            check(page.inner_text('#note') == '', 'late deny showed a note')

    # PLAY while asking, Tap still saved
    for page in run(['#ctl-voice', '#play'], 'allow'):
        check(page.evaluate('mode') == 'tap' and not lobby_open(page), 'PLAY while asking did not stay in Tap')
        check(selected(page) == 'tap', 'late allow switched the choice after PLAY')
        check_mic_off(page, 'after PLAY while asking')

    # PLAY with Voice saved, then change to Tap while asking
    for answer in ('allow', 'deny'):
        for page in run(['#play', '#ctl-tap'], answer, saved_voice=True):
            check(selected(page) == 'tap', f'Tap not selected after late {answer}')
            check(lobby_open(page), f'late {answer} started a game after Tap was clicked')
            check_mic_off(page, f'after PLAY, Tap, late {answer}')

    # Voice, Tap, Voice: the last click is Voice, with one stream only
    for page in run(['#ctl-voice', '#ctl-tap', '#ctl-voice'], 'allow'):
        check(selected(page) == 'voice', 'Voice not selected when it was clicked last')
        check(live_tracks(page) == 1, f'{live_tracks(page)} mic streams live, wanted 1')


# Plays one Tap run without waiting in real time: call the game's own step() in a loop.
AUTOPILOT = """
() => {
  let frames = 0, lastFlap = -1;
  for (let i = 0; i < 120 * 40 && state !== 'over'; i++) {
    const pl = P1(), next = pipes.find(q => q.x + PW > pl.x - R);
    const aim = next ? next.gy + Math.min(30, next.g / 2 - 45) : H / 2;
    if (state === 'ready' || (pl.y > aim && pl.vy > 0 && t - lastFlap > .12)) { flap(pl); lastFlap = t; }
    step(STEP);
    if (i % 400 === 0) { render(1); frames++; }
  }
  if (state === 'over') { for (let i = 0; i < 100; i++) step(STEP); render(1); frames++; }
  return { score: P1().score, hero: P1().hero, world, mode, state, frames };
}
"""

SEED = """
(() => { let a = 12345; Math.random = () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a);
  t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; })();
"""


def test_combos(pw):
    scores = []
    with game(pw, init=[SEED]) as page:
        for hero in HEROES:
            for world in WORLDS:
                page.click(f'#heroes [data-id="{hero}"]')
                page.click(f'#worlds [data-id="{world}"]')
                page.click('#ctl-tap')
                page.click('#play')
                r = page.evaluate(AUTOPILOT)
                check((r['hero'], r['world'], r['mode']) == (hero, world, 'tap'), f'{hero}/{world}: wrong setup {r}')
                scores.append(r['score'])
                page.click('#menu')
    good = sum(s > 0 for s in scores)
    print(f'  combos: {len(scores)} runs, {good} scored, scores {scores}')
    check(len(scores) == 24, f'only {len(scores)} runs')
    check(good >= 18, f'score only went up in {good}/24 runs')


def test_voice(pw):
    with game(pw, init=[TONE]) as page:
        mic_on(page)
        check(selected(page) == 'voice', 'Voice not selected')
        page.evaluate('__volume(0.8)')
        page.wait_for_function('level > 0.4 && parseFloat(document.getElementById("micbar").style.width) > 40')
        page.evaluate('__volume(0)')
        page.wait_for_function('level < 0.05')
        page.click('#play')
        check(page.evaluate('mode') == 'voice', 'PLAY did not start Voice')
        check(page.evaluate('Music.timer === null'), 'music playing in Voice')
        page.evaluate('__volume(0.8)')
        page.wait_for_function("state === 'warmup'")
        page.wait_for_function('P1().y < H / 3')            # loud = up
        page.evaluate('__volume(0)')
        page.wait_for_function('P1().y > GROUND - 40')      # quiet = down
        page.wait_for_function("state === 'playing' && pipes.length > 0")
        page.wait_for_timeout(2500)
        check(page.evaluate("state === 'playing' && P1().alive"), 'died in Voice')
    # mic refused at PLAY: falls back to Tap, and the lobby agrees
    with game(pw, init=[SAVED_VOICE, ASK]) as page:
        page.click('#play')
        page.evaluate('__deny()')
        check(page.evaluate('mode') == 'tap' and not lobby_open(page), 'refused mic at PLAY did not start Tap')
        page.click('#menu')
        check(selected(page) == 'tap', 'lobby does not show Tap after the fallback')
        check(not page.is_visible('#microw'), 'mic test showing after the fallback')


def test_duo(pw):
    with game(pw) as page:
        page.click('#ctl-duo')
        check(page.is_visible('#p2chips'), 'Player 2 hero chips not showing')
        page.click('#p2chips [data-id="bean"]')
        page.click('#play')
        check(page.evaluate("mode === 'duo' && players.length === 2 && players[1].hero === 'bean'"), '2 Player did not start')
        flaps = lambda: page.evaluate('[players[0].flaps, players[1].flaps]')
        box = page.locator('#c').bounding_box()
        for name, press, want in (
                ('Space', lambda: page.keyboard.press('Space'), [1, 0]),
                ('ArrowUp', lambda: page.keyboard.press('ArrowUp'), [1, 1]),
                ('W', lambda: page.keyboard.press('w'), [2, 1]),
                ('Enter', lambda: page.keyboard.press('Enter'), [2, 2]),
                ('left half', lambda: page.mouse.click(box['x'] + box['width'] * .25, box['y'] + box['height'] / 2), [3, 2]),
                ('right half', lambda: page.mouse.click(box['x'] + box['width'] * .75, box['y'] + box['height'] / 2), [3, 3])):
            press()
            check(flaps() == want, f'{name}: flaps {flaps()}, wanted {want}')
        page.evaluate("() => { for (let i = 0; i < 120 * 20 && state !== 'over'; i++) step(STEP); render(1); }")
        check(page.evaluate("state === 'over' && players.every(p => !p.alive) && stats.ach.includes('duo')"), 'race did not finish')
        page.wait_for_timeout(900)
        page.keyboard.press('Space')
        check(page.evaluate("state === 'ready' && players.length === 2"), 'retry did not reset the race')


def test_phone(pw):
    with game(pw, viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, device_scale_factor=2) as page:
        def lobby_fits(when):
            bad = page.evaluate("""() => { const l = document.getElementById('lobby'), out = [];
              for (const e of l.querySelectorAll('*')) { const r = e.getBoundingClientRect();
                if (r.width && (r.left < -1 || r.right > innerWidth + 1)) out.push(e.id || e.className || e.tagName); }
              return { out, over: l.scrollWidth - l.clientWidth, width: innerWidth }; }""")
            check(bad['width'] == 390, f'page is {bad["width"]} wide, not 390')
            check(not bad['out'] and bad['over'] <= 0, f'lobby cut off {when}: {bad["out"][:3]}')
        lobby_fits('in Tap')
        page.tap('#ctl-duo')
        lobby_fits('in 2 Player')
        page.tap('#ctl-voice')
        page.wait_for_function('an !== null')
        lobby_fits('in Voice')
        page.tap('#ctl-tap')
        page.tap('#play')
        check(not lobby_open(page), 'PLAY did not start the game')
        boxes = page.evaluate("""() => ['c', 'menu', 'pause'].map(id => { const r = document.getElementById(id).getBoundingClientRect();
          return { l: r.left, t: r.top, r: r.right, b: r.bottom }; })""")
        c, menu, pause = boxes
        check(c['l'] >= 0 and c['t'] >= 0 and c['r'] <= 390 and c['b'] <= 844, f'game canvas cut off: {c}')
        # the score is drawn at the top middle of the canvas, about y 25..100 of 640
        score_top = c['t'] + (c['b'] - c['t']) * 25 / 640
        for name, b in (('MENU', menu), ('PAUSE', pause)):
            check(b['l'] >= 0 and b['r'] <= 390, f'{name} off screen')
            check(b['b'] <= score_top, f'{name} covers the score')
        page.tap('#c')
        check(page.evaluate("state === 'playing' && players[0].flaps === 1"), 'tapping the game does nothing')


def test_repo(pw):
    def read(name):
        path = os.path.join(ROOT, name)
        check(os.path.isfile(path), f'{name} is missing')
        with open(path, encoding='utf-8') as f:
            return f.read()
    readme, lic, ignore, html = read('README.md'), read('LICENSE'), read('.gitignore'), read('index.html')
    for need in (LIVE, '## How to play', '## Run it yourself', 'LICENSE'):
        check(need in readme, f'README lacks {need}')
    pics = re.findall(r'!\[[^\]]*\]\(([^)]+)\)', readme)
    check(pics, 'README has no picture')
    tracked = subprocess.run(['git', 'ls-files'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()
    for p in pics:
        check(p in tracked, f'README picture {p} is not in git')
    check('MIT License' in lic and 'Copyright (c) 2026 Butta Adem' in lic, 'LICENSE is not MIT for Butta Adem 2026')
    for need in ('__pycache__', '.DS_Store', 'tests/out'):
        check(need in ignore, f'.gitignore lacks {need}')
    check('claude:search' not in html, 'claude:search tag still there')
    check('<meta name="description"' in html, 'no description tag')
    for prop in ('og:title', 'og:description', 'og:image', 'og:url'):
        check(f'property="{prop}"' in html, f'no {prop} tag')
    check(f'property="og:url" content="{LIVE}"' in html, 'og:url is not the live link')
    check('rel="icon"' in html, 'no favicon')
    img = re.search(r'property="og:image" content="([^"]+)"', html).group(1)
    check(img.startswith(LIVE) and img[len(LIVE):] in tracked, f'og:image does not point at a picture in the repo: {img}')


def test_subfolder(pw):
    with game(pw, prefix='/stick-jump/') as page:
        check(page.evaluate('location.pathname') == '/stick-jump/', 'not served from the subfolder')
        page.click('#play')
        page.click('#c')
        page.wait_for_timeout(500)
        check(page.evaluate("state !== 'ready'"), 'game did not start')
        img = page.get_attribute('meta[property="og:image"]', 'content')
        check(img and img.startswith(LIVE), 'og:image is not an absolute live URL')
        files = [img[len(LIVE):]] + page.evaluate("[...document.querySelectorAll('[src], link[href]')].map(e => e.getAttribute('src') || e.getAttribute('href')).filter(u => !/^(https?:|data:)/.test(u))")
        for f in files:
            status = page.request.get(urllib.parse.urljoin(page.url_root, f)).status
            check(status == 200, f'{f} gives {status} under /stick-jump/')


TESTS = ['microws', 'micoff', 'race', 'combos', 'voice', 'duo', 'phone', 'repo', 'subfolder']


def main(names):
    unknown = [n for n in names if n not in TESTS]
    if unknown:
        print(f'unknown test: {unknown[0]} (pick from {", ".join(TESTS)})')
        return 2
    failed = 0
    with sync_playwright() as pw:
        for name in names or TESTS:
            try:
                globals()['test_' + name](pw)
                print(f'PASS {name}')
            except Exception as e:
                failed += 1
                why = (str(e).strip().splitlines() or [type(e).__name__])[0]
                print(f'FAIL {name}: {why}')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
