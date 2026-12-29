"""AXIOM second-version cover art: the whole room leans one way (columns, floor, every iron plumb bob); one gold bob hangs true.
python3 scene.py out.png scale samples"""
import bpy,sys,math,random
from mathutils import Vector
out,scale,spp=sys.argv[1],float(sys.argv[2]),int(sys.argv[3])
import os; HUB=os.getcwd()
LEAN=math.radians(14)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; C=S.collection.objects
def mat(name): 
    m=bpy.data.materials.new(name); m.use_nodes=True; return m,m.node_tree.nodes,m.node_tree.links,m.node_tree.nodes['Principled BSDF']
def obj(name,me,m,parent=None):
    o=bpy.data.objects.new(name,me); C.link(o); me.materials.append(m) if not me.materials else None
    if parent: o.parent=parent
    return o
def lathe(name,prof,n=96):
    v=[];f=[]
    for r,z in prof:
        for i in range(n):
            a=2*math.pi*i/n; v.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(len(prof)-1):
        for i in range(n):
            k=(i+1)%n; f.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.update()
    for p in me.polygons: p.use_smooth=True
    return me
def noise(N,L,coord,sc,det=8,rough=.6):
    t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=sc; t.inputs['Detail'].default_value=det; t.inputs['Roughness'].default_value=rough
    L.new(coord,t.inputs['Vector']); return t.outputs['Fac']
def ramp(N,L,fac,stops):
    r=N.new('ShaderNodeValToRGB'); L.new(fac,r.inputs[0]); e=r.color_ramp.elements
    e[0].position,e[0].color=stops[0][0],(*stops[0][1],1); e[1].position,e[1].color=stops[1][0],(*stops[1][1],1)
    return r.outputs[0]
# --- materials
stone,N,L,B=mat('stone'); co=N.new('ShaderNodeNewGeometry').outputs['Position']
L.new(ramp(N,L,noise(N,L,co,1.6,12,.7),((.35,(.030,.027,.025)),(.72,(.17,.15,.13)))),B.inputs['Base Color']); B.inputs['Roughness'].default_value=.72
b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.55; b.inputs['Distance'].default_value=.05; L.new(noise(N,L,co,9,12,.72),b.inputs['Height']); L.new(b.outputs[0],B.inputs['Normal'])
floor,N,L,B=mat('floor'); co=N.new('ShaderNodeTexCoord').outputs['Object']
br=N.new('ShaderNodeTexBrick'); br.offset=0; br.inputs['Scale'].default_value=1; br.inputs['Brick Width'].default_value=1.5; br.inputs['Row Height'].default_value=1.5; br.inputs['Mortar Size'].default_value=.012
br.inputs['Color1'].default_value=(.020,.018,.017,1); br.inputs['Color2'].default_value=(.030,.027,.025,1); br.inputs['Mortar'].default_value=(.002,.002,.002,1); L.new(co,br.inputs['Vector']); L.new(br.outputs['Color'],B.inputs['Base Color'])
L.new(ramp(N,L,noise(N,L,co,1.1,10,.65),((.40,(.06,)*3),(.66,(.34,)*3))),B.inputs['Roughness'])
b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.12; b.inputs['Distance'].default_value=.02; L.new(noise(N,L,co,14,8),b.inputs['Height']); L.new(b.outputs[0],B.inputs['Normal'])
iron,N,L,B=mat('iron'); co=N.new('ShaderNodeTexCoord').outputs['Object']; B.inputs['Metallic'].default_value=.9
L.new(ramp(N,L,noise(N,L,co,7,10,.7),((.35,(.022,.024,.028)),(.75,(.085,.088,.098)))),B.inputs['Base Color']); L.new(ramp(N,L,noise(N,L,co,11,8),((.3,(.32,)*3),(.7,(.62,)*3))),B.inputs['Roughness'])
b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.3; b.inputs['Distance'].default_value=.01; L.new(noise(N,L,co,30,8),b.inputs['Height']); L.new(b.outputs[0],B.inputs['Normal'])
gold,N,L,B=mat('gold'); co=N.new('ShaderNodeTexCoord').outputs['Object']; B.inputs['Metallic'].default_value=1
L.new(ramp(N,L,noise(N,L,co,14,8),((.3,(.13,)*3),(.7,(.27,)*3))),B.inputs['Roughness'])
img=N.new('ShaderNodeTexImage'); img.image=bpy.data.images.load(HUB+'/assets/brand/flat/ndch_mark_flat_black_2048.png'); img.extension='CLIP'
sx=N.new('ShaderNodeSeparateXYZ'); L.new(co,sx.inputs[0]); cx=N.new('ShaderNodeCombineXYZ')
EM,EZ=.34,.90   # emblem size and height on the bob
for i,(s,c0) in enumerate(((sx.outputs['X'],0),(sx.outputs['Z'],EZ))):
    m=N.new('ShaderNodeMath'); m.operation='MULTIPLY_ADD'; L.new(s,m.inputs[0]); m.inputs[1].default_value=1/EM; m.inputs[2].default_value=.5-c0/EM; L.new(m.outputs[0],cx.inputs[i])
