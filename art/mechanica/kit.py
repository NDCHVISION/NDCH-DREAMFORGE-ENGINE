"""Blender kit: materials, shapes, the NDCH emblem, lights, motion keys and Cycles settings shared by every film."""
import bpy,bmesh,os,sys,time,numpy as np
from math import *
from mathutils import Vector,Matrix,Quaternion,Euler
from clock import *
HERE=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; COL=S.collection
class NT:
    def __init__(s,m): s.t=m.node_tree; s.n=s.t.nodes; s.l=s.t.links
    def a(s,ty,inp=None,**k):
        n=s.n.new('ShaderNode'+ty)
        for q,v in k.items(): setattr(n,q,v)
        for q,v in (inp or {}).items():
            if hasattr(v,'node'): s.l.new(v,n.inputs[q])
            else: n.inputs[q].default_value=v
        return n
    def m(s,op,a,b=0.,c=None,clamp=False):
        n=s.n.new('ShaderNodeMath'); n.operation=op; n.use_clamp=clamp
        for i,v in enumerate([a,b]+([c] if c is not None else [])):
            if hasattr(v,'node'): s.l.new(v,n.inputs[i])
            else: n.inputs[i].default_value=v
        return n.outputs[0]
    def add(s,a,b): return s.m('ADD',a,b)
    def mul(s,a,b): return s.m('MULTIPLY',a,b)
    def inv(s,a): return s.m('SUBTRACT',1.,a)
    def ramp(s,fac,a,b):
        n=s.a('MapRange',{'Value':fac,'From Min':a,'From Max':b}); n.interpolation_type='SMOOTHSTEP'; return n.outputs[0]
    def mix(s,f,a,b):
        n=s.n.new('ShaderNodeMix'); n.data_type='RGBA'
        for i,v in ((0,f),(6,a),(7,b)):
            if hasattr(v,'node'): s.l.new(v,n.inputs[i])
            else: n.inputs[i].default_value=v if (i==0 or len(v)==4) else (*v,1)
        return n.outputs[2]
    def pos(s,world=False): return s.a('NewGeometry').outputs['Position'] if world else s.a('TexCoord').outputs['Object']
    def xyz(s,v): return s.a('SeparateXYZ',{'Vector':v}).outputs
    def noise(s,v,sc,det=4.,ro=.6,dis=0.): return s.a('TexNoise',{'Vector':v,'Scale':sc,'Detail':det,'Roughness':ro,'Distortion':dis}).outputs[0]
    def tex(s,v,sc,off=(0,0,0)):
        """baked marble veins, fuzz, stone (R,G,B), box-projected so every side is right"""
        mp=s.a('Mapping',{'Vector':v}); mp.inputs['Scale'].default_value=(sc,)*3; mp.inputs['Location'].default_value=off
        n=s.a('TexImage',{'Vector':mp.outputs[0]},image=IMG,projection='BOX',projection_blend=.25); return s.a('SeparateColor',{'Color':n.outputs[0]}).outputs
    def bump(s,h,st=.5,d=.05): return s.a('Bump',{'Height':h,'Strength':st,'Distance':d}).outputs[0]
