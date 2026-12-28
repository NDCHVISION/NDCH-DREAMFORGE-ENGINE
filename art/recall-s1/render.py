"""THE RECALL S1: 9:16 motion reel from the ten approved slides. Code only: no image or video generation in this
file (the plates were extended by the free outpaint lane; any Wan figure clips are optional layers, see FIG).

Each 9:16 plate (1242x2208: the slide pixel-exact in the middle, the outpainted world around it) is lifted into 2.5D
with its Depth Anything V2 map and given its own camera and motion; the lines are set in the art, so the bands
holding them (and the NDCH wordmark) are kept rigid and always fully inside the frame. Cuts land on the beat
(timeline.json), and every join is made for its moment:

  1>2 THRESHOLD>CLIMB    the camera whips up the thread: he went up anyway
  2>3 CLIMB>PRICE        up the thread again, into the scale's chain
  3>4 PRICE>CALABASH     the price is paid in gold: a flash off the scale
  4>5 CALABASH>WRONG     the weight drops: a fall down the frame
  5>6 WRONG>PLUMB        a held breath: the frame dips to black and comes back dead still
  6>7 PLUMB>STORM        the stillness shatters into the storm's shards
  7>8 STORM>WEB          the storm's spin winds down into the web
  8>9 WEB>DAWN           match cut: the spider at the web's hub becomes the spider at the temple's hub
  9>10 DAWN>TURN         the push through the doorway carries into the light
  10>end                 dawn floods the frame, the emblem and the title land on the chord, and the end
                         dissolves back into the opening frame for the loop

usage: python3 render.py out.mp4 [from_s to_s]   (a range renders a preview of just that part)
       python3 render.py --stills t1 t2 ...      (contact sheet stills.jpg)
"""
import json, math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rigs
pass  # v2.x: recall_type.py sits next to this file
import recall_type as RT
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
PW, PH, SL, ST = 1242, 2208, 81, 429          # plate size; the slide's place in it
FY0 = 144                                     # plate row of the frame's top when the camera is centred
ASSETS = '/home/claude/ndch-dreamforge-engine/assets'
tl = json.load(open('timeline.json'))
S, D, TOTAL, ENDC = tl['starts'], tl['durs'], tl['total'], tl['end_card']
NS = 10
RT.setup(json.load(open('art/lines.json')), tl, 1, 7, {0: ('KWAKU ANANSI', 'the spider who owned every story')})
GRID_T0 = 0.19   # the music's first beat in reel time
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)

# rigid bands (slide rows as fractions): the header and the line + wordmark
BANDS = [(0.0, 0.065), (0.635, 0.83)]
# the thread each slide hangs on (slide px polyline, drawn bottom to top so the light travels upward)
THREAD = {0: [(661, 560), (675, 0)], 1: [(553, 900), (553, 0)], 3: [(640, 900), (640, 0)],
          5: [(540, 300), (540, 0)], 6: [(538, 300), (538, 0)], 8: [(535, 380), (535, 0)],
          9: [(532, 410), (532, 0)]}
SPIDER = [(405, 783), (513, 472), (540, 640), (486, 580), (405, 580), (540, 513), (535, 513), (532, 472), (535, 459), (532, 580)]
# camera per slide: (y0 start, y0 end) frame-top offset into the plate's vertical room (0..288),
# (z start, z end) push (window = frame / z; z <= 1.035 keeps the line and wordmark whole), parallax amp px
CAM = [((280, 40), (1.0, 1.03), 12),      # THRESHOLD: from the floor up the thread
       ((200, 110), (1.01, 1.025), 10),   # CLIMB: the camera follows him up, a little behind
       ((150, 110), (1.0, 1.03), 9),      # PRICE: a slow push on the scale
       ((40, 200), (1.025, 1.01), 9),     # CALABASH: the weight pulls the frame down
       ((160, 175), (1.035, 1.0), 10),    # WRONG TURN: a slow pull back from the fork
       ((144, 144), (1.0, 1.006), 0),     # PLUMB: dead still
       ((144, 144), (1.02, 1.02), 7),     # STORM: shaken, then held
       ((144, 150), (1.035, 1.0), 8),     # WEB: pull back as the web is laid
       ((240, 270), (1.0, 1.035), 10),    # DAWN: push toward the door
       ((150, 160), (1.0, 1.025), 8)]     # TURN: push in, into the light
GOLD_LO = np.array([8, 70, 90]); GOLD_HI = np.array([32, 255, 255])


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def smooth_noise(seed, t, f=1.0):
    r = np.random.default_rng(seed); ph = r.uniform(0, 6.28, 3); fr = f * np.array([1.0, 1.7, 2.9])
    return float(sum(np.sin(2 * np.pi * fr[k] * t + ph[k]) / (k + 1) for k in range(3)) / 1.83)


def band_mask(shape):
    m = np.zeros(shape, np.float32)
    for a, b in BANDS:
        m[ST + int(a * 1350) - 10: ST + int(b * 1350) + 10, :] = 1
    return m


