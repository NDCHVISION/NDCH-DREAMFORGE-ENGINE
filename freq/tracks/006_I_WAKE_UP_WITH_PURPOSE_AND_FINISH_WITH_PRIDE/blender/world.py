# FREQ 006 · Panathenaic Stadium in Blender. +Y = closed end (SE), +X = SW (Ardettos side), metres.
import bpy, math, os, numpy as np
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__)); C=70.; Y0=-117.4
SUN={'dawn':(-.62,.70,.30),'noon':(-.25,-.45,.86),'gold':(.93,-.30,.20)}
HAZE={'dawn':((.62,.40,.31),4300),'noon':((.62,.74,.86),7500),'gold':((.72,.45,.27),4200),'night':((.055,.055,.10),4200)}
sc=None; HZ=None
def reset():
    global sc
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; return sc
def mesh(n,v,f,uv=None,m=None,smooth=False):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(map(float,p)) for p in v],[],f)
    if uv is not None:
        l=me.uv_layers.new(name='UV'); l.data.foreach_set('uv',np.asarray(uv,np.float32).ravel())
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(f))
    if m: me.materials.append(m)
    o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); return o
def link_haze(m,sock):
    nt=m.node_tree; N=nt.nodes; o=[x for x in N if x.type=='OUTPUT_MATERIAL'][0]
    col,dist=HZ; cd=N.new('ShaderNodeCameraData'); a=N.new('ShaderNodeMath'); a.operation='DIVIDE'; a.inputs[1].default_value=-dist
    e=N.new('ShaderNodeMath'); e.operation='EXPONENT'; s=N.new('ShaderNodeMath'); s.operation='SUBTRACT'; s.inputs[0].default_value=1
    em=N.new('ShaderNodeEmission'); em.inputs[0].default_value=(*col,1); mx=N.new('ShaderNodeMixShader')
    nt.links.new(cd.outputs['View Distance'],a.inputs[0]); nt.links.new(a.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],s.inputs[1])
    nt.links.new(s.outputs[0],mx.inputs[0]); nt.links.new(sock,mx.inputs[1]); nt.links.new(em.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0])
def mat(n,c,r=.8,tex=None,scale=1,haze=True,bump=0,emit=0,rnd=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Specular IOR Level'].default_value=.3
    src=None
    if tex:
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{HERE}/tex/{tex}.png',check_existing=True)
        u=nt.nodes.new('ShaderNodeUVMap'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,scale,1) if np.isscalar(scale) else (*scale,1)
        nt.links.new(u.outputs[0],mp.inputs[0]); nt.links.new(mp.outputs[0],t.inputs[0]); src=t.outputs[0]
        nt.links.new(src,b.inputs['Base Color'])
        if bump:
            q=nt.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value=bump; q.inputs['Distance'].default_value=.01; nt.links.new(src,q.inputs['Height']); nt.links.new(q.outputs[0],b.inputs['Normal'])
    if rnd:
        oi=nt.nodes.new('ShaderNodeObjectInfo'); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value=1-rnd; mr.inputs[4].default_value=1+rnd
        mu=nt.nodes.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; mu.inputs[6].default_value=(*c,1)
        nt.links.new(oi.outputs['Random'],mr.inputs[0]); nt.links.new(mr.outputs[0],mu.inputs[7]); nt.links.new(mu.outputs[2],b.inputs['Base Color'])
    if emit: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=emit
    if emit: m.cycles.emission_sampling='NONE'
    if haze: link_haze(m,b.outputs[0])
    return m
def path(o,ns=60,na=96,y0=Y0):
    p=[(o,y) for y in np.linspace(y0,C,ns)]+[(o*math.cos(t),C+o*math.sin(t)) for t in np.linspace(0,math.pi,na)[1:-1]]
    return np.array(p+[(-o,y) for y in np.linspace(C,y0,ns)])
def arclen(p): return np.concatenate([[0],np.cumsum(np.hypot(*np.diff(p,axis=0).T))])
def sweep(n,prof,m,smooth=False,uvs=1/16.,rows=None,caps=False,y0=Y0):
    P=[path(o,y0=y0) for o,_ in prof]; k=len(P[0]); v=np.concatenate([np.c_[p,np.full(k,z)] for p,(_,z) in zip(P,prof)]); f=[];uv=[]
    for j in range(len(prof)-1):
        u=arclen(P[j])*uvs; d=math.dist(prof[j],prof[j+1]); r=j if rows is None else rows[j]
        a=(r*.37)%1; va=(r%8)/8+.004; vb=va+.117
        for i in range(k-1):
            f.append((j*k+i,j*k+i+1,(j+1)*k+i+1,(j+1)*k+i)); uv+=[(u[i]+a,va),(u[i+1]+a,va),(u[i+1]+a,vb),(u[i]+a,vb)]
    if caps:
        L=len(prof); f+=[tuple(j*k for j in range(L)),tuple(j*k+k-1 for j in range(L))[::-1]]; uv+=[(o/16,z/16) for o,z in prof]+[(o/16,z/16) for o,z in prof[::-1]]
    return mesh(n,v,f,uv,m,smooth)
class Boxes:
    def __init__(s): s.v=[];s.f=[];s.uv=[]
    def add(s,c,d,hx,hy,z0,z1,q=0.,bottom=False):
        t=(-d[1],d[0]); k=len(s.v)
        for z in(z0,z1):
            for a,b in((-1,-1),(1,-1),(1,1),(-1,1)): s.v.append((c[0]+d[0]*a*hx+t[0]*b*hy,c[1]+d[1]*a*hx+t[1]*b*hy,z))
        F=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]+([(3,2,1,0)] if bottom else [])
        for g in F:
            s.f.append(tuple(k+i for i in g)); w=(hx if g in((0,1,5,4),(2,3,7,6)) else hy)/8
            s.uv+=[(q,.01),(q+w,.01),(q+w,.115),(q,.115)]
    def done(s,n,m): return mesh(n,s.v,s.f,s.uv,m)