IMG=bpy.data.images.load(os.path.abspath('tex.png')); IMG.colorspace_settings.name='Non-Color'
NAMES={'col':'Base Color','met':'Metallic','ro':'Roughness','em':'Emission Color','es':'Emission Strength','sh':'Sheen Weight','sr':'Sheen Roughness','st':'Sheen Tint','coat':'Coat Weight','cr':'Coat Roughness','nor':'Normal','spec':'Specular IOR Level','tr':'Transmission Weight','ior':'IOR','ss':'Subsurface Weight','al':'Alpha'}
def mat(name,fn=None,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=NT(m); t.n.clear()
    o=t.a('OutputMaterial'); b=t.a('BsdfPrincipled'); t.l.new(b.outputs[0],o.inputs[0])
    if fn: k.update(fn(t))
    for q,v in k.items():
        i=b.inputs[NAMES[q]]
        if hasattr(v,'node'): t.l.new(v,i)
        else: i.default_value=(*v,1) if hasattr(v,'__len__') and len(v)==3 and q in('col','em','st') else v
    m.cycles.emission_sampling='NONE'; return m
VAL={}
def val(t,name,v=0.):
    """a named value node the film can animate: VAL[name](x)"""
    n=t.a('Value'); n.outputs[0].default_value=v; VAL.setdefault(name,[]).append(n); return n.outputs[0]
def setv(name,x):
    for n in VAL.get(name,[]): n.outputs[0].default_value=float(x)
def gold(name='gold',tone=(1.,.62,.24),dark=(.62,.33,.09),ro=.2,scale=1.,brush=1.,age=0.,heat=None,axis=(.6,30,.6)):
    def fn(t):
        p=t.pos(); mp=t.a('Mapping',{'Vector':p}); mp.inputs['Scale'].default_value=tuple(a*scale for a in axis)
        br=t.tex(mp.outputs[0],.11)[1]; q9=t.tex(p,.13*scale); n1=t.add(t.mul(q9[2],.65),t.mul(q9[1],.35)); fine=t.tex(p,.35*scale)[1]
        c=t.mix(br,dark,tone)
        if age: c=t.mix(t.mul(t.ramp(n1,.62,.40),age),c,(.055,.030,.016))
        r=t.add(t.add(ro,t.mul(br,.12)),t.mul(t.ramp(n1,.42,.68),.14 if not age else .26))
        h=t.add(t.mul(br,.35*brush),t.mul(n1,.5 if age else .12)); d=dict(col=c,met=1.,ro=r,nor=t.bump(t.add(h,t.mul(fine,.12)),.22,.03/scale))
        if heat:
            H=val(t,heat); k=t.ramp(t.add(n1,t.mul(H,.22)),.56,.86); d.update(em=t.mix(k,(1.,.10,.012),(1.,.45,.10)),es=t.mul(t.mul(k,H),3.2))
        return d
    return mat(name,fn)
def marble(name='marble',base=(.006,.0055,.007),vein=(.55,.34,.14),ro=.14,scale=.12,vs=.9,wet=0.,glow=None,world=False,bump=.06):
    def fn(t):
        p=t.pos(world); q=t.tex(p,scale); q2=t.tex(p,scale*5.3,(.3,.1,.7)); c=t.mix(t.mul(q[0],vs),base,vein); c=t.mix(t.mul(q2[2],.35),c,tuple(x*2.2 for x in base))
        d=dict(col=c,ro=t.add(ro,t.mul(t.ramp(q2[1],.35,.8),.18)),met=t.mul(q[0],.6),nor=t.bump(t.add(t.mul(q2[2],bump),t.mul(q[0],bump*.4)),.35,.05))
        if glow: d.update(em=(1.,.42,.10),es=t.mul(t.mul(q[0],q[0]),val(t,glow)))
        return d
    return mat(name,fn)
def stone(name='stone',a=(.035,.032,.032),b=(.11,.095,.085),ro=.62,scale=.12,bump=.5,vein=0.,world=False,dist=.08,wet=0.):
    def fn(t):
        p=t.pos(world); q=t.tex(p,scale); q2=t.tex(p,scale*4.7,(.4,.2,.6)); q3=t.tex(p,scale*17,(.1,.8,.3))
        n=t.tex(p,scale*2.3,(.7,.3,.9))[1]; h=t.add(t.add(t.mul(q[2],.6),t.mul(q2[2],.4)),t.add(t.mul(q3[2],.14),t.mul(n,.9)))
        c=t.mix(t.ramp(t.add(t.mul(q[2],.5),t.mul(n,.6)),.32,.78),a,b); c=t.mix(t.mul(q3[1],.25),c,tuple(x*.4 for x in a))
        if vein: c=t.mix(t.mul(q[0],vein),c,(.62,.38,.14))
        r=t.add(ro,t.mul(q2[1],.2))
        if wet: r=t.m('MAXIMUM',.05,t.m('SUBTRACT',r,t.mul(t.ramp(t.add(q[1],t.mul(n,.4)),.45,.75),wet)))
        return dict(col=c,ro=r,nor=t.bump(h,bump,dist),met=t.mul(q[0],vein*.7))
    return mat(name,fn)
def emit(name,col,v): return mat(name,lambda t:dict(col=(0,0,0),em=col,es=val(t,name,v),ro=1.))
def thinglass(name='glass',tint=(.93,.96,.95),edge=(.42,.46,.44)):
    """blown glass as a thin shell: clear face on, darker and mirror-like at the rim. The depth pass sees through it."""
    m=bpy.data.materials.new(name); m.use_nodes=True; t=NT(m); t.n.clear(); o=t.a('OutputMaterial'); lw=t.a('LayerWeight',{'Blend':.5}).outputs['Facing']; f=t.m('POWER',lw,3.2)
    tr=t.a('BsdfTransparent',{'Color':t.mix(t.m('POWER',lw,5.),tint,edge)}); gl=t.a('BsdfGlossy',{'Color':(1,1,1,1),'Roughness':.015}); mx=t.a('MixShader'); t.l.new(t.m('MINIMUM',t.add(.035,t.mul(f,.62)),.46),mx.inputs[0]); t.l.new(tr.outputs[0],mx.inputs[1]); t.l.new(gl.outputs[0],mx.inputs[2]); t.l.new(mx.outputs[0],o.inputs[0]); return m
# ---------- shapes
def obj(name,me,m=None):
    if m: me.materials.append(m)
    o=bpy.data.objects.new(name,me); COL.objects.link(o); return o
def mesh(name,v,f,m=None,smooth=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,p)) for p in v],[],[tuple(map(int,q)) for q in f]); me.update()
    if smooth is not None: sharp(me,smooth)
    return obj(name,me,m)