def polyline_fields(pts):
    """distance to the thread and position along it (0 bottom .. 1 top), in plate px"""
    P = [(x + SL, y + ST) for x, y in pts]
    yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32)
    best = np.full((PH, PW), 1e9, np.float32); u = np.zeros((PH, PW), np.float32)
    seglen = [math.dist(P[k], P[k + 1]) for k in range(len(P) - 1)]; L = sum(seglen); acc = 0
    for k in range(len(P) - 1):
        (x0, y0), (x1, y1) = P[k], P[k + 1]; dx, dy = x1 - x0, y1 - y0; l2 = dx * dx + dy * dy
        s = np.clip(((xx - x0) * dx + (yy - y0) * dy) / l2, 0, 1)
        d = np.hypot(xx - (x0 + s * dx), yy - (y0 + s * dy))
        upd = d < best; best[upd] = d[upd]; u[upd] = ((acc + s * seglen[k]) / L)[upd]; acc += seglen[k]
    # extend past the slide top: the outpaint continues the thread upward
    return best, u


def load():
    P = []
    B = band_mask((PH, PW))
    for i in range(NS):
        E = cv2.imread(f'plates/plate{i + 1:02d}.png').astype(np.float32)
        if i == 8:      # DAWN: the outpaint's open sky above the temple reads too bright at the frame's top: sink it
            g = np.clip((np.arange(PH) - 230) / 260, 0, 1)[:, None, None] ** 1.5; E = E * (0.12 + 0.88 * g)
        if i == 7:      # WEB: the outpaint's web arcs under the slide pull the eye down: quieter
            g = np.clip((1820 - np.arange(PH)) / 160, 0, 1)[:, None, None]; E = E * (0.45 + 0.55 * g)
        Dm = np.load(f'plates/pdepth{i + 1:02d}.npy')
        Dm = cv2.GaussianBlur(Dm, (0, 0), 3)
        Bs = cv2.GaussianBlur(B, (0, 0), 14)
        Dm = Dm * (1 - Bs) + 0.5 * Bs                        # the lettering stays rigid
        hsv = cv2.cvtColor(E.astype(np.uint8), cv2.COLOR_BGR2HSV)
        gold = cv2.inRange(hsv, GOLD_LO, GOLD_HI).astype(np.float32) / 255
        gold = cv2.GaussianBlur(gold, (0, 0), 1.2) * (1 - Bs)
        d = dict(E=E, D=Dm.astype(np.float32), gold=gold)
        if i in THREAD:
            dist, u = polyline_fields(THREAD[i])
            d['thr'] = np.clip(1 - dist / 9, 0, 1) * np.clip(gold * 2.5, 0, 1); d['thr_u'] = u
        P.append(d)
    # WEB: the web laid strand by strand: a copy with the web taken out, and each pixel's angle around the hub
    E = P[7]['E']; hsv = cv2.cvtColor(E.astype(np.uint8), cv2.COLOR_BGR2HSV)
    web = cv2.inRange(hsv, np.array([8, 40, 45]), np.array([34, 255, 255]))
    cx, cy = SPIDER[7][0] + SL, SPIDER[7][1] + ST
    yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32)
    r = np.hypot(xx - cx, yy - cy)
    keep = (r < 95).astype(np.uint8) * 255                   # the spider himself stays
    bandm = (cv2.GaussianBlur(B, (0, 0), 6) > 0.02).astype(np.uint8) * 255
    hole = cv2.dilate(cv2.bitwise_and(web, cv2.bitwise_not(cv2.bitwise_or(keep, bandm))), np.ones((5, 5), np.uint8))
    P[7]['noweb'] = cv2.inpaint(E.astype(np.uint8), hole, 4, cv2.INPAINT_TELEA).astype(np.float32)
    P[7]['ang'] = (np.arctan2(xx - cx, -(yy - cy)) % (2 * np.pi)) / (2 * np.pi)   # 0 straight up, clockwise
    P[7]['r'] = r
    # v6 rigs: the scale rocks, he climbs (CLIMB, CALABASH), the knotted thread trembles
    rigs.build_reach(P[0])
    rigs.build_price(P[2])
    rigs.build_climb(P[1], 'climb', (200, 90, 830, 840), 573, rise=135, every=1)
    rigs.build_climb(P[3], 'climb', (210, 200, 850, 840), 637, rise=110, every=2)
    rigs.build_wrong(P[4])
    return P


