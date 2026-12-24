"""REALMS 002B . SOVEREIGN: Blender look test, the gallery storm moment (shot 24, gallery_brace, 4:20.3).

One scene, built in code, rendered in several looks so they can be compared on the same frame.
Run:  blender -b -noaudio --python storm.py -- LOOK OUT.png [frame] [res_pct] [samples]
LOOK: photo | anime | dream   ("painted" is made from the photo render in post, see post.py)
Frame is the shot's local frame at 24 fps (0 = 4:20.3, the downbeat of chorus 2). The scene is deterministic.
Free and code only: Blender 4.0 Cycles on CPU, no generation credits. Stand-in keeper: three.js Xbot (MIT) with a
coat and peaked cap built here, no hood; the production keeper is Alex (Mixamo), kept out of git.
"""
import bpy, bmesh, math, random, sys, os
from mathutils import Vector, Euler, Matrix

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
LOOK = argv[0] if argv else 'photo'
OUT = argv[1] if len(argv) > 1 else f'/tmp/{LOOK}.png'
FRAME = int(argv[2]) if len(argv) > 2 else 0
RES = int(argv[3]) if len(argv) > 3 else 100
SAMPLES = int(argv[4]) if len(argv) > 4 else 0
W, H = (int(os.environ.get('W', 1080)), int(os.environ.get('H', 1920)))
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 24
BPM = 78.0
BEAT = 60.0 / BPM
T = FRAME / FPS                     # seconds into the shot
rng = random.Random(2002)

# ---------------------------------------------------------------- clean slate
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, RES
sc.render.fps = FPS
sc.render.film_transparent = False
sc.view_settings.view_transform = 'AgX' if LOOK != 'anime' else 'Standard'
try:
    sc.view_settings.look = 'AgX - Punchy' if LOOK == 'dream' else 'AgX - Base Contrast'
except TypeError:
    pass
sc.cycles.use_denoising = False
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 4
sc.cycles.transparent_max_bounces = 16
sc.cycles.volume_bounces = 0
sc.cycles.volume_step_rate = 4.0
sc.cycles.caustics_reflective = False
sc.cycles.caustics_refractive = False
sc.cycles.sample_clamp_indirect = 4.0
sc.cycles.sample_clamp_direct = 8.0
if os.environ.get('NOTREE'): sc.cycles.use_light_tree = False
sc.cycles.samples = SAMPLES or {'photo': 48, 'anime': 12, 'dream': 32}[LOOK]
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.04
sc.render.threads_mode = 'AUTO'

# ---------------------------------------------------------------- storm clock (shared by every look)
# Chorus 2 opens at 4:20.3: storm 0.92. A strike lands on the first downbeat (frame 0) and again 4 bars later.
STRIKES = [0.0, BEAT * 16]
def flash(t):
    f = 0.0
    for s in STRIKES:
        d = t - s
        if 0 <= d < 0.6:
            f = max(f, math.exp(-d * 9) * (1.0 if d < 0.05 or 0.12 < d < 0.17 else 0.55))
    return f
FL = flash(T)
LENS_PERIOD = BEAT * 16                       # one full turn per 4 bars: a beam passes every bar (4 panels)
BEAM0 = math.radians(float(os.environ.get('BEAM0', 0)))   # beam 0's heading at the downbeat, relative to the camera's side
LENS_A = 2 * math.pi * T / LENS_PERIOD

KA = math.radians(-28)                     # where he stands on the gallery (radians, 0 = +x)
CA = KA + math.radians(float(os.environ.get('CA', 34)))
LENS_A += CA + BEAM0

# ---------------------------------------------------------------- helpers
def link(ob):
    sc.collection.objects.link(ob); return ob

def mesh_ob(name, build):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); build(bm); bm.to_mesh(me); bm.free()
    return link(bpy.data.objects.new(name, me))

def nodes_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    return m, nt, out

TOON = LOOK == 'anime'
DREAM = LOOK == 'dream'

def surf(name, color, rough=0.6, metal=0.0, spec=0.3, emis=None, emis_s=0.0, alpha=1.0, trans=0.0, ior=1.45, shade_band=None):
    """One material per surface; the anime look swaps every PBR surface for a two-band toon diffuse + flat shadow tint."""
    m, nt, out = nodes_mat(name)
    if TOON:
        t = nt.nodes.new('ShaderNodeBsdfToon'); t.component = 'DIFFUSE'; t.inputs['Size'].default_value = shade_band or 0.62
        t.inputs['Smooth'].default_value = 0.0; t.inputs['Color'].default_value = (*color, 1)
        amb = nt.nodes.new('ShaderNodeEmission'); amb.inputs[0].default_value = (color[0] * 0.04 + 0.006, color[1] * 0.035 + 0.005, color[2] * 0.06 + 0.018, 1)
        add = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(t.outputs[0], add.inputs[0]); nt.links.new(amb.outputs[0], add.inputs[1])
        last = add
        if emis is not None and emis_s > 0:
            e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*emis, 1); e.inputs[1].default_value = emis_s
            a2 = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(last.outputs[0], a2.inputs[0]); nt.links.new(e.outputs[0], a2.inputs[1]); last = a2
        if alpha < 1:
            tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = alpha
            nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(last.outputs[0], mx.inputs[2]); last = mx
        nt.links.new(last.outputs[0], out.inputs[0])
        return m
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value = (*color, 1); p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    p.inputs['Specular IOR Level'].default_value = spec
    p.inputs['IOR'].default_value = ior
    if trans: p.inputs['Transmission Weight'].default_value = trans
    if emis is not None:
        p.inputs['Emission Color'].default_value = (*emis, 1); p.inputs['Emission Strength'].default_value = emis_s
    p.inputs['Alpha'].default_value = alpha
    nt.links.new(p.outputs[0], out.inputs[0])
    if alpha < 1: m.blend_method = 'BLEND'
    return m

