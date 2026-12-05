"""FREQ engine v2, song-length build (FREQ 004 first): engine2's locked look driven by chor004 + cam004 on the song clock.

Patches engine2 in place (rig.pose, rig.stair_glow, the env, the hem simulation, the camera) and overrides
render() for the song's flash, beam and ring ignitions.  chunkrender: --engine engine3
usage: python engine3.py frames OUTDIR t1,t2,... [scale] [sub]
"""
import hashlib, json, math, os, sys, time
import numpy as np
import moderngl
import engine as E

HERE = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.environ.get('F004_ENV', os.path.join(HERE, '..', '..', 'freq', 'tracks', '004_I_TAKE_CARE_OF_MYSELF', 'prep', 'env.json'))
E.ENV = json.load(open(ENV_PATH))
# F004_ASPECT=h renders the native 16:9 plate (1920x1080); the lens widens by F004_HFOV (tan scale) so the
# figure keeps room around it in the wider frame.
ASPECT = os.environ.get('F004_ASPECT', 'v')
HFOV = float(os.environ.get('F004_HFOV', '1.0'))
if ASPECT == 'h':
    E.W, E.H = 1920, 1080
import rig
import engine2 as E2
import chor004 as C
import cam004 as CAM

rig.pose = C.pose
rig.stair_glow = C.stair_glow
W, H, FPS = E2.W, E2.H, E2.FPS
DUR = E2.DUR = C.DUR
env = E2.env


def _resim_hem():
    t0 = E2._SIM_T0
    n = int((DUR + 1.5 - t0) / E2._SIM_DT)
    key = hashlib.sha1((open(os.path.join(HERE, 'chor004.py')).read() + open(os.path.join(HERE, 'body004.py')).read()
                        + str(n)).encode()).hexdigest()[:12]
    cache = os.path.join(HERE, f'.hem_{key}.npy')
    if os.path.exists(cache):
        return n, np.load(cache)
    k, c = 70.0, 2 * math.sqrt(70.0) * 0.32
    out = np.zeros((n, 3))
    P = C.pose(t0)
    w, rest = E2._waist_rest(P)
    x, v = rest.copy(), np.zeros(3)
    wprev = w
    for i in range(n):
        t = t0 + i * E2._SIM_DT
        P = C.pose(t)
        w, rest = E2._waist_rest(P)
        if np.linalg.norm(w - wprev) > 0.3:          # teleport under the whiteout: start the hem at rest
            x, v = rest.copy(), np.zeros(3)
        wprev = w
        a = -k * (x - rest) - c * v
        v = v + a * E2._SIM_DT
        x = x + v * E2._SIM_DT
        d = x - w
        x = w + d / (np.linalg.norm(d) + 1e-9) * E2.HEM_L
        out[i] = x
    np.save(cache, out)
    return n, out


E2._sim_n, E2.HEM = _resim_hem()
if ASPECT == 'h':
    def camera_full(t, _cf=CAM.camera_full):
        pos, fwd, up, fov, focus, ap = _cf(t)
        return pos, fwd, up, 2 * math.atan(math.tan(fov / 2) * HFOV), focus, ap
else:
    camera_full = CAM.camera_full
E2.camera_full = camera_full
subframes_for = E2.subframes_for


class Engine3(E2.Engine2):
    def render(self, t, fade_in=1.0, sub=None):
        ctx = self.ctx
        nsub = sub or self.sub
        self.f_acc.use(); ctx.clear(0, 0, 0, 0)
        shutter = 0.5 / FPS
        for s in range(nsub):
            ts = t + (s + 0.5) / nsub * shutter - shutter / 2 if nsub > 1 else t
            pos, fwd, up, fov, focus, ap = camera_full(ts)
            k, b, v, a = env('kick', ts), env('bass', ts), env('vocal', ts), env('air', ts)
            flash = C.flash(ts)
            beam = C.beam_base(ts) + 0.30 * k + 0.08 * b
            ctx.disable(moderngl.BLEND)
            self.f_scene.use(); ctx.clear()
            sp, sg = E2.stair_uniforms(ts)
            self.set(self.scene, res=(float(self.sw), float(self.sh)), time=ts, camPos=tuple(pos), camFwd=tuple(fwd),
                     camUp=tuple(up), fovY=fov, kick=k, bass=b, vocal=v, air=a, beamI=beam, flash=flash,
                     jitter=float(s) + t * 7.31, **E2.figure_uniforms(ts, b, k))
            self.scene['ringT'].value = [float(x) for x in C.ring_times(ts)]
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
        self.set(self.final, img=0, bloom=1, res=(float(W), float(H)), time=t, exposure=0.85, bloomK=0.22, fadeIn=fade_in, punch=0.45)
        self.vaos['final'].render(moderngl.TRIANGLE_STRIP)
        data = self.f_out.read(components=3)
        return np.frombuffer(data, np.uint8).reshape(H, W, 3)[::-1]


Engine2 = Engine3


def main():
    out = sys.argv[2]; times = [float(x) for x in sys.argv[3].split(',')]
    scale = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
    sub = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    from PIL import Image
    e = Engine3(scale, sub)
    os.makedirs(out, exist_ok=True)
    for tt in times:
        t0 = time.time()
        img = e.render(tt, sub=sub)
        Image.fromarray(img).save(os.path.join(out, f'still_{tt:06.2f}.png'))
        print(f'{tt:.2f}s rendered in {time.time() - t0:.2f}s', flush=True)


if __name__ == '__main__':
    main()
