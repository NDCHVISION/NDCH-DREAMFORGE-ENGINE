"""The climber: one figure, seen from behind or in profile, built from paper pieces.
Brown skin, shaved head, charcoal robe, a gold sash. Coordinates are relative to the feet."""
from __future__ import annotations

import math

ROBE = '#2A2724'
ROBE_DARK = '#201E1C'
SLEEVE = '#252320'
SKIN = '#6A4630'
SKIN_DARK = '#563826'
SASH = '#B8913F'
TROUSER = '#1B1A1C'


def _p(fx, fy, h, pts):
    return [(fx + x * h, fy + y * h) for x, y in pts]


def climber(fr, fx, fy, h, d=1.0, pose='climb', step=0.0, lantern=True, rim=None, alpha=1.0, glow=1.0):
    """pose: climb | stand | seated | rise (arms opening). step 0..1 swings the climbing legs."""
    P = lambda pts: _p(fx, fy, h, pts)
    sh = dict(d=d, shadow=0.45, sh_off=(3, 5), sh_blur=5, alpha=alpha)
    pieces = []
    if pose == 'seated':
        # cross-legged from behind: a wide low robe mound
        pieces.append((ROBE_DARK, [P([(-0.32, 0.0), (0.32, 0.0), (0.30, -0.07), (0.22, -0.13), (-0.22, -0.13), (-0.30, -0.07)])]))
        pieces.append((ROBE, [P([(-0.24, -0.06), (0.24, -0.06), (0.15, -0.20), (0.12, -0.34), (0.19, -0.49), (0.15, -0.55),
                                 (0.06, -0.57), (-0.06, -0.57), (-0.15, -0.55), (-0.19, -0.49), (-0.12, -0.34), (-0.15, -0.20)])]))
        pieces.append((SASH, [P([(-0.128, -0.30), (0.128, -0.30), (0.124, -0.33), (-0.124, -0.33)])]))
        pieces.append((SLEEVE, [P([(-0.19, -0.50), (-0.15, -0.53), (-0.20, -0.10), (-0.27, -0.10)]),
                                P([(0.19, -0.50), (0.15, -0.53), (0.20, -0.10), (0.27, -0.10)])]))
        neck_y, head_y = -0.56, -0.645
    else:
        sw = math.sin(step * math.pi * 2)
        if pose == 'climb':
            lf = (-0.07, -0.07 - 0.05 * max(0, sw))   # raised foot on the next step
            rf = (0.07, 0.0 - 0.05 * max(0, -sw))
            lk = (-0.10, -0.24)
            rk = (0.06, -0.22)
        else:
            lf, rf, lk, rk = (-0.07, 0.0), (0.07, 0.0), (-0.07, -0.24), (0.07, -0.24)
        legs = []
        for (kx, ky), (fx2, fy2) in ((lk, lf), (rk, rf)):
            legs.append(P([(kx - 0.045, ky), (kx + 0.045, ky), (fx2 + 0.04, fy2), (fx2 - 0.04, fy2)]))
            legs.append(P([(kx - 0.05, -0.42), (kx + 0.05, -0.42), (kx + 0.045, ky), (kx - 0.045, ky)]))
        pieces.append((TROUSER, legs))
        pieces.append((ROBE, [P([(-0.18, -0.25), (0.18, -0.25), (0.12, -0.50), (0.19, -0.73), (0.15, -0.79), (0.05, -0.81),
                                 (-0.05, -0.81), (-0.15, -0.79), (-0.19, -0.73), (-0.12, -0.50)])]))
        pieces.append((ROBE_DARK, [P([(-0.17, -0.25), (0.17, -0.25), (0.155, -0.33), (-0.155, -0.33)])]))
        pieces.append((SASH, [P([(-0.128, -0.49), (0.128, -0.49), (0.124, -0.525), (-0.124, -0.525)])]))
        if pose == 'rise':
            arms = [P([(-0.17, -0.78), (-0.11, -0.74), (-0.30, -0.98), (-0.35, -0.95)]),
                    P([(0.17, -0.78), (0.11, -0.74), (0.30, -0.98), (0.35, -0.95)])]
            hands = [P([(-0.36, -0.96), (-0.31, -1.00), (-0.29, -0.96), (-0.33, -0.93)]),
                     P([(0.36, -0.96), (0.31, -1.00), (0.29, -0.96), (0.33, -0.93)])]
        else:
            arms = [P([(-0.15, -0.78), (-0.21, -0.72), (-0.22, -0.44), (-0.16, -0.44), (-0.14, -0.70)]),
                    P([(0.15, -0.78), (0.21, -0.72), (0.22, -0.44), (0.16, -0.44), (0.14, -0.70)])]
            hands = [P([(-0.215, -0.42), (-0.15, -0.42), (-0.16, -0.36), (-0.205, -0.36)]),
                     P([(0.215, -0.42), (0.15, -0.42), (0.16, -0.36), (0.205, -0.36)])]
        pieces.append((SLEEVE, arms))
        pieces.append((SKIN_DARK, hands))
        neck_y, head_y = -0.80, -0.89
    pieces.append((SKIN_DARK, [P([(-0.035, neck_y + 0.03), (0.035, neck_y + 0.03), (0.03, neck_y - 0.05), (-0.03, neck_y - 0.05)])]))
    head = [(fx + 0.066 * h * math.cos(a), fy + head_y * h + 0.07 * h * math.sin(a)) for a in [i * math.pi / 18 for i in range(36)]]
    pieces.append((SKIN, [head]))

    if rim:  # rim light: a gold copy nudged toward the light, under the figure
        rx, ry, col = rim
        for col0, polys in pieces:
            fr.piece([[(x + rx, y + ry) for x, y in p] for p in polys], col, d=d, shadow=0, alpha=alpha * 0.9, edge=False, tex=0.3)
    for col, polys in pieces:
        fr.piece(polys, col, **sh)
    if lantern and pose in ('climb', 'stand'):
        lx, ly = fx + 0.215 * h, fy - 0.30 * h
        fr.piece([[(lx - 0.006 * h, fy - 0.36 * h), (lx + 0.006 * h, fy - 0.36 * h), (lx + 0.006 * h, ly), (lx - 0.006 * h, ly)]], '#8C6B2E', d=d, shadow=0, alpha=alpha)
        fr.piece([[(lx - 0.035 * h, ly), (lx + 0.035 * h, ly), (lx + 0.03 * h, ly + 0.09 * h), (lx - 0.03 * h, ly + 0.09 * h)]], '#C9A34E', d=d, alpha=alpha, shadow=0.4)
        fr.piece([[(lx - 0.022 * h, ly + 0.015 * h), (lx + 0.022 * h, ly + 0.015 * h), (lx + 0.02 * h, ly + 0.075 * h), (lx - 0.02 * h, ly + 0.075 * h)]], '#F2D58A', d=d, alpha=alpha, shadow=0, tex=0.3)
        fr.glow(lx, ly + 0.045 * h, 1.3 * h, '#E3B25A', 0.42 * glow * alpha, d=d, falloff=2.2)
        return (lx, ly + 0.045 * h)
    return None