# ------------------------------------------------------------------ camera
def view(P, i, tau, extra=(0.0, 0.0, 1.0), par=None):
    """render slide i at local time fraction tau. extra = (dx, dy, dz) for transitions (frame px, zoom mult)"""
    (y0a, y0b), (za, zb), amp = CAM[i]
    e = ease(tau) if i else (tau * (2 - tau) if tau < 1 else 1.0)   # the opening is already moving on frame one
    z = (za + (zb - za) * e) * extra[2]
    y0 = y0a + (y0b - y0a) * e
    cx = PW / 2 + extra[0]
    cy = y0 + H / 2 + extra[1]
    t_ = S[i] + tau * D[i]
    k = sum(1 for c in SUBCUTS if S[i] - 1e-6 < c <= t_)           # v2 template: a new framing every few beats
    if k:                                                           # v2.2: each re-frame is a fast eased push (0.28 s), not a jump
        last = max(c for c in SUBCUTS if S[i] - 1e-6 < c <= t_)
        g = ease((t_ - last) / 0.28)
        za_, pa_ = (1.0 + 0.13 * (k - 1), min(0.9, 0.3 * (k - 1)))   # v2.3: a step-in on each re-frame, never back out
        zb_, pb_ = (1.0 + 0.13 * k, min(0.9, 0.3 * k))
        za_, zb_ = min(za_, 1.42), min(zb_, 1.42)
        zt = za_ + (zb_ - za_) * g; pull = pa_ + (pb_ - pa_) * g
        fx, fy = SPIDER[i][0] + SL, SPIDER[i][1] + ST
        z *= zt; cx += (fx - cx) * pull; cy += (fy - cy) * pull
        if i in (1, 3):                                             # each re-frame of the climb lands with a jolt up
            last = max(c for c in SUBCUTS if S[i] - 1e-6 < c <= t_)
            cy -= 24 * math.exp(-(t_ - last) / 0.12)
    if i != 5: z *= 1 + 0.014 * beat_pulse(t_)
    cx = min(max(cx, W / (2 * z)), PW - W / (2 * z)); cy = min(max(cy, H / (2 * z)), PH - H / (2 * z))
    if i == 6:                                             # STORM: shaken, then he holds and the frame steadies
        sh = 9 * max(0.0, 1 - max(0.0, tau - 0.45) / 0.3)
        t = tau * D[6]
        cx += sh * smooth_noise(1, t, 2.3); cy += sh * smooth_noise(2, t, 2.1)
    sx = XX / z + (cx - W / (2 * z)); sy = YY / z + (cy - H / (2 * z))
    d = P[i]
    if amp:
        Dv = cv2.remap(d['D'], sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        ph = (e - 0.5) * 2 if par is None else par
        sx = sx + amp * (Dv - 0.5) * ph * 1.0
        sy = sy + amp * 0.7 * (Dv - 0.5) * ph
    src = d['E']
    if i == 7: src = web_layer(d, tau)
    lay = effects(d, i, tau, src)
    return cv2.remap(lay, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


SUBCUTS = tl.get('subcuts', [])
SHOTS = [(1.40, 0.95), (1.12, 0.25)]


def beat_pulse(t, decay=0.16):
    ph = ((t - GRID_T0) % tl['beat'])
    return math.exp(-ph / decay)


# ------------------------------------------------------------------ per-slide life
def web_layer(d, tau):
    """THE WEB: 'One thread. Then the next. Then the whole sky.' Spokes are laid one at a time, clockwise from
    straight up, over the line; then the whole web brightens."""
    t = tau * D[7]
    a0 = tl['vo_at'][7] + tl['speech'][7][0] - S[7]; a1 = tl['vo_at'][7] + tl['speech'][7][1] - S[7]
    f = np.clip((t - a0 + 0.15) / (a1 - a0), 0, 1.0)
    n = 12
    k = d['ang'] * n
    sector = np.floor(k)
    reveal = np.clip((f * n - sector) / 0.6, 0, 1)                         # each sector takes ~0.6 of its slot
    reveal = np.where(d['r'] < 120, 1.0, reveal).astype(np.float32)        # the hub is there from the start
    out = d['noweb'] + (d['E'] - d['noweb']) * reveal[..., None]
    edge = np.clip(1 - abs(f * n - k - 0.0) * 1.5, 0, 1) * (f < 1) * np.clip(d['r'] / 300, 0, 1)
    glint = (d['E'] - d['noweb']).clip(0, 255).mean(2) / 255 * edge * reveal
    out = out + glint[..., None] * np.array([120, 200, 255], np.float32) * 1.4
    if f >= 1:                                                             # the whole sky: the web breathes once
        b = math.sin(min(1.0, (t - a1 + 0.15) / 1.2) * math.pi) * 0.35
        out = out + (d['E'] - d['noweb']).clip(0, 255) * b
    return out


# ------------------------------------------------------------------ v3: Anansi moves (Wan 2.2 clips, free lane)
# Each clip was made from a crop of the approved slide above its line (ai/crops.json). It is colour-matched to the
# slide and blended in only where it differs from its own first frame (both where he was and where he is now),
# feathered to the crop's edges, so the approved pixels stay everywhere he is not moving.
import os
FIGC = {1: '02_the_climb', 3: '04_the_calabash', 6: '07_the_storm', 9: '10_the_turn'}   # v3 takes: CLIMB take1, STORM take1. CALABASH (the calabash melted into his
# body from ~2 s) and TURN (turned into an off-model face) were rejected on the leg-and-form check.
FIG_OFF = {}                       # seconds into the clip at the slide's cut
# v5: CALABASH take 2 and TURN take 1 (gentler retries) hold their form only for their first ~3.3 s and ~2.8 s
# (later frames grow extra feelers / turn him off-model), so they play slowed to fit the slide inside that span
FIG_SPEED = {1: 0.75, 3: 0.75, 9: 0.55}   # v8: CLIMB too (its later frames grow a second strand)
_clipc = {}


def clip_frames(i):
    if i in _clipc: return _clipc[i]
    name = FIGC[i]; f = f'ai/{name}.mp4'
    if not os.path.exists(f): _clipc[i] = None; return None
    x0, y0, x1, y1 = json.load(open('ai/crops.json'))[name]
    ref = cv2.imread(f'ai/{name}_crop.png').astype(np.float32)
    cap = cv2.VideoCapture(f); fps = cap.get(cv2.CAP_PROP_FPS) or 16; fr = []
    while True:
        ok, im = cap.read()
        if not ok: break
        fr.append(cv2.resize(im, (x1 - x0, y1 - y0), interpolation=cv2.INTER_CUBIC).astype(np.float32))
    f0 = fr[0]
    a = ref.reshape(-1, 3).std(0) / (f0.reshape(-1, 3).std(0) + 1e-3); b = ref.reshape(-1, 3).mean(0) - f0.reshape(-1, 3).mean(0) * a
    fr = [np.clip(x * a + b, 0, 255) for x in fr]
    h, w = fr[0].shape[:2]
    r = np.minimum.reduce([np.arange(w)[None].repeat(h, 0), np.arange(w)[::-1][None].repeat(h, 0),
                           np.arange(h)[:, None].repeat(w, 1), np.arange(h)[::-1][:, None].repeat(w, 1)]).astype(np.float32)
    edge = np.clip(r / 40, 0, 1)
    _clipc[i] = dict(fr=fr, fps=fps, box=(x0 + SL, y0 + ST, x1 + SL, y1 + ST), edge=edge, ref=ref)
    return _clipc[i]


def figure(out, i, t):
    c = clip_frames(i)
    if c is None: return out
    k = min(len(c['fr']) - 1, int((t + FIG_OFF.get(i, 0)) * FIG_SPEED.get(i, 1.0) * c['fps']))
    F = c['fr'][k]; F0 = c['fr'][0]
    dmap = np.abs(F - F0).mean(2)
    m = cv2.GaussianBlur(cv2.dilate((dmap > 10).astype(np.uint8), np.ones((15, 15), np.uint8)).astype(np.float32), (0, 0), 6)
    m = np.clip(m, 0, 1) * c['edge']
    m[:110] *= np.clip((np.arange(110)[:, None] - 70) / 40, 0, 1) if c['box'][1] - ST < 60 else 1   # never the header (Wan rewrites letters)
    x0, y0, x1, y1 = c['box']
    out = out.copy() if out is not None else out
    out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - m[..., None]) + F * m[..., None]
    return out


def effects(d, i, tau, src):
    t = tau * D[i]
    out = src.copy() if src is d['E'] else src
    a_, b_ = tl['speech'][i]; line_mid = (tl['vo_at'][i] or 0) + a_ + 0.42 * (b_ - a_) - S[i]   # about the line's key word
    tugk = None
    if i == 0:
        out, tugk, tugph = rigs.apply_reach(d, t, tl['beat'])
    if i == 2:
        out = rigs.apply_price(d, t, line_mid)
    elif i in (1, 3):
        c = clip_frames(i)
        fr = None
        if c is not None:
            k = min(len(c['fr']) - 1, int(t * FIG_SPEED.get(i, 1.0) * c['fps'])); fr = c['fr'][k]
        out = rigs.apply_climb(d, 'climb', t, tl['beat'], D[i], fr)
    elif i == 4:
        out = rigs.apply_wrong(d, t, line_mid)
    elif i in FIGC:
        out = figure(out, i, t)
    # light running up the thread
    if 'thr' in d:
        speed = 0.75 if i in (0, 1, 3) else 0.45
        ph = (t * speed) % 1.0 if i != 5 else 0.5 + 0.5 * math.sin(t * 1.1)
        if i == 5:                                     # PLUMB: no travel, the thread simply holds its light
            pulse = 0.35 + 0.15 * math.sin(t * 2.2)
            out = out + (d['thr'] * pulse)[..., None] * np.array([90, 170, 230], np.float32)
        else:
            if i == 0 and tugk is not None and tugk >= 0:
                ph = min(1.2, tugph * tl['beat'] * 1.6)                 # each tug sends the light up the thread
            band = np.exp(-((d['thr_u'] - ph) / 0.06) ** 2)
            out = out + (d['thr'] * band * 1.3)[..., None] * np.array([110, 190, 255], np.float32)
    # the gold breathes with the counting figure (one swell per two beats), very lightly
    swell = 0.5 + 0.5 * math.cos(2 * math.pi * (S[i] + t) / (2 * tl['beat']))
    if i not in (1, 2, 3, 4):                         # rigged slides: their gold has moved
        out = out + (d['gold'] * 0.10 * swell)[..., None] * out
    # v7: the line lights up as the narrator reads it: a warm sweep runs across the words in step with the voice
    if False:
        a_, b_ = tl['speech'][i]; v0 = tl['vo_at'][i] + a_ - S[i]; v1 = tl['vo_at'][i] + b_ - S[i]
        if v0 - 0.2 < t < v1 + 0.6:
            tm = d.get('textmask')
            if tm is None:
                hsv = cv2.cvtColor(np.clip(d['E'], 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)
                tm = np.zeros(hsv.shape[:2], np.float32)
                y0b, y1b = ST + int(0.635 * 1350), ST + int(0.83 * 1350)
                sub = hsv[y0b:y1b, SL:SL + 760]
                tm[y0b:y1b, SL:SL + 760] = ((sub[..., 2] > 150) & (sub[..., 1] < 70)).astype(np.float32)
                tm = cv2.GaussianBlur(tm, (0, 0), 1.2); d['textmask'] = tm
                xs = np.where(tm.max(0) > 0.3)[0]; d['textx'] = (xs.min(), xs.max()) if len(xs) else (SL, SL + 700)
            xa, xb = d['textx']; prog = (t - v0) / max(0.3, v1 - v0)
            cx = xa + (xb - xa) * prog
            xx = np.arange(tm.shape[1], dtype=np.float32)
            sweep = np.exp(-((xx - cx) / 70.0) ** 2) * 0.55 + np.clip((cx - xx) / 400.0, 0, 1) * 0.0
            fade = min(1.0, (v1 + 0.6 - t) / 0.6)
            out = out + (tm * sweep[None, :] * fade)[..., None] * np.array([60, 120, 160], np.float32)
    # v7: light travels through the webs on the beat, in rings from the hub
    if (i == 7 and t > (tl['vo_at'][7] + tl['speech'][7][1] - S[7])) or i == 8:
        hub = (SPIDER[i][0] + SL, SPIDER[i][1] + ST)
        rr = d.get('hubr')
        if rr is None:
            yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32); rr = np.hypot(xx - hub[0], yy - hub[1]); d['hubr'] = rr
            hsv = cv2.cvtColor(np.clip(d['E'], 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)
            web = cv2.inRange(hsv, np.array([8, 40, 60]), np.array([34, 255, 255])).astype(np.float32) / 255
            d['webm'] = web * (rr > 70) * (1 - band_cache())
        per = 2 * tl['beat']; phase = ((S[i] + t - GRID_T0) % per) / per
        ring = sum(np.exp(-((rr - (phase + k) * 520.0) / 26.0) ** 2) for k in range(0, 2))
        out = out + (d['webm'] * ring * 0.9)[..., None] * np.array([80, 170, 255], np.float32)
    if i == 8:                                         # DAWN: the light grows through the door
        out = dawn(out, d, t / D[8], (589 + SL, 702 + ST), 0.15, 0.55)
    if i == 9:
        out = dawn(out, d, t / D[9], (532 + SL, 600 + ST), 0.35, 0.8)
    return out


_rays = {}


def dawn(out, d, f, c, a, b):
    key = c
    if key not in _rays:
        yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32)
        ang = np.arctan2(yy - c[1], xx - c[0]); r = np.hypot(xx - c[0], yy - c[1])
        rays = 0.6 + 0.4 * (np.sin(ang * 23) * 0.5 + np.sin(ang * 37 + 1) * 0.3 + np.sin(ang * 11 + 2) * 0.2)
        _rays[key] = (rays, np.exp(-r / 520), ang)
    rays, fall, ang = _rays[key]
    warm = cv2.cvtColor(np.clip(d['E'], 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    k = (a + (b - a) * ease(f)) * fall * (0.35 + rays) * (0.25 + warm)
    k = k * (1 - band_cache())
    return out + k[..., None] * np.array([70, 150, 235], np.float32)


_bc = []


def band_cache():
    if not _bc: _bc.append(cv2.GaussianBlur(band_mask((PH, PW)), (0, 0), 12))
    return _bc[0]


# ------------------------------------------------------------------ overlays in frame space
_motes = np.random.default_rng(3).uniform(0, 1, (70, 5))


def motes(img, t, k=1.0):
    """gold dust drifting up through the dark, in three depths"""
    for x, y, z, s, p in _motes:
        depth = 0.3 + z
        px = (x * W + 30 * math.sin(t * 0.4 + p * 6)) % W
        py = (y * H - t * 40 * depth) % H
        r = 1.0 + 2.2 * z
        a = (0.25 + 0.5 * z) * (0.5 + 0.5 * math.sin(t * (1 + s) + p * 6)) * k
        if a < 0.05: continue
        x0, y0 = int(px) - 8, int(py) - 8
        if x0 < 0 or y0 < 0 or x0 + 16 >= W or y0 + 16 >= H: continue
        g = np.exp(-((np.arange(16)[None] - 8) ** 2 + (np.arange(16)[:, None] - 8) ** 2) / (2 * r * r))
        img[y0:y0 + 16, x0:x0 + 16] += (g * a)[..., None] * np.array([90, 180, 245], np.float32)
    return img


_shards = None


def shards(img, tau, spider_xy):
    """THE STORM: obsidian shards whip past round him; they never cross the line, and thin out as he holds"""
    global _shards
    rng = np.random.default_rng(11)
    if _shards is None:
        _shards = []
        for _ in range(34):
            n = rng.integers(3, 6); rad = rng.uniform(34, 120)
            pts = np.array([[math.cos(a) * rad * rng.uniform(0.5, 1.3), math.sin(a) * rad * rng.uniform(0.3, 1.0)]
                            for a in np.sort(rng.uniform(0, 2 * np.pi, n))], np.float32)
            _shards.append(dict(pts=pts, R=rng.uniform(280, 760), a0=rng.uniform(0, 2 * np.pi), w=rng.uniform(1.6, 3.2),
                                rot=rng.uniform(-5, 5), z=rng.uniform(0.5, 1.3), dy=rng.uniform(-0.35, 0.35)))
    t = tau * D[6]
    calm = np.clip(1 - (tau - 0.5) / 0.35, 0.12, 1)
    layer = np.zeros_like(img); alpha = np.zeros(img.shape[:2], np.float32)
    cx, cy = spider_xy
    for k, s in enumerate(_shards):
        if k / len(_shards) > calm: continue
        a = s['a0'] + s['w'] * t
        x = cx + math.cos(a) * s['R']; y = cy + math.sin(a) * s['R'] * 0.55 + s['dy'] * s['R']
        if math.hypot(x - cx, y - cy) < 170: continue
        th = s['rot'] * t; c, si = math.cos(th), math.sin(th)
        p = (s['pts'] @ np.array([[c, si], [-si, c]], np.float32)) * s['z'] + [x, y]
        trail = np.array([-math.sin(a), math.cos(a) * 0.55]) * s['w'] * s['R'] / FPS * 2.2
        for j, f in enumerate((0.2, 0.35, 0.55, 1.0)):     # a motion trail behind each shard, the shard itself last
            q = (p - trail * (3 - j) * 0.7).astype(np.int32)
            cv2.fillPoly(layer, [q], (12, 11, 13), cv2.LINE_AA)
            cv2.fillPoly(alpha, [q], f * 0.95, cv2.LINE_AA)
        # one lit edge, the side that faces the gold light at his centre
        mid = p.mean(0); k = int(np.argmin(np.linalg.norm(p - [cx, cy], axis=1)))
        e2 = np.array([p[k - 1], p[k], p[(k + 1) % len(p)]], np.int32)
        cv2.polylines(layer, [e2], False, (70, 150, 215), 2, cv2.LINE_AA)
    alpha = cv2.GaussianBlur(alpha, (0, 0), 1.6); layer = cv2.GaussianBlur(layer, (0, 0), 0.8)
    fb = frame_band()
    alpha *= (1 - fb)
    return img * (1 - alpha[..., None]) + layer * alpha[..., None]


_fb = []


def frame_band():
    """the rigid bands in frame space (STORM's camera barely moves, so a fixed mask is enough)"""
    if not _fb:
        m = np.zeros((H, W), np.float32)
        for a, b in BANDS:
            m[ST - FY0 + int(a * 1350) - 40: ST - FY0 + int(b * 1350) + 40] = 1
        _fb.append(cv2.GaussianBlur(m, (0, 0), 10))
    return _fb[0]


# ------------------------------------------------------------------ end card
FONT = f'{ASSETS}/fonts/CormorantGaramond-Regular.ttf'
EMB = cv2.imread(f'{ASSETS}/brand/ndch_emblem_gold_rgba.png', cv2.IMREAD_UNCHANGED)


def text_layer(lines):
    im = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(im)
    for txt, size, y, track in lines:
        f = ImageFont.truetype(FONT, size)
        ws = [dr.textlength(c, font=f) for c in txt]; tw = sum(ws) + track * (len(txt) - 1)
        x = (W - tw) / 2
        for c, w_ in zip(txt, ws):
            dr.text((x, y), c, font=f, fill=255); x += w_ + track
    return np.array(im, np.float32) / 255


_card = {}


def end_card(f):
    """the emblem lands, then THE RECALL / SEASON 1, on the final chord; f 0..1 over the card"""
    if not _card:
        _card['t'] = text_layer([('THE RECALL', 92, 1010, 22)])
        _card['s'] = text_layer([('SEASON 1', 40, 1135, 16), ('What story are you carrying forward?', 38, 1215, 1)])
        e = cv2.resize(EMB, (210, int(210 * EMB.shape[0] / EMB.shape[1])), interpolation=cv2.INTER_AREA)
        _card['e'] = e
    img = np.zeros((H, W, 3), np.float32)
    yy = YY - 980; xx = XX - 540
    img += (np.exp(-(xx ** 2 / 9e4 + yy ** 2 / 2.2e5)) * 38)[..., None] * np.array([0.35, 0.7, 1.0], np.float32)
    e = _card['e']; a_e = ease(f / 0.25)
    s = 1.12 - 0.12 * a_e
    ee = cv2.resize(e, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    h, w = ee.shape[:2]; x0, y0 = W // 2 - w // 2, 870 - h
    al = ee[..., 3:4].astype(np.float32) / 255 * a_e
    img[y0:y0 + h, x0:x0 + w] = img[y0:y0 + h, x0:x0 + w] * (1 - al) + ee[..., :3].astype(np.float32) * al
    gold = np.array([120, 200, 238], np.float32)
    img = img * (1 - _card['t'][..., None] * ease((f - 0.12) / 0.25)) + _card['t'][..., None] * gold * ease((f - 0.12) / 0.25)
    sa = _card['s'] * ease((f - 0.3) / 0.25) * 0.85
    img = img * (1 - sa[..., None]) + sa[..., None] * np.array([200, 222, 236], np.float32)
    return img


# ------------------------------------------------------------------ transitions
TR = 0.42   # one beat


# ------------------------------------------------------------------ v8: the lens (one finish over every frame)
_GOLD = np.array([0.42, 0.78, 1.0], np.float32)                 # BGR warm gold
_grain = np.stack([cv2.GaussianBlur(g, (0, 0), 0.9) * 2.2 for g in np.random.default_rng(11).normal(0, 1, (8, H // 3, W // 3)).astype(np.float32)])


_EDGE = (1 - np.clip((YY[:, :1] - 1500) / 260, 0, 1) ** 1.1 * 0.97)[..., None]     # v2.1: the plate's bottom edge sinks to black


def lens(img, t):
    """halation round the gold, a thin anamorphic streak off the hottest gold points (never the white type),
    and fine grain that lives in the shadows. Deterministic in t, so the loop seam stays clean."""
    x = np.clip(img, 0, 255) * _EDGE
    sm = cv2.resize(x, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(sm.astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
    v = hsv[..., 2] / 255.0; sat = hsv[..., 1] / 255.0
    gold = np.clip((sat - 0.3) / 0.25, 0, 1)                    # gold, not white type
    hal = np.clip((v - 0.62) / 0.38, 0, 1) ** 1.5 * (0.35 + 0.65 * gold)
    hal = cv2.GaussianBlur(hal, (0, 0), 7)
    hot = np.clip((v - 0.80) / 0.2, 0, 1) ** 2 * gold
    streak = cv2.GaussianBlur(hot, (0, 0), sigmaX=34, sigmaY=0.8) * 3.0
    glow = cv2.resize(hal * 38 + streak * 46, (W, H), interpolation=cv2.INTER_CUBIC)
    x = x + glow[..., None] * _GOLD
    # grain: two-pixel, monochrome, strongest in the shadows, a fresh pattern every frame (cycled, deterministic)
    g = _grain[(int(round(t * FPS)) // 3) % len(_grain)]          # grain refreshes 10x a second: alive, and light to encode
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
    lum = x.mean(2, keepdims=True) / 255.0
    x = x + g[..., None] * (1.9 * (1 - lum) + 0.4)
    return x


def frame_at(P, t):
    return lens(_frame_at(P, t), t)


def _frame_at(P, t):
    if t >= ENDC:
        return end_frame(P, t)
    i = max(k for k in range(NS) if S[k] <= t + 1e-6)
    tau = (t - S[i]) / D[i]
    img = slide_frame(P, i, tau)
    # ---- the outgoing half of each join (last half-beat of slide i) and incoming half (first half-beat of i+1)
    into = t - S[i]                      # time since this slide's cut
    left = S[i] + D[i] - t               # time to the next cut
    h = TR / 2
    if i + 1 < NS and left < h:
        img = join(P, i, img, 1 - left / h, out=True, t=t)
    if i > 0 and into < h:
        img = join(P, i - 1, img, into / h, out=False, t=t)
    if i == 0 and 0.2 < t < 2.6: img = glint(img, t)
    tfade = ease((left - 0.05) / 0.25) if i + 1 < NS else 1.0
    return RT.type_layer(img, i, t, fade=min(tfade, ease(into / 0.2) if i else 1.0))


def glint(img, t):
    """v2.2 hook: a spark of gold runs up the thread from his raised leg into the dark, the first thing that happens"""
    g = ease((t - 0.2) / 2.2); yc = 700 - 760 * g
    lum = img[:, 560:820].mean(2)
    out = img.copy()
    for k in range(9):                                  # the head and its fading trail
        y = int(yc + k * 26)
        if not 0 <= y < H: continue
        x = 560 + int(np.argmax(lum[y]))
        a = (1 - k / 9) ** 2 * math.sin(math.pi * min(1, (t - 0.2) / 2.3)) ** 0.5
        r = 40 if k == 0 else 18
        y0, y1, x0, x1 = max(0, y - r * 3), min(H, y + r * 3), max(0, x - r * 3), min(W, x + r * 3)
        yy, xx = np.mgrid[y0:y1, x0:x1]
        blob = np.exp(-((yy - y) ** 2 + (xx - x) ** 2) / (2 * r * r)).astype(np.float32) * a * (230 if k == 0 else 120)
        out[y0:y1, x0:x1] += blob[..., None] * np.array([0.45, 0.8, 1.0], np.float32)
    return out


def slide_frame(P, i, tau, extra=(0.0, 0.0, 1.0)):
    img = view(P, i, tau, extra)
    t = S[i] + tau * D[i]
    if i == 6 and clip_frames(6) is None:          # code shards only if the Wan storm is not there
        sp = (SPIDER[6][0] + SL - PW / 2 + W / 2, SPIDER[6][1] + ST - FY0)
        img = shards(img, tau, sp)
    img = motes(img, t, 0.5 if i in (5,) else 1.0)
    return img


def vblur(img, px):
    if px < 2: return img
    k = np.zeros((int(px) | 1, 1), np.float32); k[:] = 1 / k.size
    return cv2.filter2D(img, -1, k)


def join(P, i, img, f, out, t):
    """i is the join's left slide; f 0..1 through this half of the join"""
    if i in (1, 3):            # v2.4: hard cut on the beat, the incoming frame lands with a small punch
        if out: return img
        z = 1 + 0.06 * (1 - ease(f))
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
        return cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    if i in (0,):              # a whip along the thread: up the climb (0, 1), down with the weight (3).
        up = i != 3            # the next slide is stacked above (up) or below (down) and the camera travels to it
        g = 0.5 * ease(f) if out else 0.5 + 0.5 * ease(f)          # 0..1 across the whole join
        a = img if out else slide_frame(P, i, 1.0)
        b = slide_frame(P, i + 1, 0.0) if out else img
        off = int(round(g * H)) * (1 if up else -1)
        canvas = np.zeros((2 * H, W, 3), np.float32)
        if up: canvas[:H] = b; canvas[H:] = a; y0 = H - off
        else: canvas[:H] = a; canvas[H:] = b; y0 = -off
        fr = canvas[y0:y0 + H]
        return vblur(fr, 70 * math.sin(math.pi * g))
    if i == 2:                 # a flash of gold off the scale
        k = (f if out else 1 - f) ** 2
        return img + k * 45 * np.array([0.45, 0.8, 1.0], np.float32)
    if i == 4:                 # a held breath: dip to black
        return img * (1 - ease(f) if out else ease(f))
    if i == 5:                 # the stillness shatters (handled as a full cross-join on the incoming side)
        if out: return img
        return shatter(P, img, f)
    if i == 6:                 # the storm's spin winds down into the web
        ang = (8 * (f if out else -(1 - f)))
        M = cv2.getRotationMatrix2D((W / 2, SPIDER[6][1] + ST - FY0), ang * ease(f if out else 1 - f) * 0.9, 1.0 + 0.04 * (f if out else 1 - f))
        r = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        k = f if out else 1 - f
        return r * (1 - 0.55 * k)
    if i == 7:                 # match cut: hub to hub, through a push
        z = 1 + (0.18 * ease(f) if out else 0.18 * (1 - ease(f)))
        c = (SPIDER[7][0], SPIDER[7][1] + ST - FY0) if out else (SPIDER[8][0], SPIDER[8][1] + ST - FY0)
        M = cv2.getRotationMatrix2D(c, 0, z)
        img = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        k = (f if out else 1 - f) ** 2
        return img + k * 40 * np.array([0.4, 0.75, 1.0], np.float32)
    if i == 8:                 # through the door into the light
        k = (f if out else 1 - f)
        z = 1 + 0.08 * (ease(f) if out else 0)
        if out:
            M = cv2.getRotationMatrix2D((589, 702 + ST - FY0), 0, z); img = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        return img + (k ** 2) * 55 * np.array([0.45, 0.8, 1.0], np.float32)
    return img


_cells = None


def shatter(P, img_b, f):
    """6>7: the still frame of THE PLUMB breaks into shards that fly outward, revealing THE STORM"""
    global _cells
    a = slide_frame(P, 5, 1.0)
    if _cells is None:
        rng = np.random.default_rng(5)
        sub = cv2.Subdiv2D((0, 0, W, H))
        cx, cy = SPIDER[5][0], SPIDER[5][1] + ST - FY0
        pts = [(float(np.clip(cx + rng.normal(0, 380), 1, W - 2)), float(np.clip(cy + rng.normal(0, 600), 1, H - 2))) for _ in range(38)]
        for p in pts: sub.insert(p)
        facets, centers = sub.getVoronoiFacetList([])
        _cells = []
        for fc, c in zip(facets, centers):
            m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [fc.astype(np.int32)], 255)
            v = np.array([c[0] - cx, c[1] - cy]); v = v / (np.linalg.norm(v) + 1e-6)
            _cells.append((m, c, v * rng.uniform(500, 1100), rng.uniform(-40, 40)))
    out = img_b.copy(); e = ease(f) ** 1.3
    for m, c, v, rot in _cells:
        M = cv2.getRotationMatrix2D((float(c[0]), float(c[1])), rot * e, 1 - 0.25 * e)
        M[:, 2] += v * e
        am = cv2.warpAffine(m, M, (W, H)).astype(np.float32) / 255 * (1 - e ** 2)
        ai = cv2.warpAffine(a, M, (W, H))
        out = out * (1 - am[..., None]) + ai * am[..., None]
        edge = cv2.morphologyEx((am > 0.5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(np.float32)
        out += edge[..., None] * np.array([60, 150, 220], np.float32) * (1 - e)
    return out


def end_frame(P, t):
    tout = 1 - ease((t - (TOTAL - 0.95)) / 0.3)
    last = RT.type_layer(slide_frame(P, NS - 1, 1.0 + (t - ENDC) / D[NS - 1]), NS - 1, t, fade=tout)
    # v2.4: through the dark, never a double exposure: X sinks to black, frame one rises out of it
    k = (t - (TOTAL - 0.8)) / 0.8
    if k <= 0: return last
    if k < 0.45: return last * (1 - 0.92 * ease(k / 0.45))
    first = RT.type_layer(slide_frame(P, 0, 0.0), 0, 0.0)
    return first * (0.08 + 0.92 * ease((k - 0.45) / 0.55))


def end_frame_v9(P, t):
    f = (t - ENDC) / (TOTAL - ENDC)
    card = end_card(min(1.0, f / 0.62))
    # dawn floods in over the last of THE TURN, then the card; the last 0.7 s dissolves into the opening frame
    if f < 0.14:
        last = slide_frame(P, 9, 1.0, (0, 0, 1 + 0.02 * f / 0.14))
        k = ease(f / 0.14)
        flood = last + k * 230 * np.array([0.5, 0.82, 1.0], np.float32)
        return flood * (1 - k) + card * k + (1 - k) * 0
    back = (t - (TOTAL - 0.7)) / 0.7
    if back > 0:
        first = RT.type_layer(slide_frame(P, 0, 0.0), 0, 0.0)
        return card * (1 - ease(back)) + first * ease(back)
    return card


# ------------------------------------------------------------------ main
def main():
    P = load()
    if sys.argv[1] == '--stills':
        ts = [float(x) for x in sys.argv[2:]]
        ims = [cv2.resize(np.clip(frame_at(P, t), 0, 255).astype(np.uint8), (360, 640)) for t in ts]
        for im, t in zip(ims, ts): cv2.putText(im, f'{t:.2f}', (8, 630), 0, 0.8, (0, 255, 0), 2)
        rows = [np.hstack(ims[k:k + 6] + [np.zeros_like(ims[0])] * (6 - len(ims[k:k + 6]))) for k in range(0, len(ims), 6)]
        cv2.imwrite('stills.jpg', np.vstack(rows)); return
    out = sys.argv[1]
    a, b = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0.0, TOTAL)
    n0, n1 = int(round(a * FPS)), int(round(b * FPS))
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if a == 0 and len(sys.argv) <= 3:
        cmd += ['-i', 'audio_final.wav', '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '256k', '-shortest']
    cmd += ['-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(n0, n1):
        fr = frame_at(P, n / FPS)
        p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
        if n % 150 == 0: print(f'{n / FPS:.1f}s', flush=True)
    p.stdin.close(); p.wait()


if __name__ == '__main__':
    main()