L.new(cx.outputs[0],img.inputs['Vector'])
lt=N.new('ShaderNodeMath'); lt.operation='LESS_THAN'; L.new(sx.outputs['Y'],lt.inputs[0]); lt.inputs[1].default_value=0
ma=N.new('ShaderNodeMath'); ma.operation='MULTIPLY'; L.new(img.outputs['Alpha'],ma.inputs[0]); L.new(lt.outputs[0],ma.inputs[1])
mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(ma.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=(.95,.62,.22,1); mx.inputs[7].default_value=(.012,.008,.004,1); L.new(mx.outputs[2],B.inputs['Base Color'])
b=N.new('ShaderNodeBump'); b.invert=True; b.inputs['Strength'].default_value=1; b.inputs['Distance'].default_value=.02; L.new(ma.outputs[0],b.inputs['Height']); L.new(b.outputs[0],B.inputs['Normal'])
def emit(name,col,st):
    m,N,L,B=mat(name); e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=st; L.new(e.outputs[0],N['Material Output'].inputs[0]); return m
thread=emit('thread',(1,.40,.06),2.2); cord,_,_,B=mat('cord'); B.inputs['Base Color'].default_value=(.10,.085,.07,1); B.inputs['Roughness'].default_value=.6
# --- geometry
room=bpy.data.objects.new('room',None); C.link(room); room.rotation_euler=(0,LEAN,0)      # the whole room rolls
bob_prof=[(.001,0),(.035,.09),(.10,.32),(.18,.62),(.235,.86),(.262,1.02),(.268,1.10),(.262,1.17),(.235,1.21),(.20,1.225),(.20,1.25),(.225,1.265),(.225,1.31),(.20,1.325),(.13,1.345),(.105,1.38),(.10,1.46),(.115,1.475),(.115,1.52),(.10,1.535),(.06,1.55),(.045,1.60),(.001,1.61)]
def smooth(p,a,b,k=8):
    # round the body of the bob: Catmull-Rom between profile points a..b
    o=p[:a]
    for i in range(a,b):
        q=[Vector(p[j]) for j in (max(i-1,a),i,i+1,min(i+2,b))]
        for t in (n/k for n in range(k)): v=.5*((2*q[1])+(q[2]-q[0])*t+(2*q[0]-5*q[1]+4*q[2]-q[3])*t*t+(3*q[1]-q[0]-3*q[2]+q[3])*t**3); o.append((v.x,v.y))
    return o+p[b:]
bob_prof=smooth(bob_prof,1,9); bob_prof=smooth(bob_prof,len(bob_prof)-6,len(bob_prof)-1)
bob=lathe('bob',bob_prof,160); 
cyl=lathe('cy',[(1,0),(1,1)],12)
def hang(x,y,z,s,m,cm,parent,top=11,cr=.011):
    o=obj('b',bob.copy(),m,parent); o.location=(x,y,z); o.scale=(s,)*3; o.rotation_euler=(0,0,0 if parent is None else random.random()*6)
    c=obj('c',cyl.copy(),cm,parent); c.location=(x,y,z+1.6*s); c.scale=(cr*s,cr*s,top)
random.seed(4)
GZ=1.28
hang(0,0,GZ,1.42,gold,thread,None,cr=.0085)
for x,y,z,s in [(-1.75,.9,1.35,.72),(1.62,.7,1.95,.72),(-1.35,3.1,1.15,.74),(1.25,3.3,1.2,.74),(-2.75,3.4,1.5,.74),(2.75,3.2,2.2,.74),(-1.15,6.2,3.75,.70),(1.75,6.6,2.9,.78),(-2.1,6.4,2.5,.78),(2.35,6.2,1.55,.78),(-3.5,7,1.6,.78),(3.7,7,2.4,.78),(-2.4,10.4,1.2,.8),(1.7,10,2.6,.8),(-2.0,-.3,3.1,.60),(2.15,-.2,3.05,.60)]:
    hang(x,y,z,s,iron,cord,room)
fl=[];n=20
def column(x,y,r=.52,h=12):
    v=[];K=140
    for z in (0,h):
        for i in range(K):
            a=2*math.pi*i/K; q=r*(1-.075*abs(math.sin(10*a))); v.append((q*math.cos(a),q*math.sin(a),z))
    me=bpy.data.meshes.new('col'); me.from_pydata(v,[],[(i,(i+1)%K,K+(i+1)%K,K+i) for i in range(K)]); o=obj('col',me,stone,room); o.location=(x,y,0)
    bs=obj('base',lathe('base',[(r*1.5,0),(r*1.5,.22),(r*1.35,.24),(r*1.38,.36),(r*1.2,.44),(r*1.08,.50),(r*1.0,.56)]),stone,room); bs.location=(x,y,0); [setattr(p,'use_smooth',False) for p in bs.data.polygons]
for y in (1.6,5,8.4,11.8,15.2):
    for sgn in (-1,1): column(sgn*3.1,y); column(sgn*6.4,y+.6)
me=bpy.data.meshes.new('fl'); me.from_pydata([(-30,-14,0),(30,-14,0),(30,40,0),(-30,40,0)],[],[(0,1,2,3)]); obj('fl',me,floor,room)
door=emit('door',(1,.50,.17),1.6); N=door.node_tree.nodes; L=door.node_tree.links
g=N.new('ShaderNodeNewGeometry'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],sp.inputs[0]); mr=N.new('ShaderNodeMapRange'); L.new(sp.outputs['Z'],mr.inputs[0]); mr.inputs[1].default_value=0; mr.inputs[2].default_value=13; mr.inputs[3].default_value=2.4; mr.inputs[4].default_value=.0
L.new(mr.outputs[0],N['Emission'].inputs[1])
# a tall doorway of light at the far end, leaning with everything else
me=bpy.data.meshes.new('d'); me.from_pydata([(-.72,19,0),(.72,19,0),(.72,19,16),(-.72,19,16)],[],[(0,1,2,3)]); obj('door',me,door,room)
me=bpy.data.meshes.new('w'); me.from_pydata([(-20,19.2,0),(20,19.2,0),(20,19.2,16),(-20,19.2,16)],[],[(0,1,2,3)]); obj('wall',me,stone,room)
# --- light
def area(loc,tgt,size,p,col):
    d=bpy.data.lights.new('a','AREA'); d.size=size; d.energy=p; d.color=col; o=bpy.data.objects.new('a',d); C.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
