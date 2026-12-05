"""FREQ 004 camera: a keyed shot list on the song clock.

Each entry is (time, pre, post, shot): the move into it blends over [time - pre, time + post].
A shot is f(t, a, b) -> dict(az|rel, el, dist, fov, tgt, ap, roll), with a/b its own start and the next shot's start.
az is world degrees around the subject (0 = +z, behind them at the start; 180 = in front); rel is relative to the
figure's facing (rel 180 = their face).
"""
import math
import numpy as np
import rig
import chor004 as C
import engine as E

clamp, ease_io = E.clamp, E.ease_io
nrm = E.normalize


def U(t, a, b):
    return clamp((t - a) / max(b - a, 1e-3))


# ---------------- shot types ----------------
ORB = 0.4          # orbit / spin speeds scaled down: slow, weighted camera moves
def behind_low(az=-14, el=-7, d0=2.9, d1=2.6, fov=46, tgt='mid'):
    return lambda t, a, b: dict(az=az + 4 * U(t, a, b), el=el, dist=d0 + (d1 - d0) * U(t, a, b), fov=fov, tgt=tgt, ap=0.004, roll=0)


def profile(az=82, el=1, dist=2.15, fov=50, tgt='mid', drift=0):
    return lambda t, a, b: dict(az=az + drift * U(t, a, b), el=el, dist=dist, fov=fov, tgt=tgt, ap=0.005, roll=0)


def low_front(az=168, el=-17, d0=2.6, d1=2.35, fov=46, roll=-2, tgt='mid'):
    return lambda t, a, b: dict(az=az, el=el, dist=d0 + (d1 - d0) * U(t, a, b), fov=fov, tgt=tgt, ap=0.004, roll=roll)


def arc(az0=150, az1=122, el=3, dist=3.2, fov=40, tgt='mid', ap=0.004, e1=None, d1=None):
    def f(t, a, b):
        u = ease_io(U(t, a, b))
        return dict(az=az0 + (az1 - az0) * u, el=el + ((e1 - el) * u if e1 is not None else 0),
                    dist=dist + ((d1 - dist) * u if d1 is not None else 0), fov=fov, tgt=tgt, ap=ap, roll=0)
    return f


def head_close(az=158, el=-3, d0=2.05, d1=1.6, fov=34, rel=False, drift=8):
    def f(t, a, b):
        u = ease_io(U(t, a, b))
        s = dict(el=el, dist=d0 + (d1 - d0) * u, fov=fov, tgt='head', ap=0.013, roll=0)
        s['rel' if rel else 'az'] = az + drift * u
        return s
    return f


def high(az=176, e0=30, e1=14, d0=1.95, d1=2.75, fov=40, tgt='head', rel=False):
    def f(t, a, b):
        u = ease_io(U(t, a, b))
        s = dict(el=e0 + (e1 - e0) * u, dist=d0 + (d1 - d0) * u, fov=fov, tgt=tgt, ap=0.009, roll=0)
        s['rel' if rel else 'az'] = az
        return s
    return f


def orbit(az0=200, speed=25, el=8, dist=2.6, fov=42, tgt='mid', roll=0, rel=False):
    def f(t, a, b):
        s = dict(el=el, dist=dist, fov=fov, tgt=tgt, ap=0.005, roll=roll)
        s['rel' if rel else 'az'] = az0 + ORB * speed * (t - a)
        return s
    return f


def overhead(az0=180, speed=14, el=76, dist=3.3, fov=46, roll0=0, roll1=30, tgt='mid'):
    return lambda t, a, b: dict(az=az0 + ORB * speed * (t - a), el=el, dist=dist, fov=fov, tgt=tgt, ap=0.003,
                                roll=roll0 + (roll1 - roll0) * ease_io(U(t, a, b)))


def macro(az=172, el=4, d0=1.25, d1=0.85, fov=28, rel=False):
    def f(t, a, b):
        u = ease_io(U(t, a, b))
        s = dict(el=el, dist=d0 + (d1 - d0) * u, fov=fov, tgt='head', ap=0.02, roll=0)
        s['rel' if rel else 'az'] = az
        return s
    return f


def wide_low(az=180, el=-9, dist=2.9, fov=50, drift=-10, tgt='mid'):
    return lambda t, a, b: dict(az=az + drift * U(t, a, b), el=el, dist=dist, fov=fov, tgt=tgt, ap=0.003, roll=0)


