import bpy,math,sys
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=int(sys.argv[2]) if len(sys.argv)>2 else 96;S.cycles.use_denoising=True
S.render.resolution_x=S.render.resolution_y=int(sys.argv[3]) if len(sys.argv)>3 else 900
S.render.film_transparent=True;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
F=bpy.data.fonts.load('/root/.fonts/CormorantGaramond-Bold.ttf')
def letter(ext,bev,off,z,res=10):
    c=bpy.data.curves.new('R','FONT');c.body='R';c.font=F;c.size=2.6;c.align_x='CENTER';c.align_y='CENTER';c.extrude=ext;c.bevel_depth=bev;c.bevel_resolution=res;c.offset=off;c.resolution_u=32
    o=bpy.data.objects.new('R',c);o.location=(0,0,z);S.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False)
    for p in o.data.polygons:p.use_smooth=True
    return o
def mat(n):
    m=bpy.data.materials.new(n);m.use_nodes=True;return m,m.node_tree.nodes,m.node_tree.links,m.node_tree.nodes['Principled BSDF']
# velvet: dark crimson body, strong sheen, brushed nap
v,N,K,P=mat('velvet');P.inputs['Roughness'].default_value=.95;P.inputs['Specular IOR Level'].default_value=.12
P.inputs['Sheen Weight'].default_value=1;P.inputs['Sheen Roughness'].default_value=.34;P.inputs['Sheen Tint'].default_value=(1,.10,.10,1)
tc=N.new('ShaderNodeTexCoord');n1=N.new('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=2.6;n1.inputs['Detail'].default_value=4;n1.inputs['Distortion'].default_value=1.2;K.new(tc.outputs['Object'],n1.inputs['Vector'])
r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.36;r.color_ramp.elements[0].color=(.050,.0015,.004,1);r.color_ramp.elements[1].position=.66;r.color_ramp.elements[1].color=(.26,.006,.014,1);K.new(n1.outputs[0],r.inputs[0]);K.new(r.outputs[0],P.inputs['Base Color'])
n2=N.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=150;n2.inputs['Detail'].default_value=2;K.new(tc.outputs['Object'],n2.inputs['Vector'])
b1=N.new('ShaderNodeBump');b1.inputs['Strength'].default_value=.45;b1.inputs['Distance'].default_value=.012;K.new(n2.outputs[0],b1.inputs['Height'])
b2=N.new('ShaderNodeBump');b2.inputs['Strength'].default_value=.55;b2.inputs['Distance'].default_value=.10;K.new(n1.outputs[0],b2.inputs['Height']);K.new(b1.outputs[0],b2.inputs['Normal']);K.new(b2.outputs[0],P.inputs['Normal'])
g,N,K,P=mat('gold');P.inputs['Base Color'].default_value=(.83,.50,.16,1);P.inputs['Metallic'].default_value=1;P.inputs['Roughness'].default_value=.24
a=letter(.05,.085,-.030,.16);a.data.materials.clear();a.data.materials.append(v)
h=letter(.03,.030,.052,0,6);h.data.materials.clear();h.data.materials.append(g)
def area(loc,rot,e,size,c):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=size;l.color=c;o=bpy.data.objects.new('l',l);o.location=loc;S.collection.objects.link(o)
    from mathutils import Vector;o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-3.2,3.4,3.2),0,330,1.6,(1,.86,.66));area((3.6,-1.6,1.4),0,120,1.2,(1,.72,.48));area((0,.5,5),0,55,4,(1,.92,.85));area((-1,-4,1.2),0,60,1,(1,.6,.4))
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(.10,.07,.05,1);W.node_tree.nodes['Background'].inputs[1].default_value=.5
c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=2.35;o=bpy.data.objects.new('c',c);o.location=(0,0,8);S.collection.objects.link(o);S.camera=o
xs=[(h.matrix_world@q.co) for q in h.data.vertices];o.location.x=(min(p.x for p in xs)+max(p.x for p in xs))/2;o.location.y=(min(p.y for p in xs)+max(p.y for p in xs))/2
if len(sys.argv)>4:
    for mm,cc in((v,(1,1,1,1)),(g,(0,0,0,1))):
        nt=mm.node_tree;e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=cc;nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
    S.view_settings.view_transform='Standard';S.view_settings.look='None';S.cycles.use_denoising=False
S.render.filepath=sys.argv[1];bpy.ops.render.render(write_still=True)
