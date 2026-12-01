"""FREQ 002 // Visual: the five worlds of the climb. Design space 1080x1920 (9:16);
the 16:9 cut widens the same worlds (wings at x<0 and x>1080 are drawn too)."""
from __future__ import annotations

import math

import numpy as np

from figure import climber
from paper import Frame, ellipse, ridge, rect, lerp, ease

GOLD = '#E8C46A'
GOLD_DEEP = '#C9A34E'
CREAM = '#F5F2EB'
X0, X1 = -900, 1980  # world drawn wider than 9:16 so 16:9 framings have wings


# ---------------------------------------------------------------- shared bits
def stars(fr, seed, n=60, d=0.05, ymax=900, alpha=0.55):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        x, y = X0 + rng.random() * (X1 - X0), 80 + rng.random() * (ymax - 80)
        r = 2 + rng.random() * 3.5
        fr.piece([[(x, y - r * 2), (x + r * 0.5, y), (x, y + r * 2), (x - r * 0.5, y)], [(x - r * 2, y), (x, y - r * 0.5), (x + r * 2, y), (x, y + r * 0.5)]],
                 '#CFC6B4', d=d, shadow=0, alpha=alpha * (0.5 + rng.random() * 0.5), edge=False, tex=0.2)


def mist(fr, y, d, t, seed, alpha=0.06, color='#C9C2B4', speed=12.0, thick=90):
    rng = np.random.default_rng(seed)
    off = (t * speed) % 600
    pts = []
    x = X0 - 600 + off
    while x < X1 + 600:
        pts.append((x, y + math.sin(x / 140 + seed) * 22 + math.sin(x / 47 + seed * 3) * 8 + (rng.random() - 0.5) * 6))
        x += 40
    bottom = [(px, py + thick * (0.5 + 0.5 * math.sin(px / 210 + seed)) + 10) for px, py in reversed(pts)]
    fr.piece([pts + bottom], color, d=d, alpha=alpha, shadow=0.12, sh_blur=14, tex=0.5)


def stair_path():
    """Zig-zag stair from the bottom of frame to the temple, as (x, y, width) per step."""
    steps = []
    legs = [((520, 1980), (700, 1560)), ((700, 1560), (430, 1240)), ((430, 1240), (640, 1010)),
            ((640, 1010), (520, 860)), ((520, 860), (600, 770))]
    for (ax, ay), (bx, by) in legs:
        n = max(4, int(abs(by - ay) / 26))
        for i in range(n):
            f = i / n
            y = lerp(ay, by, f)
            x = lerp(ax, bx, f)
            w = lerp(150, 26, (1980 - y) / (1980 - 770)) ** 1.0
            steps.append((x, y, w))
    return steps


STEPS = stair_path()


def mix(a, b, f):
    f = max(0.0, min(1.0, f))
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{round(x + (y - x) * f):02X}' for x, y in zip(ca, cb))


def stairs(fr, d, lit_from=None, lit_n=0, lit_glow=0.0, levels=None, flash=None):
    """levels: {step index: 0..1} lights steps gold; flash: {step index: 0..1} extra bloom on a fresh hit."""
    for i, (x, y, w) in enumerate(STEPS):
        h = max(4, w * 0.13)
        lv = levels.get(i, 0.0) if levels else (1.0 if (lit_from is not None and lit_from <= i < lit_from + lit_n) else 0.0)
        top = mix('#5E584E', '#D9B15A', lv)
        body = mix('#47433C', '#9C7A35', lv)
        fr.piece([rect(x - w / 2, y, w, h)], body, d=d, shadow=0.5, sh_off=(2, 4), sh_blur=4, edge=w > 40)
        fr.piece([rect(x - w / 2, y - h * 0.35, w, h * 0.45)], top, d=d, shadow=0, edge=False)
        g = (lit_glow if levels is None else 1.0) * lv * 0.35 + (flash.get(i, 0.0) * 0.55 if flash else 0.0)
        if g > 0.01:
            fr.glow(x, y, w * 0.9, '#E3B25A', g, d=d)


