"""The seeker: a procedural skeleton animated to the song, with feet that plant (no sliding).

Choreography over the FREQ 002 hook (local seconds):
  0.00 - 6.74   walks out of the tunnel into the light, one step per beat (108 BPM, 0.556 s)
  6.74 - 8.96   arrives, settles (follow-through), breathes, head bowed
  8.96 - 10.9   reaches up, pushes the hood back (face revealed), hands come down
 11.19 - 13.37  lifts the face to the light, then sinks into a crouch (anticipation)
 13.37 - 17.09  climbs a spiral stair of light, one stair per sung "up" (14), arms pumping
 17.09 -        last "up!": lands the top stair and throws both arms wide to the light
"""
import math, os
import numpy as np

# Face rule (issue #279): no lit face until the head is rebuilt. Default 'hooded' keeps the hood up for the
# whole act, so the face stays in the hood's shadow. DFE_FACE=open restores the hood-down reveal (look-dev only).
HOODED = os.environ.get('DFE_FACE', 'hooded') != 'open'

BEAT = 0.556
HOOKS_L = [0.06, 2.29, 4.51, 6.74, 8.96, 11.19]
UPS_L = [13.37 + i * 0.279 for i in range(7)] + [15.32 + i * 0.279 for i in range(7)]
T_ARRIVE = 6.74
T_CLIMB = UPS_L[0]
LAST_UP = UPS_L[-1]

# stair of light: one stair per "up", spiral around the shaft axis
STAIR_N = 14
STAIR_RISE = 0.42
STAIR_R = 0.85
STAIR_DA = 0.40          # radians per stair
STAIR_A0 = math.pi + STAIR_DA  # ground spot at angle pi: the climb starts heading -z

L_THIGH, L_SHIN = 0.46, 0.45
L_UPPER, L_FORE = 0.30, 0.28
PELVIS_H = 0.93


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def sstep(a, b, x):
    x = clamp((x - a) / (b - a))
    return x * x * (3 - 2 * x)


def ease_out(x, p=3):
    x = clamp(x)
    return 1 - (1 - x) ** p


def ease_in(x, p=2):
    x = clamp(x)
    return x ** p


def ease_back(x, s=1.4):
    x = clamp(x) - 1
    return 1 + x * x * ((s + 1) * x + s)


def ease_io(x):
    x = clamp(x)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def v3(*a):
    return np.array(a, dtype=np.float64)


def nrm(v):
    return v / (np.linalg.norm(v) + 1e-9)


UP = v3(0, 1, 0)


def basis(yaw):
    F = v3(-math.sin(yaw), 0, -math.cos(yaw))
    R = v3(math.cos(yaw), 0, -math.sin(yaw))
    return R, F


def ik2(A, C, l1, l2, pole):
    d = C - A
    dl = float(np.linalg.norm(d))
    dl = min(max(dl, 1e-4), l1 + l2 - 1e-3)
    dirv = d / (np.linalg.norm(d) + 1e-9)
    C = A + dirv * dl
    a = (l1 * l1 - l2 * l2 + dl * dl) / (2 * dl)
    h = math.sqrt(max(l1 * l1 - a * a, 0.0))
    pp = pole - dirv * float(np.dot(pole, dirv))
    pp = nrm(pp)
    return A + dirv * a + pp * h, C


def stair(i):
    a = STAIR_A0 + i * STAIR_DA
    c = v3(STAIR_R * math.cos(a), STAIR_RISE * (i + 1), STAIR_R * math.sin(a))
    # tangent (direction of climb) -> facing yaw
    yaw = math.pi - a          # face along the spiral (continuous, no wrap)
    return c, yaw, a


def stair_ground():
    # where the figure stands before the climb: a short step below stair 0, on the floor
    c0, yaw0, a0 = stair(0)
    a = STAIR_A0 - STAIR_DA
    return v3(STAIR_R * math.cos(a), 0.0, STAIR_R * math.sin(a)), math.pi - a


# ---------- walk ----------
V_WALK = 0.5 / BEAT          # one 0.5 m step per beat
T_DECEL = 1.1