R1,Z1,RISE,RUN,NR=20.6,1.55,.385,.72,23
def seat(row):  # (radius of the riser, tread height) for row 0..45
    if row<NR: return R1+row*RUN, Z1+(row+1)*RISE
    r=R1+NR*RUN+2.0; z=Z1+NR*RISE+1.5; i=row-NR; return r+i*RUN, z+(i+1)*RISE
def profile():
    p=[(R1-.55,.28),(R1-.55,Z1-.10),(R1-.61,Z1-.10),(R1-.61,Z1)]; rows=[0,0,0]
    for i in range(46):
        if i==NR:
            r=R1+NR*RUN; z=Z1+NR*RISE; p+=[(r+2.0-.06,z),(r+2.0-.06,z+1.38),(r+2.0-.14,z+1.38),(r+2.0-.14,z+1.5)]; rows+=[1,2,2,2]
        r,t=seat(i); p+=[(r+.05,t-RISE),(r+.05,t-.09),(r,t-.09),(r,t)]; rows+=[i+3]*4
    r,t=seat(45); r+=RUN; p+=[(r+1.6,t),(r+1.6,t+1.15),(r+2.2,t+1.15),(r+2.2,-2)]; rows+=[4,5,5,6]
    return p,rows[:len(p)-1]
def aisles():
    A=[((s,0),(0,y)) for s in(1,-1) for y in np.arange(-108,66,14.5)]
    return A+[((math.cos(t),math.sin(t)),(0,C)) for t in np.linspace(0,math.pi,13)]
def terrain(x,y):
    r=np.where(y<C,np.abs(x),np.hypot(x,y-C)); top=seat(45)[1]+.7
    e=np.clip((r-60)/150,0,1); ard=36*np.exp(-((x-165)/85)**2-((y-40)/125)**2); agr=15*np.exp(-((x+165)/90)**2-((y-30)/120)**2); bk=11*np.exp(-((y-250)/110)**2-(x/190)**2)
    bump=1.6*np.sin(x*.043+1)*np.cos(y*.051)+.9*np.sin(x*.11+y*.08)
    z=top+(ard+agr+bk)*np.clip((r-58)/45,0,1)+bump*np.clip((r-60)/20,0,1)-55*np.clip((r-230)/500,0,1)
    return np.where(r<58.6,-1.5,z)*np.clip((y-Y0+2)/12,0,1)+np.where(y<Y0+10,-.12,0)
_ICO={}
def ico(n):
    if n not in _ICO:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=n,radius=1); o=bpy.context.object
        _ICO[n]=(np.array([q.co[:] for q in o.data.vertices]),np.array([p.vertices[:] for p in o.data.polygons])); bpy.data.objects.remove(o)
    return _ICO[n]
