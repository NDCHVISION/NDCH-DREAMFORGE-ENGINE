#!/usr/bin/env python3
"""ANECHOIC toll: the flip's bell, swinging. Renders the frames make_toll.py cuts together.

    python3 art/anechoic-flip/blender/toll.py OUTDIR [scale percent] [samples] [frame,frame,...]

30 fps. Frames 0-65 are one full swing (hits at 0 and 33). 66-86 are the third hit, with fewer sparks.
"still" is the bell at rest. Everything after 86 reuses 21-32, so only 88 frames are ever rendered.
"""
import sys
from math import cos, exp, pi, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUTDIR = Path(sys.argv[1]).resolve(); OUTDIR.mkdir(parents=True, exist_ok=True)
PCT, SPP = int(sys.argv[2]) if len(sys.argv) > 2 else 100, int(sys.argv[3]) if len(sys.argv) > 3 else 40
WANT = sys.argv[4].split(",") if len(sys.argv) > 4 else ["still"] + [str(i) for i in range(87)]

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
LEAN, EXTRA, LIP = 12.5, 6.0, 26.8

# camera: centred under the pivot, pulled back so the full swing stays in frame, bell high to leave room for the line
co, cam = S.camera, S.camera.data
aim = Vector((PIVOT.x, 0, -.98)); D, el = 17.0, radians(-21)
co.location = aim + Vector((0, -D * cos(el), D * sin(el)))
co.rotation_euler = (aim - co.location).to_track_quat("-Z", "Y").to_euler()
cam.lens = 24.0 * D / 7.25
S.render.use_persistent_data = True


def pose(f):
    """Right apex on frame 0. The clapper drags behind, lands on the trailing lip at each apex and rebounds."""
    k, u = divmod(f / HALF, 1); side = 1 if int(k) % 2 == 0 else -1
    a = cos(pi * f / HALF); t = u * HALF / FPS
    shiver = .35 * exp(-t / .10) * sin(2 * pi * 8 * t) * side         # the rim gives a little when it is struck
    s = 1 - .15 * sin(pi * u / .18) if u < .18 else 1 - 2 * ((u - .18) / .82) ** 1.25
    return LEAN * a, EXTRA * a + shiver, -LIP * s * side


def place(sw, ex, rel):
    chain.matrix_world = Matrix.Translation(PIVOT) @ Matrix.Rotation(radians(-sw), 4, "Y")
    crown = PIVOT + Vector((sin(radians(sw)), 0, -cos(radians(sw)))) * REACH
    bell.matrix_world = Matrix.Translation(crown) @ Matrix.Rotation(radians(-sw - ex), 4, "Y")
    clap.matrix_local = Matrix.Translation((0, 0, HINGE)) @ Matrix.Rotation(-radians(rel), 4, "Y")
    bpy.context.view_layer.update()


# sparks: thrown once per hit, then only gravity, drag and cooling
def burst(side, n, seed):
    r = np.random.default_rng(seed); d = Vector((-.80 * side, -.22, -.30)).normalized(); out = []
    while len(out) < n:
        u = (d + Vector(r.normal(0, .58, 3))).normalized()
        if u.dot(d) > .25:
            out.append((u * float(.8 + 6.2 * r.random() ** 1.6), float(r.uniform(.16, .62)), float(r.uniform(.0011, .0025))))
    place(*pose(0 if side > 0 else HALF))
    return bell.matrix_world @ Vector((-.90 * side, -.03, TOP - H + .005)) + Vector((-.055 * side, -.05, -.04)), out


HITS = [(0, 1, *burst(1, 120, 34)), (HALF, .5, *burst(-1, 60, 35)), (2 * HALF, .5, *burst(1, 60, 36))]
MATS = [g["glow"](f"c{i}", c, s) for i, (c, s) in enumerate([((1, .60, .24), 7), ((1, .44, .12), 4.5), ((1, .30, .05), 2.2), ((.9, .16, .02), .9)])]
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
        first = .085 if start == 0 else .035                           # frame 0 already shows the burst open
        age = (f - start) / FPS + first
        if f < start or age > .75:
            continue
        side = 1 if start != HALF else -1
        for o, off, en in LAMPS:                                       # a short glow that dies smoothly, never a strobe
            o.data.energy = en * power * exp(-(age - first) / .11); o.location = origin + Vector((off[0] * side, off[1], off[2]))
        at = lambda v, t: origin + v * ((1 - exp(-2.2 * t)) / 2.2) + Vector((0, 0, -2.6 * t * t))
        for v, life, r in parts:
            if age > life:
                continue
            q = age / life; tail = min(.048 * (1 - .4 * q), .96 * age); pts = [at(v, max(0, age - tail * (1 - k / 5))) for k in range(6)]
            rad = [r * (1 - .6 * q) * (.12 + .88 * (k / 5) ** .7) * (1 if k < 5 else .35) for k in range(6)]
            vs, fs = g["tube"](pts, rad, 6, False)
            live.append(g["obj"]("spark", vs, fs, MATS[min(3, int(q * 4))]))


# the swing is keyed so Cycles can blur it; the sparks are drawn as streaks already
for f in range(-1, 89):
    place(*pose(f))
    for o in (chain, bell, clap):
        o.keyframe_insert("location", frame=f + 10); o.keyframe_insert("rotation_euler", frame=f + 10)
place(0, 0, 0)
for f in (199, 200, 201):
    for o in (chain, bell, clap):
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
S.render.use_motion_blur, S.render.motion_blur_shutter = True, .42

for w in WANT:
    out = OUTDIR / (f"{w}.png" if w == "still" else f"{int(w):03d}.png")
    if out.exists():
        continue
    if w == "still":
        S.frame_set(200); sparks(10**6)
    else:
        S.frame_set(int(w) + 10); sparks(int(w))
    S.cycles.seed = 0 if w == "still" else int(w)
    S.render.filepath = str(out); bpy.ops.render.render(write_still=True)
