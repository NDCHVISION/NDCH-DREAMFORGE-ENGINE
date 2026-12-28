"""One arrow for every shot of MOTICLIPS 003, modelled and lit in Blender (bpy 5.3, Cycles).
python arrow.py name  -> out/name.png (RGBA). Arrow points along +X, nock at the origin, 31 units long.
Dark wrapped shaft, gold thread at the feathers, three bone feathers, horn nock, steel head."""
import bpy, math, sys, json, random
from mathutils import Vector
L = 31.0

def mat(name, col, rough=.5, metal=0., bump=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if bump:
        w = nt.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = bump; w.bands_direction = 'X'; w.inputs['Distortion'].default_value = .6
        c = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(c.outputs['Object'], w.inputs['Vector'])
        p = nt.nodes.new('ShaderNodeBump'); p.inputs['Strength'].default_value = .5; p.inputs['Distance'].default_value = .04
        nt.links.new(w.outputs['Fac'], p.inputs['Height']); nt.links.new(p.outputs['Normal'], b.inputs['Normal'])
    return m

def rod(x0, x1, r0, r1, m):
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r0, radius2=r1, depth=x1 - x0, location=((x0 + x1) / 2, 0, 0), rotation=(0, math.pi / 2, 0))
    o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth_by_angle(angle=.6); return o

def feather(ang, m, seed):
    """a parabolic vane, barbs swept back, a few splits in the edge"""
    random.seed(seed); n = 90; x0, x1, h = 1.5, 7.2, .95; v = []; f = []
    split = {random.randrange(12, 80): random.uniform(.12, .3) for _ in range(5)}
    for i in range(n + 1):
        u = i / n; x = x1 - (x1 - x0) * u                               # front (low) to back (high)
        hh = h * (min(1, u / .75) ** .8) * (1 if u < .86 else math.cos((u - .86) / .14 * math.pi / 2) ** .55)
        hh *= 1 - split.get(i, 0); sw = hh * .75
        for k in range(5):
            q = k / 4; y = .03 * math.sin(u * 9 + q * 2) * q
            v.append((x - sw * q, y, .22 + hh * q))
    for i in range(n):
        for k in range(4):
            a = i * 5 + k; f.append((a, a + 1, a + 6, a + 5))
    me = bpy.data.meshes.new('f'); me.from_pydata(v, [], f); o = bpy.data.objects.new('f', me); bpy.context.collection.objects.link(o)
    o.data.materials.append(m); o.rotation_euler = (ang, 0, 0)
    s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .035
    return o

def build(roll):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    shaft = mat('shaft', (.115, .066, .036), .38, 0, 3.2); gold = mat('gold', (.80, .50, .15), .28, 1); horn = mat('horn', (.05, .04, .035), .3)
    steel = mat('steel', (.62, .64, .67), .32, .55); bone = mat('bone', (.72, .64, .50), .7, 0, 9.)
    b = bone.node_tree.nodes['Principled BSDF']
    nt = bone.node_tree; tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, math.radians(38), 0)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); mp.inputs['Scale'].default_value = (1, 1, 1)
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.bands_direction = 'X'; wv.inputs['Scale'].default_value = 3.4; wv.inputs['Distortion'].default_value = 1.6; wv.inputs['Detail Scale'].default_value = 1.2
    ns = nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 1.1; ns.inputs['Detail'].default_value = 5
    nt.links.new(mp.outputs['Vector'], wv.inputs['Vector']); nt.links.new(tc.outputs['Object'], ns.inputs['Vector'])
    mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'; mx.inputs[1].default_value = .45; nt.links.new(wv.outputs['Fac'], mx.inputs[0])
    m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = .75; nt.links.new(ns.outputs['Fac'], m2.inputs[0]); nt.links.new(m2.outputs[0], mx.inputs[2])
    rp = nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position = .22; rp.color_ramp.elements[0].color = (.20, .145, .09, 1); rp.color_ramp.elements[1].position = .72; rp.color_ramp.elements[1].color = (.74, .62, .44, 1)
    nt.links.new(mx.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], b.inputs['Base Color'])
    parts = [rod(.7, L - 1.9, .19, .19, shaft), rod(0, .7, .13, .21, horn), rod(1.0, 1.5, .215, .215, gold), rod(7.3, 7.9, .215, .215, gold), rod(L - 2.5, L - 1.9, .22, .22, gold)]
    parts += [feather(a, bone, i) for i, a in enumerate((0, 2 * math.pi / 3, 4 * math.pi / 3))]
    v = [(L, 0, 0), (L - 2.1, 0, .62), (L - 1.75, 0, .16), (L - 1.75, 0, -.16), (L - 2.1, 0, -.62), (L - 1.3, .13, 0), (L - 1.3, -.13, 0)]
    f = [(0, 1, 5), (1, 2, 5), (2, 3, 5), (3, 4, 5), (4, 0, 5), (1, 0, 6), (2, 1, 6), (3, 2, 6), (4, 3, 6), (0, 4, 6)]
    me = bpy.data.meshes.new('h'); me.from_pydata(v, [], f); h = bpy.data.objects.new('h', me); bpy.context.collection.objects.link(h); me.materials.append(steel); parts.append(h)
    root = bpy.data.objects.new('arrow', None); bpy.context.collection.objects.link(root)
    for p in parts: p.parent = root
    root.rotation_euler = (roll, 0, 0); return root

