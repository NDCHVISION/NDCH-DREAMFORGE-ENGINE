"""RESONANCE: the Blender scene (Cycles, CPU). Builds everything in code, no .blend needed.

  python3 scene.py 1080 1920 3 ren "range(0,60)"   # width height samples outdir frames
  python3 scene.py blend 760 resonance.blend        # save frame 760 as a .blend to open in Blender

Finished frames are skipped, so a stopped render resumes. Frame f is written as <outdir>/<f+100>.exr.
"""
import bpy,sys,numpy as np,os,time
from math import *
from mathutils import Vector,Matrix
from timeline import *
from scipy.ndimage import gaussian_filter,map_coordinates
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; C=S.collection
rng=np.random.default_rng(5)
# ---------- helpers
class NT:
    def __init__(s,m): s.t=m.node_tree; s.n=s.t.nodes; s.l=s.t.links
    def a(s,ty,inp=None,**k):
        n=s.n.new(ty)
        for q,v in k.items(): setattr(n,q,v)
        for q,v in (inp or {}).items():
            if hasattr(v,'node'): s.l.new(v,n.inputs[q])
            else: n.inputs[q].default_value=v
        return n
    def m(s,op,a,b=0,c=None,clamp=False):
        n=s.n.new('ShaderNodeMath'); n.operation=op; n.use_clamp=clamp
        for i,v in enumerate([a,b]+([c] if c is not None else [])):
            if hasattr(v,'node'): s.l.new(v,n.inputs[i])
            else: n.inputs[i].default_value=v
        return n.outputs[0]
    def ramp(s,fac,a,b): 
        n=s.a('ShaderNodeMapRange',{'Value':fac,'From Min':a,'From Max':b}); n.interpolation_type='SMOOTHSTEP'; return n.outputs[0]
    def mix(s,f,a,b):
        n=s.n.new('ShaderNodeMix'); n.data_type='RGBA'
        for i,v in ((0,f),(6,a),(7,b)):
            if hasattr(v,'node'): s.l.new(v,n.inputs[i])
            else: n.inputs[i].default_value=v
        return n.outputs[2]
def mat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=NT(m); t.n.clear()
    o=t.a('ShaderNodeOutputMaterial'); b=t.a('ShaderNodeBsdfPrincipled'); t.l.new(b.outputs[0],o.inputs[0]); return m,t,b
def put(t,b,**k):
    names={'col':'Base Color','met':'Metallic','ro':'Roughness','em':'Emission Color','es':'Emission Strength','sh':'Sheen Weight','sr':'Sheen Roughness','st':'Sheen Tint','coat':'Coat Weight','cr':'Coat Roughness','nor':'Normal','an':'Anisotropic','spec':'Specular IOR Level'}
    for q,v in k.items():
        i=b.inputs[names[q]]
        if hasattr(v,'node'): t.l.new(v,i)
        else: i.default_value=v
# ---------- sea
A,Rn=1000,430
RI,RO=5.35,52.
u=np.linspace(0,1,Rn); rad=RI+(RO-RI)*(u*.45+.55*u**2.2)
th=np.linspace(0,2*pi,A,endpoint=False)
R,T=np.meshgrid(rad,th,indexing='ij'); X=R*np.cos(T); Y=R*np.sin(T)
def noise2(X,Y,sc,seed):
    g=np.random.default_rng(seed).normal(size=(256,256)); g=gaussian_filter(g,1.6,mode='wrap'); g/=g.std()
    return map_coordinates(g,[(X/sc*3.2)%256,(Y/sc*3.2)%256],order=3,mode='grid-wrap')
far=np.clip((R-RI)/14,0,1)
warp=far*(2.5*noise2(X+90,Y+40,14,1)+1.0*noise2(X+20,Y+70,6.0,2))
ph=(R-RI+warp)/2.35+.001
fr=ph%1.0
def bump(x,a,b): 
    t=np.clip((x-a)/(b-a),0,1); return np.sqrt(np.clip(1-(2*t-1)**2,0,1))
