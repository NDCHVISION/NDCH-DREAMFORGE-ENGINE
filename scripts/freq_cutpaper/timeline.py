"""FREQ 002 // Visual: song time -> picture.

One function, frame(t, fmt), draws the plate (no captions) for song time t in seconds.
fmt 'v' is 1080x1920, fmt 'h' is 1920x1080. Captions and the corner tag are laid on later
by ffmpeg, so every cut shares one set of plates.

Story (take A, 3:37):
  0:00  night stair, the climb starts            (flight 1)
  0:15  each 'up' lights the next step gold      (and again at every up line)
  0:36  a higher flight, seen up close            (flight 2, mirrored mountain)
  1:12  the last flight to the temple             (flight 3), pushing into its light
  1:30  inside: the wall, seated, one lantern     (the whisper)
  1:46  silence: the lantern goes out, a gold thread stays
  1:47  the drop: the wall breaks open in gold, he rises
  2:05  close on him, rim-lit; the ups punch in
  2:25  dawn on the ridge, three framings
  3:27  dusk, back down to the night stair: the last frame is the first frame (loops)
"""
from __future__ import annotations

import json
import math
import os
from functools import lru_cache

import numpy as np
from PIL import Image

import scenes
from paper import Cam, Frame, lerp

HERE = os.path.dirname(os.path.abspath(__file__))
TRACK = os.path.join(HERE, '..', '..', 'freq', 'tracks', '002_MASTER_MY_FOCUS')
TIMING = json.load(open(os.path.join(TRACK, 'timing.json')))
FPS = 24
DUR = 216.86
EIGHTH = TIMING['eighth']
UPS = TIMING['ups']
PAIRS = [UPS[i:i + 2] for i in range(0, len(UPS), 2)]  # 8 pairs of 'up' lines
SILENCE = TIMING['silence']
DROP = TIMING['drop']
FMT = {'v': (1080, 1920), 'h': (1920, 1080)}
SD = scenes.SD


# ---------------------------------------------------------------- easing and timing helpers
def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def seg(t, a, b):
    return 0.0 if t <= a else 1.0 if t >= b else (t - a) / (b - a)