def light(d, col, e, size=14):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.color = col; l.size = size; o = bpy.data.objects.new('l', l); bpy.context.collection.objects.link(o)
    o.location = Vector((L / 2, 0, 0)) + Vector(d); o.rotation_euler = (-Vector(d)).to_track_quat('-Z', 'Y').to_euler()

def render(name, cam, look, fov, lights, res, roll=.35, ambient=(.10, .12, .15), samples=96, up='Y', ortho=None):
    build(roll)
    for l in lights: light(*l)
    sc = bpy.context.scene; w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*ambient, 1); sc.world = w
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); o.location = cam
    o.rotation_euler = (Vector(look) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
    if ortho: c.type = 'ORTHO'; c.ortho_scale = ortho
    else: c.angle = math.radians(fov)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = False; sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = res; sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = f'/root/bl/out/{name}.png'
    bpy.ops.render.render(write_still=True)
    from bpy_extras.object_utils import world_to_camera_view as w2c
    bpy.context.view_layer.update()
    pt = lambda x: (lambda q: (q.x * res[0], (1 - q.y) * res[1]))(w2c(sc, o, Vector((x, 0, 0))))
    json.dump({'nock': pt(0), 'tip': pt(L), 'bow': pt(L - 3)}, open(f'/root/bl/out/{name}.json', 'w'))

WARM, COOL = (1, .62, .28), (.62, .74, 1)
C = math.cos; S = math.sin
def orbit(yaw, dist, pitch=0, at=L / 2):
    """camera yaw degrees round from square-on: + swings it toward the tip (the arrow comes at the lens)"""
    y, p = math.radians(yaw), math.radians(pitch); return (at + dist * S(y) * C(p), -dist * C(y) * C(p), dist * S(p))
SHOTS = {
 'side': dict(cam=(L / 2, -60, 0), look=(L / 2, 0, 0), fov=30, ortho=34, lights=[((-14, -12, 16), COOL, 6500), ((-26, -8, -4), WARM, 5200), ((10, -14, 14), COOL, 4500)], res=(2720, 480)),
 # HOLD: three quarter, the arrow comes out toward the lens on the right; gold rim from the right
 'hold': dict(cam=orbit(32, 46, 6, 6), look=(6, 0, 0), fov=26, lights=[((8, 6, 22), WARM, 11000), ((14, -22, 8), WARM, 3600), ((-24, -16, 10), COOL, 2200)], res=(2200, 1400), roll=.15),
 # AIM: seen from behind his shoulder, tail near, tip away
 'aim': dict(cam=orbit(-48, 52, 10), look=(L / 2, 0, 0), fov=40, lights=[((-10, -14, 20), COOL, 6000), ((24, -12, 6), WARM, 7500)], res=(2200, 1200), roll=.2),
 # MARK: standing in the disc, tail toward the lens, lit gold from the strike
 'mark': dict(cam=orbit(-40, 50, 4), look=(L / 2, 0, 0), fov=40, lights=[((26, -10, 4), WARM, 15000), ((-12, -12, 20), COOL, 6500)], res=(2200, 1000), roll=.5),
}
if __name__ == '__main__':
    for n in sys.argv[1:] or SHOTS: render(n, **SHOTS[n])
