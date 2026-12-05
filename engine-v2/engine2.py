"""FREQ engine v2: the seeker, with directed camera.

Same pipeline as engine.py (GLSL on llvmpipe: raymarched scene -> embers -> subframe motion blur ->
DOF -> bloom -> grade), plus:
  * rig.py skeleton: walk on the beat, hood drop, look up, crouch, spiral climb one stair per "up"
  * coat hem on a damped spring (follow-through), flutter from bass + speed
  * a continuous one-take camera built from 8 shots, each an orbit (azimuth / elevation / distance /
    lens) around a smoothed subject, blended on the hook lines so every move lands on the downbeat
  * adaptive motion blur: subframes from the screen-space speed of camera AND limbs

usage: engine2.py frames OUTDIR t1,t2,.. [scale] [sub]
       engine2.py video OUT.raw [scale] [first] [last]
"""
import math, os, sys, time
import numpy as np
import moderngl
import engine as E
import rig

W, H, FPS, DUR = E.W, E.H, E.FPS, E.DUR
LOOK = os.environ.get("DFE_LOOK", "").strip().lower()   # "" = house look; "sovereign" = REALMS 002
HOOKS_L, UPS_L = rig.HOOKS_L, rig.UPS_L
LAST_UP = rig.LAST_UP
env = E.env
clamp, ease_io, ease_out = E.clamp, E.ease_io, E.ease_out
nrm = E.normalize

# ---------------- coat hem: damped spring hanging from the waist ----------------
HEM_L = 0.62
_SIM_DT = 1 / 240
_SIM_T0 = -0.5
_sim_n = int((DUR + 1.5 - _SIM_T0) / _SIM_DT)


def _waist_rest(P):
    waist = P['pel'] + P['spine'] * 0.07
    return waist, waist - P['spine'] * HEM_L


def _simulate_hem():
    k, c = 70.0, 2 * math.sqrt(70.0) * 0.32
    out = np.zeros((_sim_n, 3))
    P = rig.pose(_SIM_T0)
    w, rest = _waist_rest(P)
    x, v = rest.copy(), np.zeros(3)
    for i in range(_sim_n):
        t = _SIM_T0 + i * _SIM_DT
        P = rig.pose(t)
        w, rest = _waist_rest(P)
        a = -k * (x - rest) - c * v
        v = v + a * _SIM_DT
        x = x + v * _SIM_DT
        d = x - w                                  # inextensible-ish: keep hem length
        x = w + d / (np.linalg.norm(d) + 1e-9) * HEM_L
        out[i] = x
    return out


HEM = _simulate_hem()


def hem_at(t):
    x = (t - _SIM_T0) / _SIM_DT
    i = int(min(max(x, 0), _sim_n - 2)); f = min(max(x - i, 0.0), 1.0)
    return HEM[i] * (1 - f) + HEM[i + 1] * f


# ---------------- figure uniforms ----------------
def rodrigues(v, axis, ang):
    axis = nrm(axis)
    return v * math.cos(ang) + np.cross(axis, v) * math.sin(ang) + axis * np.dot(axis, v) * (1 - math.cos(ang))


def figure_uniforms(t, bass=0.0, kick=0.0):
    P = rig.pose(t, bass, kick)
    k = clamp(P['hood'] / 2.05)
    # hood base frame: rides the head while up, the body once it is down
    bR, bU = P['bodyR'], P['spine']
    bF = nrm(np.cross(bU, bR))
    fR = nrm(P['headR'] * (1 - k) + bR * k)
    fU = nrm(P['headU'] * (1 - k) + bU * k)
    fF = nrm(np.cross(fU, fR))
    pivot = P['neck'] + bU * 0.03 - bF * 0.075
    ang = P['hood'] * 1.18
    O = pivot + rodrigues(P['head'] - pivot, bR, ang) - bU * 0.05 * k - bF * 0.03 * k
    hR = rodrigues(fR, bR, ang); hU = rodrigues(fU, bR, ang); hF = rodrigues(fF, bR, ang)
    hem = hem_at(t)
    vel = (rig.pose(t + 0.02)['pel'] - rig.pose(t - 0.02)['pel']) / 0.04
    fl = clamp(0.25 * float(np.linalg.norm(vel)) + 0.6 * bass)
    u = dict(jPel=P['pel'], jChest=P['chest'], jNeck=P['neck'], jHead=P['head'],
             hR=P['headR'], hU=P['headU'], hF=P['headF'],
             jHipL=P['hipL'], jHipR=P['hipR'], jKneeL=P['kneeL'], jKneeR=P['kneeR'],
             jAnkL=P['ankL'], jAnkR=P['ankR'], jToeL=P['toeL'], jToeR=P['toeR'],
             jShL=P['shL'], jShR=P['shR'], jElL=P['elL'], jElR=P['elR'], jHaL=P['haL'], jHaR=P['haR'],
             bR=bR, bF=bF, bU=bU, jHem=hem, hoodO=O, hoodR=hR, hoodU=hU, hoodF=hF,
             figC=P['pel'] + bU * 0.12)
    return {k_: tuple(float(x) for x in v) for k_, v in u.items()} | {'flutter': fl, 'hoodK': float(k), 'faceShade': 1.0 if rig.HOODED else 0.0}


