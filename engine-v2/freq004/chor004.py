"""FREQ 004 "I Take Care of Myself": choreography on the song's own clock (no warping).

pose(t)        full skeleton at song time t (same joint dict as rig.pose)
stair_glow(t)  emission of the 14 light stairs
ring_times(t)  latest ignition time of each of the 14 gold rings
flash(t), beam_base(t)
"""
import bisect, json, math, os
import numpy as np
import rig
import body004 as B

HERE = os.path.dirname(os.path.abspath(__file__))
SONG = json.load(open(os.environ.get('F004_SONGMAP', os.path.join(HERE, '..', '..', 'freq', 'tracks', '004_I_TAKE_CARE_OF_MYSELF', 'prep', 'songmap.json'))))
BEATS = np.array(SONG['beats'], float)
BEAT = float(SONG['beat']); BAR = float(SONG['bar'])
LINES = SONG['lines']
DUR = 225.6
RIG_POSE = rig.pose            # the original rig, kept before engine3 patches rig.pose
UP, v3, nrm, clamp, sstep = rig.UP, rig.v3, rig.nrm, rig.clamp, rig.sstep
ease_io, ease_out = rig.ease_io, rig.ease_out
GPOS, GYAW = rig.stair_ground()
HOOD_UP, HOOD_DOWN = 0.0, 2.05

# ---------------- clocks ----------------
def interp(t, marks):
    """piecewise-linear song->local map; rate 1 past the last mark."""
    xs = [m[0] for m in marks]; ys = [m[1] for m in marks]
    if t <= xs[0]:
        r = (ys[1] - ys[0]) / (xs[1] - xs[0]); return ys[0] + (t - xs[0]) * r
    if t >= xs[-1]:
        return ys[-1] + (t - xs[-1])
    return float(np.interp(t, xs, ys))


# walk: rig steps land on the song beats (rig beat 0.556 / 1.155 = song beat), arrival at 7.27
WALK_MARKS = [(0.0, -1.437 * 1.155), (7.27, 6.74), (9.91, 8.45)]
HOOD_MARKS = [(16.4, 8.96), (18.59, 11.15)]
LOOK_MARKS = [(20.41, 11.19), (22.2, 12.75), (22.57, 13.30), (23.5, 13.34)]
T_LOOK2, T_CROUCH2, T_CLIMB2 = 127.52, 129.8, 130.41
CLIMB_MARKS = [(T_LOOK2, 11.19), (T_CROUCH2, 12.75)] + [(T_CLIMB2 + i * BEAT, rig.UPS_L[i]) for i in range(14)]
T_TOP = CLIMB_MARKS[-1][0]
T_WHITE = 161.23


# ---------------- providers ----------------
def rig_at(marks):
    return lambda t: RIG_POSE(interp(t, marks))


def rig_climb(t):
    """rig replay of look-up / crouch / climb; each stair's landing dip is eased over 80 ms instead of popping."""
    P = RIG_POSE(interp(t, CLIMB_MARKS))
    for i in range(0, 14):
        Ti = T_CLIMB2 + i * BEAT - 0.05          # the rig switches stairs 0.02 local s before each "up"
        if Ti <= t < Ti + 0.12:
            Pp = RIG_POSE(interp(Ti, CLIMB_MARKS))
            return B.blend(Pp, P, ease_io((t - Ti) / 0.12))
    return P


def beat_index(t):
    k = int(np.searchsorted(BEATS, t, 'right')) - 1
    return min(max(k, 0), len(BEATS) - 2)


def stance(yaw, lat=0.0):
    R, F = B.basis(yaw)
    return GPOS + R * lat, R, F


def stand(t, yaw=0.0, sway=0.0, hood=HOOD_DOWN, head_pitch=-0.15, hands=None, poles=('hang', 'hang'), drop=0.0):
    ph = 2 * math.pi * t / (2 * BAR)
    lat = 0.025 * math.sin(ph) * sway
    root, R, F = stance(yaw, lat)
    feet = (GPOS + R * -0.12, GPOS + R * 0.12)
    br = math.sin(t * 2 * math.pi / 3.6)
    return B.assemble(root, yaw + 0.06 * math.sin(ph * 0.5) * sway, feet, drop=drop + 0.015 * sway, breathe=br,
                      head_pitch=head_pitch, hood=hood, hands=hands, poles=poles)


