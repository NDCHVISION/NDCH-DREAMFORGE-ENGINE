"""MOTICLIPS 005 NO OTHER SIDE: the one bridge, built once in Blender.

The bridge runs from the near rim (y=0, where he started) to the far rim (y=SPAN).
Two 3 cm deck ropes with a catenary sag, waist-high hand ropes, rough-sawn 2x8 planks
(0.2 m wide) with two nails a side, a granite gorge and mist below. Same coordinates in every shot.

Usage: python3.13 bridge_blender.py <shot> <out.png> [planks] [width height] [samples]
  shot: wide5 (shot 5, from the far rim looking back), void1 (bare ropes into the void, for shot 1),
        side2 (side-on deck, for shot 2), sway4 (low on the deck, for shot 4)
Needs: pip install bpy==5.3.1 (Python 3.13).
"""
import sys, math, random
import bpy
from mathutils import Vector

shot = sys.argv[1] if len(sys.argv) > 1 else 'wide5'
out = sys.argv[2] if len(sys.argv) > 2 else '/tmp/bridge.png'
SPAN = 22.0
n_planks = int(sys.argv[3]) if len(sys.argv) > 3 else int(SPAN / 0.24)
W = int(sys.argv[4]) if len(sys.argv) > 4 else 540
H = int(sys.argv[5]) if len(sys.argv) > 5 else 960
SAMPLES = int(sys.argv[6]) if len(sys.argv) > 6 else 48
random.seed(5)
import os
BRIDGE_ONLY = os.environ.get('BRIDGE_ONLY') == '1'
HAZE = tuple(float(v) for v in os.environ.get('HAZE', '0.80,0.80,0.80').split(','))   # mist colour of the plate
HAZE_K = float(os.environ.get('HAZE_K', '0.09'))   # how fast the bridge fades into it, per metre

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Base Contrast'
sc.cycles.volume_step_rate = 4.0

def mat(name, color, rough=0.8, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    t = m.node_tree; b = t.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    if BRIDGE_ONLY:   # fade to the plate's mist colour with distance from the camera
        lp = t.nodes.new('ShaderNodeLightPath'); mt = t.nodes.new('ShaderNodeMath'); mt.operation = 'MULTIPLY'; mt.inputs[1].default_value = -HAZE_K
        ex = t.nodes.new('ShaderNodeMath'); ex.operation = 'EXPONENT'
        inv = t.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
        em = t.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*HAZE, 1); em.inputs['Strength'].default_value = 1.0
        mx = t.nodes.new('ShaderNodeMixShader'); out = t.nodes['Material Output']
        t.links.new(lp.outputs['Ray Length'], mt.inputs[0]); t.links.new(mt.outputs[0], ex.inputs[0]); t.links.new(ex.outputs[0], inv.inputs[1])
        t.links.new(inv.outputs[0], mx.inputs[0]); t.links.new(b.outputs[0], mx.inputs[1]); t.links.new(em.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], out.inputs['Surface'])
    return m

M_ROPE = mat('rope', (0.16, 0.12, 0.08), 0.95)
M_WOOD = mat('wood', (0.42, 0.29, 0.17), 0.85)
M_NAIL = mat('nail', (0.08, 0.08, 0.09), 0.35)
M_ROCK = mat('rock', (0.06, 0.06, 0.065), 0.9)
# rock bump
nt = M_ROCK.node_tree; bsdf = nt.nodes['Principled BSDF']
tex = nt.nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value = 1.6; tex.inputs['Detail'].default_value = 12
bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.9
nt.links.new(tex.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])

SAG = 1.1
def deck_z(y):  # catenary-ish sag between the rims
    t = y / SPAN
    return -SAG * 4 * t * (1 - t)

def rope(points, r, name, m=M_ROPE):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(len(points) - 1)
    for p, c in zip(sp.points, points): p.co = (*c, 1)
    ob = bpy.data.objects.new(name, cu); ob.data.materials.append(m); sc.collection.objects.link(ob)
    return ob

N = 60
built_to = n_planks * 0.24
for sx in (-0.45, 0.45):
    rope([(sx, SPAN * i / N, deck_z(SPAN * i / N)) for i in range(N + 1)], 0.015, f'deck{sx}')
for sx in (-0.62, 0.62):
    rope([(sx, SPAN * i / N, deck_z(SPAN * i / N) * 0.85 + 1.0) for i in range(N + 1)], 0.012, f'hand{sx}')
    # vertical hangers every 1.2 m
    for k in range(int(SPAN / 1.2) + 1):
        y = k * 1.2
        rope([(sx, y, deck_z(y) * 0.85 + 1.0), (sx * 0.73, y, deck_z(y) + 0.02)], 0.006, f'hang{sx}{k}')

bpy.ops.mesh.primitive_cube_add(size=1)
proto = bpy.context.active_object; proto.data.materials.append(M_WOOD)
bpy.ops.mesh.primitive_cylinder_add(radius=0.006, depth=0.012, vertices=8)
nproto = bpy.context.active_object; nproto.data.materials.append(M_NAIL)
for i in range(n_planks):
    y = 0.15 + i * 0.24
    if y > SPAN - 0.1: break
    z = deck_z(y) + 0.035
    ob = bpy.data.objects.new(f'plank{i}', proto.data); sc.collection.objects.link(ob)
    ob.location = (random.uniform(-0.02, 0.02), y, z)
    ob.scale = (1.12 + random.uniform(-0.03, 0.03), 0.2, 0.04)
    ang = math.atan2(deck_z(y + 0.05) - deck_z(y - 0.05), 0.1)
    ob.rotation_euler = (ang, random.uniform(-0.01, 0.01), random.uniform(-0.03, 0.03))
    for sx in (-0.45, 0.45):
        for dy in (-0.05, 0.05):
            nb = bpy.data.objects.new(f'n{i}{sx}{dy}', nproto.data); sc.collection.objects.link(nb)
            nb.location = (sx, y + dy, z + 0.021)