def stair_uniforms(t):
    sp = []
    for i in range(rig.STAIR_N):
        c, yaw, a = rig.stair(i)
        sp += [float(c[0]), float(c[1]) - 0.03, float(c[2]), float(yaw)]
    return sp, [float(g) for g in rig.stair_glow(t)]


# ---------------- camera: one take, eight shots ----------------
def _smooth(fn, t, half=3, step=0.06, sig=2.0):
    acc, ws = 0.0, 0.0
    for k in range(-half, half + 1):
        w = math.exp(-(k / sig) ** 2)
        acc = acc + fn(t + k * step) * w
        ws += w
    return acc / ws


def subj_mid(t):
    P = rig.pose(t)
    return P['chest'] * 0.55 + P['head'] * 0.45


def subj_head(t):
    return rig.pose(t)['head']


def subj_yaw(t):
    return rig.pose(t)['yaw']


def ramp(t, a, b):
    return clamp((t - a) / (b - a))


# shot table: (az world deg or None, rel az deg, el deg, dist, fov deg, target ('mid'|'head'), aperture, roll deg)
def shot(i, t):
    if i == 0:   # behind, low: silhouette walking into the column of light (hook 1)
        return dict(az=-14 + 4 * ramp(t, 0, 2.3), el=-7, dist=2.9 - 0.3 * ramp(t, 0, 2.3), fov=46, tgt='mid', ap=0.004, roll=0)
    if i == 1:   # tracking profile from the right, light ahead at frame right (hook 2)
        return dict(az=82, el=1, dist=2.15, fov=50, tgt='mid', ap=0.005, roll=0)
    if i == 2:   # low front: they step into the light toward the lens (hook 3)
        return dict(az=168, el=-17, dist=2.6 - 0.25 * ramp(t, 4.5, 6.74), fov=46, tgt='mid', ap=0.004, roll=-2)
    if LOOK == 'sovereign' and i == 3:   # worm's eye from behind: the hood against the lighthouse lamp crowning the shaft (hook 4)
        return dict(az=-150 + 26 * ease_io(ramp(t, 6.5, 9.2)), el=-66 + 6 * ease_io(ramp(t, 6.5, 9.2)), dist=2.2,
                    fov=62, tgt='head', ap=0.003, roll=-4)
    if i == 3:   # slow arc, 3/4 front: arrival, breath, the column around them (hook 4)
        return dict(az=150 - 28 * ease_io(ramp(t, 6.5, 9.2)), el=3, dist=3.2, fov=40, tgt='mid', ap=0.004, roll=0)
    if rig.HOODED and i == 4:   # face rule: wide from behind, the figure a silhouette against the column (hook 5)
        return dict(az=-24 + 10 * ease_io(ramp(t, 8.9, 11.2)), el=-6, dist=3.1 - 0.3 * ease_io(ramp(t, 9.2, 10.6)), fov=42,
                    tgt='mid', ap=0.004, roll=0)
    if rig.HOODED and i == 5:   # face rule: high and behind, hood toward the light, then the crouch (hook 6)
        pb = ease_io(ramp(t, 12.6, 13.4))
        return dict(az=12, el=34 - 16 * pb, dist=2.7 + 0.4 * pb, fov=42, tgt='mid', ap=0.004, roll=0)
    if i == 4:   # close-up push-in: the hood comes down (hook 5)
        return dict(az=158 + 8 * ease_io(ramp(t, 8.9, 11.2)), el=-3, dist=2.05 - 0.45 * ease_io(ramp(t, 9.2, 10.6)), fov=34,
                    tgt='head', ap=0.013, roll=0)
    if i == 5:   # high angle: the face lifts into the light, then the crouch (hook 6)
        pb = ease_io(ramp(t, 12.6, 13.4))
        return dict(az=176, el=30 - 16 * pb, dist=1.95 + 0.8 * pb, fov=40, tgt='head', ap=0.009, roll=0)
    if i == 6:   # low boom alongside the climb, outside the spiral, the beam behind them (ups 1-7)
        return dict(rel=-122, el=-22 + 6 * ramp(t, 13.4, 15.3), dist=2.8, fov=48, tgt='mid', ap=0.005, roll=5)
    if i == 7:   # crane over the top, looking down the shaft: dolly zoom as they climb toward us (ups 8-14)
        z = ease_io(ramp(t, 15.4, 17.2))
        d = 3.0 + 3.6 * z
        fov = math.degrees(2 * math.atan(3.0 * math.tan(math.radians(35)) / d))
        return dict(rel=150, el=70, dist=d, fov=fov, tgt='head', ap=0.003, roll=10 + 26 * z)
    raise ValueError