vel=.60
prof=np.where(fr<vel, .95*bump(fr,0,vel)**.9, .34*bump(fr,vel,1))
amp=.20+1.35*np.clip((R-RI)/11,0,1)
fold=.10*noise2(X,Y,2.2,3)*(fr<vel)*bump(fr,0,vel)*far
terr=far*(1.0*noise2(X+5,Y+5,22,4))+np.clip((R-17)/30,0,1)**1.5*8.5
Z0=prof*amp*(1+.3*noise2(X,Y,9,6)*far)+fold+terr*.75-.15*(1-far)
idx=np.arange(A*Rn).reshape(Rn,A)
q=np.stack([idx[:-1],idx[1:],np.roll(idx,-1,1)[1:],np.roll(idx,-1,1)[:-1]],-1).reshape(-1,4)
me=bpy.data.meshes.new('sea')
me.vertices.add(A*Rn); me.loops.add(q.size); me.polygons.add(len(q))
co=np.stack([X,Y,Z0],-1).reshape(-1,3).astype('f4'); me.vertices.foreach_set('co',co.ravel())
me.loops.foreach_set('vertex_index',q.ravel().astype('i4')); me.polygons.foreach_set('loop_start',np.arange(0,q.size,4,dtype='i4'))
me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(q),bool))
for nm,v in (('ph',ph),('glow',ph*0)):
    a=me.attributes.new(nm,'FLOAT','POINT'); a.data.foreach_set('value',v.ravel().astype('f4'))
sea=bpy.data.objects.new('sea',me); C.objects.link(sea)
IMG=bpy.data.images.load(os.path.abspath('tex.png')); IMG.colorspace_settings.name='Non-Color'
def tex(t,co,scale):
    mp=t.a('ShaderNodeMapping',{'Vector':co}); mp.inputs['Scale'].default_value=(scale,)*3
    n=t.a('ShaderNodeTexImage',{'Vector':mp.outputs[0]},image=IMG); return t.a('ShaderNodeSeparateColor',{'Color':n.outputs[0]}).outputs
def veins(t,co,scale):
    n=t.a('ShaderNodeTexNoise',{'Vector':co,'Scale':scale,'Detail':5.,'Roughness':.62,'Distortion':1.2})
    d=t.m('ABSOLUTE',t.m('SUBTRACT',n.outputs[0],.5)); return t.m('SUBTRACT',1.,t.ramp(d,0.,.022)),n.outputs[0]
m,t,b=mat('sea'); me.materials.append(m); m1=m
at=t.a('ShaderNodeAttribute',attribute_name='ph').outputs['Fac']; gl=t.a('ShaderNodeAttribute',attribute_name='glow').outputs['Fac']
f=t.m('FRACT',at); isv=t.m('LESS_THAN',f,vel)
e1=t.m('MINIMUM',f,t.m('SUBTRACT',1.,f)); e2=t.m('ABSOLUTE',t.m('SUBTRACT',f,vel)); ed=t.m('MINIMUM',e1,e2)
gold=t.m('SUBTRACT',1.,t.ramp(ed,.011,.019)); piping=t.m('SUBTRACT',1.,t.ramp(ed,.02,.05))
geo=t.a('ShaderNodeNewGeometry'); pos=t.a('ShaderNodeTexCoord').outputs['Object']
q=tex(t,pos,1/13.); v,fz,st_=q[0],q[1],q[2]
velc=t.mix(t.ramp(fz,.25,.8),(.016,.0004,.0012,1),(.125,.0030,.0085,1)); mar=t.mix(t.m('MULTIPLY',v,.9),(.006,.0056,.007,1),(.55,.34,.14,1))
c=t.mix(isv,mar,velc); c=t.mix(gold,c,(.95,.58,.20,1))
bh=t.m('ADD',t.m('MULTIPLY',fz,t.m('MULTIPLY',isv,.34)),t.m('MULTIPLY',piping,.05))
bp=t.a('ShaderNodeBump',{'Height':bh,'Strength':.6,'Distance':1.}).outputs[0]
ro=t.m('ADD',t.m('MULTIPLY',isv,.62),.20)
put(t,b,col=c,met=gold,ro=ro,nor=bp,sh=t.m('MULTIPLY',isv,t.m('SUBTRACT',1.,gold)),sr=.28,st=(.85,.035,.055,1),em=(1.,.43,.10,1),
    es=t.m('MULTIPLY',t.m('ADD',t.m('MULTIPLY',gold,14.),t.m('MULTIPLY',t.m('MULTIPLY',v,t.m('SUBTRACT',1.,isv)),2.2)),gl))