def temple(fr, x, y, s, d, lit=1.0, flare=0.0):
    """Pagoda roofs on the summit, a single lit window."""
    dark = '#16171B'
    for i, (w, hgt) in enumerate(((1.0, 0.0), (0.78, -0.34), (0.56, -0.62))):
        yy = y + hgt * 100 * s
        ww = w * 120 * s
        fr.piece([[(x - ww, yy), (x - ww * 0.55, yy - 26 * s), (x + ww * 0.55, yy - 26 * s), (x + ww, yy), (x + ww * 0.6, yy - 8 * s), (x - ww * 0.6, yy - 8 * s)]], dark, d=d, shadow=0.4)
        fr.piece([rect(x - ww * 0.5, yy, ww, 34 * s * (1 - i * 0.15))], '#1B1C20', d=d, shadow=0.35)
    fr.piece([[(x - 4 * s, y - 92 * s - 40 * s), (x + 4 * s, y - 92 * s - 40 * s), (x + 2 * s, y - 72 * s), (x - 2 * s, y - 72 * s)]], dark, d=d, shadow=0)
    fr.piece([rect(x - 10 * s, y + 6 * s, 20 * s, 22 * s)], '#F0CF7E', d=d, shadow=0, alpha=lit)
    fr.glow(x, y + 17 * s, 90 * s, '#E3B25A', 0.35 * lit, d=d)
    if flare > 0:
        fr.glow(x, y + 17 * s, (120 + 260 * flare) * s, '#F0CF7E', min(0.9, 0.45 * flare), d=d, falloff=1.8)


def pines(fr, d, spots, color='#17191D', seed=0):
    """Mountain pines: stacked paper tiers. spots = [(x, base_y, height), ...]"""
    for x, y, h in spots:
        fr.piece([rect(x - h * 0.03, y - h * 0.18, h * 0.06, h * 0.18)], '#141316', d=d, shadow=0.3, sh_blur=4)
        tiers = []
        for k in range(4):
            yy = y - h * (0.15 + k * 0.2)
            ww = h * (0.34 - k * 0.07)
            tiers.append([(x - ww, yy), (x + ww, yy), (x + ww * 0.15, yy - h * 0.32), (x - ww * 0.15, yy - h * 0.32)])
        fr.piece(tiers, color, d=d, shadow=0.45, sh_off=(3, 5), sh_blur=6)


def corner_rocks(fr, d, color='#131418', y=1680):
    fr.piece([[(X0, 3200), (X0, y - 40), (-40, y - 120), (150, y + 20), (330, y + 90), (420, 3200)]], color, d=d, shadow=0.6, sh_blur=16)
    fr.piece([[(X1, 3200), (X1, y - 60), (1120, y - 140), (930, y + 10), (760, y + 110), (680, 3200)]], color, d=d, shadow=0.6, sh_blur=16)


# ---------------------------------------------------------------- A: the climb (night)
SD = 0.6  # depth of the stair face


def world_climb(fr: Frame, t: float, fig_step=0.0, fig_at=25.0, lit_from=None, lit_n=0, lit_glow=0.0, moon=1.0, rocks=True,
                levels=None, flash=None, temple_flare=0.0, pose='climb'):
    fr.sky([(0, '#0E1014'), (0.45, '#14171C'), (0.75, '#1C1E23'), (1, '#1C1E23')])
    stars(fr, 3, d=0.04)
    fr.piece([ellipse(800, 450, 92, 92)], '#8F6F35', d=0.08, shadow=0, alpha=moon, tex=1.5)
    fr.glow(800, 450, 380, '#B8913F', 0.16 * moon, d=0.08, falloff=2.5)
    mist(fr, 470, 0.1, t, 7, alpha=0.10, color='#2A2C31', thick=40, speed=6)
    fr.piece([ridge(X0, X1, 3200, [(-500, 820), (-120, 640), (250, 760), (620, 600), (980, 700), (1400, 560), (1800, 720)], 11, rough=14)], '#1A1D22', d=0.15, shadow=0.3, sh_blur=20)
    mist(fr, 820, 0.22, t, 1, alpha=0.07)
    fr.piece([ridge(X0, X1, 3200, [(-600, 980), (-200, 880), (220, 900), (600, 760), (980, 930), (1500, 860), (1900, 990)], 12, rough=12)], '#212429', d=0.3, shadow=0.4, sh_blur=18)
    temple(fr, 600, 770, 0.55, 0.3, flare=temple_flare)
    mist(fr, 960, 0.38, t, 2, alpha=0.08)
    # the near face that carries the stair
    pines(fr, 0.3, [(140, 930, 90), (190, 945, 70), (930, 960, 95), (990, 975, 70)], color='#1D2025')
    fr.piece([ridge(X0, X1, 3200, [(-700, 1300), (-200, 1180), (250, 1060), (600, 820), (900, 1080), (1400, 1200), (1900, 1320)], 13, rough=10)], '#25282D', d=SD, shadow=0.45, sh_blur=18)
    pines(fr, SD, [(150, 1300, 190), (250, 1330, 140), (860, 1250, 170), (960, 1290, 210), (-60, 1360, 220), (1150, 1380, 230)])
    stairs(fr, SD, lit_from, lit_n, lit_glow, levels=levels, flash=flash)
    i = int(fig_at)
    x, y, w = STEPS[min(len(STEPS) - 1, i)]
    x2, y2, _ = STEPS[min(len(STEPS) - 1, i + 1)]
    f = fig_at - i
    climber(fr, lerp(x, x2, f), lerp(y, y2, f), w * 2.0, d=SD, pose=pose, step=fig_step)
    mist(fr, 1480, 0.8, t, 3, alpha=0.05, thick=110)
    if rocks:
        corner_rocks(fr, 1.25)