def dolly_zoom(rel=150, e0=70, e1=70, d0=3.0, d1=6.6, fov0=70, tgt='head', r0=10, r1=36, ws=None):
    def f(t, a, b):
        z = ease_io(U(t, a, b if ws is None else a + ws))
        d = d0 + (d1 - d0) * z
        fov = math.degrees(2 * math.atan(d0 * math.tan(math.radians(fov0 / 2)) / d))
        s = dict(el=e0 + (e1 - e0) * z, dist=d, fov=fov, tgt=tgt, ap=0.003, roll=r0 + (r1 - r0) * z)
        s['rel'] = rel
        return s
    return f


def crane_up(az0=200, speed=10, e0=5, e1=82, d0=2.6, d1=6.4, fov0=48, ws=7.0):
    """up the shaft over the dancer with a dolly zoom: the figure holds size while the rings open around them"""
    def f(t, a, b):
        z = ease_io(clamp((t - a) / ws))
        d = d0 + (d1 - d0) * z
        fov = math.degrees(2 * math.atan(d0 * math.tan(math.radians(fov0 / 2)) / d))
        return dict(az=az0 + speed * (t - a), el=e0 + (e1 - e0) * z, dist=d, fov=fov, tgt='mid', ap=0.003, roll=20 * z)
    return f


def boom(rel=-122, e0=-22, e1=-16, dist=2.8, fov=48, roll=5):
    return lambda t, a, b: dict(rel=rel, el=e0 + (e1 - e0) * U(t, a, b), dist=dist, fov=fov, tgt='mid', ap=0.005, roll=roll)


# ---------------- the shot list ----------------
WHIP = (0.18, 0.08)
SHOTS = [
    # A: walk in (sung hook from frame one)
    (0.0, 0, 0, behind_low()),
    (2.59, 0.8, 0.12, profile()),
    (4.99, 0.9, 0.12, low_front()),
    (7.03, 0.9, 0.15, arc(150, 122)),
    # B: embrace, hood, look up
    (9.91, 0.6, 0.12, head_close(160, d0=2.2, d1=1.55)),
    (13.0, 1.2, 0.3, orbit(200, 22, el=10, dist=2.5, fov=40, tgt='mid')),
    (16.4, 0.5, 0.12, head_close(158, d0=2.05, d1=1.6)),
    (18.59, 0.15, 0.1, low_front(176, -12, 2.3, 2.15, fov=44, roll=0)),
    (20.41, 0.5, 0.12, high(176, 30, 14, 1.95, 2.75)),
]


def groove_block(times, kinds):
    out = []
    for n, t in enumerate(times):
        k = kinds[n % len(kinds)]
        pre, post = WHIP if n % 2 == 0 else (0.45, 0.15)
        out.append((t, pre, post, k))
    return out


C1 = [wide_low(), orbit(120, 32, el=6, dist=2.7, fov=44), profile(124, 2, 2.3, 48, drift=-20), overhead(),
      low_front(200, -18, 2.5, 2.2, roll=4), behind_low(-30, -10, 3.2, 2.9, 48), arc(140, 220, 4, 2.6, 42, e1=16),
      head_close(190, 0, 1.9, 1.6, 36)]
# C (22.57 heavy): a cut each block start and on each tag pair
C_TIMES = [22.57, 27.63, 30.06, 37.74, 39.67, 47.37, 50.71, 55.0, 60.35, 63.19, 66.2]
SHOTS += groove_block(C_TIMES, C1)
SHOTS += [
    # D: the kneel (no kick): slow and close
    (68.79, 0.4, 0.4, arc(170, 140, 18, 2.9, 40, e1=10, d1=2.4)),
    (72.40, 0.3, 0.2, macro(176, 2, 1.35, 0.9)),
    (76.5, 0.8, 0.4, overhead(150, 8, 72, 2.6, 44, 0, 20)),
    (80.5, 0.5, 0.2, profile(268, -6, 2.0, 40, tgt='head', drift=10)),
    (82.4, 0.4, 0.2, low_front(180, -16, 2.6, 2.4)),
]
C2 = [wide_low(180, -10, 3.5, 52, drift=0), overhead(0, 30, 80, 3.6, 50, 0, 60), behind_low(10, -8, 3.0, 2.6, 46),
      orbit(260, -40, el=4, dist=2.6), head_close(180, 0, 1.9, 1.5, 36), low_front(150, -20, 2.4, 2.4)]