def sharp(me,deg=35):
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=radians(deg))
def box(name,size,m,bev=.02,seg=3,org=(0,0,0)):
    """beveled box; org shifts the mesh so the object's origin can be a corner or a hinge"""
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.)
    for v in bm.verts: v.co=Vector((v.co.x*size[0]+org[0],v.co.y*size[1]+org[1],v.co.z*size[2]+org[2]))
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=seg,profile=.6,affect='EDGES')
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); sharp(me,28); return obj(name,me,m)
def rnd(pts,r=.05):
    out=[]
    for i,p in enumerate(pts):
        if 0<i<len(pts)-1:
            p=np.array(p,float); a=np.array(pts[i-1])-p; c=np.array(pts[i+1])-p; la,lc=np.hypot(*a),np.hypot(*c)
            if la<1e-6 or lc<1e-6: out.append(tuple(p)); continue
            q=min(r,la/3,lc/3); A=p+a/la*q; D=p+c/lc*q; out+=[tuple(A),tuple(.25*A+.5*p+.25*D),tuple(D)]
        else: out.append(tuple(p))
    return out
def lathe(name,prof,m,n=128,r=.03,deg=40):
    prof=rnd(prof,r) if r else prof
    vs=[(q*cos(2*pi*i/n),q*sin(2*pi*i/n),z) for q,z in prof for i in range(n)]
    fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]
    return mesh(name,vs,fs,m,deg)
def ring(name,R,prof,m,n=256,deg=35,a0=0.,a1=2*pi):
    """sweep a closed profile [(radial,axial)] around z"""
    K=len(prof); full=abs(a1-a0-2*pi)<1e-6; nn=n if full else n+1
    vs=[((R+p)*cos(a0+(a1-a0)*i/n),(R+p)*sin(a0+(a1-a0)*i/n),z) for i in range(nn) for p,z in prof]
    fs=[(i*K+j,((i+1)%nn)*K+j,((i+1)%nn)*K+(j+1)%K,i*K+(j+1)%K) for i in range(n) for j in range(K)]
    if not full: fs+=[tuple(range(K))[::-1],tuple((nn-1)*K+j for j in range(K))]
    return mesh(name,vs,fs,m,deg)
def rprof(w,h,c=.05):
    """chamfered rectangle profile, half width w, half height h"""
    c=min(c,w*.6,h*.6); return [(-w+c,-h),(w-c,-h),(w,-h+c),(w,h-c),(w-c,h),(-w+c,h),(-w,h-c),(-w,-h+c)]
def tube(name,pts,r,m,cyc=False,res=4,rad=None):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=res; c.use_fill_caps=True; c.materials.append(m)
    s=c.splines.new('POLY'); s.points.add(len(pts)-1); s.points.foreach_set('co',np.c_[np.array(pts,float),np.ones(len(pts))].astype('f4').ravel()); s.use_cyclic_u=cyc; s.use_smooth=True
    if rad is not None: s.points.foreach_set('radius',np.array(rad,'f4'))
    o=bpy.data.objects.new(name,c); COL.objects.link(o); return o