# ---------------------------------------------------------------- C/D: the wall
def wall_pieces(seed=21):
    rng = np.random.default_rng(seed)
    pieces = []
    cols = ['#1E1F23', '#222327', '#26272B', '#2A2A2F', '#1C1D20', '#24221F']
    for row in range(-1, 18):
        y = row * 104 + (rng.random() - 0.5) * 30
        x = X0 + (rng.random() * 120) - (row % 2) * 60
        while x < X1:
            w = 110 + rng.random() * 150
            h = 96 + rng.random() * 46
            cx, cy = x + w / 2, y + h / 2
            k = 6 + int(rng.random() * 3)
            a0 = rng.random() * math.pi
            poly = []
            for j in range(k):
                a = a0 + j / k * 2 * math.pi
                rr = 0.82 + rng.random() * 0.3
                poly.append((cx + math.cos(a) * w * 0.56 * rr, cy + math.sin(a) * h * 0.56 * rr))
            pieces.append((poly, cols[int(rng.random() * len(cols))]))
            x += w * 0.92
    return pieces


WALL = wall_pieces()


def cracks(seed=5, cx=540, cy=820, n=9, length=900):
    """Branching crack lines radiating from (cx, cy). Returns list of (points, width, start_dist)."""
    rng = np.random.default_rng(seed)
    out = []

    def grow(x, y, a, L, w, dist, depth):
        pts = [(x, y)]
        seg = 22
        travelled = 0
        while travelled < L:
            a += (rng.random() - 0.5) * 0.55
            x += math.cos(a) * seg
            y += math.sin(a) * seg
            travelled += seg
            pts.append((x, y))
            if depth < 2 and rng.random() < 0.06:
                grow(x, y, a + (rng.random() - 0.5) * 1.6, L * 0.45, w * 0.55, dist + travelled, depth + 1)
        out.append((pts, w, dist))

    for k in range(n):
        a = k / n * 2 * math.pi + (rng.random() - 0.5) * 0.4
        grow(cx, cy, a, length * (0.7 + rng.random() * 0.5), 9 + rng.random() * 4, 0, 0)
    return out


CRACKS = cracks()