bpy.data.objects.remove(proto); bpy.data.objects.remove(nproto)

def rock(loc, size, name):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    ob = bpy.context.active_object; ob.name = name; ob.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mod = ob.modifiers.new('sub', 'SUBSURF'); mod.levels = 5; mod.render_levels = 5; mod.subdivision_type = 'SIMPLE'
    d = ob.modifiers.new('disp', 'DISPLACE'); t = bpy.data.textures.new(name + 't', 'CLOUDS'); t.noise_scale = 2.5; t.noise_depth = 4; d.texture = t; d.strength = 0.6
    ob.data.materials.append(M_ROCK)
    return ob
# near rim (where he started) and far rim (where he arrives), dropping deep into the mist
if not BRIDGE_ONLY:
    rock((0, -6.0, -18.7), (16, 12, 36), 'near_rim')
    rock((0, SPAN + 6.0, -18.7), (16, 12, 36), 'far_rim')
    # gorge side walls far off to the sides, lost in mist
    rock((-11, SPAN / 2, -14), (8, SPAN + 30, 44), 'wall_l')
    rock((11, SPAN / 2, -14), (8, SPAN + 30, 44), 'wall_r')
    # far crags beyond the near rim, lost in haze
    for k in range(5):
        rock((random.uniform(-12, 12), random.uniform(-40, -18), random.uniform(-10, 2)), (random.uniform(6, 12), 6, random.uniform(20, 34)), f'crag{k}')

    # mist: world volume (thin) plus a dense bank below the deck
    world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True
    wn = world.node_tree; bg = wn.nodes['Background']; bg.inputs['Color'].default_value = (0.62, 0.64, 0.66, 1); bg.inputs['Strength'].default_value = 1.0
    # thin air haze in a big box (a world volume would black out the infinite sky)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, SPAN / 2, 0))
    haze = bpy.context.active_object; haze.scale = (90, 120, 70)
    hm = bpy.data.materials.new('haze'); hm.use_nodes = True; hn = hm.node_tree
    for n in list(hn.nodes): hn.nodes.remove(n)
    hv = hn.nodes.new('ShaderNodeVolumeScatter'); hv.inputs['Density'].default_value = 0.035
    ho = hn.nodes.new('ShaderNodeOutputMaterial'); hn.links.new(hv.outputs[0], ho.inputs['Volume'])
    haze.data.materials.append(hm)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, SPAN / 2 - 10, -8.0))
    fog = bpy.context.active_object; fog.scale = (30, SPAN + 60, 11)
    fm = bpy.data.materials.new('fog'); fm.use_nodes = True; fn = fm.node_tree
    for n in list(fn.nodes): fn.nodes.remove(n)
    pv = fn.nodes.new('ShaderNodeVolumePrincipled'); pv.inputs['Density'].default_value = 0.22; pv.inputs['Color'].default_value = (1.0, 0.97, 0.93, 1); pv.inputs['Emission Strength'].default_value = 0.0
    noise = fn.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 0.08; noise.inputs['Detail'].default_value = 4
    ramp = fn.nodes.new('ShaderNodeMapRange'); ramp.inputs['From Min'].default_value = 0.35; ramp.inputs['From Max'].default_value = 0.7; ramp.inputs['To Min'].default_value = 0.05; ramp.inputs['To Max'].default_value = 0.4
    fn.links.new(noise.outputs['Fac'], ramp.inputs['Value']); fn.links.new(ramp.outputs['Result'], pv.inputs['Density'])
    o = fn.nodes.new('ShaderNodeOutputMaterial'); fn.links.new(pv.outputs[0], o.inputs['Volume'])
    fog.data.materials.append(fm)


else:
    sc.render.film_transparent = True
    world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True
    world.node_tree.nodes['Background'].inputs['Color'].default_value = (*HAZE, 1); world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.8
# low sun beyond the far rim (from the builder's view), so it back-lights the mist in shots 1-4
sun_d = bpy.data.lights.new('sun', 'SUN'); sun_d.energy = 7.0; sun_d.color = (1.0, 0.72, 0.42); sun_d.angle = math.radians(2)
sun = bpy.data.objects.new('sun', sun_d); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(84), 0, math.radians(180))   # low, shining from +Y toward -Y

cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
def look(at):
    d = Vector(at) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
if shot == 'wide5':      # from the far rim, low, looking back along the whole bridge
    cd.lens = 24; cam.location = (0.9, SPAN + 1.4, 0.9); look((0.0, SPAN * 0.35, -1.6))
elif shot == 'void1':    # at his belt on the last plank, looking down and out past the end of the deck
    cd.lens = 20; cam.location = (0.05, built_to - 0.5, deck_z(built_to) + 0.95); look((0.0, built_to + 4.0, deck_z(built_to) - 3.5))
elif shot == 'side2':
    cd.lens = 35; cam.location = (2.6, built_to - 0.6, deck_z(built_to) + 0.4); look((0.0, built_to, deck_z(built_to)))
elif shot == 'sway4':
    cd.lens = 24; cam.location = (-0.25, built_to - 2.2, deck_z(built_to) + 0.35); look((0.1, built_to + 6, deck_z(built_to) + 0.2))
cd.dof.use_dof = False
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print('done', shot, n_planks)