def ease_out(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def hits(pair):
    """The 14 'up' hits of a pair of up lines (the caption reveals each 80 ms after its eighth)."""
    return [u + 0.08 + k * EIGHTH for u in pair for k in range(7)]


def lit(t, h, ramp=0.12):
    return 0.0 if t < h else min(1.0, (t - h) / ramp)


def flash(t, h, decay=0.32):
    return 0.0 if t < h else math.exp(-(t - h) / decay)


def keys(t, ks):
    """Piecewise smooth interpolation of keyframes (time, *values)."""
    if t <= ks[0][0]:
        return ks[0][1:]
    for a, b in zip(ks, ks[1:]):
        if t <= b[0]:
            f = smooth((t - a[0]) / (b[0] - a[0]))
            return tuple(lerp(x, y, f) if isinstance(x, (int, float)) and isinstance(y, (int, float)) else (x if f < 0.5 else y)
                         for x, y in zip(a[1:], b[1:]))
    return ks[-1][1:]


def path(t, ks):
    """Piecewise linear-in-time with eased ends per segment (for the figure's step position)."""
    if t <= ks[0][0]:
        return ks[0][1]
    for (ta, va), (tb, vb) in zip(ks, ks[1:]):
        if t <= tb:
            f = (t - ta) / (tb - ta)
            f = 0.5 - 0.5 * math.cos(math.pi * f) if abs(vb - va) > 0 else f
            return lerp(va, vb, f)
    return ks[-1][1]


def step_pos(at):
    S = scenes.STEPS
    i = int(max(0, min(len(S) - 1, math.floor(at))))
    j = min(len(S) - 1, i + 1)
    f = at - i
    return lerp(S[i][0], S[j][0], f), lerp(S[i][1], S[j][1], f)


def aim(fmt, px, py, d, sx, sy, z, rot=0.0):
    """Camera that puts design point (px, py) on layer depth d at screen fraction (sx, sy) with zoom z.
    z is given for the 9:16 frame; the 16:9 frame keeps the same pixel scale (z * 9/16) and
    lifts the subject a little less, since its captions sit lower."""
    W, H = FMT[fmt]
    if fmt == 'h':
        z = z * 0.5625
        sy = 0.5 + (sy - 0.5) * 1.5
    base = max(W / 1080, H / 1920)
    zd = (1 + (z - 1) * d) * base
    cxd = px - (sx * W - W / 2) / zd
    cyd = py - (sy * H - H / 2) / zd
    return Cam(540 + (cxd - 540) / d, 960 + (cyd - 960) / d, z, rot)


# ---------------------------------------------------------------- the climb (flights 1-3, and the loop end)
TEMPLE = (600, 800)
OPEN = None  # set below: the figure's feet on step 14, where the song opens and loops


def ladder(t, pair_a, pair_b, base_levels=None):
    """Steps 26..39 light on the first pair's 14 hits, 40..44 on the next pair's first five;
    the next pair's other nine hits flare the temple."""
    levels = dict(base_levels or {})
    fl = {}
    temple = 0.0
    if pair_a:
        for k, h in enumerate(hits(pair_a)):
            levels[26 + k] = max(levels.get(26 + k, 0), lit(t, h))
            fl[26 + k] = flash(t, h)
    if pair_b:
        for k, h in enumerate(hits(pair_b)):
            if k < 5:
                levels[40 + k] = max(levels.get(40 + k, 0), lit(t, h))
                fl[40 + k] = flash(t, h)
            else:
                temple += 0.07 * lit(t, h) + 0.35 * flash(t, h)
    return levels, fl, temple


def newest_lit(t, pair):
    """Continuous index of the step being lit right now (for the camera to ride)."""
    hs = hits(pair)
    n = sum(lit(t, h, 0.28) for h in hs)
    return 25.5 + n


OPEN = step_pos(14)


def flight1(t, fmt):
    fig = path(t, [(0, 14), (2.0, 14), (15.0, 24.6), (19.6, 24.6), (31.5, 31.6), (36.6, 33.0)])
    levels, fl, temple = ladder(t, PAIRS[0], PAIRS[1])
    walking = 2.0 < t < 15.0 or 19.6 < t < 36.6
    fx, fy = step_pos(fig)
    lx, ly = step_pos(min(44, newest_lit(t, PAIRS[0])))
    l2x, l2y = step_pos(min(44, 39 + sum(lit(t, h, 0.28) for h in hits(PAIRS[1])[:5])))
    k = [
        (0.0, OPEN[0], OPEN[1], 0.50, 0.58, 1.00, 0.0),
        (2.0, fx, fy, 0.50, 0.58, 1.00, 0.0),
        (9.0, fx, fy, 0.50, 0.56, 1.06, 0.0),
        (15.1, fx, fy, 0.50, 0.58, 1.12, 0.0),
        (15.8, lx, ly, 0.50, 0.50, 2.30, 0.0),
        (19.0, lx, ly, 0.50, 0.46, 2.50, 0.0),
        (21.4, fx, fy, 0.42, 0.57, 1.35, -1.0),
        (31.8, fx, fy, 0.56, 0.57, 1.28, 1.0),
        (33.0, l2x, l2y, 0.50, 0.48, 1.70, 0.0),
        (36.6, TEMPLE[0], TEMPLE[1], 0.50, 0.42, 2.10, 0.0),
    ]
    _, px, py, sx, sy, z, rot = (0,) + keys(t, k)
    cam = aim(fmt, px, py, SD, sx, sy, z, rot)
    kw = dict(rocks=False, fig_at=fig, fig_step=(fig % 1.0) if walking else 0.0, levels=levels, flash=fl, temple_flare=temple,
              pose='climb' if walking or t < 2 else 'stand')
    return scenes.world_climb, kw, cam, False, t


def flight2(t, fmt):
    fig = path(t, [(36.0, 9.0), (49.8, 24.6), (54.0, 24.6), (67.6, 32.0), (72.4, 33.4)])
    levels, fl, temple = ladder(t, PAIRS[2], PAIRS[3])
    walking = t < 49.8 or 54.0 < t
    fx, fy = step_pos(fig)
    lx, ly = step_pos(min(44, newest_lit(t, PAIRS[2])))
    l2x, l2y = step_pos(min(44, 39 + sum(lit(t, h, 0.28) for h in hits(PAIRS[3])[:5])))
    k = [
        (36.0, fx, fy, 0.50, 0.55, 1.90, 0.0),
        (49.8, fx, fy, 0.50, 0.57, 2.00, 0.0),
        (50.6, lx, ly, 0.50, 0.48, 2.60, 0.0),
        (53.9, lx, ly, 0.50, 0.45, 2.80, 0.0),
        (56.8, 570, 1240, 0.50, 0.55, 1.00, 0.0),
        (67.6, fx, fy, 0.50, 0.56, 1.25, -1.0),
        (68.6, l2x, l2y, 0.50, 0.46, 1.80, 0.0),
        (72.4, TEMPLE[0], TEMPLE[1], 0.50, 0.40, 2.20, 0.0),
    ]
    _, px, py, sx, sy, z, rot = (0,) + keys(t, k)
    cam = aim(fmt, px, py, SD, sx, sy, z, rot)
    kw = dict(rocks=False, fig_at=fig, fig_step=(fig % 1.0) if walking else 0.0, levels=levels, flash=fl, temple_flare=temple,
              pose='climb' if walking else 'stand', moon=0.8)
    return scenes.world_climb, kw, cam, True, t


def flight3(t, fmt):
    fig = path(t, [(72.0, 30.0), (85.6, 43.6), (90.5, 43.6)])
    walking = t < 85.6
    trail = {i: 0.35 for i in range(0, 26)}
    trail.update({i: 1.0 for i in range(26, 45)})
    temple = 0.35
    for h in hits(PAIRS[4]):
        temple += 0.10 * lit(t, h) + 0.30 * flash(t, h)
    temple += 1.2 * smooth(seg(t, 89.0, 90.5))
    fx, fy = step_pos(fig)
    k = [
        (72.0, fx, fy, 0.50, 0.60, 1.60, -2.0),
        (85.6, fx, fy, 0.50, 0.62, 1.70, 2.0),
        (87.6, fx, fy, 0.50, 0.66, 1.90, 0.5),
        (90.5, TEMPLE[0], TEMPLE[1] + 10, 0.50, 0.46, 3.40, 0.0),
    ]
    _, px, py, sx, sy, z, rot = (0,) + keys(t, k)
    cam = aim(fmt, px, py, SD, sx, sy, z, rot)
    kw = dict(rocks=False, fig_at=fig, fig_step=(fig % 1.0) if walking else 0.0, levels=trail, temple_flare=temple,
              pose='climb' if walking else 'stand', moon=0.55)
    return scenes.world_climb, kw, cam, False, t


def loop_end(t, fmt):
    """Back at the foot of the night stair; at t = DUR this is exactly flight1(0)."""
    tl = t - DUR
    k = [
        (DUR - 9.5, OPEN[0], OPEN[1] - 60, 0.50, 0.55, 1.25, 0.0),
        (DUR, OPEN[0], OPEN[1], 0.50, 0.58, 1.00, 0.0),
    ]
    _, px, py, sx, sy, z, rot = (0,) + keys(t, k)
    cam = aim(fmt, px, py, SD, sx, sy, z, rot)
    kw = dict(rocks=False, fig_at=14, fig_step=0.0, levels=None, flash=None, temple_flare=0.0, pose='climb')
    return scenes.world_climb, kw, cam, False, tl


# ---------------------------------------------------------------- the wall and the drop
def wall(t, fmt):
    cnt = sum(lit(t, h, 0.2) for h in hits(PAIRS[5]))
    pulse = sum(flash(t, h, 0.25) for h in hits(PAIRS[5])) * 0.6
    crack = 0.62 * cnt / 14
    flick = 1.0 + 0.05 * math.sin(t * 7.3) + 0.03 * math.sin(t * 13.1 + 1)
    out = smooth(seg(t, SILENCE[0], SILENCE[0] + 0.16))
    lantern = flick * (1 - 0.93 * out)
    cg = 1.0 - 0.5 * out
    k = [
        (89.5, 540, 1180, 0.50, 0.55, 1.00, 0.0),
        (106.5, 540, 1150, 0.50, 0.53, 1.22, 0.0),
        (107.1, 540, 1150, 0.50, 0.53, 1.24, 0.0),
    ]
    _, px, py, sx, sy, z, rot = (0,) + keys(t, k)
    cam = aim(fmt, px, py - (110 if fmt == 'h' else 0), 1.0, sx, sy, z, rot)
    kw = dict(mouth=520 if fmt == 'h' else 0, crack=crack, burst=0.0, pose='seated', lantern_glow=lantern, crack_glow=cg, pulse=pulse)
    return scenes.world_wall, kw, cam, False, t


def burst_amt(t):
    return 0.62 * ease_out(seg(t, DROP, DROP + 1.5)) + 0.23 * seg(t, DROP + 1.5, 145.8)


def drop(t, fmt):
    b = burst_amt(t)
    pulse = sum(flash(t, h, 0.3) for h in hits(PAIRS[6])) * 0.7
    shake = 16 * math.exp(-(t - DROP) / 0.45) if t >= DROP else 0.0
    k = [
        (DROP, 540, 1150, 0.50, 0.53, 1.24, 0.0),
        (DROP + 1.3, 540, 1060, 0.50, 0.50, 0.96, 0.0),
        (125.9, 600, 1000, 0.50, 0.50, 1.06, 1.5),
    ]
    _, px, py, sx, sy, z, rot = (0,) + keys(t, k)
    cam = aim(fmt, px, py - (110 if fmt == 'h' else 0), 1.0, sx, sy, z, rot)
    cam.x += shake * math.sin(t * 61)
    cam.y += shake * math.cos(t * 47)
    kw = dict(mouth=520 if fmt == 'h' else 0, crack=1.0, burst=b, pose='rise', lantern_glow=0.0, crack_glow=1.0, pulse=pulse + 0.5 * math.exp(-(t - DROP) / 0.35))
    return scenes.world_wall, kw, cam, False, t


def risen(t, fmt):
    b = burst_amt(t)
    hs = hits(PAIRS[7])
    pulse = sum(flash(t, h, 0.3) for h in hs) * 0.7
    punch = sum(flash(t, h, 0.18) for h in hs) * 0.05
    k = [
        (125.6, 540, 1180, 0.50, 0.62, 1.90, -1.0),
        (139.0, 540, 1160, 0.50, 0.62, 2.10, 1.0),
        (145.8, 540, 1150, 0.50, 0.60, 2.30, 0.0),
    ]
    _, px, py, sx, sy, z, rot = (0,) + keys(t, k)
    cam = aim(fmt, px, py, 1.0, sx, sy, z + punch, rot)
    kw = dict(mouth=520 if fmt == 'h' else 0, crack=1.0, burst=b, pose='rise', lantern_glow=0.0, crack_glow=1.0, pulse=pulse)
    return scenes.world_wall, kw, cam, False, t


# ---------------------------------------------------------------- the ridge at dawn, then dusk
def ridge_sun(t):
    rise = smooth(seg(t, 145.0, 156.0))
    sets = smooth(seg(t, 199.0, 207.8))
    return 0.35 + 0.65 * rise - 0.6 * sets, lerp(lerp(1180, 1010, rise), 1120, sets)


def ridge1(t, fmt):
    sun, sy_ = ridge_sun(t)
    k = [(145.0, 540, 1150, 0.50, 0.55, 0.95, 0.0), (163.8, 540, 1300, 0.50, 0.60, 1.25, 0.0)]
    _, px, py, sx, sy, z, rot = (0,) + keys(t, k)
    return scenes.world_ridge, dict(sun=sun, sun_y=sy_), aim(fmt, px, py, 1.0, sx, sy, z, rot), False, t


def ridge2(t, fmt):
    sun, sy_ = ridge_sun(t)
    k = [(163.2, 540, 1210, 0.40, 0.58, 2.10, 1.0), (181.8, 540, 1230, 0.60, 0.58, 2.30, -1.0)]
    _, px, py, sx, sy, z, rot = (0,) + keys(t, k)
    return scenes.world_ridge, dict(sun=sun, sun_y=sy_), aim(fmt, px, py, 1.0, sx, sy, z, rot), True, t


def ridge3(t, fmt):
    sun, sy_ = ridge_sun(t)
    k = [(181.2, 300, 1150, 0.50, 0.55, 1.05, 0.0), (199.0, 780, 1150, 0.50, 0.55, 1.10, 0.0),
         (207.9, 540, 1100, 0.50, 0.52, 0.95, 0.0)]
    _, px, py, sx, sy, z, rot = (0,) + keys(t, k)
    return scenes.world_ridge, dict(sun=sun, sun_y=sy_), aim(fmt, px, py, 1.0, sx, sy, z, rot), False, t


# ---------------------------------------------------------------- the edit
# (start, end, shot); transitions overlap neighbours: (centre, length, kind)
SHOTS = [
    (0.0, 36.6, flight1),
    (36.0, 72.4, flight2),
    (72.0, 90.5, flight3),
    (89.5, 107.1, wall),
    (DROP, 125.9, drop),
    (125.6, 145.8, risen),
    (145.0, 163.8, ridge1),
    (163.2, 181.8, ridge2),
    (181.2, 207.9, ridge3),
    (207.3, DUR + 0.1, loop_end),
]
TRANSITIONS = [
    (36.3, 0.6, 'mist'),      # breath: up a flight
    (72.2, 0.6, 'mist'),      # breath: the last flight
    (89.9, 0.7, 'light'),     # into the temple's light, out onto the wall
    (DROP, 0.0, 'cut'),       # the drop is a hard hit: the wall bursts on the beat
    (125.75, 0.5, 'light'),   # flare to the close-up
    (145.4, 0.8, 'light'),    # gold into dawn
    (163.5, 0.6, 'mist'),
    (181.5, 0.6, 'mist'),
    (207.6, 0.7, 'mist'),     # dusk mist back down to the night stair
]


BOUNDS = [c for c, _, _ in TRANSITIONS]
assert len(BOUNDS) == len(SHOTS) - 1


def shot_at(t):
    """The shot on screen at t (each transition centre hands over to the next shot)."""
    import bisect
    return SHOTS[bisect.bisect_right(BOUNDS, t)][2]


def render_shot(fn, t, fmt):
    W, H = FMT[fmt]
    world, kw, cam, mirror, tw = fn(t, fmt)
    fr = Frame(W, H, cam)
    world(fr, tw, **kw)
    fr.vignette(0.35)
    img = fr.img
    if mirror:
        img = img[:, ::-1]
    return np.clip(img, 0, 1)


@lru_cache(None)
def _noise(W, H, seed=3):
    """Soft cloud field for mist wipes (low-frequency, built from upscaled random grids)."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((H, W), np.float32)
    for cell, amp in ((6, 0.55), (14, 0.3), (32, 0.15)):
        g = rng.random((cell * H // max(W, H) + 2, cell * W // max(W, H) + 2)).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
        acc += np.asarray(im, np.float32) / 255 * amp
    acc = (acc - acc.min()) / (acc.max() - acc.min())
    return acc


def blend(a, b, f, kind, W, H):
    if kind == 'light':
        out = a * (1 - smooth(f)) + b * smooth(f)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.45) / H) ** 2)
        k = (math.sin(math.pi * f) ** 1.5) * 0.6 * np.clip(1.1 - r * 1.4, 0, 1)
        gold = np.array([0.93, 0.76, 0.42], np.float32)
        return 1 - (1 - out) * (1 - gold[None, None, :] * k[..., None])
    # mist: a drift of paper fog rises from the bottom and leaves the next scene behind it
    n = _noise(W, H)
    yy = np.linspace(1, 0, H, dtype=np.float32)[:, None]
    v = yy * 0.55 + n * 0.45
    edge = f * 1.3 - 0.15
    m = np.clip((edge - v) / 0.12 + 0.5, 0, 1)
    m = m * m * (3 - 2 * m)
    out = a * (1 - m[..., None]) + b * m[..., None]
    veil = np.exp(-((v - edge) / 0.11) ** 2) * 0.42 * math.sin(math.pi * f)
    fog = np.array([0.36, 0.35, 0.33], np.float32)
    return out * (1 - veil[..., None]) + fog[None, None, :] * veil[..., None]


def frame(t, fmt):
    """The finished plate for song time t (float RGB HxWx3, graded, no text)."""
    W, H = FMT[fmt]
    for c, L, kind in TRANSITIONS:
        if L > 0 and c - L / 2 <= t < c + L / 2:
            i = BOUNDS.index(c)
            fa, fb = SHOTS[i][2], SHOTS[i + 1][2]
            a = render_shot(fa, t, fmt)
            b = render_shot(fb, t, fmt)
            img = blend(a, b, (t - (c - L / 2)) / L, kind, W, H)
            break
    else:
        img = render_shot(shot_at(t), t, fmt)
    f = np.array([0x0E, 0x0D, 0x0B], np.float32) / 255
    return f[None, None, :] + np.clip(img, 0, 1) * (1 - f[None, None, :])


def frame_bytes(args):
    t, fmt = args
    return (np.clip(frame(t, fmt), 0, 1) * 255 + 0.5).astype(np.uint8).tobytes()