# ---------- dais: polished disc
m2,t,b=mat('disc'); pos=t.a('ShaderNodeTexCoord').outputs['Object']
sx=t.a('ShaderNodeSeparateXYZ',{'Vector':pos}); rr=t.m('SQRT',t.m('ADD',t.m('POWER',sx.outputs[0],2.),t.m('POWER',sx.outputs[1],2.)))
v=tex(t,pos,1/9.)[0]
ring=0
for r0,w in ((5.05,.035),(4.86,.012),(1.12,.018)):
    k=t.m('SUBTRACT',1.,t.ramp(t.m('ABSOLUTE',t.m('SUBTRACT',rr,r0)),w,w+.012)); ring=k if ring==0 else t.m('MAXIMUM',ring,k)
c=t.mix(t.m('MULTIPLY',v,.45),(.006,.0055,.007,1),(.30,.19,.09,1)); c=t.mix(ring,c,(.95,.58,.2,1))
G=t.a('ShaderNodeValue'); 
put(t,b,col=c,met=ring,ro=.13,em=(1.,.43,.1,1),es=t.m('MULTIPLY',ring,G.outputs[0]))
def lathe(name,prof,mt,n=192):
    vs=[(r*cos(2*pi*i/n),r*sin(2*pi*i/n),z) for r,z in prof for i in range(n)]
    fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]
    d=bpy.data.meshes.new(name); d.from_pydata(vs,[],fs); d.polygons.foreach_set('use_smooth',[True]*len(fs)); d.materials.append(mt)
    o=bpy.data.objects.new(name,d); C.objects.link(o); return o
def rnd(pts,r=.05): # small chamfers so smooth shading holds
    out=[]
    for i,p in enumerate(pts):
        if 0<i<len(pts)-1:
            p=np.array(p); a=np.array(pts[i-1])-p; c=np.array(pts[i+1])-p; la,lc=np.hypot(*a),np.hypot(*c); q=min(r,la/3,lc/3)
            A_=p+a/la*q; C_=p+c/lc*q
            out+=[tuple(p+a/la*q*1.6),tuple(A_),tuple(.25*A_+.5*p+.25*C_),tuple(C_),tuple(p+c/lc*q*1.6)]
        else: out.append(p)
    return out