SHOTS += groove_block([84.19, 87.19, 91.0, 95.0, 97.75], C2)
SHOTS += [
    # E/F/G: embrace, heart, the stairs appear one per line, look up at them
    (99.6, 0.6, 0.3, arc(160, 200, 4, 3.0, 40, d1=2.4)),
    (104.0, 0.8, 0.3, head_close(185, -2, 1.8, 1.45, 34)),
    (107.3, 0.3, 0.2, macro(178, 3, 1.3, 0.95)),
    (109.77, 0.6, 0.3, orbit(205, 9, el=22, dist=3.9, fov=52, tgt='mid')),
    (118.88, 0.6, 0.3, behind_low(-20, -24, 2.4, 2.1, 50, tgt='head')),
    (122.72, 0.4, 0.2, orbit(140, 36, el=6, dist=2.5, fov=42)),
    (125.36, 0.25, 0.1, head_close(178, -6, 1.7, 1.45, 34)),
    (127.52, 0.4, 0.12, high(176, 30, 14, 1.95, 2.75)),
    # H: drop -> the climb
    (130.41, 0.1, 0.08, boom(-122, -22, -16, 2.8, 48, 5)),
    (133.8, 0.9, 0.2, dolly_zoom(150, 70, 70, 3.0, 6.6, 70, ws=3.2)),
    (138.2, 1.0, 0.4, orbit(0, 18, el=8, dist=2.8, fov=42, tgt='head', rel=True)),
    # I/J: on top of the stairs
    (145.82, 0.5, 0.2, head_close(172, 0, 1.9, 1.5, 34, rel=True, drift=10)),
    (150.2, 0.6, 0.3, high(180, 55, 48, 2.4, 2.6, 44, rel=True)),
    (153.52, 0.8, 0.3, lambda t, a, b: dict(rel=160, el=-28, dist=3.6, fov=50, tgt='mid', ap=0.003, roll=0)),
    (157.6, 0.6, 0.2, orbit(200, 20, el=0, dist=2.3, fov=38, tgt='head', rel=True)),
    (160.4, 0.3, 0.2, macro(180, 0, 1.4, 0.8, rel=True)),
]
C3 = [wide_low(180, -12, 3.6, 52, drift=14), orbit(90, 45, el=4, dist=2.6, fov=44), overhead(90, -20, 80, 3.4, 48, 0, -40),
      profile(124, 0, 2.2, 46, drift=24), low_front(170, -20, 2.5, 2.2, roll=-5), behind_low(-20, -9, 3.0, 2.7)]
SHOTS += groove_block([161.23, 163.88, 165.93, 168.8, 172.55, 175.53][:-1], C3)
SHOTS += [
    # K: breath ritual
    (176.63, 0.8, 0.4, arc(165, 195, 2, 3.0, 40, d1=2.4)),
    (183.38, 0.8, 0.4, high(180, 22, 50, 2.6, 3.4, 44, tgt='mid')),
    (186.56, 0.6, 0.3, macro(180, 4, 1.3, 0.9)),
]
C4 = [wide_low(180, -10, 3.5, 52, drift=-16), overhead(270, 40, 80, 3.4, 50, 0, 70), low_front(200, -22, 2.4, 2.1, roll=6),
      orbit(300, -55, el=6, dist=2.5, fov=44), head_close(176, -2, 1.8, 1.5, 34), profile(278, 0, 2.3, 46, drift=-30),
      behind_low(-25, -10, 3.1, 2.7, 48), arc(120, 240, 2, 2.6, 44, e1=20)]
SHOTS += groove_block([190.11, 192.0, 193.25, 195.21, 197.2, 199.0, 200.8, 202.41, 203.84, 205.77], C4)
SHOTS += [
    # H finale: crane up the shaft, all rings firing
    (207.45, 0.12, 0.1, crane_up(200, 12, 4, 82, 2.6, 6.4, 48, ws=7.2)),
    # L/M: heart, hood back up, end on the same behind-low frame as frame 0
    (215.15, 0.9, 0.3, head_close(178, 0, 2.2, 1.55, 34)),
    (219.6, 0.7, 0.3, low_front(176, -14, 2.4, 2.6, fov=44, roll=0)),
    (222.49, 0.1, 0.06, lambda t, a, b: dict(az=-14, el=-7, dist=2.9, fov=46, tgt='mid', ap=0.004, roll=0)),
]
SHOTS.sort(key=lambda s: s[0])
# cinematic grammar: a move either cuts clean on the beat or travels slowly; no fast whips between angles
SHOTS = [(t, 0.0, 0.0, f) if pre + post < 0.5 else (t, max(pre, 0.6), max(post, 0.3), f) for t, pre, post, f in SHOTS]
SHOT_T = [s[0] for s in SHOTS]


