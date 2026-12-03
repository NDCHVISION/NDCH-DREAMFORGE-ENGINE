"""FREQ engine test: GPU-style shader pipeline (GLSL on Mesa llvmpipe, CPU only).

Passes per output frame:
  for each motion-blur subframe: raymarched scene (HDR + depth) -> 3D ember particles -> accumulate
  depth-of-field gather -> bloom (5-level down/up chain) -> grade (ACES, split tone, halation, CA, grain)
Camera, light and particles are driven by the song: hook-line times and the seven-note "up" grid
from timing.json, plus band envelopes (kick / bass / vocal / air) measured from the audio.

usage: python engine.py frames OUTDIR start end [scale] [sub]     # PNG stills at given local times
       python engine.py video  OUT.raw  [scale] [sub]             # raw rgb24 frames to stdout file
"""
import json, math, os, sys, time
import numpy as np
import moderngl

HERE = os.path.dirname(os.path.abspath(__file__))
# frame size: vertical by default; DFE_ASPECT=16:9 renders 1920x1080 for the YouTube cut (same camera, same fovY)
W, H = (1920, 1080) if os.environ.get('DFE_ASPECT', '9:16') == '16:9' else (1080, 1920)
FPS = 30
T0 = 108.08                       # song time of local 0 (the hook reel's window)
DUR = 17.77
HOOKS = [108.14, 110.37, 112.59, 114.82, 117.04, 119.27]
UPS = [121.45 + i * 0.279 for i in range(7)] + [123.40 + i * 0.279 for i in range(7)]
HOOKS_L = [h - T0 for h in HOOKS]
UPS_L = [u - T0 for u in UPS]
T1 = UPS_L[0]                    # first "up": the camera leaves the tunnel
LAST_UP = UPS_L[-1]

# audio envelopes (kick/bass/vocal/air at fps) from songprep.py. DFE_ENV picks the file; with none, the act renders on
# flat envelopes (chunkrender.py --episode --env reads the song's own envelopes at song time instead).
_ENV_PATH = os.environ.get('DFE_ENV', os.path.join(HERE, 'env.json'))
ENV = json.load(open(_ENV_PATH)) if os.path.exists(_ENV_PATH) else \
    {'fps': 30, **{k: [0.0, 0.0] for k in ('kick', 'bass', 'vocal', 'air', 'rms')}}


def env(name, t):
    a = ENV[name]
    x = t * ENV['fps']
    i = int(min(max(x, 0), len(a) - 2))
    f = min(max(x - i, 0.0), 1.0)
    return a[i] * (1 - f) + a[i + 1] * f


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def ease_io(x):           # cubic in-out
    x = clamp(x)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def ease_out(x, p=3):
    x = clamp(x)
    return 1 - (1 - x) ** p


def ease_expo(x):
    x = clamp(x)
    return 1.0 if x >= 1 else 1 - 2 ** (-10 * x)


def smooth_noise(t, seed, freq):
    # sum of sines: deterministic handheld drift
    return sum(math.sin(t * freq * k + seed * 13.1 * k) / k for k in (1.0, 2.3, 4.1)) / 1.6


def normalize(v):
    v = np.asarray(v, np.float64)
    return v / (np.linalg.norm(v) + 1e-12)


def camera(t):
    """Returns pos, fwd, fovY, focus distance, aperture."""
    # --- tunnel dolly toward the lone figure, one eased step on every hook line
    steps = sum(0.42 * ease_out((t - h) / 0.7) for h in HOOKS_L)
    z = 16.5 - 7.0 * ease_io(t / T1 * 0.92 + 0.04) - steps
    hand = 0.035
    pa = np.array([0.06 * math.sin(t * 0.35) + hand * smooth_noise(t, 1, 0.9),
                   1.48 + hand * smooth_noise(t, 2, 1.1), z])
    tgt_a = np.array([0.0, 1.32 + 0.02 * smooth_noise(t, 3, 0.7), 0.0])
    # --- the climb: spiral up the shaft, a hard eased lift on every "up"
    ta = max(t - T1, 0.0)
    lift = sum(2.25 * ease_expo((t - u) / 0.24) for u in UPS_L)
    y = 1.9 + 0.55 * ta + lift
    th = 0.9 + 0.11 * ta + sum(0.16 * ease_out((t - u) / 0.3) for u in UPS_L)
    r = 2.75
    pb = np.array([r * math.cos(th), y, r * math.sin(th)])
    radial = normalize([math.cos(th), 0, math.sin(th)])
    tang = normalize([-math.sin(th), 0, math.cos(th)])
    pitch = math.radians(66 + 6 * ease_io(ta / 4.5))
    fwd_b = normalize(-radial * math.cos(pitch) * 0.55 + tang * math.cos(pitch) * 0.45 + np.array([0, math.sin(pitch), 0]))
    # --- transition: one continuous crane + whip-tilt on the first "up" (no cut)
    a = ease_io((t - T1 + 0.05) / 0.9)
    # crane arcs up and over the figure: blend through a raised midpoint
    mid = np.array([0.0, 3.6, 4.2])
    pos = (1 - a) ** 2 * pa + 2 * (1 - a) * a * mid + a ** 2 * pb if t > T1 - 0.05 else pa
    fwd_a = normalize(tgt_a - pa)
    fwd = normalize(fwd_a * (1 - a) + fwd_b * a) if t > T1 - 0.05 else fwd_a
    # tiny kick shake
    k = env('kick', t)
    pos = pos + np.array([0, 0.006 * k * math.sin(t * 61), 0])
    fov = math.radians(52 + 10 * a)
    focus = float(np.linalg.norm(pa - np.array([0, 1.3, 0]))) * (1 - a) + 3.2 * a
    aperture = 0.0032 * (1 - a) + 0.0026 * a
    return pos, fwd, fov, focus, aperture