lathe('disc',rnd([(0.001,0),(5.15,0),(5.25,-.12),(5.40,-.14),(5.8,-1.2)],.04),m2)
# ---------- metal of the symbol
m3,t,b=mat('metal'); pos=t.a('ShaderNodeTexCoord').outputs['Object']
GO=t.a('ShaderNodeValue'); HE=t.a('ShaderNodeValue')
n1=t.a('ShaderNodeTexNoise',{'Vector':pos,'Scale':2.6,'Detail':7.,'Roughness':.72,'Distortion':.4}).outputs[0]
mp=t.a('ShaderNodeMapping',{'Vector':pos}); mp.inputs['Scale'].default_value=(.7,30.,1.)
br=t.a('ShaderNodeTexNoise',{'Vector':mp.outputs[0],'Scale':2.2,'Detail':3.}).outputs[0]
nr=t.a('ShaderNodeSeparateXYZ',{'Vector':t.a('ShaderNodeVectorTransform',{'Vector':t.a('ShaderNodeNewGeometry').outputs['Normal']},vector_type='NORMAL',convert_from='WORLD',convert_to='OBJECT').outputs[0]})
ny=t.m('ABSOLUTE',nr.outputs[1]); edge=t.m('MULTIPLY',t.ramp(ny,.05,.25),t.m('SUBTRACT',1.,t.ramp(ny,.9,.985)))
bronze=t.mix(t.ramp(n1,.38,.66),(.060,.034,.018,1),(.36,.19,.075,1)); bronze=t.mix(edge,bronze,(.98,.62,.25,1))
goldc=t.mix(br,(.80,.47,.13,1),(1.,.70,.28,1)); goldc=t.mix(edge,goldc,(1.,.80,.42,1))
c=t.mix(GO.outputs[0],bronze,goldc)
r1=t.m('ADD',.22,t.m('MULTIPLY',n1,.28)); r2=t.m('ADD',.20,t.m('MULTIPLY',br,.16)); ro=t.m('ADD',t.m('MULTIPLY',r1,t.m('SUBTRACT',1.,GO.outputs[0])),t.m('MULTIPLY',r2,GO.outputs[0]))
bp=t.a('ShaderNodeBump',{'Height':t.m('ADD',t.m('MULTIPLY',n1,t.m('MULTIPLY',.05,t.m('SUBTRACT',1.,t.m('MULTIPLY',GO.outputs[0],.97)))),t.m('MULTIPLY',br,.012)),'Strength':.35,'Distance':.6}).outputs[0]
hn=t.ramp(t.m('ADD',n1,t.m('MULTIPLY',HE.outputs[0],.22)),.60,.86)
put(t,b,col=c,met=1.,ro=ro,nor=bp,em=t.mix(hn,(1.,.10,.012,1),(1.,.45,.10,1)),es=t.m('MULTIPLY',t.m('MULTIPLY',hn,HE.outputs[0]),3.2))
stem=lathe('stem',[(.001,0),(.30,.02),(.44,.14),(.47,.32),(.42,.52),(.30,.66),(.22,.74),(.27,.79),(.27,.86),(.20,.92),(.20,2.55),(.25,2.62),(.25,2.75),(.001,2.8)],m3,96)
# outline poses, right half: list of segments with fixed counts
def seg(pts,n):
    pts=np.array(pts,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(pts,axis=0).T))]; s=np.linspace(0,d[-1],n+1)[:-1]
    return np.c_[np.interp(s,d,pts[:,0]),np.interp(s,d,pts[:,1])]
def arc(cx,cz,r,a0,a1,n=24): 
    a=np.linspace(a0,a1,n); return [(cx+r*cos(q),cz+r*sin(q)) for q in a]
cnt=(14,26,44,8,44,22)
def shoulder():
    P=np.array([(.24,2.5),(.40,2.95),(1.18,3.15),(1.2,4.1)]); q=np.linspace(0,1,24)[:,None]
    return ((1-q)**3*P[0]+3*(1-q)**2*q*P[1]+3*(1-q)*q*q*P[2]+q**3*P[3]).tolist()
