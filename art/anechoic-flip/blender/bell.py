#!/usr/bin/env python3
"""ANECHOIC flip: one bell, one chain, two poses. Needs `pip install bpy opencv-python-headless`.

    python3 art/anechoic-flip/blender/bell.py strike|still OUT.png [scale percent] [samples]
"""
import sys
from math import cos, pi, radians, sin
from pathlib import Path

import bpy  # first: bmesh and mathutils come with it
import bmesh
import cv2
import numpy as np
from mathutils import Matrix, Vector

POSE, OUT = sys.argv[1], str(Path(sys.argv[2]).resolve())
PCT, SPP = int(sys.argv[3]) if len(sys.argv) > 3 else 100, int(sys.argv[4]) if len(sys.argv) > 4 else 160
ROOT = Path(__file__).resolve().parents[3]
SWING, EXTRA = (15.0, 7.0) if POSE == "strike" else (0.0, 0.0)   # chain lean, extra lean of the bell
PIVOT, REACH = Vector((-0.62, 0, 2.02)), 1.95                      # chain pivot, pivot to crown loop

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
rng = np.random.default_rng(34)


# ---------- helpers
def obj(name, verts, faces, mat, parent=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.validate()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); me.materials.append(mat); o.parent = parent
    return o


def lathe(profile, n=288):
    p = np.array(profile); a = np.linspace(0, 2 * pi, n, endpoint=False)
    v = [(r * cos(t), r * sin(t), z) for r, z in p for t in a]
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(p) - 1) for j in range(n)]
    return v, f


def tube(path, rad, n=20, closed=True):
    path = [Vector(p) for p in path]; m = len(path); v, f = [], []
    nrm = None
    for i, c in enumerate(path):
        t = (path[(i + 1) % m] - path[i - 1]).normalized() if closed or 0 < i < m - 1 else (path[min(i + 1, m - 1)] - path[max(i - 1, 0)]).normalized()
        if nrm is None:
            nrm = t.orthogonal().normalized()
        nrm = (nrm - t * nrm.dot(t)).normalized(); b = t.cross(nrm)
        r = rad[i] if hasattr(rad, "__len__") else rad
        v += [c + (nrm * cos(a) + b * sin(a)) * r for a in np.linspace(0, 2 * pi, n, endpoint=False)]
    for i in range(m if closed else m - 1):
        for j in range(n):
            k = (i + 1) % m
            f.append((i * n + j, i * n + (j + 1) % n, k * n + (j + 1) % n, k * n + j))
    return v, f