def blur_px(t):
    # how far the image moves during the shutter (pixels): rotation + translation against a 3 m subject
    s = 0.5 / FPS
    p0, f0, fov, _, _ = camera(t - s / 2)
    p1, f1, _, _, _ = camera(t + s / 2)
    ang = math.acos(max(-1.0, min(1.0, float(np.dot(f0, f1)))))
    ang += float(np.linalg.norm(p1 - p0)) / 3.0
    return ang / fov * H


def look_at(pos, fwd, fov, aspect):
    up0 = np.array([0.0, 1.0, 0.0])
    r = normalize(np.cross(fwd, up0))
    u = np.cross(r, fwd)
    view = np.eye(4)
    view[0, :3], view[1, :3], view[2, :3] = r, u, -fwd
    view[:3, 3] = -view[:3, :3] @ pos
    f = 1 / math.tan(fov / 2)
    n_, f_ = 0.05, 300.0
    proj = np.zeros((4, 4))
    proj[0, 0], proj[1, 1] = f / aspect, f
    proj[2, 2], proj[2, 3] = (f_ + n_) / (n_ - f_), 2 * f_ * n_ / (n_ - f_)
    proj[3, 2] = -1
    return proj @ view, u


def ring_times():
    return [u for u in UPS_L]


# ---------------- embers ----------------
RNG = np.random.default_rng(7)
NP = 1100
_kind = RNG.random(NP) < 0.30
P0 = np.empty((NP, 3))
P0[_kind, 0] = RNG.uniform(-1.6, 1.6, _kind.sum())
P0[_kind, 1] = RNG.uniform(0.0, 3.3, _kind.sum())
P0[_kind, 2] = RNG.uniform(0.5, 12.0, _kind.sum())
rr = 4.3 * np.sqrt(RNG.random((~_kind).sum()))
aa = RNG.uniform(0, 2 * np.pi, (~_kind).sum())
P0[~_kind, 0] = rr * np.cos(aa)
P0[~_kind, 2] = rr * np.sin(aa)
P0[~_kind, 1] = RNG.uniform(0.0, 62.0, (~_kind).sum())
SPD = RNG.uniform(0.18, 0.55, NP)
PH = RNG.uniform(0, 2 * np.pi, (NP, 3))
BR = RNG.uniform(0.1, 1.0, NP) ** 3
YMAX = np.where(_kind, 3.4, 62.0)


def embers(t):
    b = env('bass', t)
    rise = SPD * t * (1.0 + 0.35 * b)
    y = np.mod(P0[:, 1] + rise, YMAX)
    x = P0[:, 0] + 0.18 * np.sin(t * 0.7 + PH[:, 0]) + 0.05 * np.sin(t * 2.3 + PH[:, 1])
    z = P0[:, 2] + 0.18 * np.cos(t * 0.6 + PH[:, 2])
    tw = 0.55 + 0.45 * np.sin(t * (3 + 5 * BR) + PH[:, 0] * 3)
    br = BR * tw
    return np.stack([x, y, z, br], 1).astype('f4')


# ---------------- GL setup ----------------
def load_post():
    src = open(os.path.join(HERE, 'shaders', 'post.glsl')).read()
    parts = {}
    for chunk in src.split('// ===== ')[1:]:
        name, body = chunk.split('\n', 1)
        parts[name.split()[0]] = look(body)
    return parts


def look(src):
    """DFE_LOOK=v3 (default) turns on the v3 grade and figure shading; DFE_LOOK=v2 is the look before #279's review."""
    if os.environ.get('DFE_LOOK', 'v3') != 'v3' or not src.lstrip().startswith('#version'):
        return src
    a, b = src.lstrip().split('\n', 1)
    return a + '\n#define LOOK3 1\n' + b