def emit_mat(name, color, strength, alpha=1.0, facing=None):
    m, nt, out = nodes_mat(name)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*color, 1); e.inputs[1].default_value = strength
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    if facing is not None:
        lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = facing
        inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
        nt.links.new(lw.outputs['Facing'], inv.inputs[1])
        mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = alpha
        nt.links.new(inv.outputs[0], mul.inputs[0]); nt.links.new(mul.outputs[0], mx.inputs[0])
    else:
        mx.inputs[0].default_value = alpha
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    return m

def assign(ob, m):
    ob.data.materials.clear(); ob.data.materials.append(m); return ob

def ring_ob(name, r_in, r_out, z0, z1, seg=64):
    def b(bm):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r_out, radius2=r_out, depth=z1 - z0)
        bmesh.ops.translate(bm, vec=(0, 0, (z0 + z1) / 2), verts=bm.verts)
    o = mesh_ob(name, b)
    if r_in > 0:
        def c(bm):
            bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r_in, radius2=r_in, depth=(z1 - z0) + 0.2)
            bmesh.ops.translate(bm, vec=(0, 0, (z0 + z1) / 2), verts=bm.verts)
        hole = mesh_ob(name + '_cut', c); hole.display_type = 'WIRE'; hole.hide_render = True
        md = o.modifiers.new('cut', 'BOOLEAN'); md.object = hole; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
    return o

def smooth(ob):
    for p in ob.data.polygons: p.use_smooth = True
    return ob

# ---------------------------------------------------------------- palette (REALMS 002: violet night, gold only from the lamp)
GOLD = (1.0, 0.62, 0.24)
VIOLET_SKY = (0.035, 0.028, 0.075) if not DREAM else (0.09, 0.03, 0.16)
STONE = (0.62, 0.60, 0.58)
IRON = (0.035, 0.035, 0.04)
BRASS = (0.78, 0.55, 0.22)

# ---------------------------------------------------------------- the tower, gallery and lantern (Fastnet-like granite tower)
tower = mesh_ob('tower', lambda bm: (bmesh.ops.create_cone(bm, cap_ends=True, segments=72, radius1=4.4, radius2=3.0, depth=30),
                                       bmesh.ops.translate(bm, vec=(0, 0, -15.15), verts=bm.verts)))
smooth(tower)
m_stone = surf('stone', STONE, rough=0.85)
if not TOON:   # granite block courses: a brick texture on the tower drives colour and bump
    nt = m_stone.node_tree; p = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.0
    br.inputs['Color1'].default_value = (0.60, 0.58, 0.55, 1); br.inputs['Color2'].default_value = (0.52, 0.50, 0.48, 1)
    br.inputs['Mortar'].default_value = (0.35, 0.34, 0.33, 1); br.inputs['Mortar Size'].default_value = 0.012
    br.inputs['Brick Width'].default_value = 1.1; br.inputs['Row Height'].default_value = 0.45
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); nt.links.new(tc.outputs['Object'], mp.inputs[0])
    nt.links.new(mp.outputs[0], br.inputs['Vector']); nt.links.new(br.outputs['Color'], p.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35
    nt.links.new(br.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs[0], p.inputs['Normal'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0
    wet = nt.nodes.new('ShaderNodeMapRange'); wet.inputs['To Min'].default_value = 0.25; wet.inputs['To Max'].default_value = 0.75
    nt.links.new(nz.outputs['Fac'], wet.inputs['Value']); nt.links.new(wet.outputs[0], p.inputs['Roughness'])   # rain-wet streaks
assign(tower, m_stone)

deck = ring_ob('deck', 0.0, 3.75, -0.18, 0.0, 72)
assign(deck, surf('deck_iron', (0.06, 0.06, 0.065), rough=0.35, metal=0.6))   # wet iron deck: reflections of the lamp
m_iron = surf('iron', IRON, rough=0.4, metal=0.7)
for i in range(36):                                   # rail posts
    a = i / 36 * 2 * math.pi
    post = mesh_ob(f'post{i}', lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.022, radius2=0.022, depth=1.1))
    post.location = (math.cos(a) * 3.62, math.sin(a) * 3.62, 0.55); assign(post, m_iron)
for z in (0.55, 1.1):
    bpy.ops.mesh.primitive_torus_add(major_radius=3.62, minor_radius=0.025, major_segments=128, minor_segments=8, location=(0, 0, z))
    assign(bpy.context.active_object, m_iron)

parapet = ring_ob('parapet', 0.0, 2.35, 0.0, 0.95, 72); assign(parapet, m_stone)
LR = 2.22
def thin_glass(name, tint, glossy=0.10, emis=0.0, emis_c=(1, 1, 1), alpha_glossy=None):
    # thin glass: transparent + a fresnel glossy layer, no refraction (clean on CPU without a denoiser)
    m, nt, out = nodes_mat(name)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (*tint, 1)
    gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.04
    fr = nt.nodes.new('ShaderNodeLayerWeight'); fr.inputs[0].default_value = 0.2
    mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(fr.outputs['Fresnel'], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2])
    last = mx
    if emis > 0:
        e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*emis_c, 1); e.inputs[1].default_value = emis
        a = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(last.outputs[0], a.inputs[0]); nt.links.new(e.outputs[0], a.inputs[1]); last = a
    nt.links.new(last.outputs[0], out.inputs[0])
    return m