from kitshape import EMB
def emblem(name,height,m,depth=.1,flat=False,ridge=True):
    """the NDCH mark as a solid, facing -y, centred on its origin; height in units"""
    s=height/8.; e=bpy.data.objects.new(name,None); COL.objects.link(e); out=[]
    for off,ext in ((0,.40),(-.17,.48))[:2 if ridge else 1]:
        c=bpy.data.curves.new(name,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; b=.07 if off==0 else .03
        c.extrude=ext*depth/.4; c.bevel_depth=b; c.bevel_resolution=3; c.offset=-b+off; c.materials.append(m)
        for P in EMB:
            q=c.splines.new('POLY'); q.points.add(len(P)-1); q.points.foreach_set('co',np.c_[P,np.zeros(len(P)),np.ones(len(P))].astype('f4').ravel()); q.use_cyclic_u=True
        o=bpy.data.objects.new(name+'_c',c); COL.objects.link(o); o.parent=e; o.rotation_euler=(pi/2,0,0); o.scale=(s,s,s); out.append(o)
    return e
# ---------- lights, world
def area(name,loc,tg,size,power,col=(1,.8,.6),sy=None,glossy=True):
    l=bpy.data.lights.new(name,'AREA'); l.energy=power; l.color=col; l.size=size
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new(name,l); COL.objects.link(o); aim(o,loc,tg); o.visible_glossy=glossy; return o
def point(name,loc,power,col=(1,.5,.2),r=.2,glossy=False):
    l=bpy.data.lights.new(name,'POINT'); l.energy=power; l.color=col; l.shadow_soft_size=r; o=bpy.data.objects.new(name,l); o.location=loc; COL.objects.link(o); o.visible_glossy=glossy; return o
def spot(name,loc,tg,power,col,ang=40,r=.3,blend=.5):
    l=bpy.data.lights.new(name,'SPOT'); l.energy=power; l.color=col; l.spot_size=radians(ang); l.spot_blend=blend; l.shadow_soft_size=r; o=bpy.data.objects.new(name,l); COL.objects.link(o); aim(o,loc,tg); return o
def sun(name,dr,power,col,ang=2.):
    l=bpy.data.lights.new(name,'SUN'); l.energy=power; l.color=col; l.angle=radians(ang); o=bpy.data.objects.new(name,l); COL.objects.link(o); o.rotation_euler=Vector(dr).to_track_quat('-Z','Y').to_euler(); return o
def aim(o,loc,tg): o.location=loc; o.rotation_euler=(Vector(tg)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def bakeworld(fn,w=1024):
    """fn(az,el)->rgb arrays (azimuth from +y toward +x, elevation), stored once as an image so rays stay cheap"""
    az,el=np.meshgrid((np.arange(w)+.5)/w*2*pi-pi,(np.arange(w//2)+.5)/(w//2)*pi-pi/2); rgb=fn(az,el).astype('f4')
    im=bpy.data.images.new('sky',w,w//2,float_buffer=True); im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(np.dstack([rgb,np.ones(rgb.shape[:2],'f4')]).ravel()); im.pack()
    def g(t,x,y,z):
        u=t.add(t.mul(t.m('ARCTAN2',x,y),1/(2*pi)),.5); v=t.add(t.mul(t.m('ARCSINE',z),1/pi),.5); c=t.a('TexImage',{'Vector':t.a('CombineXYZ',{'X':u,'Y':v,'Z':0.}).outputs[0]},image=im,extension='EXTEND').outputs[0]; return c,c
    return world(g)
def fbm2(shape,seed,beta=1.8,lo=2,ax=1.):
    """tileable cloud noise, 0..1; ax stretches it sideways"""
    h,w=shape; r=np.random.default_rng(seed); a,b=np.meshgrid(np.fft.fftfreq(w)*w*ax,np.fft.fftfreq(h)*h); k=np.hypot(a,b); k[0,0]=1; x=np.fft.ifft2(np.fft.fft2(r.normal(size=(h,w)))*k**-beta*(k>=lo)).real; return np.clip(.5+.22*x/x.std(),0,1)
def world(fn):
    """fn(t,x,y,z)->(colour reflections and light see, colour the camera sees)"""
    W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; t=NT(W); t.n.clear(); d=t.xyz(t.a('TexCoord').outputs['Generated']); r,c=fn(t,*d)
    lp=t.a('LightPath').outputs['Is Camera Ray']; b=t.a('Background',{'Color':t.mix(lp,r,c)}); o=t.a('OutputWorld'); t.l.new(b.outputs[0],o.inputs[0]); W.cycles.sampling_method='NONE'; return W
# ---------- motion: every mover is keyed at f-1, f, f+1 so Cycles blurs it properly
MOV=[]
def mover(o,fn): MOV.append((o,fn)); o.rotation_mode='QUATERNION'; return o
def M(loc=(0,0,0),rot=None,sc=1.):
    q=Quaternion() if rot is None else rot if isinstance(rot,Quaternion) else (rot.to_quaternion() if hasattr(rot,'to_quaternion') else Euler(rot).to_quaternion())
    return (tuple(map(float,loc)),q,(sc,)*3 if np.isscalar(sc) else tuple(sc))
def ax(a,ang): return Quaternion(Vector(a).normalized(),ang)
CD=bpy.data.cameras.new('cam'); CAM=bpy.data.objects.new('cam',CD); COL.objects.link(CAM); S.camera=CAM; CD.sensor_fit='VERTICAL'; CD.sensor_height=36; CD.clip_end=2000; CD.clip_start=.002; CAM.rotation_mode='QUATERNION'
def camq(c): return ((Vector(c['t'])-Vector(c['p'])).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(c['roll'],3,'Z')).to_quaternion()
def setframe(F,f):
    s,a,b=shot(F.SHOTS,f); S.render.motion_blur_shutter=getattr(F,'SHUT',{}).get(s,.38); g=[max(a,f-1),f,min(b-1e-3,f+1)]
    prev=None
    if CAM.animation_data: CAM.animation_data_clear()
    for k,h in zip((99,100,101),g):
        c=F.camera(h); CAM.location=c['p']; q=camq(c)
        if prev and q.dot(prev)<0: q.negate()
        prev=q; CAM.rotation_quaternion=q; CD.lens=c['lens']; CAM.keyframe_insert('location',frame=k); CAM.keyframe_insert('rotation_quaternion',frame=k)
    c=F.camera(f); CD.lens=c['lens']; CD.dof.use_dof=bool(c['foc'])
    if c['foc']: CD.dof.focus_distance=float(c['foc']); CD.dof.aperture_fstop=c['fs']
    for o,fn in MOV:
        if o.animation_data: o.animation_data_clear()
        P=[fn(h) for h in g]
        if P[0]==P[1]==P[2]: o.location,o.rotation_quaternion,o.scale=P[1]; continue
        pq=None
        for k,(l,q,sc) in zip((99,100,101),P):
            if pq and q.dot(pq)<0: q=-q
            pq=q; o.location=l; o.rotation_quaternion=q; o.scale=sc
            for ch in ('location','rotation_quaternion','scale'): o.keyframe_insert(ch,frame=k)
    F.pose(sys.modules[__name__],f)
    S.frame_set(100)
def cycles(bounces=4,diffuse=1,trans=0,clamp=6.):
    S.render.engine='CYCLES'; c=S.cycles; c.device='CPU'; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='ACCURATE'
    c.max_bounces=max(bounces,trans); c.diffuse_bounces=diffuse; c.glossy_bounces=bounces; c.transmission_bounces=trans; c.transparent_max_bounces=16; c.volume_bounces=0
    c.sample_clamp_indirect=clamp; c.sample_clamp_direct=40; c.caustics_reflective=c.caustics_refractive=False; c.use_adaptive_sampling=False; c.use_light_tree=True; c.light_sampling_threshold=.03
    r=S.render; r.use_persistent_data=True; r.use_motion_blur=True; r.motion_blur_shutter=.5; S.view_layers[0].use_pass_z=True; S.view_layers[0].pass_alpha_threshold=.5
    im=r.image_settings; im.media_type='MULTI_LAYER_IMAGE'; im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='16'; im.exr_codec='DWAA'
