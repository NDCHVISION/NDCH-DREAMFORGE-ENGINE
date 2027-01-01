"""THE RECALL v4: one slide as a real 3D shot in Blender (run inside Blender; params in the global P).

The textless master (or its motion clip, as an image sequence) sits on a 1.28 x 1.92 plane displaced by its Depth
Anything map; the camera moves in true 3D (parallax is real, not a remap); effects are real particles and volume
light. Writes one H.264 MP4 per slide at 1080x1920, 30 fps, no text (type is set later in frame space).

P = {plate, depth, seq (optional: folder of JPG frames, f_0001.jpg..), seq_frames, disp, frames,
     cam0: [x, y, dist_mul], cam1: [x, y, dist_mul], fx: [names], tint: [r, g, b], out}
fx names: water (needs P['water'] bands), bubbles, bubbles_up (dense, fast), motes (gold dust), embers, rain, haze, smoke
"""
import bpy, bmesh, math, os, random

sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.textures, bpy.data.images, bpy.data.cameras, bpy.data.lights,
            bpy.data.particles):
    for b in list(blk):
        if b.users == 0:
            blk.remove(b)

sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.fps = 30
sc.frame_start, sc.frame_end = 1, int(P['frames'])
sc.eevee.taa_render_samples = 16
try:
    sc.eevee.volumetric_samples = 32
except Exception:
    pass
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
if sc.world is None:
    sc.world = bpy.data.worlds.new("W")
sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
TINT = tuple(P.get('tint', [1.0, 0.82, 0.52]))
rng = random.Random(7)
FX_EARLY = P.get('fx', [])


def obj_from_bm(name, build):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new(); build(bm); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    return ob


def emission_mat(name, color, strength, facing=None, alpha=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*color, 1); em.inputs[1].default_value = strength
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    if facing is not None:
        lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = facing
        nt.links.new(lw.outputs['Facing'], mx.inputs[0])
    else:
        mx.inputs[0].default_value = alpha if alpha is not None else 1.0
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    try:
        m.surface_render_method = 'BLENDED'
    except Exception:
        pass
    return m


# --- the plate
def grid(bm):
    bmesh.ops.create_grid(bm, x_segments=256, y_segments=384, size=1.0)
    xs = [v.co.x for v in bm.verts]; k = 1.28 / (max(xs) - min(xs))
    for v in bm.verts:
        v.co.x *= k; v.co.y *= k * 1.5
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for l in f.loops:
            l[uv].uv = (l.vert.co.x / 1.28 + 0.5, l.vert.co.y / 1.92 + 0.5)


pl = obj_from_bm("Plate", grid)
dep = bpy.data.images.load(P['depth']); dep.colorspace_settings.name = 'Non-Color'
tex = bpy.data.textures.new("Depth", 'IMAGE'); tex.image = dep; tex.extension = 'EXTEND'
md = pl.modifiers.new("disp", 'DISPLACE'); md.texture = tex; md.texture_coords = 'UV'
md.strength = P.get('disp', 0.22); md.mid_level = 0.0; md.direction = 'Z'
mat = bpy.data.materials.new("PlateMat"); mat.use_nodes = True; nt = mat.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
ti = nt.nodes.new('ShaderNodeTexImage'); ti.extension = 'EXTEND'
if P.get('movie'):
    im = bpy.data.images.load(P['movie']); im.source = 'MOVIE'
    ti.image = im; ti.image_user.frame_duration = int(P['frames']); ti.image_user.frame_start = 1
    ti.image_user.frame_offset = 0; ti.image_user.use_auto_refresh = True
elif P.get('seq'):
    first = sorted(f for f in os.listdir(P['seq']) if f.endswith('.jpg'))[0]
    im = bpy.data.images.load(os.path.join(P['seq'], first)); im.source = 'SEQUENCE'
    ti.image = im; ti.image_user.frame_duration = int(P['seq_frames']); ti.image_user.frame_start = 1
    ti.image_user.frame_offset = 0; ti.image_user.use_auto_refresh = True
else:
    ti.image = bpy.data.images.load(P['plate'])
em = nt.nodes.new('ShaderNodeEmission'); out = nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(ti.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0])