def tree(kind,rg):
    bv,bf=ico(3 if kind=='cyp' else 2); V=[];F=[];k=0
    if kind=='cyp': L=[((0,0,.50),(.115,.115,.50))]
    else:
        bv,bf=ico(1); L=[]
        for _ in range(9):
            c0=(rg.uniform(-.24,.24),rg.uniform(-.24,.24),rg.uniform(.50,.88)); R=rg.uniform(.12,.21)
            for _ in range(15):
                a_,r_=rg.uniform(0,6.28),R*rg.random()**.5; L.append(((c0[0]+r_*math.cos(a_),c0[1]+r_*math.sin(a_),c0[2]+rg.uniform(-.028,.045)*(1.3-r_/R)),(rg.uniform(.034,.062),rg.uniform(.034,.062),rg.uniform(.020,.036))))
    for c,q in L:
        d=1+.16*np.sin(bv[:,0]*7+rg.uniform(0,9))*np.sin(bv[:,1]*8+rg.uniform(0,9))*np.sin(bv[:,2]*7+rg.uniform(0,9))+rg.normal(0,.10 if kind!='cyp' else .06,len(bv)); w=bv*d[:,None]
        if kind=='cyp': w[:,:2]*=(1.05-.62*np.clip(w[:,2:3],-1,1))*np.clip((w[:,2:3]+1.12)*3,.3,1)
        V.append(w*np.array(q)+np.array(c)); F.append(bf+k); k+=len(bv)
    return np.concatenate(V),np.concatenate(F)