CUTS = [(2.29, 0.85, 0.12), (4.51, 0.9, 0.12), (6.74, 0.9, 0.15), (8.96, 0.8, 0.12),
        (11.19, 0.8, 0.12), (13.37, 0.55, 0.12), (15.32, 0.95, 0.2)]


def _resolve(s, t, yaw_deg):
    az = s['az'] if 'az' in s else yaw_deg + s['rel']
    return az, s


def camera_full(t):
    pv = os.environ.get('PORTRAIT')
    if pv:   # look-dev camera: az,el in degrees around the head frame, dist m, fov deg
        az, el, dist, fov = [float(x) for x in pv.split(',')]
        P = rig.pose(t, 0.0, 0.0)
        hd = np.array(P['head']); R_, U_, F_ = (np.array(P[k]) for k in ('headR', 'headU', 'headF'))
        azr, elr = math.radians(az), math.radians(el)
        off = (R_ * math.sin(azr) + F_ * math.cos(azr)) * math.cos(elr) + U_ * math.sin(elr)
        tgt = hd + U_ * 0.0
        pos = tgt + off * dist
        fwd = nrm(tgt - pos)
        right = nrm(np.cross(fwd, [0, 1, 0])); up = nrm(np.cross(right, fwd))
        return pos, fwd, up, math.radians(fov), dist, 0.002
    yaw_deg = math.degrees(_smooth(subj_yaw, t))
    mid = _smooth(subj_mid, t)
    head = _smooth(subj_head, t)
    # which shots are active and the blend weight
    idx, w = 0, 0.0
    for k, (c, pre, post) in enumerate(CUTS):
        if t >= c - pre:
            idx = k + 1
            w = ease_io((t - (c - pre)) / (pre + post))
    a = shot(idx - 1, t) if idx > 0 and w < 1 else None
    b = shot(idx, t)
    def params(s):
        az, s = _resolve(s, t, yaw_deg)
        tgt = head if s['tgt'] == 'head' else mid
        return np.array([az, s['el'], math.log(s['dist']), s['fov'], s['ap'], s['roll']]), tgt
    pb, tb = params(b)
    if a is not None:
        pa, ta = params(a)
        # shortest way round for the azimuth
        da = (pb[0] - pa[0] + 180) % 360 - 180
        pb = pa + (pb - pa) * w
        pb[0] = pa[0] + da * w
        tb = ta * (1 - w) + tb * w
    az, el, ld, fov, ap, roll = pb
    dist = math.exp(ld)
    azr, elr = math.radians(az), math.radians(el)
    off = np.array([math.sin(azr) * math.cos(elr), math.sin(elr), math.cos(azr) * math.cos(elr)])
    hand = 0.018
    jit = np.array([E.smooth_noise(t, 1, 0.8), E.smooth_noise(t, 2, 1.0), E.smooth_noise(t, 3, 0.9)]) * hand
    pos = tb + off * dist + jit
    pos = pos + np.array([0, 0.005 * env('kick', t) * math.sin(t * 61), 0])
    # keep the lens inside the stone
    if pos[2] > 0.3:                                    # tunnel
        pos[0] = min(max(pos[0], -1.45), 1.45); pos[1] = min(max(pos[1], 0.25), 3.3)
    r = math.hypot(pos[0], pos[2])
    if pos[2] <= 0.3 and r > 4.2:
        pos[0] *= 4.2 / r; pos[2] *= 4.2 / r
    pos[1] = max(pos[1], 0.25)
    fwd = nrm(tb - pos)
    rr = math.radians(roll)
    right = nrm(np.cross(fwd, [0, 1, 0]))
    up0 = np.cross(right, fwd)
    up = nrm(up0 * math.cos(rr) + right * math.sin(rr))
    focus = float(np.linalg.norm(head - pos))
    return pos, fwd, up, math.radians(fov), focus, ap