area((-2.6,-3.2,6.2),(0,0,2.4),1.3,760,(1,.80,.52))      # key on the gold bob
area((3.4,-1.0,3.6),(0,0,2.2),.8,240,(1,.70,.40))          # warm edge
area((0,8,11),(0,5,0),5,900,(.62,.72,1.0))               # cool top light on the ranks
area((-7,3,5),(0,4,2),2.5,520,(1,.66,.36))
area((5.5,-3,7),(3,3,2),3,330,(.75,.80,1))
area((0,-6.5,4.6),(0,0,2.4),2.0,150,(1,.86,.66))
area((-.9,-4.2,.7),(0,0,2.2),1.5,70,(1,.78,.50))
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.010,.011,.014,1)
vm=bpy.data.materials.new('vol'); vm.use_nodes=True; N=vm.node_tree.nodes; N.clear(); o_=N.new('ShaderNodeOutputMaterial'); vs=N.new('ShaderNodeVolumeScatter'); vs.inputs['Density'].default_value=.0085; vs.inputs['Anisotropy'].default_value=.45; vm.node_tree.links.new(vs.outputs[0],o_.inputs['Volume'])
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,9,6)); q=bpy.context.object; q.scale=(24,21,16); q.data.materials.append(vm)
# --- camera
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); C.link(co); co.location=(0,-7.6,1.75); co.rotation_euler=(Vector((0,0,2.35))-co.location).to_track_quat('-Z','Y').to_euler(); cam.sensor_fit='VERTICAL'; cam.sensor_height=36; cam.lens=52
cam.dof.use_dof=True; cam.dof.focus_distance=7.6; cam.dof.aperture_fstop=2.8; S.camera=co
R=S.render; R.engine='CYCLES'; S.cycles.samples=spp; S.cycles.use_denoising=True; S.cycles.denoiser='OPENIMAGEDENOISE'; S.cycles.volume_step_rate=2; S.cycles.max_bounces=6; S.cycles.use_adaptive_sampling=True; S.cycles.sample_clamp_indirect=4
R.resolution_x,R.resolution_y=1452,2180; R.resolution_percentage=int(scale*100); S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.05
R.image_settings.file_format='PNG'; R.filepath=out; bpy.ops.render.render(write_still=True)