def world_wall(fr: Frame, t: float, crack=0.0, burst=0.0, pose='seated', lantern_glow=1.0, crack_glow=1.0, pulse=0.0, shards_t=None, mouth=0.0):
    """crack 0..1 lights the veins outward; burst 0..1 throws the stones open."""
    fr.sky([(0, '#121215'), (1, '#16161A')])
    cx, cy = 540, 820
    if burst > 0:
        fr.sky([(0, '#121215'), (1, '#16161A')])
        fr.glow(cx, cy, 1200, '#C9953F', min(0.95, 0.75 * burst + 0.25 * pulse), d=1.0, falloff=1.6)
        fr.glow(cx, cy, 460, '#F0D08A', 0.70 * burst, d=1.0, falloff=1.9)
    for poly, col in WALL:
        mx = sum(p[0] for p in poly) / 4
        my = sum(p[1] for p in poly) / 4
        if burst > 0:
            dx, dy = mx - cx, my - cy
            dist = math.hypot(dx, dy) + 1
            push = burst * 260 * max(0.0, 1 - dist / 1500) ** 0.7
            shrink = 1 - 0.12 * burst * max(0.0, 1 - dist / 900)
            poly = [((x - mx) * shrink + mx + dx / dist * push, (y - my) * shrink + my + dy / dist * push) for x, y in poly]
            if dist < 260 * burst:
                continue
        light = (300, 1400, 900, 0.55 * lantern_glow) if burst == 0 else (cx, cy, 900, 0.9 * burst)
        fr.piece([poly], col, d=1.0, shadow=0.7, sh_off=(3, 6), sh_blur=7, light=light)
    if crack > 0:
        lines = []
        for pts, w, dist in CRACKS:
            reach = crack * 1300 - dist
            if reach <= 0:
                continue
            n = max(2, min(len(pts), int(reach / 22) + 1))
            lines.append((pts[:n], w * (0.6 + 0.4 * crack)))
        if lines:
            fr.glow_mask(lines=lines, color='#E3B25A', strength=min(1.0, (0.9 * crack + 0.5 * pulse) * crack_glow), blur=22)
            fr.piece([], mix('#6B5528', '#F2D58A', crack_glow), d=1.0, shadow=0, lines=lines, edge=False, tex=0.2)
        fr.glow(cx, cy, 260, '#F2D58A', min(0.9, (0.6 * crack + 0.3 * pulse) * crack_glow), falloff=2.0)
    # cave mouth framing + floor
    fr.piece([[(X0, 3200), (X0, 1360), (200, 1330), (540, 1310), (880, 1330), (X1, 1360), (X1, 3200)]], '#18181B', d=1.15, shadow=0.6, sh_blur=18,
             light=(300, 1320, 600, 0.35 * lantern_glow))
    fr.piece([[(x - mouth, y) for x, y in [(X0, -40), (X0, 3200), (-60, 3200), (-20, 1300), (30, 700), (-10, 200), (60, -40)]]], '#101013', d=1.3, shadow=0.7, sh_blur=24)
    fr.piece([[(x + mouth, y) for x, y in [(X1, -40), (X1, 3200), (1140, 3200), (1100, 1250), (1050, 640), (1090, 180), (1030, -40)]]], '#101013', d=1.3, shadow=0.7, sh_blur=24)
    if pose == 'seated':
        climber(fr, 540, 1330, 520, d=1.15, pose='seated', lantern=False)
    else:
        rim = (0, -6, '#F2D58A') if burst > 0 else None
        climber(fr, 540, 1330, 470, d=1.15, pose=pose, lantern=False, rim=rim)
    if burst == 0:
        # the lantern on the floor, left of the figure
        lx, ly = 290, 1325
        fr.piece([rect(lx - 22, ly - 70, 44, 70)], '#C9A34E', d=1.15, shadow=0.5)
        fr.piece([rect(lx - 14, ly - 60, 28, 50)], '#F2D58A', d=1.15, shadow=0, tex=0.3)
        fr.glow(lx, ly - 35, 640, '#E3B25A', 0.5 * lantern_glow, d=1.15, falloff=2.2)
    else:
        rng = np.random.default_rng(9)
        for k in range(46):
            a = rng.random() * 2 * math.pi
            r = (120 + rng.random() * 900) * (burst if shards_t is None else shards_t)
            x, y = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.9
            s = 10 + rng.random() * 26
            rot = rng.random() * 6
            pts = [(x + math.cos(rot + j * 2.1) * s, y + math.sin(rot + j * 2.1) * s * 0.7) for j in range(3)]
            fr.piece([pts], '#2B2C31' if k % 3 else '#C9A34E', d=1.2, shadow=0.5, sh_blur=4)


# ---------------------------------------------------------------- E: the ridge at dawn
def world_ridge(fr: Frame, t: float, sun=1.0, pose='stand', sun_y=1010):
    fr.sky([(0, '#111216'), (0.40, '#1E1B1C'), (0.58, '#3A2818'), (0.64, '#5C3C1E'), (0.70, '#3A2A1E'), (1, '#1C1A1A')])
    stars(fr, 4, n=24, d=0.04, ymax=600, alpha=0.35)
    fr.piece([ellipse(560, sun_y, 130, 130)], '#BF8636', d=0.06, shadow=0, alpha=sun, tex=1.2)
    fr.glow(560, sun_y, 1000, '#B8782F', 0.42 * sun, d=0.06, falloff=1.8)
    layers = [(0.10, 1100, '#33271F', 21), (0.18, 1160, '#2B221D', 22), (0.30, 1230, '#241E1B', 23), (0.45, 1300, '#1D1917', 24)]
    for d, base, col, sd in layers:
        rng = np.random.default_rng(sd)
        peaks = [(X0 + k * 260 + rng.random() * 120, base - 60 - rng.random() * 140) for k in range(12)]
        fr.piece([ridge(X0, X1, 3200, peaks, sd, rough=10)], col, d=d, shadow=0.35, sh_blur=16, light=(560, sun_y, 800, 0.45 * sun))
        mist(fr, base + 40, d + 0.02, t, sd, alpha=0.06, color='#E9C99A', speed=8)
    # the summit he stands on
    fr.piece([[(X0, 3200), (X0, 1560), (180, 1470), (420, 1350), (540, 1330), (660, 1350), (900, 1480), (X1, 1580), (X1, 3200)]], '#141316', d=1.0, shadow=0.6, sh_blur=18)
    climber(fr, 540, 1338, 330, d=1.0, pose=pose, lantern=False, rim=(0, -4, '#E0A955'))