fork=[[(.0,2.45),(.24,2.5)],shoulder(),[(1.2,4.1),(1.2,8.7)],[(1.2,8.7),(.66,8.7)],[(.66,8.7),(.66,4.15)],arc(0,4.15,.66,0,-pi/2)]
def rot(p,c,a): x,z=p[0]-c[0],p[1]-c[1]; return (c[0]+x*cos(a)+z*sin(a),c[1]-x*sin(a)+z*cos(a))
vv=radians(30.4); L=4.6
d=np.array((sin(vv),cos(vv)))
V=[[(0,1.0),(.5,1.0)],[(.5,1.0),(.62,2.35)],[(.62,2.35),tuple(np.array((.62,2.35))+d*(L+.3))],[tuple(np.array((.62,2.35))+d*(L+.3)),tuple(np.array((0,3.2))+d*L)],[tuple(np.array((0,3.2))+d*L),(.35,3.8)],[(.35,3.8),(0,3.2)]]
# tine points along the Y arm: bend at the horizontal
Yp=[[(0,0),(.65,0)],[(.65,0),(.65,2.29)],[(.65,2.29),(2.15,4.86),(3.30,4.86)],[(3.30,4.86),(2.98,5.545)],[(2.98,5.545),(1.29,5.545),(.4,3.95)],[(.4,3.95),(0,3.26)]]
def pose(P): return np.vstack([seg(s,n) for s,n in zip(P,cnt)])
PF,PV,PY=pose(fork),pose(V),pose(Yp)
def outline(mo,vb):
    a=PF*(1-mo)+PV*mo; bb=PV*(1-mo)+PY*mo; P=a*(1-mo)+bb*mo
    if abs(vb)>1e-4:
        P=P.copy(); k=np.clip((P[:,1]-3.6)/5.1,0,1)**2; P[:,0]+=k*vb*.085
    M=P[1:].copy(); M=np.vstack([M,[[0,3.49*(1-mo)+3.26*mo]]])
    left=M[:-1][::-1]*[-1,1]
    return np.vstack([P[:1],M,left])
def curve(name,ext,bev,res=3):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=ext; c.bevel_depth=bev; c.bevel_resolution=res; c.offset=-bev; c.materials.append(m3)
    o=bpy.data.objects.new(name,c); o.rotation_euler=(pi/2,0,0); C.objects.link(o); return o
def setsp(c,loops):
    c.splines.clear()
    for P in loops:
        s=c.splines.new('POLY'); s.points.add(len(P)-1); s.points.foreach_set('co',np.c_[P,np.zeros(len(P)),np.ones(len(P))].astype('f4').ravel()); s.use_cyclic_u=True
    for s in c.splines: s.use_smooth=False