class Engine:
    def __init__(self, scale=1.0, sub=3):
        self.ctx = moderngl.create_standalone_context()
        self.sub = sub
        self.sw, self.sh = int(W * scale) // 2 * 2, int(H * scale) // 2 * 2
        ctx = self.ctx
        P = load_post()
        vs = P['quad.vert']
        self.scene = ctx.program(vertex_shader=vs, fragment_shader=open(os.path.join(HERE, 'shaders', 'scene.frag')).read())
        self.copy = ctx.program(vertex_shader=vs, fragment_shader=P['copy.frag'])
        self.dof = ctx.program(vertex_shader=vs, fragment_shader=P['dof.frag'])
        self.down = ctx.program(vertex_shader=vs, fragment_shader=P['down.frag'])
        self.up = ctx.program(vertex_shader=vs, fragment_shader=P['up.frag'])
        self.final = ctx.program(vertex_shader=vs, fragment_shader=P['final.frag'])
        self.part = ctx.program(vertex_shader=P['particles.vert'], fragment_shader=P['particles.frag'])
        quad = ctx.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], 'f4'))
        self.vaos = {n: ctx.vertex_array(getattr(self, n), [(quad, '2f', 'p')])
                     for n in ('scene', 'copy', 'dof', 'down', 'up', 'final')}
        self.pbuf = ctx.buffer(reserve=NP * 16)
        self.pvao = ctx.vertex_array(self.part, [(self.pbuf, '4f', 'pp')])

        def tex(w, h, comps=4):
            t = ctx.texture((w, h), comps, dtype='f2')
            t.filter = (moderngl.LINEAR, moderngl.LINEAR)
            t.repeat_x = t.repeat_y = False
            return t
        self.tex = tex
        self.t_scene = tex(self.sw, self.sh); self.f_scene = ctx.framebuffer([self.t_scene])
        self.t_part = tex(self.sw, self.sh); self.f_part = ctx.framebuffer([self.t_part])
        self.t_acc = tex(self.sw, self.sh); self.f_acc = ctx.framebuffer([self.t_acc])
        self.t_dof = tex(self.sw, self.sh); self.f_dof = ctx.framebuffer([self.t_dof])
        self.mips = []
        w, h = self.sw, self.sh
        for _ in range(6):
            w, h = max(w // 2, 1), max(h // 2, 1)
            t = tex(w, h); self.mips.append((t, ctx.framebuffer([t]), w, h))
        self.ups = []
        for (t, f, w, h) in self.mips[:-1]:
            t2 = tex(w, h); self.ups.append((t2, ctx.framebuffer([t2]), w, h))
        self.t_out = ctx.texture((W, H), 3); self.f_out = ctx.framebuffer([self.t_out])

    def set(self, prog, **kw):
        for k, v in kw.items():
            if k in prog:
                prog[k].value = v

    def render(self, t, fade_in=1.0, sub=None):
        ctx = self.ctx
        self.sub = sub or self.sub
        self.f_acc.use(); ctx.clear(0, 0, 0, 0)
        shutter = 0.5 / FPS
        for s in range(self.sub):
            ts = t + (s + 0.5) / self.sub * shutter - shutter / 2 if self.sub > 1 else t
            pos, fwd, fov, focus, ap = camera(ts)
            k, b, v, a = env('kick', ts), env('bass', ts), env('vocal', ts), env('air', ts)
            head = 0.55 * ease_out((ts - T1) / 0.7)
            flash = clamp((ts - (LAST_UP + 0.05)) / 0.55) ** 2 * 0.9
            beam = 1.0 + 0.30 * k + 0.08 * b + 0.25 * clamp((ts - T1) / 4.0)
            # scene
            ctx.disable(moderngl.BLEND)
            self.f_scene.use(); ctx.clear()
            self.set(self.scene, res=(float(self.sw), float(self.sh)), time=ts, camPos=tuple(pos), camFwd=tuple(fwd),
                     camUp=(0.0, 1.0, 0.0), fovY=fov, kick=k, bass=b, vocal=v, air=a, beamI=beam, headTilt=head,
                     flash=flash, jitter=float(s) + t * 7.31)
            self.scene['ringT'].value = ring_times()
            self.vaos['scene'].render(moderngl.TRIANGLE_STRIP)
            # embers
            vp, _ = look_at(pos, fwd, fov, self.sw / self.sh)
            self.pbuf.write(embers(ts).tobytes())
            self.f_part.use(); ctx.clear()
            ctx.enable(moderngl.BLEND | moderngl.PROGRAM_POINT_SIZE)
            ctx.blend_func = moderngl.ONE, moderngl.ONE
            self.t_scene.use(0)
            self.set(self.part, viewProj=tuple(vp.T.astype('f4').flatten()), camPos=tuple(pos), resY=float(self.sh),
                     fovY=fov, focusD=focus, aperture=ap, sceneTex=0, res=(float(self.sw), float(self.sh)),
                     glow=0.35 + 0.4 * a + 0.25 * k)
            self.pvao.render(moderngl.POINTS)
            # accumulate scene + embers
            self.f_acc.use()
            for src in (self.t_scene, self.t_part):
                src.use(0)
                self.set(self.copy, src=0, w=1.0 / self.sub)
                self.vaos['copy'].render(moderngl.TRIANGLE_STRIP)
            ctx.disable(moderngl.BLEND)
        # depth of field (camera at frame centre time)
        pos, fwd, fov, focus, ap = camera(t)
        self.f_dof.use(); self.t_acc.use(0)
        self.set(self.dof, src=0, res=(float(self.sw), float(self.sh)), focusD=focus, aperture=ap)
        self.vaos['dof'].render(moderngl.TRIANGLE_STRIP)
        # bloom chain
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
        # grade to output size
        self.f_out.use(); self.t_dof.use(0); low.use(1)
        self.set(self.final, img=0, bloom=1, res=(float(W), float(H)), time=t, exposure=0.9, bloomK=0.22,
                 fadeIn=fade_in)
        self.vaos['final'].render(moderngl.TRIANGLE_STRIP)
        data = self.f_out.read(components=3)
        img = np.frombuffer(data, np.uint8).reshape(H, W, 3)[::-1]
        return img


def main():
    mode = sys.argv[1]
    if mode == 'frames':
        out = sys.argv[2]; times = [float(x) for x in sys.argv[3].split(',')]
        scale = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
        sub = int(sys.argv[5]) if len(sys.argv) > 5 else 3
        from PIL import Image
        e = Engine(scale, sub)
        os.makedirs(out, exist_ok=True)
        for tt in times:
            t0 = time.time()
            img = e.render(tt)
            Image.fromarray(img).save(os.path.join(out, f'still_{tt:05.2f}.png'))
            print(f'{tt:.2f}s rendered in {time.time() - t0:.2f}s', flush=True)
    elif mode == 'patch':                 # re-render fast-moving frames with more subframes, in place
        out = sys.argv[2]
        e = Engine(1.0, 3)
        N = int(round(DUR * FPS)); LOOPN = 12
        frame0 = e.render(0.0, sub=3).astype(np.float32)
        todo = [(f, min(16, max(3, math.ceil(blur_px(f / FPS) / 5.0)))) for f in range(N)]
        todo = [(f, s) for f, s in todo if s > 3]
        print('patching', len(todo), 'frames; subframes', sum(s for _, s in todo), flush=True)
        t_start = time.time()
        with open(out, 'r+b') as fh:
            for f, s in todo:
                img = e.render(f / FPS, sub=s)
                if f >= N - LOOPN:
                    w = (f - (N - LOOPN) + 1) / (LOOPN + 1); w = w * w * (3 - 2 * w)
                    img = (img.astype(np.float32) * (1 - w) + frame0 * w).round().astype(np.uint8)
                fh.seek(f * W * H * 3); fh.write(img.tobytes())
        print(f'patched in {time.time() - t_start:.1f}s', flush=True)
    elif mode == 'video':
        out = sys.argv[2]
        scale = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
        sub = int(sys.argv[4]) if len(sys.argv) > 4 else 3
        first_f = int(sys.argv[5]) if len(sys.argv) > 5 else 0
        last_f = int(sys.argv[6]) if len(sys.argv) > 6 else int(round(DUR * FPS))
        e = Engine(scale, sub)
        t_start = time.time()
        N = int(round(DUR * FPS)); LOOPN = 12
        frame0 = e.render(0.0).astype(np.float32)
        with open(out, 'wb') as fh:
            for f in range(first_f, last_f):
                img = e.render(f / FPS)
                if f >= N - LOOPN:            # dissolve the whiteout back into frame 0 so the reel loops
                    w = (f - (N - LOOPN) + 1) / (LOOPN + 1)
                    w = w * w * (3 - 2 * w)
                    img = (img.astype(np.float32) * (1 - w) + frame0 * w).round().astype(np.uint8)
                fh.write(img.tobytes())
                if f % 30 == 0:
                    print(f'frame {f} {time.time() - t_start:.0f}s', flush=True)
        print(f'done {last_f - first_f} frames in {time.time() - t_start:.1f}s', flush=True)


if __name__ == '__main__':
    main()