glass_m = thin_glass('glass', (0.92, 0.94, 0.98)) if not TOON else emit_mat('glass_t', (0.35, 0.3, 0.6), 0.25, alpha=0.08)
glass = mesh_ob('glass', lambda bm: (bmesh.ops.create_cone(bm, cap_ends=False, segments=12, radius1=LR, radius2=LR, depth=2.7),
                                       bmesh.ops.translate(bm, vec=(0, 0, 0.95 + 1.35), verts=bm.verts)))
assign(glass, glass_m)
if not TOON:   # thin glass, rain-streaked: transparent shadow so the lamp lights the world through it
    glass.visible_shadow = False
for i in range(12):
    a = (i + 0.5) / 12 * 2 * math.pi
    mull = mesh_ob(f'mull{i}', lambda bm: bmesh.ops.create_cube(bm, size=1))
    mull.scale = (0.05, 0.05, 2.75); mull.location = (math.cos(a) * LR, math.sin(a) * LR, 0.95 + 1.35)
    mull.rotation_euler = (0, 0, a); assign(mull, m_iron)
for z in (0.97, 2.3, 3.64):
    bpy.ops.mesh.primitive_torus_add(major_radius=LR, minor_radius=0.04, major_segments=12, minor_segments=6, location=(0, 0, z))
    assign(bpy.context.active_object, m_iron)
roof = mesh_ob('roof', lambda bm: (bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=2.55, radius2=0.35, depth=1.4),
                                     bmesh.ops.translate(bm, vec=(0, 0, 3.66 + 0.7), verts=bm.verts)))
smooth(roof); assign(roof, surf('roof', (0.16, 0.16, 0.15), rough=0.85, metal=0.0))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.38, location=(0, 0, 5.3)); assign(smooth(bpy.context.active_object), surf('vent', (0.10, 0.11, 0.10), rough=0.3, metal=0.8))
rod = mesh_ob('rod', lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.02, radius2=0.005, depth=1.6))
rod.location = (0, 0, 6.3); assign(rod, m_iron)

# ---------------------------------------------------------------- the first-order Fresnel lens: brass cage, prism rings, 4 bull's-eyes
LZ = 2.05
lens = bpy.data.objects.new('lens', None); link(lens); lens.location = (0, 0, LZ); lens.rotation_euler = (0, 0, LENS_A)
prism_m = (thin_glass('prism', (0.95, 0.9, 0.8), emis=0.10 if not DREAM else 0.3, emis_c=(1.0, 0.72, 0.38)) if not TOON
           else emit_mat('prism_t', (1.0, 0.62, 0.25), 0.9, alpha=0.6))
for i in range(11):
    k = i / 10
    for sgn in (1, -1):
        zz = sgn * (0.30 + k * 0.62)
        r = 0.74 - 0.38 * k * k
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.03, major_segments=64, minor_segments=6, location=(0, 0, zz))
        t = bpy.context.active_object; t.parent = lens; assign(t, prism_m)
m_brass = surf('brass', BRASS, rough=0.25, metal=1.0) if not TOON else surf('brass_t', BRASS)
for i in range(8):
    a = i / 8 * 2 * math.pi
    rib = mesh_ob(f'rib{i}', lambda bm: bmesh.ops.create_cube(bm, size=1))
    rib.scale = (0.035, 0.035, 2.0); rib.location = (math.cos(a) * 0.78, math.sin(a) * 0.78, 0); rib.parent = lens; assign(rib, m_brass)
for k in range(4):                                    # bull's-eye panels: concentric rings facing out
    a = k * math.pi / 2
    for j in range(7):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.05 + j * 0.075, minor_radius=0.022, major_segments=48, minor_segments=6,
                                         location=(math.cos(a) * 0.8, math.sin(a) * 0.8, 0), rotation=(0, math.pi / 2, a))
        t = bpy.context.active_object; t.parent = lens; assign(t, prism_m)
ped = mesh_ob('pedestal', lambda bm: (bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.55, radius2=0.42, depth=1.0),
                                        bmesh.ops.translate(bm, vec=(0, 0, 0.95 + 0.5 - 0.95), verts=bm.verts)))
ped.location = (0, 0, 0.95); assign(ped, m_brass)

# the lamp: a small, very hot core (emission sampling off on the big emitters, per the RESONANCE lesson)
LAMP_GAIN = 1.0 + 0.15 * math.sin(T * 2 * math.pi / BEAT)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=(0, 0, LZ))
core = bpy.context.active_object; assign(core, emit_mat('core', (1.0, 0.75, 0.4), 60 * LAMP_GAIN))
core.data.materials[0].cycles.emission_sampling = 'NONE'; core.visible_glossy = False   # the point light does the lighting; no fireflies
pl = bpy.data.lights.new('lamp', 'POINT'); pl.energy = 900 * LAMP_GAIN; pl.color = (1.0, 0.70, 0.38); pl.shadow_soft_size = 0.45
link(bpy.data.objects.new('lamp', pl)).location = (0, 0, LZ)