fk=curve('fork',.27,.05); arch=curve('arch',.40,.07); emb=curve('emblem',.42,.075); emb2=curve('emblem_ridge',.50,.03)
zc,RO_,RI_=3.67,4.33,3.53
def ringpts(r,a0,a1,n): a=np.linspace(a0,a1,n); return np.c_[r*np.cos(a),zc+r*np.sin(a)]
ai=np.arcsin((4.86-zc)/RI_); aj=np.arcsin((5.545-zc)/RI_)
half=[(.65,0),(.65,2.29),(2.15,4.86)]
R_=np.vstack([half,ringpts(RI_,ai,-.015,16)]); 
outer=np.vstack([R_,ringpts(RO_,-.015,pi+.015,160),(R_*[-1,1])[::-1]])
hole=np.vstack([[(0,3.26),(1.29,5.545)],ringpts(RI_,aj,pi-aj,110),[(-1.29,5.545)]])
setsp(emb.data,[outer,hole])
# raised inner panel (the brand's double bevel)
emb2.data.offset=-.17; setsp(emb2.data,[outer,hole])
m4,t,b=mat('arch_stone'); pos=t.a('ShaderNodeTexCoord').outputs['Object']; q=tex(t,pos,1/7.); AG=t.a('ShaderNodeObjectInfo').outputs['Color']
rs=t.m('SQRT',t.m('ADD',t.m('POWER',t.a('ShaderNodeSeparateXYZ',{'Vector':pos}).outputs[0],2.),t.m('POWER',t.a('ShaderNodeSeparateXYZ',{'Vector':pos}).outputs[1],2.)))
ir=t.a('ShaderNodeAttribute',attribute_name='inl').outputs['Fac']
c=t.mix(t.m('MULTIPLY',q[0],.9),(.010,.009,.010,1),(.55,.34,.14,1)); c=t.mix(ir,c,(.95,.58,.2,1))
gs=t.a('ShaderNodeSeparateColor',{'Color':AG}).outputs[0]
put(t,b,col=c,met=ir,ro=t.m('ADD',.22,t.m('MULTIPLY',q[2],.25)),em=(1.,.40,.09,1),es=t.m('MULTIPLY',gs,t.m('ADD',t.m('MULTIPLY',ir,16.),t.m('MULTIPLY',q[0],1.5))),nor=t.a('ShaderNodeBump',{'Height':t.m('MULTIPLY',q[2],.12),'Strength':.4}).outputs[0])
ARCH=[]
def ringarch(y,r,w,dp,zc_):
    # profile in (radial, depth) with a gold inlay channel on the front face
    P=[(-w,dp),(-w,-dp+.12),(-w+.12,-dp),(-.16,-dp),(-.12,-dp-.03),(.12,-dp-.03),(.16,-dp),(w-.12,-dp),(w,-dp+.12),(w,dp)]
    inl=[0,0,0,0,1,1,0,0,0,0]; n=260; vs=[];at=[];fs=[]
    for i in range(n):
        a=2*pi*i/n
        for (p,d_),k in zip(P,inl): vs.append(((r+p)*cos(a),(r+p)*sin(a),-d_)); at.append(k)
    K=len(P)
    for i in range(n):
        for j in range(K): fs.append((i*K+j,((i+1)%n)*K+j,((i+1)%n)*K+(j+1)%K,i*K+(j+1)%K))
    d=bpy.data.meshes.new('ring'); d.from_pydata(vs,[],fs); q_=d.attributes.new('inl','FLOAT','POINT'); q_.data.foreach_set('value',at); d.materials.append(m4)
    o=bpy.data.objects.new('ring',d); o.location=(0,y,zc_); o.rotation_euler=(pi/2,0,0); C.objects.link(o); ARCH.append((o,y,r))
for y,r,w in ((11,9.2,.62),(16.5,12.8,.8),(23,17.2,1.0),(31,22.6,1.25),(41,29.5,1.6)): ringarch(y,r,w,.5+.02*r,3.6)
# ---------- lights
def area(name,loc,tg,size,power,col,sy=None):
    l=bpy.data.lights.new(name,'AREA'); l.energy=power; l.color=col; l.size=size; 
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new(name,l); o.location=loc; o.rotation_euler=(Vector(tg)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); C.objects.link(o); return o
metal=bpy.data.collections.new('metalonly'); C.children.link(metal)
for o in (fk,stem,arch,emb,emb2): metal.objects.link(o)
def only(l): l.light_linking.receiver_collection=metal
top=area('top',(2,8,24),(0,0,2),5,5200,(1,.72,.42))
rim=area('rim',(-22,16,9),(0,2,0),7,8200,(1,.36,.16),12); rim2=area('rim2',(24,10,7),(0,0,1),6,4200,(1,.60,.30),10)
key=area('key',(9,-12,14),(0,0,4.5),3.2,2100,(1,.78,.52),14); fill=area('fill',(-10,-13,5),(0,0,4.5),2.5,700,(.55,.62,1.),12); strip=area('strip',(-13,6,7),(0,0,5),2,1500,(1,.55,.28),14)
gleam=area('gleam',(0,-30,9),(0,0,4.5),2.2,0,(1,.86,.62),26); panel=area('panel',(0,-36,15),(0,0,4.2),34,0,(1,.62,.28),13)
for l in (key,fill,strip,gleam,panel): only(l)
seaL=area('seaL',(-26,34,15),(0,0,0),16,9000,(1,.40,.22)); front=area('front',(16,-30,16),(0,-6,0),14,2600,(.95,.55,.40))
for l in (seaL,front,rim2,top): l.visible_glossy=False
pl=bpy.data.lights.new('core','POINT'); pl.color=(1,.42,.12); pl.shadow_soft_size=.8; po=bpy.data.objects.new('core',pl); C.objects.link(po); po.location=(0,-2.2,4.4); po.visible_glossy=False
for q_ in (m1,m2,m3,m4): q_.cycles.emission_sampling='NONE'
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; t=NT(W); t.n.clear()
g=t.a('ShaderNodeTexCoord').outputs['Generated']; sz=t.a('ShaderNodeSeparateXYZ',{'Vector':g})
band=t.m('MULTIPLY',t.ramp(sz.outputs[2],-.05,.10),t.m('SUBTRACT',1.,t.ramp(sz.outputs[2],.12,.5)))
stripe=t.ramp(t.m('SINE',t.m('MULTIPLY',t.m('ARCTAN2',sz.outputs[0],sz.outputs[1]),5.)),.55,.95)
wc=t.mix(band,(.006,.004,.006,1),(.16,.055,.03,1)); wc2=t.mix(t.m('MULTIPLY',stripe,t.ramp(sz.outputs[2],.25,.6)),wc,(.30,.17,.09,1))
lp=t.a('ShaderNodeLightPath').outputs['Is Camera Ray']; camc=t.mix(band,(.004,.003,.004,1),(.030,.010,.009,1))
bg=t.a('ShaderNodeBackground',{'Color':t.mix(lp,wc2,camc)}); o=t.a('ShaderNodeOutputWorld'); t.l.new(bg.outputs[0],o.inputs[0])
# ---------- camera & render
cd=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cd); C.objects.link(cam); S.camera=cam; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.clip_end=300; cam.rotation_mode='QUATERNION'
def cammat(f):
    p,tg,lens,roll,foc=camera(f); q=(Vector(tg)-Vector(p)).to_track_quat('-Z','Y'); M=q.to_matrix()@Matrix.Rotation(roll,3,'Z'); return p,M,lens,foc,tg