# groove patterns: foot offsets (lateral, forward) from the home stance after each landing; one foot moves per beat.
# Grounded and compact: a wide, low base, short weighted steps, no crossing, no sashay.
HOME = ((-0.16, 0.0), (0.16, 0.0))
PATTERNS = [
    [((-0.16, 0.0), (0.36, 0.0)), ((0.06, 0.0), (0.36, 0.0)), ((-0.16, 0.0), (0.36, 0.0)), HOME],       # step-touch right
    [((-0.16, 0.0), (0.22, 0.16)), ((-0.22, 0.16), (0.22, 0.16)), ((-0.22, 0.16), (0.16, 0.0)), HOME],  # small V-step
    [((-0.36, 0.0), (0.16, 0.0)), ((-0.36, 0.0), (-0.06, 0.0)), ((-0.36, 0.0), (0.16, 0.0)), HOME],     # step-touch left
    [((-0.16, 0.0), (0.18, 0.20)), HOME, ((-0.18, -0.16), (0.16, 0.0)), HOME],                          # rock step
]
BAR_ORDER = [0, 1, 2, 3]


def groove(t, amp, yaw=0.0, hood=HOOD_DOWN, k_off=-2):
    """A grounded, masculine groove on the beat: a wide low base, short weighted steps that land on the beat
    (no sliding), the body sits down into each beat, the chest hits forward, fists stay close and pump short and
    controlled, the head nods.  amp 0 = standing still, 1 = full, >1 = harder (fists up at the chest, heavier hits)."""
    k = beat_index(t)
    b0, b1 = BEATS[k], BEATS[k + 1]
    u = clamp((t - b0) / (b1 - b0))
    n = k + k_off
    j = n % 4
    pat = PATTERNS[BAR_ORDER[(n // 4) % 4]]
    a1 = min(amp, 1.2)
    sc = clamp(amp, 0.0, 1.0)
    def cfg(i):
        c = HOME if i == 0 else pat[i - 1]
        return [(h[0] + (x[0] - h[0]) * sc, (x[1]) * sc) for h, x in zip(HOME, c)]
    A, Bc = cfg(j), cfg(j + 1)
    v = sstep(0.12, 0.92, u)
    lift = 0.06 * a1 * math.sin(math.pi * clamp((u - 0.12) / 0.80))
    cur = [(A[i][0] + (Bc[i][0] - A[i][0]) * v, A[i][1] + (Bc[i][1] - A[i][1]) * v) for i in range(2)]
    mov = [abs(Bc[i][0] - A[i][0]) + abs(Bc[i][1] - A[i][1]) > 1e-6 for i in range(2)]
    R, F = B.basis(yaw)
    feet = [GPOS + R * cur[i][0] + F * cur[i][1] + UP * (lift if mov[i] else 0.0) for i in range(2)]
    mid = ((cur[0][0] + cur[1][0]) * 0.5, (cur[0][1] + cur[1][1]) * 0.5)
    pl = 1 if mov[0] else 0                                    # planted foot takes the weight mid-step
    w = 0.45 * math.sin(math.pi * u) * (mov[0] or mov[1])
    lat = mid[0] + (cur[pl][0] - mid[0]) * w
    fwd = mid[1] + (cur[pl][1] - mid[1]) * w
    # the hit: lands on the beat, recovers smoothly through the beat (no snap)
    hit = math.exp(-((u if u < 0.5 else u - 1.0) / 0.20) ** 2)
    drop = 0.075 * min(amp, 1.0) + 0.045 * a1 * hit
    sw = math.cos(math.pi * (k + u))                           # +-1 on alternate beats
    hi = clamp(amp - 1.0, 0.0, 0.4) / 0.4                      # 0..1 for the heavy sections
    def hand(s):
        x = s * sw
        pump = max(x, 0.0) * hit
        y = -0.24 + 0.16 * hi - 0.035 * pump * a1
        z = 0.17 + 0.07 * hi + 0.06 * pump * a1
        return (0.16 - 0.02 * hi, y, z)
    br = math.sin(t * 2 * math.pi / 3.6)
    return B.assemble(GPOS + R * lat + F * fwd, yaw, tuple(feet), drop=drop, lean=0.05 * a1 + 0.05 * a1 * hit,
                      breathe=br, head_pitch=-0.10 - 0.10 * a1 * hit, head_yaw=0.05 * sw * min(amp, 1),
                      hands=(hand(1), hand(-1)), poles=('hang', 'hang'), hood=hood, twist=-0.09 * sw * a1)


def kneel(t, hood=HOOD_DOWN, bow=0.0):
    yaw = 0.0
    R, F = B.basis(yaw)
    fL = GPOS + F * 0.36 + R * -0.13                         # front foot (left), flat
    aR = GPOS + F * -0.44 + R * 0.12 + UP * 0.06             # back ankle, heel up, toes tucked
    br = math.sin(t * 2 * math.pi / 4.2)
    toes = (None, lambda an: an + F * 0.07 - UP * 0.115)
    P = B.assemble(GPOS + F * -0.02, yaw, (fL, aR), drop=0.43, lean=0.10 + 0.10 * bow, breathe=br * 1.6,
                   head_pitch=-0.25 - 0.45 * bow, hood=hood, hands=((0.20, -0.36, 0.30), (0.20, -0.42, 0.16)),
                   poles=('front', 'hang'), leg_poles=(F + UP * 0.6, F * 0.35 - UP), toes=toes)
    return P


# ---------------- gestures (hands in the chest frame, x outward per side) ----------------
G = {
    'heart':   dict(h=((0.09, 0.06, 0.14), (-0.04, 0.03, 0.17)), poles=('cross', 'cross'), head=(-0.18, 0.0)),
    'embrace': dict(h=((-0.21, -0.02, 0.07), (-0.21, 0.03, 0.10)), poles=('cross', 'cross'), head=(-0.22, 0.12)),
    'kind':    dict(h=((-0.17, 0.02, 0.10), (-0.17, 0.05, 0.13)), poles=('cross', 'cross'), head=(-0.18, -0.30)),
    'breathe': dict(h=((0.40, -0.16, 0.16), (0.40, -0.16, 0.16)), poles=('wide', 'wide'), head=(0.08, 0.0)),
    'self':    dict(h=(B.HANG, (0.02, 0.05, 0.13)), poles=('hang', 'cross'), head=(0.02, 0.0)),
    'good':    dict(h=((0.30, -0.38, 0.24), (0.30, -0.38, 0.24)), poles=('front', 'front'), head=(-0.22, 0.0)),
    'wide':    dict(h=((0.55, 0.36, 0.08), (0.55, 0.36, 0.08)), poles=('wide', 'wide'), head=(0.14, 0.0)),
    'hoodup':  dict(h=((0.11, 0.37, -0.02), (0.11, 0.37, -0.02)), poles=('wide', 'wide'), head=(-0.10, 0.0)),
    'down':    dict(h=(B.HANG, B.HANG), poles=('hang', 'hang'), head=(-0.70, 0.0)),
    'hang':    dict(h=(B.HANG, B.HANG), poles=('hang', 'hang'), head=(-0.15, 0.0)),
}
TAG = {'All good.': 'good', 'Self first.': 'self', 'Calm, whole.': 'breathe', 'Kind to me.': 'kind'}


def tag_events():
    ev = []
    for ln in LINES:
        g = TAG.get(ln['text'].strip())
        if g:
            ev.append((ln['start'] - 0.14, ln['end'] + 0.22, g))
    return ev


TAG_EV = tag_events()
LINE_STARTS = [ln['start'] for ln in LINES]

# custom gestures: (start, end, name, attack, release)
CUSTOM = [
    # kneel: breathe, then hands to the heart and stay there through the chant
    (71.6, 73.6, 'breathe', 0.6, 0.5), (73.7, 82.6, 'heart', 0.5, 0.9),
    # embrace / heart / breathe before the stairs
    (99.75, 106.9, 'embrace', 0.8, 0.6), (107.3, 112.6, 'heart', 0.5, 0.7), (112.8, 116.4, 'breathe', 0.9, 0.7),
    # on top of the stairs: heart, look down, breathe, open
    (146.6, 150.0, 'heart', 0.7, 0.6), (150.2, 153.4, 'down', 0.8, 0.7), (153.6, 157.6, 'breathe', 0.9, 0.7),
    # finale: heart, hood back up, head bowed
    (215.6, 219.4, 'heart', 0.6, 0.6), (219.6, 221.9, 'hoodup', 0.5, 0.5), (222.1, 226.0, 'hang', 0.6, 0.1),
]


def env_w(t, a, b, att, rel):
    return sstep(a, a + att, t) * (1 - sstep(b - rel, b, t))


def overlay(P, t, tags=True, scale=1.0, custom=True):
    evs = []
    if tags:
        gate = tag_gate(t) * scale
        evs += [(a, b, g, 0.26, 0.30, gate) for a, b, g in TAG_EV if a - 0.3 < t < b + 0.3]
    if custom:
        evs += [e + (1.0,) for e in CUSTOM if e[0] - 0.1 < t < e[1] + 0.1]
    for a, b, g, att, rel, sc in evs:
        w = env_w(t, a, b, att, rel) * sc
        if w > 1e-3:
            d = G[g]
            P = B.rearm(P, d['h'], w, poles=d['poles'], head=d['head'], wh=w)
    return P


NO_TAGS = [(-10.0, 18.4), (68.9, 84.1), (127.45, 161.23), (176.4, 190.11), (207.3, 300.0)]


def tag_gate(t):
    g = 1.0
    for a, b in NO_TAGS:
        g = min(g, 1 - sstep(a - 0.15, a + 0.15, t) * (1 - sstep(b - 0.15, b + 0.15, t)))
    return g


def gesture_weight(t):
    return tag_gate(t) * max([env_w(t, a, b, 0.26, 0.30) for a, b, g in TAG_EV if a - 0.3 < t < b + 0.3] or [0.0])


# ---------------- hood over the song ----------------
def hood(t):
    if t < 16.4:
        return HOOD_UP
    if t < 160.0:
        lt = t - 16.4 + 8.96
        return 2.05 * clamp(rig.ease_back((lt - 8.96 - 0.62) / 0.55, 1.2))
    return HOOD_DOWN * (1 - sstep(220.1, 221.5, t))


# ---------------- the timeline ----------------
def amp_c(t):   # groove amplitude, eased down during the tag gestures
    return 1.0 - 0.6 * gesture_weight(t)


def turn_yaw(t):
    return 2 * math.pi * ease_io(clamp((t - 84.6) / (98.8 - 84.6)))


def breath_ritual(t):
    # inhale: arms rise out and up over a bar; exhale: down over a bar
    c = (t - 176.63) / (2 * BAR)
    ph = c - math.floor(c)
    w = math.sin(math.pi * ph) ** 2
    P = stand(t, sway=0.3, head_pitch=-0.25)
    d = G['wide'] if int(math.floor(c)) % 2 else G['breathe']
    return B.rearm(P, d['h'], w, poles=d['poles'], head=(0.15 + 0.4 * w, 0.0), wh=1.0)


SEG = [  # (start, blend-in seconds, provider(t), overlay tags?)
    (-5.0, 0.0, rig_at(WALK_MARKS), False),
    (9.91, 0.7, lambda t: stand(t, sway=1.0, hood=HOOD_UP, hands=G['embrace']['h'], poles=('cross', 'cross'), head_pitch=-0.32), False),
    (16.4, 0.5, rig_at(HOOD_MARKS), False),
    (18.59, 0.25, lambda t: stand(t, sway=0.2), True),
    (20.41, 0.4, rig_at(LOOK_MARKS), False),
    (22.57, 0.22, lambda t: groove(t, amp_c(t)), True),
    (68.79, 1.8, lambda t: kneel(t, bow=sstep(74.5, 76.5, t) * (1 - sstep(80.0, 82.0, t))), False),
    (82.4, 1.8, lambda t: groove(t, amp_c(t) * sstep(82.4, 84.19, t), yaw=turn_yaw(t)), True),
    (99.6, 0.7, lambda t: stand(t, sway=0.8, head_pitch=-0.15 + 0.55 * sstep(118.9, 120.2, t) * (1 - sstep(126.6, 127.5, t))), True),
    (127.52, 0.5, rig_climb, False),
    (T_WHITE, 0.0, lambda t: groove(t, 1.25 - 0.6 * gesture_weight(t)), True),
    (176.63, 0.8, breath_ritual, False),
    (190.11, 0.25, lambda t: groove(t, 1.35 - 0.7 * gesture_weight(t)), True),
    (207.45, 0.25, lambda t: groove(t, 1.2), False),
    (215.15, 0.5, lambda t: groove(t, 1.0 * (1 - sstep(215.4, 218.5, t)), hood=hood(t)), False),
]
SEG_T = [s[0] for s in SEG]


def base_pose(t):
    i = max(bisect.bisect_right(SEG_T, t) - 1, 0)
    st, bl, fn, tags = SEG[i]
    P = fn(t)
    if i > 0 and bl > 0 and t < st + bl:
        Pp = SEG[i - 1][2](t)
        P = B.blend(Pp, P, ease_io((t - st) / bl))
    return P, i


def pose(t, bass=0.0, kick=0.0):
    P, i = base_pose(t)
    P = dict(P)
    tags = SEG[i][3]
    # finale: arms wide over the groove while the camera cranes up the shaft
    if 207.45 <= t < 215.4:
        P = B.rearm(P, G['wide']['h'], ease_io(sstep(207.45, 208.4, t) * (1 - sstep(214.6, 215.4, t))) * 0.85,
                    poles=('wide', 'wide'), head=G['wide']['head'], wh=0.6 * sstep(207.45, 208.4, t))
    P = overlay(P, t)
    P['hood'] = hood(t)
    return P


# ---------------- stairs, rings, light ----------------
STAIR_APPEAR = [s for s in LINE_STARTS if s >= 109.7][:14]
STAIR_UP = [T_CLIMB2 + i * BEAT for i in range(14)]


def stair_glow(t):
    g = []
    gone = 1 - sstep(160.95, 161.3, t)
    for i in range(14):
        a = STAIR_APPEAR[i]
        appear = sstep(a - 0.3, a + 0.05, t)
        s1 = 1.6 * math.exp(-max(t - a, 0) * 4.0) * (t > a)
        u = STAIR_UP[i]
        s2 = 2.4 * math.exp(-max(t - u - 0.08, 0) * 6.0) * (t > u + 0.02)
        g.append((appear * 0.55 + s1 + s2) * gone)
    return g


HEAVY = [(22.57, 68.79), (84.19, 99.6), (130.41, 145.82), (161.23, 176.63), (190.11, 207.45)]


def _ring_events():
    ev = [[] for _ in range(14)]
    n = 0
    for a, b in HEAVY:
        for s in LINE_STARTS:
            if a - 0.05 <= s < b:
                ev[n % 14].append(s); n += 1
    for k in range(14):                      # the climb lights each ring as they pass it
        ev[k].append(STAIR_UP[k] + 0.05)
    for bt in BEATS[(BEATS >= 207.45) & (BEATS < 223.0)]:
        for k in range(14):
            ev[k].append(float(bt) + 0.035 * k)
    return [sorted(e) for e in ev]


RING_EV = _ring_events()


def ring_times(t):
    out = []
    for e in RING_EV:
        j = bisect.bisect_right(e, t) - 1
        out.append(e[j] if j >= 0 else 1.0e4)
    return out


PULSES = [22.57, 84.19, 130.41, 190.11, 207.45]


def flash(t):
    f = 0.0
    for p in PULSES:
        if t >= p - 0.02:
            f = max(f, 0.45 * math.exp(-(t - p) * 7.0))
    f = max(f, 0.6 * clamp((t - 136.75) / 0.3) ** 2 * math.exp(-max(t - 137.05, 0) * 2.5))
    f = max(f, 1.0 * clamp((t - 160.4) / (T_WHITE - 160.4)) ** 2 * (t < T_WHITE) +
            (t >= T_WHITE) * 1.0 * math.exp(-(t - T_WHITE) * 2.2))
    return f


def beam_base(t):
    b = 0.85 + 0.15 * sstep(7.0, 22.57, t)
    b += 0.25 * sstep(T_CLIMB2, T_CLIMB2 + 4.0, t) * (1 - sstep(161.0, 165.0, t) * 0.5)
    b += 0.15 * sstep(207.0, 209.0, t)
    b -= 0.15 * (sstep(68.8, 70.0, t) - sstep(82.4, 84.2, t))
    return b