def walk_dist(t):
    t0 = T_ARRIVE - T_DECEL
    if t < t0:
        return V_WALK * t
    tau = clamp((t - t0) / T_DECEL)
    return V_WALK * t0 + V_WALK * T_DECEL * (tau - tau * tau / 2)


WALK_TOTAL = walk_dist(T_ARRIVE)


def pose(t, bass=0.0, kick=0.0):
    """Returns world-space joints and extras for the shader."""
    P = {}
    gpos, gyaw = stair_ground()
    yaw = gyaw
    hood = 0.0
    head_pitch = 0.0       # + looks up
    head_yaw = 0.0
    breathe = math.sin(t * 2 * math.pi / 3.6)
    root = gpos.copy()
    arms = 'hang'
    swing = 0.0
    pelvis_drop = 0.0
    chest_open = 0.0
    feetL = feetR = None

    if t < T_ARRIVE + 0.6:
        # ---------- walking in from the tunnel along -z to the stand spot ----------
        D = walk_dist(min(t, T_ARRIVE)) + 0.06
        start = gpos + v3(0, 0, WALK_TOTAL + 0.06)
        fwd = v3(0, 0, -1)
        R, F = basis(0.0)
        s = 0.5
        phi = D / s + 0.11
        k = math.floor(phi); fr = phi - k
        def foot_at(dd, side):
            return start + fwd * dd + R * (0.11 * side)
        planted_side = 1 if k % 2 == 0 else -1          # foot planted at step k
        sw = sstep(0.0, 1.0, fr)
        lift = 0.13 * math.sin(math.pi * clamp(fr)) * (1 - sstep(T_ARRIVE - 0.4, T_ARRIVE, t))
        pl = foot_at(k * s, planted_side)
        swf = foot_at((k - 1) * s + 2 * s * sw, -planted_side) + UP * lift
        # settle into a square stance after arriving
        settle = sstep(T_ARRIVE - 0.35, T_ARRIVE + 0.45, t)
        stanceL, stanceR = gpos + R * (-0.12), gpos + R * 0.12
        if planted_side == -1:
            fL, fR = pl, swf
        else:
            fL, fR = swf, pl
        fL = fL * (1 - settle) + stanceL * settle
        fR = fR * (1 - settle) + stanceR * settle
        feetL, feetR = fL, fR
        pd = (phi - 0.5) * s
        moving = 1 - sstep(T_ARRIVE - 0.6, T_ARRIVE, t)
        bob = (0.022 * -math.cos(2 * math.pi * fr) - 0.01) * moving
        sway = 0.028 * math.sin(math.pi * fr) * planted_side * moving
        root = start + fwd * pd
        root = root * (1 - settle) + gpos * settle
        root = root + R * sway + UP * bob
        swing = math.sin(math.pi * phi) * 0.9 * moving
        head_pitch = -0.08 - 0.10 * sstep(T_ARRIVE - 0.5, T_ARRIVE + 0.5, t)
        arms = 'walk'
        # follow-through: a small dip when the weight arrives
        pelvis_drop += 0.03 * math.sin(math.pi * clamp((t - T_ARRIVE + 0.1) / 0.6)) * (t > T_ARRIVE - 0.1)

    if t >= T_ARRIVE + 0.6 or feetL is None:
        R, F = basis(gyaw)
        feetL, feetR = gpos + R * (-0.12), gpos + R * 0.12
        root = gpos.copy()
        head_pitch = -0.18

    # ---------- the hood (8.96 - 10.9) ----------
    hood_t0 = HOOKS_L[4]
    reach = sstep(hood_t0, hood_t0 + 0.55, t)          # hands rise to the hood (anticipation)
    push = ease_out((t - hood_t0 - 0.55) / 0.42)         # push it back
    fall = ease_back((t - hood_t0 - 0.62) / 0.55, 1.2)   # hood falls, settles with overshoot
    down = sstep(hood_t0 + 1.15, hood_t0 + 1.9, t)       # hands come down
    if HOODED:
        hood = 0.0                                       # hood stays up: no reveal, face kept in shadow
    else:
        hood = 2.05 * clamp(fall)
        if t > hood_t0 and t < hood_t0 + 1.9:
            arms = 'hood'
        head_pitch += 0.12 * push * (1 - sstep(hood_t0 + 1.2, hood_t0 + 2.0, t))

    # ---------- look up + crouch (11.19 - 13.37) ----------
    lu = sstep(HOOKS_L[5] + 0.1, HOOKS_L[5] + 1.3, t)
    head_pitch += 0.38 * lu
    crouch = ease_in((t - 12.75) / 0.6, 2) * (t < T_CLIMB + 0.05)
    pelvis_drop += 0.14 * crouch
    if t > 12.75 and t < T_CLIMB:
        arms = 'load'
    head_pitch -= 0.25 * crouch

    # ---------- the climb ----------
    stair_t = [u for u in UPS_L]
    if t >= T_CLIMB - 0.02:
        i = max(j for j in range(STAIR_N) if stair_t[j] <= t + 0.02)
        u = clamp((t - stair_t[i]) / 0.26)
        cur, ycur, acur = stair(i)
        if i == 0:
            prev, yprev = gpos, gyaw
        else:
            prev, yprev, _ = stair(i - 1)
        if i >= 2:
            prev2, _, _ = stair(i - 2)
        else:
            prev2 = gpos
        lead = -1 if i % 2 == 0 else 1          # left foot leads on even stairs
        R, F = basis(ycur)
        # lead foot: swings from stair i-2 (or ground) up onto stair i on a high arc
        a_s = ease_out(u / 0.75, 2)
        lift = 0.28 * math.sin(math.pi * clamp(u / 0.75))
        footLead = prev2 * (1 - a_s) + cur * a_s + UP * lift
        footTrail = prev
        Rp, _ = basis(yprev)
        footLead = footLead + R * (0.09 * lead)
        footTrail = footTrail + Rp * (-0.09 * lead)
        if lead == -1:
            feetL, feetR = footLead, footTrail
        else:
            feetL, feetR = footTrail, footLead
        # pelvis drives up onto the new stair: anticipation already in the crouch, slight overshoot
        rise = ease_back(u, 1.15)
        mid0 = (prev + prev2) * 0.5
        mid1 = (cur + prev) * 0.5
        root = mid0 * (1 - rise) + mid1 * rise
        yaw = yprev + (ycur - yprev) * ease_io(u)
        pelvis_drop = 0.10 * (1 - rise) + 0.05
        if i == 0:
            pelvis_drop += 0.14 * (1 - ease_out(u / 0.5))
        head_pitch = 0.42 + 0.12 * kick
        arms = 'pump'
        swing = math.cos(math.pi * (i + ease_io(u))) * 1.0
        if i == STAIR_N - 1:
            fin = ease_out((t - stair_t[i] - 0.05) / 0.45)
            arms = 'final'; chest_open = fin
            head_pitch = 0.42 + 0.35 * fin
            pelvis_drop -= 0.04 * fin

    R, F = basis(yaw)
    pel = root + UP * (PELVIS_H - pelvis_drop)
    pel = pel + UP * 0.006 * breathe
    lean = 0.05 if arms == 'pump' else 0.0
    spine_up = nrm(UP * (1.0) + F * lean - F * 0.18 * chest_open)
    chest = pel + spine_up * (0.40 + 0.006 * breathe)
    neck = pel + spine_up * 0.56
    hips = [pel + R * (-0.1) - UP * 0.04, pel + R * 0.1 - UP * 0.04]
    sh = [neck - spine_up * 0.095 + R * (-0.175), neck - spine_up * 0.095 + R * 0.175]

    # legs
    knees, ankles = [], []
    for hp, ft in zip(hips, [feetL, feetR]):
        target = ft + UP * 0.075
        kn, an = ik2(hp, target, L_THIGH, L_SHIN, F + UP * 0.1)
        knees.append(kn); ankles.append(an)
    toes = [a + F * 0.15 - UP * 0.055 for a in ankles]

    # arms
    hands = []
    for side, s in ((0, -1), (1, 1)):
        shp = sh[side]
        if arms == 'walk':
            sw = swing * (1 if side == 0 else -1)
            h = shp - UP * 0.56 + F * 0.22 * sw + R * (s * 0.07) + F * 0.04
        elif arms == 'hood':
            # reach to the hood, push it back over the head, then down
            hg = neck + spine_up * 0.18 + R * (s * 0.10) + F * 0.02
            hb = neck + spine_up * 0.12 + R * (s * 0.13) - F * 0.16
            hang = shp - UP * 0.56 + R * (s * 0.07) + F * 0.04
            # arcs, not straight lines: up past the front of the chest, then back over the crown
            via = shp + F * 0.30 + R * (s * 0.10) - UP * 0.02
            def bez(a, m, b, u):
                return a * (1 - u) ** 2 + m * 2 * u * (1 - u) + b * u * u
            h = bez(hang, via, hg, reach)
            over = neck + spine_up * 0.30 + R * (s * 0.12) - F * 0.02
            h = bez(h, over, hb, push) if push > 0 else h
            if down > 0:
                via2 = shp + R * (s * 0.30) - UP * 0.10 - F * 0.05
                h = bez(h, via2, hang, down)
        elif arms == 'load':
            c = ease_in((t - 12.75) / 0.6)
            hang = shp - UP * 0.56 + R * (s * 0.07) + F * 0.04
            back = shp - UP * 0.45 - F * 0.32 + R * (s * 0.12)
            h = hang * (1 - c) + back * c
        elif arms == 'pump':
            sw = swing * (1 if side == 0 else -1)
            h = shp - UP * 0.34 + F * (0.16 + 0.26 * sw) + R * (s * 0.10) + UP * 0.08 * max(sw, 0)
        elif arms == 'final':
            fin = chest_open
            sw = swing * (1 if side == 0 else -1)
            pumpp = shp - UP * 0.34 + F * (0.16 + 0.26 * sw) + R * (s * 0.10)
            wide = shp + UP * 0.38 + R * (s * 0.42) + F * 0.05
            h = pumpp * (1 - fin) + wide * fin
        else:
            h = shp - UP * 0.56 + R * (s * 0.07) + F * 0.04 + UP * 0.004 * breathe
        pole = -F * 1.0 + R * (s * 0.6) - UP * 0.2
        if arms in ('hood', 'final'):
            pole = R * s * 1.0 - UP * 0.4 - F * 0.2
        el, hh = ik2(shp, h, L_UPPER, L_FORE, pole)
        hands.append(hh)
        P['el' + 'LR'[side]] = el
    # head orientation
    hp_ = head_pitch
    hf = nrm(F * math.cos(hp_) + UP * math.sin(hp_))
    hr = R
    hu = np.cross(hr, hf)
    head = neck + spine_up * 0.04 + hu * 0.12
    P.update(dict(pel=pel, chest=chest, neck=neck, head=head, headR=hr, headU=hu, headF=hf,
                  hipL=hips[0], hipR=hips[1], kneeL=knees[0], kneeR=knees[1], ankL=ankles[0], ankR=ankles[1],
                  toeL=toes[0], toeR=toes[1], shL=sh[0], shR=sh[1], haL=hands[0], haR=hands[1],
                  bodyR=R, bodyF=F, spine=spine_up, hood=hood, yaw=yaw))
    return P


def stair_glow(t):
    """Per-stair emission: materialises just before its "up", strikes on the foot landing, then holds."""
    g = []
    for i in range(STAIR_N):
        u = UPS_L[i]
        appear = sstep(u - 0.35, u - 0.05, t)
        strike = 2.4 * math.exp(-max(t - u - 0.08, 0) * 6.0) * (t > u + 0.08 - 0.06)
        g.append(appear * 0.55 + strike * (t > u))
    return g


class Smoother:
    """Velocity-lagged follower for coat hem follow-through."""
    pass