def setcam(f):
    s,a,b=shot(f)
    if cam.animation_data: cam.animation_data_clear()
    for k in (-1,0,1):
        g=min(max(f+k,a),b-1e-3) if k else f
        p,M,l,foc,tg=cammat(g)
        cam.location=p; cam.rotation_quaternion=M.to_quaternion(); cam.keyframe_insert('location',frame=100+k); cam.keyframe_insert('rotation_quaternion',frame=100+k)
    p,M,l,foc,tg=cammat(f); cd.lens=l; cd.dof.use_dof=bool(foc)
    if foc: cd.dof.focus_distance=float(np.linalg.norm(np.array(p)-np.array((-.93,-.32,tg[2])))); cd.dof.aperture_fstop=.28
    S.frame_set(100)
S.render.engine='CYCLES'; cy=S.cycles; cy.device='CPU'
cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.denoising_input_passes='RGB_ALBEDO_NORMAL'; cy.denoising_prefilter='FAST'
cy.max_bounces=3; cy.diffuse_bounces=0; cy.glossy_bounces=3; cy.light_sampling_threshold=.05; W.cycles.sampling_method='NONE'; cy.transmission_bounces=0; cy.volume_bounces=0; cy.sample_clamp_indirect=4; cy.sample_clamp_direct=30; cy.caustics_reflective=False; cy.caustics_refractive=False
cy.use_adaptive_sampling=False; cy.use_light_tree=False
S.render.use_persistent_data=True; S.render.use_motion_blur=True; S.render.motion_blur_shutter=.5
S.render.threads_mode='AUTO'; S.view_layers[0].use_pass_z=True
S.render.image_settings.media_type='MULTI_LAYER_IMAGE' if hasattr(S.render.image_settings,'media_type') else None
S.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; S.render.image_settings.color_depth='16'; S.render.image_settings.exr_codec='ZIP'
def setframe(f):
    z,g=ripple(R,f); co[:,2]=(Z0+z).ravel(); me.vertices.foreach_set('co',co.ravel()); me.attributes['glow'].data.foreach_set('value',g.ravel().astype('f4')); me.update()
    dg=float(ripple(np.array([4.0]),f)[1][0]); G.outputs[0].default_value=10*dg+.25
    mo=morph(f); done=f>=702; ag=archgrow(f)
    fk.hide_render=done; stem.hide_render=done or mo>.975; q_=1-.42*sm(.45,.78,mo); stem.scale=(q_,q_,1); emb.hide_render=emb2.hide_render=not done; arch.hide_render=done or ag<=.002
    if not done:
        setsp(fk.data,[outline(mo,vib(f))]); fk.data.extrude=.27+.13*mo
        if ag>.002:
            a0=ARCH0-(ARCH0+.015)*min(1,ag*2.2); a1=ARCH0+ag*(pi/2-ARCH0-.0001); n=max(4,int(90*ag)); r=np.vstack([ringpts(RO_,a0,a1,n),ringpts(RI_,a1,a0,n)]); setsp(arch.data,[r,(r*[-1,1])[::-1]])
    for o,y,r in ARCH:
        gz=0.
        for k,a in STR:
            d=(f-k)/30.-y/17.*.62
            if d>=0: gz+=a*exp(-d*1.25)*min(1,d*12+.2)
        gz+=.10*max(0,sin(f*.05-y*.25))+.20*sm(702,712,f)*(1-sm(850,899,f))
        if 207<=f<285: gz+=.42*(.5+.5*sin((f-207)*.085-y*.12))*sm(204,214,f)
        o.color=(min(gz,2)*.8,0,0,1)
    GO.outputs[0].default_value=goldness(f); HE.outputs[0].default_value=heat(f)
    fl=sum(a*exp(-(f-k)/9.) for k,a in STR if f>=k)
    pl.energy=1500*fl+900*heat(f)
    top.data.energy=4200*(1+.5*fl); dim=1-.55*sm(866,900,f)
    key.data.energy=2100*dim*(1+.4*goldness(f)); 
    key.data.energy*=1.35
    panel.data.energy=2300*goldness(f)*dim
    gx=float(lerp(-30,34,sm(712,800,f))); gleam.location=(gx,-30,9); gleam.rotation_euler=(Vector((0,0,4.5))-Vector((gx,-30,9))).to_track_quat('-Z','Y').to_euler(); gleam.rotation_euler.rotate_axis('Z',.35)
    if 770<=f<822:   # close-up: the same light sweep, placed where this camera sees its reflection
        gx=float(lerp(2,46,(f-770)/52)); gleam.location=(gx,-30,13); gleam.rotation_euler=(Vector((0,0,4.5))-Vector((gx,-30,13))).to_track_quat('-Z','Y').to_euler(); gleam.rotation_euler.rotate_axis('Z',.35)
    gleam.data.energy=(2900 if 770<=f<822 else 5200)*(1 if 706<f<822 else 0)*dim
    setcam(f)
if __name__=='__main__' and sys.argv[1]=='blend':
    S.render.resolution_x,S.render.resolution_y=1080,1920; cy.samples=64; setframe(int(sys.argv[2])); IMG.pack()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[3]),compress=True)
elif __name__=='__main__':
    W_,H_,spp=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); out=sys.argv[4]; frames=eval(sys.argv[5])
    S.render.resolution_x=W_; S.render.resolution_y=H_; S.render.resolution_percentage=100; cy.samples=spp; os.makedirs(out,exist_ok=True)
    for f in frames:
        p=f'{out}/{f+100:04d}.exr'
        if os.path.exists(p): continue
        t0=time.time(); setframe(f); cy.seed=f; t1=time.time(); S.render.filepath=p[:-4]+'_t.exr'
        bpy.ops.render.render(write_still=True); os.replace(p[:-4]+'_t.exr',p); print('FRAME',f,round(t1-t0,2),round(time.time()-t0,2),flush=True)