# --- moving water: P['water'] = [[v_lo, v_hi], ...] bands of the plate (0 bottom, 1 top) that are open water.
# Inside a band the image is pulled by a slow, horizontally stretched 4D noise (ripples drifting), with a faint
# glint shimmer; outside it the plate is untouched, so figures on the bank or in the water keep their shape.
if 'water' in FX_EARLY and P.get('water'):
    amp = P.get('water_amp', 0.0035)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['UV'], sep.inputs[0])
    mask = None
    for lo, hi in P['water']:
        a = nt.nodes.new('ShaderNodeMapRange'); a.inputs['From Min'].default_value = lo - 0.02
        a.inputs['From Max'].default_value = lo + 0.02; nt.links.new(sep.outputs['Y'], a.inputs['Value'])
        b = nt.nodes.new('ShaderNodeMapRange'); b.inputs['From Min'].default_value = hi + 0.02
        b.inputs['From Max'].default_value = hi - 0.02; nt.links.new(sep.outputs['Y'], b.inputs['Value'])
        m = nt.nodes.new('ShaderNodeMath'); m.operation = 'MULTIPLY'
        nt.links.new(a.outputs[0], m.inputs[0]); nt.links.new(b.outputs[0], m.inputs[1])
        if mask is not None:
            s = nt.nodes.new('ShaderNodeMath'); s.operation = 'MAXIMUM'
            nt.links.new(mask, s.inputs[0]); nt.links.new(m.outputs[0], s.inputs[1]); mask = s.outputs[0]
        else:
            mask = m.outputs[0]
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (7.0, 55.0, 1.0)
    nt.links.new(tc.outputs['UV'], mp.inputs[0])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'; nz.inputs['Scale'].default_value = 1.0
    nz.inputs['Detail'].default_value = 3.0; nt.links.new(mp.outputs[0], nz.inputs['Vector'])
    w = nz.inputs['W']; w.default_value = 0.0; w.keyframe_insert('default_value', frame=1)
    w.default_value = P['frames'] / 30 * 0.55; w.keyframe_insert('default_value', frame=int(P['frames']))
    try:
        for fc in mat.node_tree.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'
    except Exception:
        pass
    off = nt.nodes.new('ShaderNodeVectorMath'); off.operation = 'SUBTRACT'
    nt.links.new(nz.outputs['Color'], off.inputs[0]); off.inputs[1].default_value = (0.5, 0.5, 0.0)
    sc_ = nt.nodes.new('ShaderNodeVectorMath'); sc_.operation = 'MULTIPLY'
    nt.links.new(off.outputs[0], sc_.inputs[0]); sc_.inputs[1].default_value = (amp * 0.6, amp, 0.0)
    mv = nt.nodes.new('ShaderNodeVectorMath'); mv.operation = 'SCALE'
    nt.links.new(sc_.outputs[0], mv.inputs[0]); nt.links.new(mask, mv.inputs['Scale'])
    ad = nt.nodes.new('ShaderNodeVectorMath'); ad.operation = 'ADD'
    nt.links.new(tc.outputs['UV'], ad.inputs[0]); nt.links.new(mv.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], ti.inputs['Vector'])
    # glint: brighten where the noise peaks, only in the water and only on what is already lit
    g = nt.nodes.new('ShaderNodeMapRange'); g.inputs['From Min'].default_value = 0.55; g.inputs['From Max'].default_value = 0.75
    g.inputs['To Min'].default_value = 1.0; g.inputs['To Max'].default_value = 1.0 + P.get('water_glint', 0.35)
    nt.links.new(nz.outputs['Fac'], g.inputs['Value'])
    gm = nt.nodes.new('ShaderNodeMix'); gm.data_type = 'FLOAT'; gm.inputs['A'].default_value = 1.0
    nt.links.new(mask, gm.inputs['Factor']); nt.links.new(g.outputs[0], gm.inputs['B'])
    em_strength = gm.outputs['Result']
    nt.links.new(em_strength, em.inputs['Strength'])
pl.data.materials.append(mat)

# --- the camera (plate units; dist_mul 1.0 frames the full 1.92 height)
cd = bpy.data.cameras.new("Cam"); cd.lens = 50; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24
cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
DIST = 1.92 / (24 / 50)
for f, c in ((1, P['cam0']), (int(P['frames']), P['cam1'])):
    cam.location = (c[0], c[1], DIST * c[2] + 0.11); cam.keyframe_insert("location", frame=f)
try:
    for fc in cam.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'BEZIER'; kp.easing = 'EASE_IN_OUT'
except Exception:
    pass


