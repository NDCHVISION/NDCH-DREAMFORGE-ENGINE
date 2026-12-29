"""MOTICLIPS 004 HUNGER WAITS: one snowfall, made once in Blender and laid over every shot.

Renders an RGBA layer of falling snow with real depth of field and motion blur (Cycles, CPU),
540x960 per frame (the flakes are soft, so the build scales it to 1080x1920).
Flakes drift down and slightly LEFT (the wind blows from the clearing toward the wolf: downwind).

Usage: python3.13 snow_blender.py <out_dir> [frames=240] [seed=4]
Needs: pip install bpy==5.3.1 (Python 3.13).
"""
import sys, math, random, os
import bpy

out = sys.argv[1] if len(sys.argv) > 1 else 'snow'
frames = int(sys.argv[2]) if len(sys.argv) > 2 else 240
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 4
os.makedirs(out, exist_ok=True)
random.seed(seed)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 32
sc.cycles.use_denoising = False
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.film_transparent = True
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.5
sc.render.fps = 30
sc.frame_start, sc.frame_end = 1, frames
sc.view_settings.view_transform = 'Standard'

cam_data = bpy.data.cameras.new('cam')
cam_data.lens = 35
cam_data.dof.use_dof = True
cam_data.dof.focus_distance = 4.0
cam_data.dof.aperture_fstop = 1.2
cam = bpy.data.objects.new('cam', cam_data)
sc.collection.objects.link(cam)
sc.camera = cam
cam.location = (0, -0.0, 0)
cam.rotation_euler = (math.radians(90), 0, 0)   # looking down +Y

# Moon-white emission so the flakes read without lights; slightly blue, like the moon.
mat = bpy.data.materials.new('flake')
mat.use_nodes = True
nt = mat.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.86, 0.9, 1.0, 1); em.inputs['Strength'].default_value = 2.2
outn = nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(em.outputs[0], outn.inputs[0])

bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0)
proto = bpy.context.active_object
proto.data.materials.append(mat)
mesh = proto.data

# Flakes in a box in front of the camera: x across, y depth (1.5 to 30 m), z height.
N = 1600
span_z = 9.0
for i in range(N):
    d = 0.9 + 24.0 * random.random() ** 1.6       # more flakes near the lens
    half_w = d * 0.33 + 0.6
    x0 = random.uniform(-half_w, half_w)
    r = random.uniform(0.012, 0.03) * (0.6 + 0.4 * random.random())
    ob = bpy.data.objects.new(f'f{i}', mesh)
    sc.collection.objects.link(ob)
    ob.scale = (r, r, r * random.uniform(0.7, 1.0))
    fall = random.uniform(0.55, 1.0)            # m per second
    drift = -random.uniform(0.08, 0.22)         # leftward, m per second
    phase = random.uniform(0, 2 * math.pi)
    wob = random.uniform(0.03, 0.09)
    hl = (d * 0.6 + 2.0) / 0.55                 # visible half-height at this depth (scene units)
    z0 = random.uniform(-hl, hl + fall * frames / 30.0)   # no wrap: the build crossfades the loop
    # keyframe every 10 frames; wrap so the layer can loop
    for f in range(1, frames + 1, 10):
        t = (f - 1) / 30.0
        z = z0 - fall * t
        x = x0 + drift * t + wob * math.sin(phase + t * 1.7)
        ob.location = (x, d, z * 0.55)
        ob.keyframe_insert('location', frame=f)
    if ob.animation_data and ob.animation_data.action:
        for fc in getattr(ob.animation_data.action, 'fcurves', []):
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'
bpy.data.objects.remove(proto)

sc.render.filepath = os.path.join(os.path.abspath(out), 'snow_')
bpy.ops.render.render(animation=True)
print('done', frames)
