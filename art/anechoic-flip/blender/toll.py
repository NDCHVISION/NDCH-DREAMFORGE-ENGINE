#!/usr/bin/env python3
"""ANECHOIC toll: the flip's bell, swinging. Renders the frames make_toll.py cuts together.

    python3 art/anechoic-flip/blender/toll.py OUTDIR [scale percent] [samples] [frame,frame,...]

30 fps. Frames 0-98 are the swing (hits at 0, 33, 66), losing a little height each time. "still" is the bell at rest,
in a tighter shot and 15% larger, so the cut at frame 99 reads as an edit and not as the rig snapping back.
"""
import sys
from math import cos, exp, pi, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUTDIR = Path(sys.argv[1]).resolve(); OUTDIR.mkdir(parents=True, exist_ok=True)
PCT, SPP = int(sys.argv[2]) if len(sys.argv) > 2 else 100, int(sys.argv[3]) if len(sys.argv) > 3 else 40
WANT = sys.argv[4].split(",") if len(sys.argv) > 4 else ["still"] + [str(i) for i in range(99)]

# Same model, metal and lights as the slides: run bell.py's scene in its still pose, without its sparks or its render.
src = (HERE / "bell.py").read_text()
scene, rest = src.split('\nif POSE == "strike":\n    hit', 1)
camera = "# ---------- camera" + rest.split("# ---------- camera", 1)[1].rsplit("bpy.ops.render.render", 1)[0]
sys.argv = ["bell.py", "still", str(OUTDIR / "x.png"), str(PCT), str(SPP)]
g = {"__file__": str(HERE / "bell.py"), "__name__": "bell"}
exec(compile(scene, "bell.py", "exec"), g); exec(compile(camera, "bell.py", "exec"), g)
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

S, chain, bell, clap = g["S"], g["chain"], g["bell"], g["clap"]
PIVOT, REACH, TOP, H, HINGE = g["PIVOT"], g["REACH"], g["TOP"], g["H"], g["HINGE"]
FPS, HALF = 30, 33                                                    # one toll every 1.1 s: a heavy bell, not a handbell
LEAN, EXTRA, LIP = 12.5, 6.0, 28.1                                   # at 28.1 degrees the ball touches the inside of the lip

# camera: centred under the pivot, pulled back so the full swing stays in frame, bell high to leave room for the line
co, cam = S.camera, S.camera.data
D, el = 17.0, radians(-21)


def frame_up(z, view):
    aim = Vector((PIVOT.x, 0, z)); co.location = aim + Vector((0, -D * cos(el), D * sin(el)))
    co.rotation_euler = (aim - co.location).to_track_quat("-Z", "Y").to_euler()
    cam.lens = 24.0 * D / view


frame_up(-1.055, 7.55)
S.render.use_persistent_data = True


def pose(f):
    """Right apex on frame 0. The clapper drags behind, lands on the trailing lip at each apex and rebounds."""
    k, u = divmod(f / HALF, 1); side = 1 if int(k) % 2 == 0 else -1
    amp = 1 - .05 * f / HALF; a = amp * cos(pi * f / HALF); late = amp * cos(pi * (f - 1.6) / HALF); t = u * HALF / FPS
    shiver = .35 * exp(-t / .10) * sin(2 * pi * 8 * t) * side         # the rim gives a little when it is struck
    s = 1 - .15 * sin(pi * u / .18) if u < .18 else 1 - 2 * ((u - .18) / .82) ** 1.25
    bow = .062 * amp * sin(pi * f / HALF) + .012 * exp(-t / .12) * sin(2 * pi * 6 * t) * side
    return LEAN * a, EXTRA * late + shiver, -LIP * s * side, bow      # the bell trails the chain, and the chain bows behind the swing


LINKS = [(o, o.matrix_local.copy()) for o in S.objects if o.name.startswith("link")]


def place(sw, ex, rel, bow=0.0):
    chain.matrix_world = Matrix.Translation(PIVOT) @ Matrix.Rotation(radians(-sw), 4, "Y")
    crown = PIVOT + Vector((sin(radians(sw)), 0, -cos(radians(sw)))) * REACH
    bell.matrix_world = Matrix.Translation(crown) @ Matrix.Rotation(radians(-sw - ex), 4, "Y")
    clap.matrix_local = Matrix.Translation((0, 0, HINGE)) @ Matrix.Rotation(-radians(rel), 4, "Y")
    for o, m in LINKS:
        q = -m.translation.z / REACH; on = 0 < q < 1
        d, tilt = (bow * sin(pi * q), -bow * pi / REACH * cos(pi * q)) if on else (0, bow * pi / REACH * (1 if q >= 1 else -1))
        o.matrix_local = Matrix.Translation((d, 0, m.translation.z)) @ Matrix.Rotation(tilt, 4, "Y") @ m.to_3x3().to_4x4()
    bpy.context.view_layer.update()


