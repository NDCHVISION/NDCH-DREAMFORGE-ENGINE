"""Body builder for song-length choreography: one skeleton solver shared by every move.

assemble(...)  builds a full pose (same joint dict as rig.pose) from a lower-body description
               (where the feet are, where the pelvis sits, which way the body faces) and an
               upper-body description (hands in the chest frame, head pitch / yaw, chest open).
rearm(P, ...)  re-solves only the arms and the head of an existing pose (for gestures laid over
               rig replays, e.g. on top of the stair).
blend(Pa, Pb, w) mixes two poses joint by joint (used across move boundaries).
"""
import math
import numpy as np
import rig

v3, nrm, ik2, clamp, sstep = rig.v3, rig.nrm, rig.ik2, rig.clamp, rig.sstep
UP = rig.UP
L_THIGH, L_SHIN, L_UPPER, L_FORE, PELVIS_H = rig.L_THIGH, rig.L_SHIN, rig.L_UPPER, rig.L_FORE, rig.PELVIS_H

# hand targets are given in the chest frame (x right, y up along the spine, z forward), chest = pel + spine*0.40
HANG = (0.245, -0.495, 0.04)          # arm hanging at the side (x is mirrored per side)


def basis(yaw):
    return rig.basis(yaw)


def head_frame(F, R, spine, pitch, yaw):
    """Head forward/right/up from the body frame, a nod (pitch, + looks up) and a turn (yaw, + to the right)."""
    Fy = nrm(F * math.cos(yaw) + R * math.sin(yaw))
    Ry = nrm(np.cross(Fy, UP)) if abs(Fy[1]) < 0.99 else R
    Ry = -Ry if np.dot(Ry, R) < 0 else Ry
    hf = nrm(Fy * math.cos(pitch) + UP * math.sin(pitch))
    hr = Ry
    hu = np.cross(hr, hf)
    return hf, hr, hu


def arm_pole(kind, R, U, F, s):
    if kind == 'wide':
        return R * s * 1.0 - UP * 0.4 - F * 0.2
    if kind == 'cross':                          # hands crossing the chest: elbows out and down
        return R * s * 1.0 - UP * 0.6 + F * 0.2
    if kind == 'front':
        return R * s * 0.7 - UP * 0.8 - F * 0.1
    return -F * 1.0 + R * (s * 0.6) - UP * 0.2


def assemble(root, yaw, feet, drop=0.0, lean=0.0, chest_open=0.0, head_pitch=-0.1, head_yaw=0.0,
             hands=None, poles=('hang', 'hang'), hood=2.05, breathe=0.0, leg_poles=None, toes=None, twist=0.0):
    """root: ground point under the pelvis; feet: (L, R) ankle ground targets; hands: (relL, relR) in the chest frame,
    with x measured outward from the body's midline for each side (so the same tuple mirrors)."""
    R, F = basis(yaw)
    pel = root + UP * (PELVIS_H - drop) + UP * 0.006 * breathe
    spine_up = nrm(UP + F * lean - F * 0.18 * chest_open)
    Rs, Fs = basis(yaw + twist)                      # shoulders can turn against the hips
    chest = pel + spine_up * (0.40 + 0.006 * breathe)
    neck = pel + spine_up * 0.56
    hips = [pel + R * (-0.1) - UP * 0.04, pel + R * 0.1 - UP * 0.04]
    sh = [neck - spine_up * 0.095 + Rs * (-0.175), neck - spine_up * 0.095 + Rs * 0.175]
    knees, ankles = [], []
    for k, (hp, ft) in enumerate(zip(hips, feet)):
        target = ft + UP * 0.075
        pole = (leg_poles[k] if leg_poles is not None else F + UP * 0.1)
        kn, an = ik2(hp, target, L_THIGH, L_SHIN, pole)
        knees.append(kn); ankles.append(an)
    if toes is None:
        toes_ = [a + F * 0.15 - UP * 0.055 for a in ankles]
    else:
        toes_ = [toes[k](ankles[k]) if callable(toes[k]) else ankles[k] + F * 0.15 - UP * 0.055 for k in range(2)]
    P = dict(pel=pel, chest=chest, neck=neck, hipL=hips[0], hipR=hips[1], kneeL=knees[0], kneeR=knees[1],
             ankL=ankles[0], ankR=ankles[1], toeL=toes_[0], toeR=toes_[1], shL=sh[0], shR=sh[1],
             bodyR=R, bodyF=F, spine=spine_up, hood=hood, yaw=yaw)
    if hands is None:
        hands = (HANG, HANG)
    solve_arms(P, hands, poles, Rs, Fs)
    solve_head(P, head_pitch, head_yaw)
    return P