# beams: four spotlights riding the panels light the rain, him and the sea; the visible shafts are drawn as soft
# additive cones (a Cycles volume shaft is too noisy to clean without a denoiser on this build)
def beam_mat():
    m, nt, out = nodes_mat('beam')
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1.0, 0.80, 0.52, 1) if not DREAM else (1.0, 0.72, 0.36, 1)
    e.inputs[1].default_value = 1.0
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.45
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs['Facing'], inv.inputs[1])
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 3.5 if not TOON else 0.6
    nt.links.new(inv.outputs[0], pw.inputs[0])
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    fade = nt.nodes.new('ShaderNodeMapRange'); fade.inputs['From Min'].default_value = 0.0; fade.inputs['From Max'].default_value = 0.85
    fade.inputs['To Min'].default_value = 1.0; fade.inputs['To Max'].default_value = 0.0
    nt.links.new(sep.outputs['Z'], fade.inputs['Value'])
    fp = nt.nodes.new('ShaderNodeMath'); fp.operation = 'POWER'; fp.inputs[1].default_value = 1.6; nt.links.new(fade.outputs[0], fp.inputs[0])
    m1 = nt.nodes.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; nt.links.new(pw.outputs[0], m1.inputs[0]); nt.links.new(fp.outputs[0], m1.inputs[1])
    last = m1
    if not TOON:   # rain haze drifting through the shaft breaks it up
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 4
        mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Location'].default_value = (0, 0, -T * 0.08)
        mp.inputs['Scale'].default_value = (6, 6, 1)
        nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], nz.inputs['Vector'])
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.3; mr.inputs['From Max'].default_value = 0.7
        mr.inputs['To Min'].default_value = 0.45; mr.inputs['To Max'].default_value = 1.0; nt.links.new(nz.outputs['Fac'], mr.inputs['Value'])
        m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; nt.links.new(last.outputs[0], m2.inputs[0]); nt.links.new(mr.outputs[0], m2.inputs[1]); last = m2
    gain = nt.nodes.new('ShaderNodeMath'); gain.operation = 'MULTIPLY'; gain.inputs[1].default_value = BEAM_GAIN
    nt.links.new(last.outputs[0], gain.inputs[0])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); add = nt.nodes.new('ShaderNodeAddShader')
    sc_e = nt.nodes.new('ShaderNodeEmission'); sc_e.inputs[0].default_value = e.inputs[0].default_value
    nt.links.new(gain.outputs[0], sc_e.inputs[1])
    nt.links.new(tr.outputs[0], add.inputs[0]); nt.links.new(sc_e.outputs[0], add.inputs[1]); nt.links.new(add.outputs[0], out.inputs[0])
    nt.nodes.remove(e)
    return m
BEAM_GAIN = float(os.environ.get('BEAM_GAIN', {'photo': 1.0, 'anime': 1.1, 'dream': 1.5}[LOOK])) * LAMP_GAIN
m_beam = beam_mat()
for k in range(4):
    a = LENS_A + k * math.pi / 2
    d = Vector((math.cos(a), math.sin(a), -0.035))
    if not TOON:
        sp = bpy.data.lights.new(f'beam{k}', 'SPOT'); sp.energy = 2.4e6 if DREAM else 1.6e6; sp.color = (1.0, 0.78, 0.48)
        sp.spot_size = math.radians(4.2); sp.spot_blend = 0.6; sp.shadow_soft_size = 0.35
        ob = link(bpy.data.objects.new(f'beam{k}', sp)); ob.location = Vector((0, 0, LZ)) + d * float(os.environ.get('BEAMR', 0.9))
        ob.rotation_euler = (-d).to_track_quat('Z', 'Y').to_euler()
        ob.visible_volume_scatter = False
    L = 260.0
    def bb(bm, L=L):
        bmesh.ops.create_cone(bm, cap_ends=False, segments=32, radius1=0.45, radius2=L * math.tan(math.radians(1.7)), depth=L)
        bmesh.ops.translate(bm, vec=(0, 0, L / 2 + 0.9), verts=bm.verts)
    cone = mesh_ob(f'beamcone{k}', bb); cone.location = (0, 0, LZ)
    cone.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    smooth(cone); assign(cone, m_beam); cone.visible_shadow = False
    cone.visible_diffuse = cone.visible_glossy = False   # the shafts light nothing; the spots do

# ---------------------------------------------------------------- the keeper (stand-in: Xbot, coat and peaked cap, no hood)
KR = 3.06
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, 'assets', 'Xbot.glb'))
new_obs = [o for o in bpy.data.objects if o not in before]
arm = [o for o in new_obs if o.type == 'ARMATURE'][0]
for o in new_obs:                            # the glb also carries a cube, a sphere, a camera and a light: drop them
    if o.type in ('CAMERA', 'LIGHT') or (o.type == 'MESH' and not o.name.startswith('Beta')):
        bpy.data.objects.remove(o, do_unlink=True)
root = bpy.data.objects.new('keeper', None); link(root)
arm.parent = root
root.location = (math.cos(KA) * KR, math.sin(KA) * KR, 0.0)
root.rotation_euler = (0, 0, KA + float(os.environ.get("KROT", 90)) * math.pi / 180)   # turns the rig to face out to sea
coat_col = (0.012, 0.012, 0.014)
m_coat = surf('coat', coat_col, rough=0.45, spec=0.5) if not TOON else surf('coat_t', (0.03, 0.03, 0.04), shade_band=0.7)
if not TOON:   # waxed oilskin: wet sheen catches the gold rim
    nt = m_coat.node_tree; p = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    p.inputs['Coat Weight'].default_value = 0.6; p.inputs['Coat Roughness'].default_value = 0.15
m_skin = surf('skin', (0.28, 0.16, 0.10), rough=0.5) if not TOON else surf('skin_t', (0.45, 0.28, 0.18))
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith('Beta'):
        o.data.materials.clear(); o.data.materials.append(m_coat if 'Surface' in o.name else m_skin)
        o.visible_shadow = True