def smooth(pts, n):
    """Centripetal-ish Catmull-Rom through the profile points."""
    p = np.array(pts, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    for i in range(1, len(q) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(.5 * ((2 * q[i]) + (q[i + 1] - q[i - 1]) * t + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * t**2 + (3 * q[i] - q[i - 1] - 3 * q[i + 1] + q[i + 2]) * t**3))
    return np.array(out + [p[-1]])


# ---------- materials: object coordinates, so the patina rides with the bell and is identical in both poses
def metal(name, dark, light, rough, scale, bump, wear=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear()
    out, b = N.new("ShaderNodeOutputMaterial"), N.new("ShaderNodeBsdfPrincipled"); L.new(b.outputs[0], out.inputs[0])
    co = N.new("ShaderNodeTexCoord").outputs["Object"]

    def noise(sc, det, dist=0.0):
        k = N.new("ShaderNodeTexNoise"); L.new(co, k.inputs["Vector"])
        k.inputs["Scale"].default_value, k.inputs["Detail"].default_value, k.inputs["Distortion"].default_value = sc, det, dist
        return k.outputs[0]

    def ramp(src, stops):
        r = N.new("ShaderNodeValToRGB"); L.new(src, r.inputs[0]); e = r.color_ramp.elements
        while len(e) < len(stops):
            e.new(.5)
        for el, (p, c) in zip(e, stops):
            el.position, el.color = p, (*c, 1) if len(c) == 3 else c
        return r.outputs[0]

    mid = tuple((a + c) / 2 for a, c in zip(dark, light))
    col = ramp(noise(scale, 9, .6), [(.34, dark), (.50, mid), (.66, light)])
    if wear:                                                  # a breath of green in the low spots
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"
        L.new(ramp(noise(scale * .8 + 1.3, 8, 1.2), [(.58, (0, 0, 0)), (.76, (wear,) * 3)]), mx.inputs[0])
        L.new(col, mx.inputs[6]); mx.inputs[7].default_value = (.055, .085, .062, 1); col = mx.outputs[2]
    L.new(col, b.inputs["Base Color"]); b.inputs["Metallic"].default_value = 1
    L.new(ramp(noise(scale * 2.2, 8), [(.3, (rough[0],) * 3), (.7, (rough[1],) * 3)]), b.inputs["Roughness"])
    g = None
    for sc, st, di in ((19, bump, .02), (75, bump * 1.6, .006), (210, bump * 1.6, .002)):
        k = N.new("ShaderNodeBump"); k.inputs["Strength"].default_value, k.inputs["Distance"].default_value = st, di
        L.new(noise(sc, 6), k.inputs["Height"])
        if g:
            L.new(g, k.inputs["Normal"])
        g = k.outputs[0]
    L.new(g, b.inputs["Normal"])
    return m


def glow(name, c, s):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o, e = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value, e.inputs[1].default_value = (*c, 1), s; nt.links.new(e.outputs[0], o.inputs[0]); return m


BRONZE = metal("bronze", (.075, .050, .030), (.50, .315, .148), (.26, .46), 2.3, .13, .8)
GOLD = metal("emblem", (.72, .50, .23), (1.0, .76, .40), (.26, .34), 5, .03)
IRON = metal("iron", (.060, .046, .036), (.27, .20, .14), (.32, .52), 9, .22)

# ---------- the rig: pivot > chain; bell hangs from the crown
chain = bpy.data.objects.new("chain", None); S.collection.objects.link(chain)
chain.matrix_world = Matrix.Translation(PIVOT) @ Matrix.Rotation(radians(-SWING), 4, "Y")
crown = PIVOT + Vector((sin(radians(SWING)), 0, -cos(radians(SWING)))) * REACH
bell = bpy.data.objects.new("bell", None); S.collection.objects.link(bell)
bell.matrix_world = Matrix.Translation(crown) @ Matrix.Rotation(radians(-SWING - EXTRA), 4, "Y")

TOP = -0.20                                                    # top of the bell, below the loop's centre
H = 1.62
out_ = smooth([(1.0, 0), (1.012, .035), (.985, .10), (.925, .22), (.845, .38), (.755, .60), (.685, .86), (.645, 1.10), (.605, 1.30), (.525, 1.455), (.385, 1.555), (.20, 1.60), (.0005, 1.612)], 14)
z = out_[:, 1]
for c, w, h in ((.285, .016, .014), (.335, .010, .009), (1.215, .012, .011), (1.255, .007, .007)):   # cast bands
    out_[:, 0] += h * np.exp(-(((z - c) / w) ** 2))
dense = np.interp(np.linspace(0, 1, 900), np.linspace(0, 1, len(out_)), out_[:, 0]), np.interp(np.linspace(0, 1, 900), np.linspace(0, 1, len(out_)), out_[:, 1])
base = np.stack(dense, 1); zz = base[:, 1]
in_ = smooth([(.0005, 1.50), (.34, 1.46), (.50, 1.34), (.555, 1.10), (.60, .86), (.665, .60), (.745, .38), (.82, .20), (.875, .08), (.915, .015), (.955, -.012), (1.0, 0)], 14)
v, f = lathe(np.vstack([in_, base[1:]]))
obj("body", [(x, y, q + TOP - H) for x, y, q in v], f, BRONZE, bell)
r_at = lambda q: np.interp(q, zz, base[:, 0])

# crown loop (faces the camera) on a cast collar
a = np.linspace(0, 2 * pi, 72, endpoint=False)
v, f = tube([(.165 * cos(t), 0, -.045 + (.175 if sin(t) > 0 else .22) * sin(t)) for t in a], [.062 + .022 * max(0, -sin(t)) for t in a], 28)
obj("loop", v, f, BRONZE, bell)
v, f = lathe(smooth([(.30, 1.565), (.255, 1.60), (.20, 1.625), (.12, 1.64), (.0005, 1.645)], 8), 96)
obj("collar", [(x, y, q + TOP - H) for x, y, q in v], f, BRONZE, bell)

# emblem: the official flat mark, cast on the shoulder and wrapped to the curve
png = cv2.imread(str(ROOT / "assets/brand/flat/ndch_mark_flat_black_2048.png"), cv2.IMREAD_UNCHANGED)
mask = (png[..., 3] > 127).astype(np.uint8)
ys, xs = np.nonzero(mask); cx, cy, wid = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2, xs.max() - xs.min()
cu = bpy.data.curves.new("mark", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; EW, EZ = .50, .93
for c in cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)[0]:
    c = cv2.approxPolyDP(c, 1.4, True)[:, 0]
    if len(c) < 8:
        continue
    sp = cu.splines.new("POLY"); sp.points.add(len(c) - 1); sp.use_cyclic_u = True
    for p, (x, y) in zip(sp.points, c):
        p.co = ((x - cx) / wid * EW, -(y - cy) / wid * EW * 1.06, 0, 1)
cu.extrude, cu.bevel_depth, cu.bevel_resolution = .007, .006, 3
tmp = bpy.data.objects.new("mark", cu); S.collection.objects.link(tmp); bpy.context.view_layer.update()
me = bpy.data.meshes.new_from_object(tmp); bpy.data.objects.remove(tmp)
bm = bmesh.new(); bm.from_mesh(me)
for axis in (0, 1):
    for q in np.linspace(-EW * .6, EW * .6, 36):
        co, no = [0, 0, 0], [0, 0, 0]; co[axis], no[axis] = q, 1
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no)
for vt in bm.verts:
    x, y, d = vt.co; q = EZ + y; r = float(r_at(q)) + d + .006; t = -pi / 2 + x / float(r_at(q))
    vt.co = (r * cos(t), r * sin(t), q + TOP - H)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
em = bpy.data.objects.new("emblem", me); S.collection.objects.link(em); me.materials.append(GOLD); em.parent = bell
for p in me.polygons:
    p.use_smooth = False

# clapper: hinged inside; on the strike the ball rests on the left inner lip
L_, BALL, HINGE = 1.62, .165, TOP - H + 1.44
lean = -radians(26.8) if POSE == "strike" else 0.0             # within the bell
clap = bpy.data.objects.new("clapper", None); S.collection.objects.link(clap); clap.parent = bell
clap.matrix_local = Matrix.Translation((0, 0, HINGE)) @ Matrix.Rotation(-lean, 4, "Y")
v, f = lathe(smooth([(.0005, 0), (.036, -.02), (.034, -.7), (.040, -1.2), (.062, -1.39), (.118, -1.50), (BALL, -L_), (.140, -1.72), (.075, -1.785), (.0005, -1.80)], 12), 96)
obj("tongue", v, f, BRONZE, clap)

# chain: real interlocking links, each turned a quarter from the last; the lowest passes through the loop
WIRE, HALF, WID = .034, .108, .064
a = np.linspace(0, 2 * pi, 64, endpoint=False)
link = [(WID * cos(t), 0, (HALF - WID) * (1 if sin(t) >= 0 else -1) + WID * sin(t)) for t in a]
v, f = tube(link, WIRE, 18)
pitch = 2 * (HALF - WIRE) + .012
z0 = -REACH + .13 + .062 - .062 - .03 + HALF - WIRE - .012     # bottom arc of the lowest link under the loop's top bar
lm = obj("link0", v, f, IRON, chain); mesh = lm.data
for i in range(22):
    o = lm if i == 0 else bpy.data.objects.new(f"link{i}", mesh)
    if i:
        S.collection.objects.link(o); o.parent = chain
    o.matrix_local = Matrix.Translation((0, 0, z0 + i * pitch)) @ Matrix.Rotation(radians(90 if i == 0 else 45 if i % 2 else -45) + radians(rng.normal(0, 4)), 4, "Z") @ Matrix.Rotation(radians(rng.normal(0, 1.2)), 4, "Y")

bpy.context.view_layer.update()

# ---------- light: one warm key from the upper left, a low rim from the right, black everywhere else
def area(name, loc, at, size, power, col):
    d = bpy.data.lights.new(name, "AREA"); d.shape = "RECTANGLE"; d.size, d.size_y = size; d.energy = power; d.color = col
    o = bpy.data.objects.new(name, d); S.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False


area("key", (-3.6, -3.4, 2.6), (-.4, 0, -.7), (1.0, 2.6), 330, (1, .87, .70))
area("front", (.6, -6.0, -1.2), (-.2, 0, -.8), (2.4, 2.4), 105, (1, .88, .74))
area("rim", (3.6, 1.6, .4), (-.2, 0, -.9), (.6, 3.2), 120, (1, .80, .58))
area("lip", (-.2, -1.7, -5.0), (-.2, .2, -1.8), (3.4, .7), 130, (1, .82, .60))
area("left", (-4.2, 1.5, -.4), (-.4, 0, -1.0), (.5, 3.0), 120, (1, .84, .64))
area("under", (.5, -3.6, -4.0), (-.1, .5, -1.6), (2.2, 1.0), 150, (1, .80, .58))
W = bpy.data.worlds.new("w"); S.world = W; W.use_nodes = True; W.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)

if POSE == "strike":
    hit = bell.matrix_world @ Vector((-.90, -.03, TOP - H + .005))
    # The burst lights the metal: one flash at the contact, one from the body of the spray onto the outer lip.
    for nm, off, en, sz in (("flash", (.03, -.16, -.07), 20, .03), ("spray", (-.26, -.42, .06), 48, .14), ("mouth", (.04, -.30, -.20), 22, .10)):
        d = bpy.data.lights.new(nm, "POINT"); d.energy, d.color, d.shadow_soft_size = en, (1, .50, .16), sz
        o = bpy.data.objects.new(nm, d); S.collection.objects.link(o); o.location = hit + Vector(off); o.visible_camera = False
    hot, warm, dim = glow("hot", (1, .58, .20), 6), glow("warm", (1, .42, .10), 4), glow("dim", (1, .30, .05), 2)
    out_dir = Vector((-.80, -.22, -.42)).normalized()
    for i in range(105):                                       # thin, straight-thrown, tapered metal sparks
        u = (out_dir + Vector(rng.normal(0, .62, 3))).normalized()
        if u.dot(out_dir) < .25:
            continue
        near, ln = .012 + abs(rng.normal(0, .15)), .02 + rng.exponential(.07)
        g = Vector((0, 0, -.55))
        pos = lambda s: hit + Vector((-.055, -.05, -.04)) + u * s + g * s * s
        r = rng.uniform(.0012, .0027) * (1.25 if near < .1 else .85)
        pts = [pos(near + ln * k / 7) for k in range(8)]
        v, f = tube(pts, [r * (.15 + .85 * (k / 7) ** .7) * (1 if k < 7 else .3) for k in range(8)], 6, False)
        obj(f"spark{i}", v, f, hot if near < .07 else warm if near < .20 else dim)
    for i in range(46):                                        # a few loose grains further out
        u = (out_dir + Vector(rng.normal(0, .6, 3))).normalized(); s = .12 + abs(rng.normal(0, .17))
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rng.uniform(.0022, .005), location=hit + u * s + Vector((0, 0, -.5 * s * s)))
        bpy.context.object.data.materials.append(warm if s < .4 else dim)

# ---------- camera: locked, identical in both poses, a little below the lip
cam = bpy.data.cameras.new("cam"); co = bpy.data.objects.new("cam", cam); S.collection.objects.link(co); S.camera = co
aim, D, el = Vector((0, 0, -.42)), 17.0, radians(-21)
co.location = aim + Vector((0, -D * cos(el), D * sin(el)))
co.rotation_euler = (aim - co.location).to_track_quat("-Z", "Y").to_euler()
cam.sensor_fit, cam.sensor_height = "VERTICAL", 24.0; cam.lens = 24.0 * D / 6.2

r = S.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, PCT
cy = S.cycles; cy.device, cy.samples, cy.use_denoising, cy.denoiser = "CPU", SPP, True, "OPENIMAGEDENOISE"
cy.max_bounces, cy.glossy_bounces, cy.sample_clamp_indirect = 6, 5, 6; cy.use_adaptive_sampling, cy.adaptive_threshold = True, .015
S.view_settings.view_transform, S.view_settings.look = "AgX", "AgX - Medium High Contrast"
r.image_settings.file_format, r.image_settings.color_depth, r.filepath = "PNG", "16", OUT
bpy.ops.render.render(write_still=True)