def project(vp, p):
    c = vp @ np.array([p[0], p[1], p[2], 1.0])
    if c[3] < 0.3:
        return None
    q = np.array([c[0] / c[3], c[1] / c[3]])
    if np.any(np.abs(q) > 1.2):
        return None
    return q * 0.5 * np.array([W, H])


def blur_px(t):
    s = 0.5 / FPS
    ms = 0.0
    views = []
    for tt in (t - s / 2, t + s / 2):
        pos, fwd, up, fov, _, _ = camera_full(tt)
        vp, _ = E.look_at(pos, fwd, fov, W / H)
        P = rig.pose(tt)
        pts = [P['haL'], P['haR'], P['ankL'], P['ankR'], P['head'], P['pel'], np.array([0.0, 0.0, 6.0]), np.array([3.0, 6.0, 0.0])]
        views.append([project(vp, q) for q in pts])
    for a, b in zip(*views):
        if a is not None and b is not None:
            ms = max(ms, float(np.linalg.norm(a - b)))
    return ms


def subframes_for(t):
    return int(min(12, max(3, math.ceil(blur_px(t) / 6.5))))


# ---------------- renderer ----------------
class Engine2(E.Engine):
    def __init__(self, scale=1.0, sub=3):
        super().__init__(scale, sub)
        P = E.load_post()
        src = E.look(open(os.path.join(E.HERE, 'shaders', 'scene2.frag')).read())
        if LOOK == 'sovereign':   # DFE_LOOK=sovereign: REALMS 002 grade (violet night, gold only from the lamp)
            src = src.replace('#version 330', '#version 330\n#define SOV 1' + ('\n#define NANDEBUG 1' if os.environ.get('DFE_NANDEBUG') else '') + ''.join('\n#define %s 1' % d for d in os.environ.get('DFE_DEFS', '').split(',') if d), 1)
        self.scene = self.ctx.program(vertex_shader=P['quad.vert'], fragment_shader=src)
        quad = self.ctx.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], 'f4'))
        self.vaos['scene'] = self.ctx.vertex_array(self.scene, [(quad, '2f', 'p')])

    def render(self, t, fade_in=1.0, sub=None):
        ctx = self.ctx
        nsub = sub or self.sub
        self.f_acc.use(); ctx.clear(0, 0, 0, 0)
        shutter = 0.5 / FPS
        ringT = list(UPS_L)
        for s in range(nsub):
            ts = t + (s + 0.5) / nsub * shutter - shutter / 2 if nsub > 1 else t
            pos, fwd, up, fov, focus, ap = camera_full(ts)
            k, b, v, a = env('kick', ts), env('bass', ts), env('vocal', ts), env('air', ts)
            flash = clamp((ts - 17.30) / 0.47) ** 2 * 0.85
            beam = 1.0 + 0.30 * k + 0.08 * b + 0.25 * clamp((ts - UPS_L[0]) / 4.0)
            ctx.disable(moderngl.BLEND)
            self.f_scene.use(); ctx.clear()
            sp, sg = stair_uniforms(ts)
            self.set(self.scene, res=(float(self.sw), float(self.sh)), time=ts, camPos=tuple(pos), camFwd=tuple(fwd),
                     camUp=tuple(up), fovY=fov, kick=k, bass=b, vocal=v, air=a, beamI=beam, flash=flash,
                     jitter=float(s) + t * 7.31, **figure_uniforms(ts, b, k))
            self.scene['ringT'].value = ringT
            self.scene['stairP'].write(np.array(sp, 'f4').tobytes())
            self.scene['stairG'].value = sg
            self.vaos['scene'].render(moderngl.TRIANGLE_STRIP)
            vp, _ = E.look_at(pos, fwd, fov, self.sw / self.sh)
            self.pbuf.write(E.embers(ts).tobytes())
            self.f_part.use(); ctx.clear()
            ctx.enable(moderngl.BLEND | moderngl.PROGRAM_POINT_SIZE)
            ctx.blend_func = moderngl.ONE, moderngl.ONE
            self.t_scene.use(0)
            self.set(self.part, viewProj=tuple(vp.T.astype('f4').flatten()), camPos=tuple(pos), resY=float(self.sh),
                     fovY=fov, focusD=focus, aperture=ap, sceneTex=0, res=(float(self.sw), float(self.sh)),
                     glow=0.35 + 0.4 * a + 0.25 * k)
            self.pvao.render(moderngl.POINTS)
            self.f_acc.use()
            for src in (self.t_scene, self.t_part):
                src.use(0)
                self.set(self.copy, src=0, w=1.0 / nsub)
                self.vaos['copy'].render(moderngl.TRIANGLE_STRIP)
            ctx.disable(moderngl.BLEND)
        pos, fwd, up, fov, focus, ap = camera_full(t)
        self.f_dof.use(); self.t_acc.use(0)
        self.set(self.dof, src=0, res=(float(self.sw), float(self.sh)), focusD=focus, aperture=ap)
        self.vaos['dof'].render(moderngl.TRIANGLE_STRIP)
        src = self.t_dof
        for i, (tt, ff, w, h) in enumerate(self.mips):
            ff.use(); src.use(0)
            self.set(self.down, src=0, texel=(1.0 / src.width, 1.0 / src.height), thresh=0.9 if i == 0 else 0.0)
            self.vaos['down'].render(moderngl.TRIANGLE_STRIP)
            src = tt
        low = self.mips[-1][0]
        for i in range(len(self.ups) - 1, -1, -1):
            tt, ff, w, h = self.ups[i]
            ff.use(); self.mips[i][0].use(0); low.use(1)
            self.set(self.up, src=0, low=1, texel=(1.0 / low.width, 1.0 / low.height), k=1.0)
            self.vaos['up'].render(moderngl.TRIANGLE_STRIP)
            low = tt
        self.f_out.use(); self.t_dof.use(0); low.use(1)
        self.set(self.final, img=0, bloom=1, res=(float(W), float(H)), time=t, exposure=0.85, bloomK=0.22, fadeIn=fade_in, punch=0.45,
                 **({'look': 1.0} if LOOK == 'sovereign' else {}))
        self.vaos['final'].render(moderngl.TRIANGLE_STRIP)
        data = self.f_out.read(components=3)
        return np.frombuffer(data, np.uint8).reshape(H, W, 3)[::-1]