# pose: braced at the rail, leaning into the wind, hands on the top rail (IK to targets on the rail)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE')
pb = arm.pose.bones
act = bpy.data.actions.get('idle_Armature')
if act:
    arm.animation_data_create(); arm.animation_data.action = act
    sc.frame_set(int(act.frame_range[0] + (T * 30) % max(1, act.frame_range[1] - act.frame_range[0])))
    arm.animation_data.action = None      # keep the evaluated idle pose as the base, then edit it
sway = 0.04 * math.sin(T * 2 * math.pi / (BEAT * 4)) + 0.05 * FL
def rot(bone, x=0, y=0, z=0):
    b = pb.get('mixamorig:' + bone)
    if b: b.rotation_mode = 'XYZ'; b.rotation_euler = Euler((math.radians(x), math.radians(y), math.radians(z)))
rot('Spine', 14 + sway * 60); rot('Spine1', 8); rot('Spine2', 4); rot('Neck', -10); rot('Head', -6 + 10 * FL, 0, -8)
rot('LeftUpLeg', -6, 0, 4); rot('RightUpLeg', 18, 0, -4); rot('LeftLeg', 10); rot('RightLeg', 20)   # one foot back, braced
bpy.ops.object.mode_set(mode='OBJECT')
outv = Vector((math.cos(KA), math.sin(KA), 0)); tang = Vector((-math.sin(KA), math.cos(KA), 0))
for side, s in (('Left', 1), ('Right', -1)):
    tgt = bpy.data.objects.new(f'hand_{side}', None); link(tgt)
    tgt.location = outv * 3.58 + tang * (0.27 * s) + Vector((0, 0, 1.08))
    c = arm.pose.bones[f'mixamorig:{side}ForeArm'].constraints.new('IK'); c.target = tgt; c.chain_count = 2
    pole = bpy.data.objects.new(f'pole_{side}', None); link(pole)
    pole.location = outv * 2.6 + tang * (0.9 * s) + Vector((0, 0, 0.6)); c.pole_target = pole; c.pole_angle = math.radians(-90)

# coat (waist to knee, flared, hem lifted by the wind) and a peaked cap, bound to the bones
def coat_build(bm):
    # a fitted, knee-length oilskin coat: chest to knee, nearly straight, front opening, hem pushed back by the wind
    rings, seg = 12, 32
    vs = []
    for i in range(rings):
        k = i / (rings - 1)
        z = 1.47 - k * 0.97
        rx = 0.175 + 0.04 * k - 0.022 * math.exp(-((k - 0.36) / 0.08) ** 2) - 0.03 * max(0, 1 - k / 0.12)   # shoulders, belt line, hem
        ry = 0.12 + 0.05 * k
        ring = []
        for j in range(seg):
            a = j / seg * 2 * math.pi
            flap = 0.05 * k ** 2 * (1 + 0.4 * math.sin(a * 2 + T * 6.0))
            ring.append(bm.verts.new((math.cos(a) * rx, math.sin(a) * ry + flap, z)))
        vs.append(ring)
    for i in range(rings - 1):
        for j in range(seg):
            if i > 5 and j == seg // 4:      # front opening below the belt
                continue
            bm.faces.new((vs[i][j], vs[i][(j + 1) % seg], vs[i + 1][(j + 1) % seg], vs[i + 1][j]))
    # turned-up collar
    top = vs[0]; col = [bm.verts.new((v.co.x * 0.72, v.co.y * 0.85, v.co.z + 0.09)) for v in top]
    for j in range(seg):
        bm.faces.new((top[j], top[(j + 1) % seg], col[(j + 1) % seg], col[j]))
coat = mesh_ob('coat', coat_build); smooth(coat)
md = coat.modifiers.new('thick', 'SOLIDIFY'); md.thickness = 0.012
assign(coat, m_coat)
def cap_build(bm):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.128, radius2=0.12, depth=0.08)
    bmesh.ops.translate(bm, vec=(0, 0, 0.0375), verts=bm.verts)
    v = bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.095, radius2=0.095, depth=0.012)['verts']
    bmesh.ops.scale(bm, vec=(1.0, 0.75, 1.0), verts=v); bmesh.ops.translate(bm, vec=(0, CAP_FWD * 0.13, 0.0), verts=v)
CAP_FWD = float(os.environ.get('CAP_FWD', 1))
cap = mesh_ob('cap', cap_build); assign(cap, m_coat)
# the pose (with IK) is evaluated fresh every frame, so coat and cap are placed in world space from the evaluated bones
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get(); arm_e = arm.evaluated_get(dg)
hb = arm_e.pose.bones['mixamorig:Head']
head_w = arm_e.matrix_world @ hb.head; top_w = arm_e.matrix_world @ hb.tail
hips_w = arm_e.matrix_world @ arm_e.pose.bones['mixamorig:Hips'].head
R = root.matrix_world.to_3x3().to_4x4()
coat.matrix_world = Matrix.Translation(Vector((hips_w.x, hips_w.y, float(os.environ.get('COATZ', 0.0))))) @ R @ Euler((0, 0, math.radians(float(os.environ.get('COATROT', 90))))).to_matrix().to_4x4()
capz = head_w + Vector((0, 0, float(os.environ.get('CAPZ', 0.165))))
cap.matrix_world = Matrix.Translation(capz) @ R @ Euler((math.radians(-8 * CAP_FWD), 0, 0)).to_matrix().to_4x4()

