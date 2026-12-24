"""Finishing pass in Blender's compositor (no 3D render).
blender -b -noaudio --python post.py -- painted IN.png OUT.png
painted: the photoreal render turned into an oil painting (Kuwahara, Blender 4.0), with a bolder REALMS grade.
"""
import bpy, sys
argv = sys.argv[sys.argv.index('--') + 1:]
MODE, IN, OUT = argv[0], argv[1], argv[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
img = bpy.data.images.load(IN if not __import__('os').path.isdir(IN) else __import__('os').path.join(IN, sorted(f for f in __import__('os').listdir(IN) if f.endswith('.png'))[0]))
sc.render.resolution_x, sc.render.resolution_y = img.size[0], img.size[1]
sc.render.resolution_percentage = 100
sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; sc.cycles.use_denoising = False
sc.view_settings.view_transform = 'Standard'
sc.use_nodes = True
nt = sc.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
src = nt.nodes.new('CompositorNodeImage'); src.image = img
last = src.outputs['Image']
if MODE == 'painted':
    k = nt.nodes.new('CompositorNodeKuwahara'); k.variation = 'ANISOTROPIC'
    try:
        k.inputs['Size'].default_value = 9
    except Exception:
        k.size = 9
    try:
        k.sharpness = 0.6; k.eccentricity = 1.2; k.uniformity = 4
    except Exception:
        pass
    nt.links.new(last, k.inputs['Image']); last = k.outputs[0]
    cb = nt.nodes.new('CompositorNodeColorBalance'); cb.correction_method = 'LIFT_GAMMA_GAIN'
    cb.lift = (0.97, 0.96, 1.06); cb.gamma = (1.03, 1.0, 0.98); cb.gain = (1.12, 1.03, 0.92)
    nt.links.new(last, cb.inputs['Image']); last = cb.outputs[0]
    hs = nt.nodes.new('CompositorNodeHueSat'); hs.inputs['Saturation'].default_value = 1.25
    nt.links.new(last, hs.inputs['Image']); last = hs.outputs[0]
    gl = nt.nodes.new('CompositorNodeGlare'); gl.glare_type = 'FOG_GLOW'; gl.threshold = 0.7; gl.size = 8; gl.mix = -0.5
    nt.links.new(last, gl.inputs['Image']); last = gl.outputs[0]
comp = nt.nodes.new('CompositorNodeComposite'); nt.links.new(last, comp.inputs['Image'])
sc.render.image_settings.file_format = 'PNG'
import os
if os.path.isdir(IN):           # a folder of frames: same graph, one image at a time
    os.makedirs(OUT, exist_ok=True)
    for f in sorted(os.listdir(IN)):
        if not f.endswith('.png'): continue
        img.filepath = os.path.join(IN, f); img.reload()
        sc.render.filepath = os.path.join(OUT, f)
        bpy.ops.render.render(write_still=True)
    print('WROTE', OUT)
else:
    sc.render.filepath = OUT
    bpy.ops.render.render(write_still=True)
    print('WROTE', OUT)