def chest_frame(P):
    U = P['spine']; R = P['bodyR']; F = nrm(np.cross(U, R))
    R = nrm(np.cross(F, U))
    return P['chest'], R, U, F


def solve_arms(P, hands, poles, R=None, F=None):
    chest, Rc, U, Fc = chest_frame(P)
    R = Rc if R is None else R; F = Fc if F is None else F
    for side, s in ((0, -1), (1, 1)):
        rel = hands[side]
        x, y, z = rel
        tgt = chest + R * (x * s) + U * y + F * z
        shp = P['shL'] if side == 0 else P['shR']
        pole = arm_pole(poles[side], R, U, F, s)
        el, hh = ik2(shp, tgt, L_UPPER, L_FORE, pole)
        P['el' + 'LR'[side]] = el; P['ha' + 'LR'[side]] = hh


def solve_head(P, pitch, yaw):
    hf, hr, hu = head_frame(P['bodyF'], P['bodyR'], P['spine'], pitch, yaw)
    P['headF'], P['headR'], P['headU'] = hf, hr, hu
    P['head'] = P['neck'] + P['spine'] * 0.04 + hu * 0.12


def rel_of(P, world, side):
    """Express a world hand position in the chest frame (x outward), so rig poses can blend with gestures."""
    chest, R, U, F = chest_frame(P)
    s = -1 if side == 0 else 1
    d = world - chest
    return (float(np.dot(d, R)) * s, float(np.dot(d, U)), float(np.dot(d, F)))


def head_angles(P):
    F, R = P['bodyF'], P['bodyR']
    hf = P['headF']
    pitch = math.asin(clamp(float(hf[1]), -1.0, 1.0))
    h = hf - UP * hf[1]
    yaw = math.atan2(float(np.dot(h, R)), float(np.dot(h, F))) if np.linalg.norm(h) > 1e-6 else 0.0
    return pitch, yaw


def rearm(P, hands, w, poles=('hang', 'hang'), head=None, wh=None):
    """Blend the pose's arms toward hands (chest frame) by weight w, and its head toward head=(pitch, yaw) by wh."""
    P = dict(P)
    if w > 1e-4:
        cur = (rel_of(P, P['haL'], 0), rel_of(P, P['haR'], 1))
        mix = tuple(tuple(c * (1 - w) + g * w for c, g in zip(cur[k], hands[k])) for k in range(2))
        solve_arms(P, mix, poles)
    if head is not None and (wh if wh is not None else w) > 1e-4:
        ww = wh if wh is not None else w
        p0, y0 = head_angles(P)
        solve_head(P, p0 * (1 - ww) + head[0] * ww, y0 * (1 - ww) + head[1] * ww)
    return P


VEC_KEYS = ('pel', 'chest', 'neck', 'head', 'hipL', 'hipR', 'kneeL', 'kneeR', 'ankL', 'ankR', 'toeL', 'toeR',
            'shL', 'shR', 'elL', 'elR', 'haL', 'haR')
DIR_KEYS = ('headR', 'headU', 'headF', 'bodyR', 'bodyF', 'spine')


def blend(Pa, Pb, w):
    if w <= 0: return Pa
    if w >= 1: return Pb
    P = {}
    for k in VEC_KEYS:
        P[k] = Pa[k] * (1 - w) + Pb[k] * w
    for k in DIR_KEYS:
        P[k] = nrm(Pa[k] * (1 - w) + Pb[k] * w)
    P['hood'] = Pa['hood'] * (1 - w) + Pb['hood'] * w
    da = (Pb['yaw'] - Pa['yaw'] + math.pi) % (2 * math.pi) - math.pi
    P['yaw'] = Pa['yaw'] + da * w
    return P