class Forest:
    # one merged mesh: overlapping instances made Cycles walk dozens of boxes per ray (24 s of a 42 s frame)
    def __init__(s,rg): s.rg=rg; s.P=[tree('pine',rg) for _ in range(9)]; s.C=[tree('cyp',rg) for _ in range(4)]; s.B=[ico(2)]; s.V=[];s.F=[];s.T=[];s.n=0; s.K=Boxes()
    def add(s,kind,loc,h,sq=(1,1)):
        rg=s.rg; v,f=(s.P if kind=='pine' else s.C if kind=='cyp' else s.B)[rg.integers({'pine':9,'cyp':4,'blob':1}[kind])]; a=rg.uniform(0,6.28); c,q=math.cos(a),math.sin(a)
        if kind=='blob': v=v*(1+rg.normal(0,.13,(len(v),1)))*.42+np.array([0,0,.35])
        w=np.c_[(v[:,0]*c-v[:,1]*q)*sq[0],(v[:,0]*q+v[:,1]*c)*sq[1],v[:,2]]*h+np.array(loc); s.V.append(w); s.F.append(f+s.n); s.n+=len(w); s.T.append(np.full(len(w),rg.uniform(.62,1.35)*(.7 if kind=='cyp' else 1)))
        if kind=='pine': s.K.add((loc[0],loc[1]),(1,0),.016*h,.016*h,loc[2]-.5,loc[2]+.62*h)
    def done(s,n,m,bark):
        V=np.concatenate(s.V).astype(np.float32); F=np.concatenate(s.F).astype(np.int32); me=bpy.data.meshes.new(n); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(len(F)*3); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,len(F)*3,3,dtype=np.int32))
        at=me.attributes.new('tone','FLOAT','POINT'); at.data.foreach_set('value',np.concatenate(s.T).astype(np.float32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me.materials.append(m); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); s.K.done(n+'_trunks',bark); print(n,len(F),'faces')
def leafmat():
    m=mat('leaf',(.034,.055,.026),1); nt=m.node_tree; b=nt.nodes['Principled BSDF']; N=nt.nodes.new
    g=N('ShaderNodeNewGeometry'); z=N('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=4.2; z.inputs['Detail'].default_value=3; nt.links.new(g.outputs['Position'],z.inputs['Vector'])
    bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=1; bp.inputs['Distance'].default_value=.55; nt.links.new(z.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
    a=N('ShaderNodeAttribute'); a.attribute_name='tone'; r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.36; r.color_ramp.elements[0].color=(.010,.018,.010,1); r.color_ramp.elements[1].position=.66; r.color_ramp.elements[1].color=(.060,.088,.036,1); nt.links.new(z.outputs[0],r.inputs[0])
    x=N('ShaderNodeVectorMath'); x.operation='SCALE'; nt.links.new(r.outputs[0],x.inputs[0]); nt.links.new(a.outputs['Fac'],x.inputs['Scale']); nt.links.new(x.outputs[0],b.inputs['Base Color']); return m
def inst(d,loc,s,rz=0):
    o=bpy.data.objects.new('i',d); o.location=loc; o.scale=s if hasattr(s,'__len__') else (s,)*3; o.rotation_euler=(0,0,rz); sc.collection.objects.link(o); return o
def build(light,city=True):
    global HZ; HZ=HAZE[light]; rg=np.random.default_rng(11); night=light=='night'
    M=mat('marble',(.8,.76,.68),.62,'marble'); TR=mat('track',(.04,.04,.04),.7,'track',.5,bump=.6); SA=mat('sand',(.6,.5,.36),.95,'sand',.14); PV=mat('pave',(.7,.66,.6),.75,'pave',.12)
    LN=mat('line',(.78,.76,.70),.6); MT=mat('metal',(.30,.31,.32),.45); HL=mat('hill',(.085,.09,.045),1); BK=mat('bark',(.10,.075,.055),1)
    p,rows=profile(); sweep('stands',p,M,rows=rows,caps=True)
    # half steps on the aisles
    B=Boxes()
    for d,s in aisles():
        for i in range(46):
            r,t=seat(i); B.add((s[0]+d[0]*(r-.17),s[1]+d[1]*(r-.17)),d,.18,.55,t-RISE-.01,t-RISE/2,rg.random())
    B.done('steps',M)
    sweep('walk',[(17.05,.28),(R1-.5,.28)],PV,uvs=1/8.); sweep('parapet',[(16.62,0),(16.62,.95),(16.56,.95),(16.56,1.06),(17.12,1.06),(17.12,.28)],M,rows=[7,7,7,3,5])
    def flat(n,pts,z,m): 
        return mesh(n,[(x,y,z) for x,y in pts],[tuple(range(len(pts)))],[(x,y) for x,y in pts],m)
    flat('track',path(16.63),0,TR); flat('infield',path(7.6,y0=-92),.006,SA)
    v=[];f=[]
    for k in range(7):
        o=8.0+k*1.22; a,b=path(o-.027),path(o+.027); q=len(v); n=len(a); v+=[(x,y,.011) for x,y in a]+[(x,y,.011) for x,y in b]; f+=[(q+i,q+n+i,q+n+i+1,q+i+1) for i in range(n-1)]
    mesh('lanes',v,f,None,LN)
    flat('cross',[(-7.7,57),(7.7,57),(7.7,60.4),(-7.7,60.4)],.010,TR); flat('slab',[(-1.7,57),(1.7,57),(1.7,60.4),(-1.7,60.4)],.013,PV)
    flat('plaza',[(-120,-330),(120,-330),(120,Y0),(-120,Y0)],-.03,PV)
    # finish line on the +X straight, gold edge
    flat('finish',[(7.9,2.6),(15.4,2.6),(15.4,3.0),(7.9,3.0)],.014,LN); GD=mat('gold',(1,.55,.12),.4,emit=5 if night else .6); flat('finish2',[(7.9,2.36),(15.4,2.36),(15.4,2.46),(7.9,2.46)],.015,GD)
    # herms at the turn
    B=Boxes()
    for x in(-7.0,7.0):
        B.add((x,58.7),(1,0),.30,.30,0,.22); B.add((x,58.7),(1,0),.17,.15,.22,1.62,.3); B.add((x,58.7),(1,0),.25,.10,1.32,1.46,.6)
    B.done('herms',M)
    for x in(-7.0,7.0):
        for s in(-1,1):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=14,radius=.155,location=(x,58.7+s*.05,1.80)); o=bpy.context.object; o.scale=(.92,1.02,1.28); o.data.materials.append(M); bpy.ops.object.shade_smooth()
    # east tunnel (in -X tier near the turn): dark vault mouth with marble cheeks
    B=Boxes(); y=54.
    B.add((-24.6,y),(1,0),4.7,3.0,.28,4.1,.2); B.add((-24.6,y),(1,0),4.85,3.2,4.1,4.45,.5); B.done('tunnel',M)
    DK=mat('dark',(.01,.009,.008),1); mesh('mouth',[(-19.88,y-2.2,.29),(-19.88,y+2.2,.29),(-19.88,y+2.2,3.05),(-19.88,y-2.2,3.05)],[(0,1,2,3)],None,DK)
    # railing on the walkway between tiers
    r=R1+NR*RUN+.25; z=Z1+NR*RISE; B=Boxes(); pp=path(r,90,120); L=arclen(pp); 
    for s in np.arange(0,L[-1],2.2):
        x,yy=np.interp(s,L,pp[:,0]),np.interp(s,L,pp[:,1]); B.add((x,yy),(1,0),.022,.022,z,z+1.0)
    B.done('posts',MT)
    for h in(.55,1.0): sweep('rail',[(r-.022,z+h-.02),(r-.022,z+h+.02),(r+.022,z+h+.02)],MT)
    # floodlight masts on the rim
    B=Boxes(); H=Boxes(); masts=[]; rr=seat(45)[0]+RUN+2.9; pp=path(rr,90,120); L=arclen(pp); zt=seat(45)[1]
    for s in np.linspace(8,L[-1]-8,18):
        x,yy=np.interp(s,L,pp[:,0]),np.interp(s,L,pp[:,1]); B.add((x,yy),(1,0),.11,.11,zt-2,zt+11); tx,ty=0,min(max(yy,-90),C); d=Vector((tx-x,ty-yy)).normalized(); t=(-d.y,d.x); masts.append((x,yy,zt+11.2,d))
        B.add((x,yy),t,1.5,.06,zt+10.2,zt+10.35); B.add((x,yy),t,1.5,.06,zt+11.3,zt+11.45)
        for zz in(10.25,11.35):
            for q in(-1.2,-.4,.4,1.2): (H if night else B).add((x+t[0]*q+d.x*.2,yy+t[1]*q+d.y*.2),d,.10,.26,zt+zz+.1,zt+zz+.6,bottom=True)
    B.done('masts',MT)
    if night:
        LM=mat('lamps',(1,.90,.72),.5,haze=False,emit=26); H.done('lamps',LM)
        for i,(x,yy,z,d) in enumerate(masts):
            if i%2: continue
            l=bpy.data.lights.new('fl','SPOT'); l.energy=78000; l.color=(1,.86,.66); l.spot_size=math.radians(74); l.spot_blend=.9; l.shadow_soft_size=.9
            o=bpy.data.objects.new('fl',l); o.location=(x+d.x*.6,yy+d.y*.6,z); o.rotation_euler=(Vector((x*.12,yy*.93,0))-Vector((x,yy,z))).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
    # hills and trees
    gx=np.concatenate([np.linspace(-700,-75,36),np.linspace(-68,68,69),np.linspace(75,700,36)]); gy=np.concatenate([np.linspace(-118,140,87),np.linspace(148,900,40)])
    X,Y=np.meshgrid(gx,gy); Z=terrain(X,Y); w=len(gx); r_=np.where(Y<C,np.abs(X),np.hypot(X,Y-C))
    f=[(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i) for j in range(len(gy)-1) for i in range(w-1) if min(r_[j,i],r_[j,i+1],r_[j+1,i],r_[j+1,i+1])>57.2]
    mesh('hills',np.c_[X.ravel(),Y.ravel(),Z.ravel()].tolist(),f,None,HL,True)
    LF=leafmat(); T=Forest(rg); n=0
    while n<460:
        x,yy=rg.uniform(-140,140),rg.uniform(-112,215); r=abs(x) if yy<C else math.hypot(x,yy-C)
        if not 62.5<r<112 or (yy>C+10 and rg.random()>.45): continue
        z=float(terrain(np.array(x),np.array(yy)))
        if rg.random()<.2: T.add('cyp',(x,yy,z-.3),rg.uniform(8,15))
        else: T.add('pine',(x,yy,z-.4),rg.uniform(6.5,13),(rg.uniform(.85,1.2),1))
        n+=1
    n=0
    while n<900:
        x,yy=rg.uniform(-330,330),rg.uniform(-112,400); r=abs(x) if yy<C else math.hypot(x,yy-C)
        if r<108 or rg.random()>np.exp(-(r-108)/90)+.1: continue
        T.add('blob',(x,yy,float(terrain(np.array(x),np.array(yy)))-1.2),rg.uniform(11,20)); n+=1
    T.done('forest',LF,BK)
    if city: build_city(rg,night,mat,LF,BK)
    # sky and sun
    wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; nt=wd.node_tree; e=nt.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(f'{HERE}/tex/sky_{light}.hdr'); nt.links.new(e.outputs[0],nt.nodes['Background'].inputs[0])
    nt.nodes['Background'].inputs[1].default_value={'dawn':.62,'noon':.75,'gold':.8,'night':.8}[light]; wd.cycles.sampling_method='MANUAL'; wd.cycles.sample_map_resolution=512
    if not night:
        d=Vector(SUN[light]).normalized(); l=bpy.data.lights.new('sun','SUN'); l.energy={'dawn':8.5,'noon':5.2,'gold':6.5}[light]; l.color={'dawn':(1,.52,.22),'noon':(1,.95,.86),'gold':(1,.57,.26)}[light]; l.angle=.014
        o=bpy.data.objects.new('sun',l); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); sc.collection.objects.link(o)
def build_city(rg,night,mat,LF,BK):
    # low cream Athens blocks to the north-west, Acropolis, Lycabettus, mountains
    ms=[mat(f'bld{i}',c,.9,rnd=.12) for i,c in enumerate([(.36,.30,.24),(.42,.37,.31),(.29,.24,.20)])]; WN=mat('win',(1,.62,.28),1,emit=2.2 if night else 0) if night else mat('win',(.09,.10,.12),.4)
    G=mat('plain',(.12,.12,.075),1); mesh('plain',[(-9000,-14000,-9),(9000,-14000,-9),(9000,-250,-9),(-9000,-250,-9)],[(0,1,2,3)],None,G)
    mesh('garden',[(-500,-420,-.2),(500,-420,-.2),(500,-119,-.15),(-500,-119,-.15)],[(0,1,2,3)],None,G)
    Bs=[Boxes() for _ in ms]; W=Boxes(); k=0
    while k<3000:
        y=-520-rg.exponential(900); x=rg.uniform(-1,1)*(450-y*.75)
        if y<-5200 or math.hypot(x-798,y+1148)<270 or math.hypot(x+1080,y+1035)<430: continue
        d=(math.cos(a:=rg.choice([.3,.5,.75])+rg.normal(0,.04)),math.sin(a)); hx,hy=rg.uniform(7,17),rg.uniform(7,15); g0=min(60,max(0,(math.hypot(x,y)-600)*.022)); h=rg.uniform(13,27)-9+g0; Bs[rg.integers(3)].add((x,y),d,hx,hy,-12,h)
        if y>-1700:
            fl=int((h+9-g0)/3.2)
            for q in range(1,fl):
                if night:
                    for u in np.arange(-hx+1.6,hx-1,3.0):
                        if rg.random()<.30: W.add((x+d[0]*u-d[1]*(-1 if False else 1)*(hy+.06),y+d[1]*u+d[0]*(hy+.06)),d,.75,.05,g0-9+q*3.2+.6,g0-9+q*3.2+2.1)
                else: W.add((x-d[1]*(hy+.05),y+d[0]*(hy+.05)),d,hx*.88,.05,g0-9+q*3.2+.7,g0-9+q*3.2+2.0)
        k+=1
    for b,m in zip(Bs,ms): b.done('city',m)
    W.done('windows',WN)
    T=Forest(rg)
    for _ in range(300): T.add('cyp' if rg.random()<.25 else 'pine',(rg.uniform(-420,420),rg.uniform(-470,-190),-.6),rg.uniform(7,12))
    T.done('garden_trees',LF,BK)
    RK=mat('rock',(.34,.28,.21),1); 
    def hill(cx,cy,rx,ry,h,flat,m,a=0,nr=26,na=72,pw=1.5,z0=-9):
        v=[];f=[]
        for i in range(nr):
            q=i/(nr-1)
            for j in range(na):
                t=2*math.pi*j/na; s=1+.07*math.sin(3*t+1)+.05*math.sin(7*t)+.025*math.sin(15*t+2); X=q*rx*s*math.cos(t);Y=q*ry*s*math.sin(t)
                hh=h*(1 if q<flat else (1-((q-flat)/(1-flat))**(1/pw))) ; hh=hh*(1+(.05*math.sin(9*t+q*7) if q>=flat else 0))+((7*math.sin(23*t+q*31)+5*math.sin(41*t-q*17)+4*math.sin(67*t))*min(1,(1-q)*6) if pw>2 and q>=flat else 0)
                v.append((cx+X*math.cos(a)-Y*math.sin(a),cy+X*math.sin(a)+Y*math.cos(a),z0+hh))
        for i in range(nr-1):
            for j in range(na): f.append((i*na+j,i*na+(j+1)%na,(i+1)*na+(j+1)%na,(i+1)*na+j))
        return mesh('hill',v,f,None,m)
    a=.35; ax,ay=798,-1148; az=math.atan2(ay,ax)+math.pi/2
    hill(ax,ay,235,140,92,.56,RK,az,pw=2.1)
    # Parthenon + walls
    MB=mat('acro',(.80,.68,.50),.7); B=Boxes(); u=(math.cos(az),math.sin(az)); n=(-u[1],u[0]); zt=83.
    P=lambda a_,b_:(ax+u[0]*a_+n[0]*b_,ay+u[1]*a_+n[1]*b_)
    B.add(P(10,0),u,35.5,16.2,zt,zt+1.8); 
    for i in range(17):
        for s in(-1,1): B.add(P(10-34+i*4.25,s*14.6),u,.95,.95,zt+1.8,zt+12.2)
    for i in range(8):
        for s in(-1,1): B.add(P(10+s*34,-14.6+i*4.17),u,.95,.95,zt+1.8,zt+12.2)
    B.add(P(10,0),u,14,8,zt+1.8,zt+11); 
    for s in(-1,1): B.add(P(10,s*14.6),u,35.2,1.2,zt+12.2,zt+15.4)
    for s in(-1,1): B.add(P(10+s*34,0),u,1.2,15.6,zt+12.2,zt+15.4); B.add(P(10+s*34,0),u,1.0,10,zt+15.4,zt+17.2); B.add(P(10+s*34,0),u,1.0,4.5,zt+17.2,zt+18.8)
    B.add(P(-70,30),u,11,6,zt,zt+9); B.add(P(88,-6),u,14,10,zt-4,zt+9)
    for s in(-1,1): B.add(P(-5,s*76),u,118,2,zt-16,zt+2.5)
    for s in(-1,1): B.add(P(s*126-5,0),u,2,66,zt-16,zt+2.5)
    B.done('parthenon',MB)
    GH=mat('lyc',(.10,.105,.06),1); hill(-1080,-1035,430,330,212,.03,GH,.6,pw=1.35); B=Boxes(); B.add((-1080,-1035),(1,0),13,8,200,211); B.add((-1066,-1035),(1,0),2.5,2.5,205,221); B.done('chapel',MB)
    MN=mat('mtn',(.11,.12,.13),1); v=[];f=[]; na=220
    for j in range(na):
        t=math.pi+math.pi*(j/(na-1)); D=11500; h=430+260*math.sin(t*5+1)+140*math.sin(t*13)+60*math.sin(t*31)
        v+=[(D*math.cos(t),D*math.sin(t),-20),(D*1.08*math.cos(t),D*1.08*math.sin(t),max(120,h))]
    f=[(2*j,2*j+2,2*j+3,2*j+1) for j in range(na-1)]; mesh('mtn',v,f,None,MN,True)
    if night:
        for s in(-1,1):
            for q in(-60,0,60):
                l=bpy.data.lights.new('ac','SPOT'); l.energy=2.6e6; l.color=(1,.70,.36); l.spot_size=1.5; l.shadow_soft_size=3; o=bpy.data.objects.new('ac',l); p=P(q,s*150); o.location=(*p,30); t=P(q*.6,0); o.rotation_euler=(Vector((*t,86))-Vector((*p,30))).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
# ---------------------------------------------------------------- hero
def ink(part='',col=None,nrm=None):
    K=bpy.data.materials.new('ink_'+part); K.use_nodes=True; nt=K.node_tree; N=nt.nodes.new; L=nt.links.new; b=nt.nodes['Principled BSDF']; skin=part in('Body','Hair','Eyelashes'); b.inputs['Base Color'].default_value=(.006,.0055,.006,1)
    b.inputs['Roughness'].default_value=.50 if skin else .74 if part!='Sneakers' else .5; b.inputs['Specular IOR Level'].default_value=.45 if skin else .25
    if not skin: b.inputs['Sheen Weight'].default_value=.22; b.inputs['Sheen Tint'].default_value=(1,.72,.42,1); b.inputs['Sheen Roughness'].default_value=.45
    if col:  # the real texture, taken down to near-black so the silhouette holds
        t=N('ShaderNodeTexImage'); t.image=col; m=N('ShaderNodeMix'); m.data_type='RGBA'; m.blend_type='MULTIPLY'; m.inputs[0].default_value=1; k=.24 if skin else .11 if part!='Sneakers' else .30; m.inputs[7].default_value=(k,k*.97,k*.95,1); L(t.outputs[0],m.inputs[6]); L(m.outputs[2],b.inputs['Base Color'])
    lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.18
    if nrm:
        t=N('ShaderNodeTexImage'); t.image=nrm; nrm.colorspace_settings.name='Non-Color'; n=N('ShaderNodeNormalMap'); n.inputs[0].default_value=1.5 if not skin else 1.0; L(t.outputs[0],n.inputs[1]); out=n.outputs[0]
        if part=='Body':  # pores
            tc=N('ShaderNodeUVMap'); w1=N('ShaderNodeTexNoise'); w1.inputs['Scale'].default_value=620; w1.inputs['Detail'].default_value=2; L(tc.outputs[0],w1.inputs['Vector']); q=N('ShaderNodeBump'); q.inputs['Strength'].default_value=.30; q.inputs['Distance'].default_value=.0016; L(w1.outputs[0],q.inputs['Height']); L(out,q.inputs['Normal']); out=q.outputs[0]
        if part in('Hoody','Pants'):  # knit weave, seen only in close shots
            tc=N('ShaderNodeUVMap'); w1=N('ShaderNodeTexNoise'); w1.inputs['Scale'].default_value=420; w1.inputs['Detail'].default_value=1; L(tc.outputs[0],w1.inputs['Vector']); q=N('ShaderNodeBump'); q.inputs['Strength'].default_value=.22; q.inputs['Distance'].default_value=.002; L(w1.outputs[0],q.inputs['Height']); L(out,q.inputs['Normal']); out=q.outputs[0]
        L(out,b.inputs['Normal'])
    pw=N('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=2.9; mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=2.4
    L(lw.outputs['Facing'],pw.inputs[0]); L(pw.outputs[0],mu.inputs[0]); ra=N('ShaderNodeAttribute'); ra.attribute_name='rim'; m2=N('ShaderNodeMath'); m2.operation='MULTIPLY'; L(mu.outputs[0],m2.inputs[0]); L(ra.outputs['Fac'],m2.inputs[1]); L(m2.outputs[0],b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value=(1,.56,.14,1); K.cycles.emission_sampling='NONE'; return K
class Hero:
    def __init__(s,clip,glb):
        old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{glb}/david_{clip}.glb'); new=[o for o in bpy.data.objects if o not in old]
        s.ms=[o for o in new if o.type=='MESH' and o.find_armature()]; s.arm=s.ms[0].find_armature()
        for o in new:
            if o.type=='MESH' and o not in s.ms: o.hide_render=True
        for o in s.ms:
            im=[None,None]
            for n in o.data.materials[0].node_tree.nodes:
                if n.type=='TEX_IMAGE' and n.outputs[0].links: im[n.outputs[0].links[0].to_node.type=='NORMAL_MAP']=n.image
            me=o.data; co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); part=o.name.split('.')[0].split('_')[-1]; ext=co.max(0)-co.min(0); up=int(np.argmax(ext)); mid=(co[:,0].max()+co[:,0].min())/2; hw=ext[0]/2
            r=np.clip((np.abs(co[:,0]-mid)/hw-.30)/.35,0,1) if part=='Pants' else np.ones(len(co)); at=me.attributes.new('rim','FLOAT','POINT'); at.data.foreach_set('value',r.astype(np.float32))
            K=ink(part,*im); o.data.materials.clear(); o.data.materials.append(K); o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
        a=s.arm.animation_data.action; s.f0,s.f1=a.frame_range; r=s.arm
        while r.parent: r=r.parent
        s.e=bpy.data.objects.new('hero',None); sc.collection.objects.link(s.e); r.parent=s.e; sc.frame_set(int(s.f0)); lo,hi=s.box(); s.k=1.83/178 if hi.z-lo.z>50 else 1.; s.e.scale=(s.k,)*3
    def box(s):
        bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); P=[]
        for o in s.ms:
            e=o.evaluated_get(dg); m=e.to_mesh(); a=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',a); a=a.reshape(-1,3); w=np.array(e.matrix_world); P.append(a@w[:3,:3].T+w[:3,3]); e.to_mesh_clear()
        P=np.concatenate(P); return Vector(P.min(0)),Vector(P.max(0))
    def pose(s,frac,pos,heading,ground=None):
        s.e.location=(0,0,0); s.e.rotation_euler=(0,0,0); f=s.f0+(s.f1-s.f0)*frac; sc.frame_set(int(f),subframe=f%1); s.e.rotation_euler=(0,0,heading); lo,hi=s.box(); c=(lo+hi)/2
        s.e.location=(pos[0]-c.x,pos[1]-c.y,pos[2]-lo.z); return s
def camera(loc,tgt,fov,W,H,focus=None,fstop=4,roll=0):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); sc.camera=o; o.location=loc; q=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y'); o.rotation_euler=q.to_euler(); o.rotation_euler.rotate_axis('Z',roll)
    c.sensor_fit='VERTICAL' if H>=W else 'HORIZONTAL'; c.angle=math.radians(fov); c.clip_end=30000; c.clip_start=.05
    if focus: c.dof.use_dof=True; c.dof.focus_distance=focus; c.dof.aperture_fstop=fstop
    return o
def render(out,W,H,S,ev=0):
    r=sc.render; r.engine='CYCLES'; y=sc.cycles; y.device=os.environ.get('CYDEV','CPU'); y.samples=S; y.use_denoising=True; y.denoiser='OPENIMAGEDENOISE'; y.denoising_prefilter='FAST'; y.denoising_quality='BALANCED'; y.max_bounces=2; y.diffuse_bounces=2; y.glossy_bounces=1; y.use_adaptive_sampling=False; y.sample_clamp_indirect=4; y.sample_clamp_direct=0; y.use_light_tree=True; y.caustics_reflective=False
    r.resolution_x=W; r.resolution_y=H; r.threads_mode='AUTO'; r.use_persistent_data=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=ev; r.filepath=out; r.image_settings.file_format=os.environ.get('FMT','PNG'); r.image_settings.quality=97; bpy.ops.render.render(write_still=True)