# sparks: thrown once per hit, then only gravity, drag and cooling
def burst(side, n, seed):
    r = np.random.default_rng(seed); d = Vector((-.84 * side, -.34, -.12)).normalized(); out = []
    while len(out) < n:
        u = (d + Vector(r.normal(0, .58, 3))).normalized()
        if u.dot(d) > .35:
            out.append((u * float(.6 + 5.4 * r.random() ** 1.5), float(r.uniform(.16, .46)), float(r.uniform(.0010, .0024))))
    place(*pose({34: 0, 35: HALF, 36: 2 * HALF}[seed]))
    return bell.matrix_world @ Vector((-.945 * side, -.05, TOP - H - .022)), out      # where the ball meets the lip


HITS = [(0, 1, *burst(1, 84, 34)), (HALF, .85, *burst(-1, 64, 35)), (2 * HALF, .75, *burst(1, 54, 36))]
MATS = [g["glow"](f"c{i}", c, s) for i, (c, s) in enumerate([((1, .66, .30), 14), ((1, .46, .13), 8), ((1, .30, .05), 3.6), ((.9, .15, .02), 1.3)])]
LAMPS = []
for nm, off, en, sz in (("flash", (.03, -.16, -.07), 20, .03), ("spray", (-.26, -.42, .06), 48, .14), ("mouth", (.04, -.30, -.20), 22, .10)):
    d = bpy.data.lights.new(nm, "POINT"); d.color, d.shadow_soft_size = (1, .50, .16), sz
    o = bpy.data.objects.new(nm, d); S.collection.objects.link(o); o.visible_camera = False; LAMPS.append((o, off, en))
live = []


def sparks(f):
    for o in live:
        bpy.data.objects.remove(o)
    live.clear()
    for o, _, _ in LAMPS:
        o.data.energy = 0
    for start, power, origin, parts in HITS:
        first = .085 if start == 0 else .085                           # frame 0 already shows the burst open
        age = (f - start) / FPS + first
        if f < start or age > .75:
            continue
        side = 1 if start != HALF else -1
        for o, off, en in LAMPS:                                       # a short glow that dies smoothly, never a strobe
            o.data.energy = en * power * exp(-(age - first) / .11); o.location = origin + Vector((off[0] * side, off[1], off[2]))
        at = lambda v, t: origin + v * ((1 - exp(-4.0 * t)) / 4.0) + Vector((0, 0, -5.6 * t * t))
        for v, life, r in parts:
            if age > life:
                continue
            q = age / life; tail = min(.050 + .030 * q, .96 * age); pts = [at(v, max(0, age - tail * (1 - k / 9))) for k in range(10)]   # long enough to show the fall
            rad = [r * (1 - .6 * q) * (.10 + .90 * (k / 9) ** .8) * (1 if k < 9 else .35) for k in range(10)]
            vs, fs = g["tube"](pts, rad, 6, False)
            live.append(g["obj"]("spark", vs, fs, MATS[min(3, int(q * 4))]))


# the swing is keyed so Cycles can blur it; the sparks are drawn as streaks already
for f in range(-1, 101):
    place(*pose(f))
    for o in (chain, bell, clap, *(l for l, _ in LINKS)):
        o.keyframe_insert("location", frame=f + 10); o.keyframe_insert("rotation_euler", frame=f + 10)
place(0, 0, 0)
for f in (199, 200, 201):
    for o in (chain, bell, clap, *(l for l, _ in LINKS)):
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
S.render.use_motion_blur, S.render.motion_blur_shutter = True, .42

for w in WANT:
    out = OUTDIR / (f"{w}.png" if w == "still" else f"{int(w):03d}.png")
    if out.exists():
        continue
    if w == "still":
        S.frame_set(200); sparks(10**6); frame_up(-1.164, 6.6); S.render.resolution_percentage = round(PCT * 1.1)
    else:
        S.frame_set(int(w) + 10); sparks(int(w)); frame_up(-1.055, 7.55); S.render.resolution_percentage = PCT
    S.cycles.seed = 0 if w == "still" else int(w)
    S.render.filepath = str(out); bpy.ops.render.render(write_still=True)