# ---------------- subject tracking ----------------
def _gauss(fn, t, half=5, step=0.08, sig=3.0):
    acc, ws = None, 0.0
    for k in range(-half, half + 1):
        w = math.exp(-(k / sig) ** 2)
        tt = t + k * step
        tt = min(tt, C.T_WHITE - 1e-3) if t < C.T_WHITE else max(tt, C.T_WHITE)   # never smooth across the teleport
        v = fn(tt) * w
        acc = v if acc is None else acc + v
        ws += w
    return acc / ws


def _mid(t):
    P = rig.pose(t); return P['chest'] * 0.55 + P['head'] * 0.45


def _head(t):
    return rig.pose(t)['head']


def _yawvec(t):
    F = rig.pose(t)['bodyF']; return np.array([F[0], F[2]])


def subj_yaw_deg(t):
    f = _gauss(_yawvec, t)
    # figure facing F = (-sin yaw, -cos yaw): camera az convention matches engine2's (az 0 = behind at yaw 0)
    return math.degrees(math.atan2(-f[0], -f[1]))


def _shot_params(i, t, yaw_deg, mid, head):
    st, pre, post, fn = SHOTS[i]
    b = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else C.DUR
    s = fn(t, st, b)
    az = s['az'] if 'az' in s else yaw_deg + s['rel']
    tgt = head if s['tgt'] == 'head' else mid
    return np.array([az, s['el'], math.log(s['dist']), s['fov'], s['ap'], s['roll']]), tgt


def camera_full(t):
    yaw_deg = subj_yaw_deg(t)
    mid = _gauss(_mid, t)
    head = _gauss(_head, t)
    i = 0
    for k in range(len(SHOTS)):
        if SHOTS[k][0] - SHOTS[k][1] <= t:
            i = k
    st, pre, post, fn = SHOTS[i]
    pb, tb = _shot_params(i, t, yaw_deg, mid, head)
    if i > 0 and t < st + post and pre + post > 0:
        w = ease_io((t - (st - pre)) / (pre + post))
        pa, ta = _shot_params(i - 1, t, yaw_deg, mid, head)
        da = (pb[0] - pa[0] + 180) % 360 - 180
        p = pa + (pb - pa) * w
        p[0] = pa[0] + da * w
        pb, tb = p, ta * (1 - w) + tb * w
    az, el, ld, fov, ap, roll = pb
    roll *= 0.35
    dist = math.exp(ld)
    azr, elr = math.radians(az), math.radians(el)
    off = np.array([math.sin(azr) * math.cos(elr), math.sin(elr), math.cos(azr) * math.cos(elr)])
    hand = 0.005 + 0.002 * E.env('kick', t)          # a breath of operator drift, never shake
    jit = np.array([E.smooth_noise(t, 1, 0.8), E.smooth_noise(t, 2, 1.0), E.smooth_noise(t, 3, 0.9)]) * hand
    pos = tb + off * dist + jit
    # keep the lens inside the stone (tunnel |x|<1.75 for z>0.3; shaft r<4.6)
    r = math.hypot(pos[0], pos[2])
    if r > 4.2:                                   # outside the shaft: only the tunnel mouth is open
        if pos[2] > 0.3 and abs(pos[0]) < 1.45 and pos[1] < 3.3:
            pass
        elif pos[2] >= 4.0:                       # deep in the tunnel: stay between its walls
            pos[0] = min(max(pos[0], -1.45), 1.45); pos[1] = min(pos[1], 3.3)
        else:
            pos[0] *= 4.2 / r; pos[2] *= 4.2 / r
    pos[1] = max(pos[1], 0.25)
    fwd = nrm(tb - pos)
    rr = math.radians(roll)
    right = nrm(np.cross(fwd, [0, 1, 0]))
    up0 = np.cross(right, fwd)
    up = nrm(up0 * math.cos(rr) + right * math.sin(rr))
    focus = float(np.linalg.norm(head - pos))
    return pos, fwd, up, math.radians(fov), focus, ap