# ---------------------------------------------------------------- the sea (Blender's ocean simulation, storm level 0.92)
SEA_Z = -29.0
bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, SEA_Z))
sea = bpy.context.active_object; sea.name = 'sea'
oc = sea.modifiers.new('ocean', 'OCEAN')
oc.geometry_mode = 'GENERATE'; oc.resolution = 12 if RES >= 100 else 8; oc.spatial_size = 120; oc.repeat_x = oc.repeat_y = 4
oc.wave_scale = 3.2; oc.choppiness = 1.6; oc.wind_velocity = 26.0; oc.wave_alignment = 0.55; oc.wave_direction = math.radians(200)
oc.time = 12.0 + T * 1.0; oc.random_seed = 7; oc.use_foam = True; oc.foam_coverage = 0.25; oc.foam_layer_name = 'foam'
sea.location = (-240, -240, SEA_Z)
if TOON:
    m_sea, nt, out = nodes_mat('sea_t')
    t = nt.nodes.new('ShaderNodeBsdfToon'); t.inputs['Size'].default_value = 0.35; t.inputs['Smooth'].default_value = 0.0
    t.inputs['Color'].default_value = (0.05, 0.05, 0.12, 1)
    gl = nt.nodes.new('ShaderNodeBsdfToon'); gl.component = 'GLOSSY'; gl.inputs['Size'].default_value = 0.12; gl.inputs['Smooth'].default_value = 0.0
    gl.inputs['Color'].default_value = (1.0, 0.8, 0.5, 1)
    amb = nt.nodes.new('ShaderNodeEmission'); amb.inputs[0].default_value = (0.012, 0.010, 0.03, 1)
    fa = nt.nodes.new('ShaderNodeAttribute'); fa.attribute_name = 'foam'
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[1].position = 0.45
    fe = nt.nodes.new('ShaderNodeEmission'); fe.inputs[0].default_value = (0.55, 0.52, 0.66, 1); fe.inputs[1].default_value = 0.35
    nt.links.new(fa.outputs['Fac'], ramp.inputs[0])
    a1 = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(t.outputs[0], a1.inputs[0]); nt.links.new(gl.outputs[0], a1.inputs[1])
    a2 = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(a1.outputs[0], a2.inputs[0]); nt.links.new(amb.outputs[0], a2.inputs[1])
    mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(ramp.outputs[0], mx.inputs[0])
    nt.links.new(a2.outputs[0], mx.inputs[1]); nt.links.new(fe.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
else:
    m_sea, nt, out = nodes_mat('sea')
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value = (0.004, 0.008, 0.012, 1) if not DREAM else (0.01, 0.004, 0.02, 1)
    p.inputs['Roughness'].default_value = 0.06; p.inputs['Specular IOR Level'].default_value = 0.6
    fa = nt.nodes.new('ShaderNodeAttribute'); fa.attribute_name = 'foam'
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.25; mr.inputs['From Max'].default_value = 0.9
    nt.links.new(fa.outputs['Fac'], mr.inputs['Value'])
    foam = nt.nodes.new('ShaderNodeBsdfPrincipled'); foam.inputs['Base Color'].default_value = (0.75, 0.78, 0.82, 1)
    foam.inputs['Roughness'].default_value = 0.8
    mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(mr.outputs[0], mx.inputs[0])
    nt.links.new(p.outputs[0], mx.inputs[1]); nt.links.new(foam.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
assign(sea, m_sea)

# the rock the tower stands on, with spray bursting up it on the beat
rock = mesh_ob('rock', lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=4, radius=9.0))
rock.location = (0, 0, SEA_Z - 2.5); rock.scale = (1.3, 1.1, 0.55)
tx = bpy.data.textures.new('rockn', 'CLOUDS'); tx.noise_scale = 2.2
dm = rock.modifiers.new('d', 'DISPLACE'); dm.texture = tx; dm.strength = 2.4
assign(smooth(rock), surf('rock', (0.08, 0.075, 0.07), rough=0.55))

# ---------------------------------------------------------------- the sky: storm cloud dome, lightning bolt, flash light
def sky_mat():
    m, nt, out = nodes_mat('sky')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6 if not DREAM else 1.1
    nz.inputs['Detail'].default_value = 8; nz.inputs['Roughness'].default_value = 0.62
    nz.inputs['Distortion'].default_value = 0.4 if not DREAM else 2.6       # dream: domain-warped, swirling sky
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Location'].default_value = (T * 0.02, T * 0.01, 0)
    mp.inputs['Scale'].default_value = (1.0, 1.0, 2.2)
    nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    if TOON:
        ramp.color_ramp.interpolation = 'CONSTANT'
        e = ramp.color_ramp.elements; e[0].position = 0.0; e[0].color = (0.004, 0.003, 0.012, 1)
        e[1].position = 0.52; e[1].color = (0.014, 0.011, 0.032, 1)
        e2 = ramp.color_ramp.elements.new(0.64); e2.color = (0.035, 0.028, 0.07, 1)
    elif DREAM:
        e = ramp.color_ramp.elements; e[0].position = 0.25; e[0].color = (0.03, 0.005, 0.07, 1)
        e[1].position = 0.75; e[1].color = (0.32, 0.06, 0.35, 1)
        e2 = ramp.color_ramp.elements.new(0.55); e2.color = (0.09, 0.02, 0.20, 1)
        e3 = ramp.color_ramp.elements.new(0.68); e3.color = (0.55, 0.28, 0.10, 1)
    else:
        e = ramp.color_ramp.elements; e[0].position = 0.40; e[0].color = (0.004, 0.004, 0.008, 1)
        e[1].position = 0.66; e[1].color = (0.11, 0.11, 0.15, 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[1].default_value = (1.0 + 3.0 * FL) * (1.6 if DREAM else 1.0)
    nt.links.new(ramp.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0])
    return m
bpy.ops.mesh.primitive_uv_sphere_add(radius=900, segments=64, ring_count=32, location=(0, 0, 0))
dome = bpy.context.active_object; dome.name = 'sky'; assign(smooth(dome), sky_mat())
for p in dome.data.polygons: p.flip()
dome.visible_shadow = False
try:
    dome.data.materials[0].cycles.emission_sampling = 'NONE'
except Exception:
    pass

def bolt(seed, start, end, n=7, spread=14.0):
    r = random.Random(seed); pts = [Vector(start), Vector(end)]
    for _ in range(n):
        new = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            mid = (a + b) / 2 + Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-0.3, 0.3))) * spread * (b - a).length / 200
            new += [mid, b]
        pts = new
    cu = bpy.data.curves.new('bolt', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.35; cu.bevel_resolution = 1
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, v in zip(sp.points, pts): p.co = (*v, 1)
    return link(bpy.data.objects.new('bolt', cu))
moon = bpy.data.lights.new('skyfill', 'SUN'); moon.energy = 0.025 if not TOON else 0.10; moon.color = (0.55, 0.55, 0.85)
mo = link(bpy.data.objects.new('skyfill', moon)); mo.rotation_euler = (math.radians(60), 0, math.radians(140))
mo.visible_volume_scatter = False   # the haze is lit only by the lamp, the beams and lightning

# ---------------------------------------------------------------- rain: slanted streaks in a box around the shot, falling with the clock
def rain_build(bm, n=9000, box=(26, 26, 22), center=(0, 0, 0)):
    wind = Vector((0.55, -0.25, -1.0)).normalized()
    for i in range(n):
        p = Vector((rng.uniform(-1, 1) * box[0] / 2, rng.uniform(-1, 1) * box[1] / 2, rng.uniform(-1, 1) * box[2] / 2)) + Vector(center)
        L = rng.uniform(0.35, 0.8); w = 0.006
        side = wind.cross(Vector((0.3, 1, 0))).normalized() * w
        a, b = p, p + wind * L
        vs = [bm.verts.new(a - side), bm.verts.new(a + side), bm.verts.new(b + side), bm.verts.new(b - side)]
        bm.faces.new(vs)
rain = mesh_ob('rain', rain_build) if not os.environ.get('NORAIN') else mesh_ob('rain', lambda bm: None)
fall = (T * 9.5) % 22.0
rain.location = Vector((0.55, -0.25, -1.0)).normalized() * fall + Vector((3.0, -1.0, 4.0))
if TOON:
    assign(rain, emit_mat('rain_t', (0.70, 0.70, 0.92), 0.6, alpha=0.28))
else:
    m_rain = surf('rain', (0.85, 0.88, 0.95), rough=0.1, alpha=0.30, spec=0.5)
    assign(rain, m_rain)
rain.visible_shadow = False
for p in rain.data.polygons: p.use_smooth = False
rain2 = rain.copy(); rain2.data = rain.data; link(rain2)
rain2.location = rain.location - Vector((0.55, -0.25, -1.0)).normalized() * 22.0

# ---------------------------------------------------------------- atmosphere: storm haze; the beams show in it (photo, dream)
if os.environ.get('HAZEVOL'):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 10))
    vol = bpy.context.active_object; vol.name = 'haze'; vol.scale = (320, 320, 120)
    vm, nt, out = nodes_mat('haze')
    pv = nt.nodes.new('ShaderNodeVolumePrincipled')
    pv.inputs['Density'].default_value = float(os.environ.get('HAZE', 0.0035 if not DREAM else 0.005))
    pv.inputs['Color'].default_value = (0.75, 0.78, 0.9, 1) if not DREAM else (1.0, 0.7, 0.85, 1)
    pv.inputs['Anisotropy'].default_value = 0.35
    nt.links.new(pv.outputs[0], out.inputs['Volume'])
    assign(vol, vm); vol.visible_shadow = False