def main():
    mode = sys.argv[1]
    if mode == 'frames':
        out = sys.argv[2]; times = [float(x) for x in sys.argv[3].split(',')]
        scale = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
        sub = int(sys.argv[5]) if len(sys.argv) > 5 else 1
        from PIL import Image
        e = Engine2(scale, sub)
        os.makedirs(out, exist_ok=True)
        for tt in times:
            t0 = time.time()
            img = e.render(tt, sub=sub)
            Image.fromarray(img).save(os.path.join(out, f'still_{tt:05.2f}.png'))
            print(f'{tt:.2f}s rendered in {time.time() - t0:.2f}s', flush=True)
    elif mode == 'plan':
        N = int(round(DUR * FPS))
        subs = [subframes_for(f / FPS) for f in range(N)]
        print('total subframes', sum(subs), 'max', max(subs))
        print(' '.join(str(s) for s in subs))
    elif mode == 'video':
        out = sys.argv[2]
        scale = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
        first_f = int(sys.argv[4]) if len(sys.argv) > 4 else 0
        N = int(round(DUR * FPS)); LOOPN = 12
        last_f = int(sys.argv[5]) if len(sys.argv) > 5 else N
        e = Engine2(scale, 3)
        t_start = time.time()
        frame0 = e.render(0.0, sub=subframes_for(0.0)).astype(np.float32)
        mode_ = 'r+b' if os.path.exists(out) else 'wb'
        with open(out, mode_) as fh:
            for f in range(first_f, last_f):
                t = f / FPS
                img = e.render(t, sub=subframes_for(t))
                if f >= N - LOOPN:
                    w = (f - (N - LOOPN) + 1) / (LOOPN + 1); w = w * w * (3 - 2 * w)
                    img = (img.astype(np.float32) * (1 - w) + frame0 * w).round().astype(np.uint8)
                fh.seek(f * W * H * 3); fh.write(img.tobytes())
                if f % 15 == 0:
                    print(f'frame {f} {time.time() - t_start:.0f}s', flush=True)
        print(f'done {last_f - first_f} frames in {time.time() - t_start:.1f}s', flush=True)


if __name__ == '__main__':
    main()