def particles(name, src_loc, src_scale, count, life, dirv, speed, rand, size, inst, brown=0.0, gravity=0.0):
    src = obj_from_bm(name + "Src", lambda bm: bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1.0))
    src.location = src_loc; src.scale = src_scale
    s = src.modifiers.new(name, 'PARTICLE_SYSTEM').particle_system.settings
    s.count = count; s.frame_start = -int(life); s.frame_end = int(P['frames']); s.lifetime = life; s.lifetime_random = 0.5
    s.emit_from = 'FACE'; s.physics_type = 'NEWTON'; s.effector_weights.gravity = gravity
    s.normal_factor = 0.0; s.object_align_factor = (dirv[0] * speed, dirv[1] * speed, dirv[2] * speed)
    s.factor_random = rand; s.brownian_factor = brown
    s.render_type = 'OBJECT'; s.instance_object = inst; s.particle_size = 1.0; s.size_random = 0.85
    src.show_instancer_for_render = False
    return src


def sphere(name, r, mat):
    o = obj_from_bm(name, lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)); o.location = (9, 9, 9)
    o.data.materials.append(mat); return o


FX = P.get('fx', [])
if 'bubbles' in FX or 'bubbles_up' in FX:
    b = sphere("Bubble", 0.007, emission_mat("BubbleM", (1, 0.88, 0.62), 3.0, facing=0.25))
    fast = 'bubbles_up' in FX
    particles("Bub", (0, -1.2, 0.15), (0.65, 0.08, 1), 420 if fast else 240, 120 if fast else 170, (0, 1, 0),
              0.032 if fast else 0.017, 0.06, 1, b, brown=0.12)
if 'motes' in FX:
    m = sphere("Mote", 0.0028, emission_mat("MoteM", TINT, 6.0, alpha=0.85))
    particles("Mot", (0, 0, 0.35), (0.7, 1.0, 0.15), 520, 240, (0.2, 0.35, 0), 0.0035, 0.004, 1, m, brown=0.35)
if 'embers' in FX:
    e = sphere("Ember", 0.0035, emission_mat("EmberM", (1.0, 0.45, 0.12), 14.0, alpha=1.0))
    particles("Emb", (0, -1.0, 0.25), (0.6, 0.15, 1), 260, 150, (0.15, 1, 0.05), 0.012, 0.01, 1, e, brown=0.5)
if 'rain' in FX:
    r = obj_from_bm("Drop", lambda bm: bmesh.ops.create_cube(bm, size=1.0)); r.scale = (0.0012, 0.03, 0.0012); r.location = (9, 9, 9)
    r.data.materials.append(emission_mat("DropM", (0.85, 0.85, 0.8), 2.0, alpha=0.55))
    particles("Rain", (0, 1.15, 0.5), (0.75, 0.1, 0.3), 900, 40, (0.05, -1, 0), 0.09, 0.01, 1, r)
if 'smoke' in FX:
    sm = sphere("Puff", 0.05, emission_mat("PuffM", (0.55, 0.45, 0.35), 0.35, alpha=0.06))
    particles("Smk", (0, -0.3, 0.2), (0.6, 0.05, 1), 160, 200, (0.1, 1, 0), 0.006, 0.004, 1, sm, brown=0.25)
if 'haze' in FX or 'bubbles' in FX or 'bubbles_up' in FX:
    vol = obj_from_bm("Haze", lambda bm: bmesh.ops.create_cube(bm, size=1.0)); vol.location = (0, 0, 1.0); vol.scale = (3, 4, 0.8)
    vm = bpy.data.materials.new("HazeM"); vm.use_nodes = True; vn = vm.node_tree
    for n in list(vn.nodes):
        vn.nodes.remove(n)
    pv = vn.nodes.new('ShaderNodeVolumeScatter'); pv.inputs['Density'].default_value = 0.05; pv.inputs['Color'].default_value = (*TINT, 1)
    o3 = vn.nodes.new('ShaderNodeOutputMaterial'); vn.links.new(pv.outputs[0], o3.inputs['Volume']); vol.data.materials.append(vm)
    sp = bpy.data.lights.new("Sun", 'SPOT'); sp.energy = 1200; sp.spot_size = math.radians(34); sp.spot_blend = 0.7; sp.color = TINT
    so = bpy.data.objects.new("Sun", sp); sc.collection.objects.link(so); so.location = (0.15, 2.6, 1.4); so.rotation_euler = (math.radians(-58), 0, math.radians(4))

# --- output
try:
    sc.render.image_settings.media_type = 'VIDEO'
except Exception:
    pass
sc.render.image_settings.file_format = 'FFMPEG'
sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'
sc.render.ffmpeg.constant_rate_factor = 'HIGH'; sc.render.ffmpeg.ffmpeg_preset = 'GOOD'
sc.render.ffmpeg.audio_codec = 'NONE'
sc.render.filepath = P['out']
bpy.ops.render.render(animation=True)