world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (*VIOLET_SKY, 1)
world.node_tree.nodes['Background'].inputs[1].default_value = 0.05

# ---------------------------------------------------------------- the dream look: gold motes drifting up through the beams
if DREAM:
    def motes(bm):
        for i in range(700):
            p = Vector((rng.uniform(-9, 9), rng.uniform(-9, 9), rng.uniform(-4, 9)))
            if (p - Vector((math.cos(CA) * 6.5, math.sin(CA) * 6.5, 0.5))).length < 3.5: continue   # none right at the lens
            p.z += (T * 0.6 + rng.random() * 13) % 13 - 4
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rng.uniform(0.008, 0.025),
                                       matrix=Matrix.Translation(p))
    mo2 = mesh_ob('motes', motes); assign(mo2, emit_mat('mote', (1.0, 0.72, 0.32), 30))
    mo2.visible_shadow = False

# ---------------------------------------------------------------- camera: outside the rail, a little above, the lantern behind him
cam_d = bpy.data.cameras.new('cam'); cam_d.lens = 24 if not os.environ.get('LENS') else float(os.environ['LENS'])
cam_d.sensor_fit = 'VERTICAL' if H > W else 'HORIZONTAL'; cam_d.sensor_width = 36; cam_d.sensor_height = 24
cam_d.clip_start = 0.05; cam_d.clip_end = 3000
cam = link(bpy.data.objects.new('cam', cam_d)); sc.camera = cam
push = min(1.0, T / 10.0); push = push * push * (3 - 2 * push)
CR = float(os.environ.get('CR', 6.2)) - 0.8 * push
CZ = float(os.environ.get('CZ', 2.6)) + 0.4 * push
cam.location = (math.cos(CA) * CR, math.sin(CA) * CR, CZ)
kh = Vector(root.location) + Vector((0, 0, 1.6)); lampv = Vector((0, 0, LZ))
look = kh.lerp(lampv, float(os.environ.get('MIXL', 0.4))) + Vector((0, 0, float(os.environ.get('LZ', 0.0)) - 0.0))
shake = 0.03 * FL
cam.location = Vector(cam.location) + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * shake
cam.rotation_euler = (look - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler()

bpy.context.view_layer.update()
if FL > 0.05:
    fw = (cam.matrix_world.to_3x3() @ Vector((0, 0, -1))); fw.z = 0; fw.normalize()
    side = Vector((-fw.y, fw.x, 0)) * float(os.environ.get('BOLTX', -0.45))
    base = (fw + side).normalized() * 380
    b = bolt(11, (base.x + 40, base.y + 20, 300), (base.x, base.y, SEA_Z))
    b.data.materials.append(emit_mat('boltm', (0.80, 0.78, 1.0) if not DREAM else (1.0, 0.85, 0.55), 80 * FL))
    fl = bpy.data.lights.new('flash', 'SUN'); fl.energy = 6.0 * FL; fl.color = (0.75, 0.75, 1.0); fl.angle = math.radians(8)
    fo = link(bpy.data.objects.new('flash', fl)); fo.rotation_euler = (math.radians(55), 0, math.radians(-125))

# ---------------------------------------------------------------- look-specific finishing: lines (anime), compositor grade
sc.render.use_freestyle = TOON
if TOON:
    vl = sc.view_layers[0]; fs = vl.freestyle_settings
    fs.crease_angle = math.radians(140)
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new('ink')
    if ls.linestyle is None: ls.linestyle = bpy.data.linestyles.new('ink')
    ls.select_by_visibility = True; ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True
    ls.linestyle.color = (0.02, 0.015, 0.04); ls.linestyle.thickness = 3.0 * RES / 100
    # keep rain, sky, sea and beams out of the ink: put them in a collection Freestyle excludes
    excl = bpy.data.collections.new('noink'); sc.collection.children.link(excl)
    for o in [rain, rain2, sea, dome] + [o for o in bpy.data.objects if o.name.startswith('beamcone')]:
        for c in o.users_collection: c.objects.unlink(o)
        excl.objects.link(o)
    ls.select_by_collection = True; ls.collection = excl; ls.collection_negation = 'EXCLUSIVE'
    sc.render.line_thickness_mode = 'ABSOLUTE'

sc.use_nodes = True
nt = sc.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
rl = nt.nodes.new('CompositorNodeRLayers'); comp = nt.nodes.new('CompositorNodeComposite')
last = rl.outputs['Image']
def g(node):
    global last
    nt.links.new(last, node.inputs[0] if node.bl_idname != 'CompositorNodeMixRGB' else node.inputs[1]); last = node.outputs[0]; return node
# storm haze from the mist pass: far things sink into the night (cheaper and cleaner than a volume)
sc.view_layers[0].use_pass_mist = True
sc.world.mist_settings.start = 15; sc.world.mist_settings.depth = float(os.environ.get('MIST', 420)); sc.world.mist_settings.falloff = 'QUADRATIC'
fogc = nt.nodes.new('CompositorNodeRGB'); fogc.outputs[0].default_value = {'photo': (0.010, 0.011, 0.018, 1), 'anime': (0.012, 0.010, 0.028, 1), 'dream': (0.07, 0.02, 0.10, 1)}[LOOK]
mixf = nt.nodes.new('CompositorNodeMixRGB'); mixf.blend_type = 'MIX'
mm = nt.nodes.new('CompositorNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = 0.85
nt.links.new(rl.outputs['Mist'], mm.inputs[0]); nt.links.new(mm.outputs[0], mixf.inputs[0])
nt.links.new(last, mixf.inputs[1]); nt.links.new(fogc.outputs[0], mixf.inputs[2]); last = mixf.outputs[0]
gl = nt.nodes.new('CompositorNodeGlare'); gl.glare_type = 'FOG_GLOW'; gl.quality = 'MEDIUM'
gl.threshold = 1.2 if not DREAM else 0.6; gl.size = 8 if not DREAM else 9; gl.mix = -0.55 if not DREAM else -0.2
nt.links.new(last, gl.inputs['Image']); last = gl.outputs[0]
if DREAM:
    ld = nt.nodes.new('CompositorNodeLensdist'); ld.inputs['Dispersion'].default_value = 0.035; ld.use_fit = True
    nt.links.new(last, ld.inputs['Image']); last = ld.outputs[0]
    st = nt.nodes.new('CompositorNodeGlare'); st.glare_type = 'STREAKS'; st.streaks = 6; st.threshold = 2.5; st.mix = -0.7
    nt.links.new(last, st.inputs['Image']); last = st.outputs[0]
cb = nt.nodes.new('CompositorNodeColorBalance'); cb.correction_method = 'LIFT_GAMMA_GAIN'
cb.lift = (0.985, 0.975, 1.03) if not DREAM else (0.99, 0.95, 1.05)
cb.gain = (1.04, 1.0, 0.96)
nt.links.new(last, cb.inputs['Image']); last = cb.outputs[0]
nt.links.new(last, comp.inputs['Image'])

sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '8'
sc.render.filepath = OUT
sc.frame_set(1)
if os.environ.get('SAVE_BLEND'):
    bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAVE_BLEND'])
bpy.ops.render.render(write_still=True)
print('WROTE', OUT)
