"""Exterior set: headland from scanned sea cliffs, tower, cottage, sea, sky. Z up, metres, tower axis at origin, ground z=0, sea z=SEA.
Moon due +X. python3 ext.py  -> ext.blend"""
import bpy,bmesh,math,os,random,sys
import numpy as np
from mathutils import Vector,Matrix,noise
ROOT=os.path.dirname(os.path.abspath(__file__)); A=ROOT+'/a/'
SEA=-13.0; EL=math.radians(12.85); random.seed(4); rng=np.random.default_rng(4)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def coll(n):
    c=bpy.data.collections.new(n); bpy.context.scene.collection.children.link(c); return c
def link(o,c): c.objects.link(o); return o
def img(p,nc=False):
    i=bpy.data.images.load(p,check_existing=True)
    if nc: i.colorspace_settings.name='Non-Color'
    return i
class N:
    def __init__(s,name,surf=True):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.n=s.t.nodes; s.l=s.t.links
        s.b=s.n.get('Principled BSDF'); s.o=s.n.get('Material Output')
    def a(s,k,**kw):
        x=s.n.new(k)
        for q,v in kw.items():
            if q.startswith('i_'):
                key=q[2:]; key=int(key) if key.isdigit() else key.replace('_',' ')
                x.inputs[key].default_value=v
            else: setattr(x,q,v)
        return x
    def c(s,a,b): s.l.new(a,b)
    def math(s,op,a,b=None,clamp=False):
        x=s.a('ShaderNodeMath',operation=op,use_clamp=clamp)
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: s.c(v,x.inputs[i])
        return x.outputs[0]
    def mix(s,f,a,b,bt='MIX'):
        x=s.a('ShaderNodeMix',data_type='RGBA',blend_type=bt)
        for k,v in ((0,f),(6,a),(7,b)):
            if isinstance(v,(int,float,tuple)): x.inputs[k].default_value=v
            else: s.c(v,x.inputs[k])
        return x.outputs[2]
    def rng(s,v,a,b,c=0.,d=1.,st=True):
        x=s.a('ShaderNodeMapRange'); x.interpolation_type='SMOOTHSTEP' if st else 'LINEAR'
        for i,q in enumerate((v,a,b,c,d)):
            if isinstance(q,(int,float)): x.inputs[i].default_value=q
            else: s.c(q,x.inputs[i])
        return x.outputs[0]
def tex(name,tname,scale=1.,tint=(1,1,1,1),proj='BOX',nstr=1.,rough=None,sat=1.,val=1.,coord='Object',big=0.):
    """scanned material, box projected in metres (scale = metres per tile)"""
    k=N(name); d=A+'t/'+tname+'/'
    tc=k.a('ShaderNodeTexCoord'); mp=k.a('ShaderNodeMapping'); mp.inputs[3].default_value=(1/scale,)*3
    k.c(tc.outputs[coord],mp.inputs[0])
    def im(f,nc):
        e=[x for x in os.listdir(d) if x.startswith(f)]
        if not e: return None
        i=k.a('ShaderNodeTexImage',projection=proj); i.projection_blend=.25; i.image=img(d+e[0],nc); k.c(mp.outputs[0],i.inputs[0]); return i.outputs[0]
    c=im('diffuse',False); h=k.a('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=val; k.c(c,h.inputs['Color'])
    col=k.mix(1.,h.outputs[0],tint,'MULTIPLY')
    if big:
        nz=k.a('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=big; nz.inputs['Detail'].default_value=4; k.c(tc.outputs[coord],nz.inputs[0])
        col=k.mix(1.,col,k.mix(k.rng(nz.outputs[0],.35,.65),(.55,.55,.58,1),(1.1,1.08,1.0,1)),'MULTIPLY')
    k.c(col,k.b.inputs['Base Color'])
    r=im('rough',True)
    if rough is not None: k.b.inputs['Roughness'].default_value=rough
    elif r: k.c(r,k.b.inputs['Roughness'])
    dp=im('displacement',True)
    if dp:
        bp=k.a('ShaderNodeBump'); bp.inputs['Strength'].default_value=min(1,.8*nstr); bp.inputs['Distance'].default_value=.02*scale*nstr; k.c(dp,bp.inputs['Height']); k.c(bp.outputs[0],k.b.inputs['Normal'])
    k.col=col; return k
def flat(name,c,r=.5,m=0.,**kw):
    k=N(name); k.b.inputs['Base Color'].default_value=(*c,1); k.b.inputs['Roughness'].default_value=r; k.b.inputs['Metallic'].default_value=m
    for a,v in kw.items(): k.b.inputs[a.replace('_',' ')].default_value=v
    return k
def paint(name,c,r=.45,wear=.35,scale=3.):
    """painted iron: slight runs, chips and rust at noise"""
    k=N(name); tc=k.a('ShaderNodeTexCoord'); n1=k.a('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=scale; n1.inputs['Detail'].default_value=8; n1.inputs['Roughness'].default_value=.7; k.c(tc.outputs['Object'],n1.inputs[0])
    f=k.rng(n1.outputs[0],.60,.68); f=k.math('MULTIPLY',f,wear); k.c(k.mix(f,(*c,1),(.09,.035,.015,1)),k.b.inputs['Base Color']); k.c(k.rng(n1.outputs[0],.3,.7,r-.12,r+.2),k.b.inputs['Roughness'])
    bp=k.a('ShaderNodeBump'); bp.inputs['Strength'].default_value=.25; bp.inputs['Distance'].default_value=.004; k.c(n1.outputs[0],bp.inputs['Height']); k.c(bp.outputs[0],k.b.inputs['Normal']); return k
def me(name,v,f,mat=None,smooth=False,c=None):
    m=bpy.data.meshes.new(name); m.from_pydata([tuple(x) for x in v],[],[tuple(x) for x in f]); m.update()
    if smooth: m.shade_smooth()
    o=bpy.data.objects.new(name,m)
    if mat: m.materials.append(mat.m if hasattr(mat,"m") else mat)
    if c: link(o,c)
    return o
def lathe(name,prof,seg=96,mat=None,c=None,smooth=True,ang=35):
    v=[];f=[];n=len(prof)
    for i in range(seg):
        a=2*math.pi*i/seg
        for r,z in prof: v.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(seg):
        j=(i+1)%seg
        for k in range(n-1): f.append((i*n+k,j*n+k,j*n+k+1,i*n+k+1))
    o=me(name,v,f,mat,False,c)
    if smooth: o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(ang))
    return o
def box(name,s,loc,mat,c,rot=(0,0,0),bev=.01):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=s,verts=bm.verts)
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bev,min(s)*.3),segments=2,affect='EDGES')
    m=bpy.data.meshes.new(name); bm.to_mesh(m); bm.free(); o=bpy.data.objects.new(name,m); o.location=loc; o.rotation_euler=rot; m.materials.append(mat.m); m.shade_smooth(); m.set_sharp_from_angle(angle=.6); return link(o,c)
def tube(name,pts,r,mat,c,cyc=False,res=6):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; s=cu.splines.new('POLY'); s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts): p.co=(*q,1)
    s.use_cyclic_u=cyc; cu.bevel_depth=r; cu.bevel_resolution=res; cu.use_fill_caps=True; cu.materials.append(mat.m); o=bpy.data.objects.new(name,cu); return link(o,c)
def ring(name,R,z,r,mat,c,seg=96): return tube(name,[(R*math.cos(a),R*math.sin(a),z) for a in np.linspace(0,2*math.pi,seg,endpoint=False)],r,mat,c,True)
def pol(a,r,z=0): return (r*math.cos(a),r*math.sin(a),z)

# ---------- headland plan ----------
def outline(n=1600):
    """closed only at sea: from (-420,+) round the tip to (-420,-)"""
    P=[(-420,70),(-300,58),(-220,60),(-150,46),(-95,40),(-55,30),(-25,24),(2,20),(17,9),(20,-3),(13,-15),(-4,-22),(-30,-25),(-62,-33),(-100,-37),(-150,-50),(-215,-52),(-300,-64),(-420,-74)]
    P=np.array(P,float); t=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    # catmull via dense gaussian smoothing
    u=np.linspace(0,t[-1],n); Q=np.stack([np.interp(u,t,P[:,i]) for i in(0,1)],1)
    k=np.exp(-.5*(np.arange(-60,61)/22.)**2); k/=k.sum(); 
    pad=np.r_[Q[:1]+(np.arange(-60,0)[:,None])*(Q[1]-Q[0]),Q,Q[-1:]+(np.arange(1,61)[:,None])*(Q[-1]-Q[-2])]
    Q=np.stack([np.convolve(pad[:,i],k,'valid') for i in(0,1)],1)
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; T=np.gradient(Q,axis=0); T/=np.hypot(*T.T)[:,None]; O=np.stack([-T[:,1],T[:,0]],1)   # travelling west->tip->west with land on the right: outward = left
    return Q,s,O
OQ,OS,OO=outline()
def edge(s):
    return np.stack([np.interp(s,OS,OQ[:,i]) for i in(0,1)],-1),np.stack([np.interp(s,OS,OO[:,i]) for i in(0,1)],-1)
def dist_out(x,y,ws=False):
    """signed distance to the cliff edge, + = seaward"""
    P=np.stack([np.ravel(x),np.ravel(y)],1); out=np.empty(len(P)); so=np.empty(len(P))
    for i in range(0,len(P),20000):
        q=P[i:i+20000]; d=q[:,None]-OQ[None,::3]; k=(d**2).sum(2).argmin(1); out[i:i+20000]=(d[np.arange(len(q)),k]*OO[::3][k]).sum(1); so[i:i+20000]=OS[::3][k]
    return (out.reshape(np.shape(x)),so.reshape(np.shape(x))) if ws else out.reshape(np.shape(x))
def ground(x,y):
    """height of the grassy top"""
    x=np.asarray(x,float); y=np.asarray(y,float)
    h=.9*np.sin(x*.031+1.3)*np.cos(y*.043)+.45*np.sin(x*.083+y*.061)+.18*np.sin(x*.21-y*.17+2)
    r=np.hypot(x,y); k=np.clip((r-7)/16,0,1); k=k*k*(3-2*k); h=h*k
    h+=np.clip((-x-40)/260,0,1)*5.5
    return h
PATH=[(-150,-6),(-120,3),(-92,8),(-66,2),(-44,-5),(-26,-4),(-12,-1),(-4.6,0)]
def path_xy(u):
    P=np.array(PATH,float); t=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; uu=np.linspace(0,t[-1],600); Q=np.stack([np.interp(uu,t,P[:,i]) for i in(0,1)],1)
    k=np.exp(-.5*(np.arange(-40,41)/14.)**2); k/=k.sum(); pad=np.r_[np.repeat(Q[:1],40,0),Q,np.repeat(Q[-1:],40,0)]; Q=np.stack([np.convolve(pad[:,i],k,'valid') for i in(0,1)],1)
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; return np.stack([np.interp(u,s,Q[:,i]) for i in(0,1)],-1),s[-1]
PL=path_xy(0)[1]
def load(n,sub=None):
    with bpy.data.libraries.load(A+f'm/{n}/{n}.blend') as (a,b): b.objects=[o for o in a.objects if (sub is None or o in sub)]
    for i in bpy.data.images:
        if i.filepath.endswith('.exr') and i.source=='FILE':
            p=bpy.path.abspath(i.filepath,library=None) if i.filepath[:2]!='//' else A+f'm/{n}/'+i.filepath[2:]
            for q in(p[:-4]+'.png',p[:-4]+'.jpg'):
                if os.path.exists(q): i.filepath=q; i.colorspace_settings.name='Non-Color'; i.reload()
    return {o.name:o for o in b.objects if o}

def build_land(c):
    # cliffs: scans bent along the coast
    got={}
    for n in('coastal_cliff_01','coastal_cliff_02','coastal_cliff_04'):
        d=load(n,[n+'_LOD2',n+'_LOD3']); got[n]={k[-1]:v for k,v in d.items()}
        mt=got[n]['2'].data.materials[0]; nt=mt.node_tree; b=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'][0]
        # wet, dark band above the waterline
        L=nt.links; g=nt.nodes.new('ShaderNodeNewGeometry'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],sp.inputs[0])
        nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.35; L.new(g.outputs['Position'],nz.inputs[0])
        ad=nt.nodes.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=-3.; L.new(nz.outputs[0],ad.inputs[0]); L.new(sp.outputs[2],ad.inputs[2])
        mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=SEA+.2-1.5; mr.inputs[2].default_value=SEA+3.6-1.5; mr.inputs[3].default_value=1; mr.inputs[4].default_value=0; L.new(ad.outputs[0],mr.inputs[0])
        old=b.inputs['Base Color'].links[0].from_socket; mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; L.new(mr.outputs[0],mx.inputs[0]); L.new(old,mx.inputs[6]); mx.inputs[7].default_value=(.22,.23,.25,1); L.new(mx.outputs[2],b.inputs['Base Color'])
        hs=nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=.42; hs.inputs['Value'].default_value=.85; L.new(mx.outputs[2],hs.inputs['Color']); L.new(hs.outputs[0],b.inputs['Base Color'])
        ro=b.inputs['Roughness'].links[0].from_socket if b.inputs['Roughness'].links else None
        m2=nt.nodes.new('ShaderNodeMix'); m2.data_type='FLOAT'; L.new(mr.outputs[0],m2.inputs[0]); 
        if ro: L.new(ro,m2.inputs[2])
        m2.inputs[3].default_value=.22; L.new(m2.outputs[0],b.inputs['Roughness'])
    ZS=1.55
    stip=OS[np.hypot(OQ[:,0]-20,OQ[:,1]+3).argmin()]
    seq=[('coastal_cliff_02',1.5,False),('coastal_cliff_04',1.45,False),('coastal_cliff_01',1.5,False),('coastal_cliff_02',1.55,True),('coastal_cliff_04',1.4,True),('coastal_cliff_01',1.5,True)]
    def place(n,sc,mir,s0,lod):
        src=got[n][lod].data; nv=len(src.vertices); co=np.empty(nv*3,np.float32); src.vertices.foreach_get('co',co); co=co.reshape(-1,3).astype(float)
        x0,x1=co[:,0].min(),co[:,0].max(); u=(co[:,0]-x0); L=(x1-x0)
        if mir: u=L-u
        s=s0+(L-u)*sc                     # viewed from the sea (-Y), +X runs right; travelling with land on the right the coast runs the other way
        e,o=edge(s); y=co[:,1]; med=np.median(y[(co[:,2]>4)&(co[:,2]<8)])
        out=-(y-med)*sc*1.05
        # ends tuck into the next piece
        t=np.clip(np.minimum(u,L-u)/6.,0,1); out=out-(1-t)**2*3.0
        bn=np.clip((u/L*60).astype(int),0,59); top=np.array([np.percentile(co[bn==b,2],99) if (bn==b).any() else np.nan for b in range(60)]); top=np.where(np.isnan(top),np.nanmedian(top),top)
        kk=np.exp(-.5*(np.arange(-9,10)/3.5)**2); kk/=kk.sum(); top=np.convolve(np.r_[[top[0]]*9,top,[top[-1]]*9],kk,'valid'); tp=np.interp(u/L*60-.5,np.arange(60),top)
        z=co[:,2]/np.maximum(tp,3.2)*(-SEA+.55)+SEA-.35
        # follow the ground at the lip
        gz=ground(*(e-o*3).T); w=np.clip((z-SEA)/(-SEA),0,1)**2; z=z+gz*w
        m=src.copy(); P=np.stack([e[:,0]+o[:,0]*out,e[:,1]+o[:,1]*out,z],1).astype(np.float32); m.vertices.foreach_set('co',P.ravel()); 
        if mir is False: pass
        else: m.flip_normals()
        m.update(); ob=bpy.data.objects.new('cliff_'+n,m); link(ob,c)
        tgt={'2':170000,'3':120000}[lod]
        if len(m.polygons)>tgt: md=ob.modifiers.new('d','DECIMATE'); md.ratio=tgt/len(m.polygons); dg=bpy.context.evaluated_depsgraph_get(); nm=bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); ob.modifiers.clear(); ob.data=nm; bpy.data.meshes.remove(m)
        return s0+L*sc
    # forward (south side + tip) then backward
    s=stip-75; i=0
    order=[(0,'2'),(1,'2'),(2,'2'),(3,'3'),(5,'3'),(4,'3')]
    s=stip-95
    for j,l in [(1,'2'),(3,'2'),(2,'2'),(0,'3'),(4,'3'),(5,'3')]:
        if s>OS[-1]-60: break
        s=place(*seq[j],s,l)-7
    s=stip-95+7
    for j,l in [(0,'2'),(5,'2'),(4,'3'),(3,'3'),(2,'3')]:
        n,sc,mi=seq[j]; L=(got[n]['3'].dimensions.x if got[n]['3'].dimensions.x else 90)
        L={'coastal_cliff_01':91.98,'coastal_cliff_02':40.93,'coastal_cliff_04':86.78}[n]*sc
        if s-L<20: break
        place(n,sc,mi,s-L,l); s=s-L+7
    # top: turf fitted to the real lip of the scans (rays from above)
    from mathutils.bvhtree import BVHTree
    vs=[];fs=[];base=0
    for o in c.objects:
        if not o.name.startswith('cliff_'): continue
        m=o.data; q=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',q); q=q.reshape(-1,3); vs.append(q); ls=np.empty(len(m.loops),np.int32); m.loops.foreach_get('vertex_index',ls); st=np.empty(len(m.polygons),np.int32); m.polygons.foreach_get('loop_start',st); tt=np.empty(len(m.polygons),np.int32); m.polygons.foreach_get('loop_total',tt)
        for A_,n_ in zip(st,tt): pass
        k3=st[tt>=3]; fs.append(np.stack([ls[k3],ls[k3+1],ls[k3+2]],1)+base); k4=st[tt==4]; fs.append(np.stack([ls[k4],ls[k4+2],ls[k4+3]],1)+base); base+=len(q)
    bv=BVHTree.FromPolygons(np.concatenate(vs).tolist(),np.concatenate(fs).tolist())
    ss=np.linspace(0,OS[-1],700); lip=np.zeros(700); lz=np.zeros(700); offs=np.arange(9,-16,-.35)
    for i,sv in enumerate(ss):
        e,o_=edge(np.array([sv])); e=e[0]; o_=o_[0]; lip[i]=np.nan
        for w in offs:
            h=bv.ray_cast(Vector((*(e+o_*w),60)),Vector((0,0,-1)))
            if h[0] and h[0].z>float(ground(e[0]+o_[0]*w,e[1]+o_[1]*w))-1.15: lip[i]=w; lz[i]=h[0].z; break
    bad=np.isnan(lip); print('LIP nan',bad.sum(),np.nanmin(lip),np.nanmax(lip)); lip[bad]=np.interp(ss[bad],ss[~bad],lip[~bad]); lz[bad]=np.interp(ss[bad],ss[~bad],lz[~bad])
    lip=np.array([lip[max(0,i-3):i+4].min() for i in range(700)]); kk=np.exp(-.5*(np.arange(-4,5)/2.)**2); kk/=kk.sum(); lip=np.convolve(np.r_[[lip[0]]*4,lip,[lip[-1]]*4],kk,'valid')-.25; lz=np.convolve(np.r_[[lz[0]]*4,lz,[lz[-1]]*4],kk,'valid')
    global LIP; LIP=(ss,lip,lz)
    for o in list(c.objects):
        if not o.name.startswith('cliff_'): continue
        m=o.data; q=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',q); q=q.reshape(-1,3); d_,s_=dist_out(q[:,0],q[:,1],True); e2=d_-np.interp(s_,ss,lip); kill=(e2<-3.2)
        bm=bmesh.new(); bm.from_mesh(m); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.nonzero(kill)[0]],context='VERTS'); bm.to_mesh(m); bm.free(); m.update()
    xs=np.r_[np.linspace(-420,-90,166),np.linspace(-89,34,330)]; ys=np.linspace(-85,85,400); X,Y=np.meshgrid(xs,ys,indexing='ij'); D,SS=dist_out(X,Y,True); Z=ground(X,Y)
    LP=np.interp(SS,ss,lip); LZ=np.interp(SS,ss,lz); E_=D-LP; k_=np.clip((E_+9)/7.5,0,1); k_=k_*k_*(3-2*k_); Z=Z*(1-k_)+np.clip(LZ-.22,Z-1.6,Z+.35)*k_-np.clip(E_+1.5,0,9)**1.3*2.2
    pu=np.linspace(0,PL,900); pq=path_xy(pu)[0]
    dp=np.full(X.shape,99.); F=(Y>-30)&(Y<30)&(X>-160)
    pt=np.stack([X[F],Y[F]],1); dd=np.empty(len(pt))
    for i in range(0,len(pt),20000): dd[i:i+20000]=np.sqrt(((pt[i:i+20000,None]-pq[None])**2).sum(2)).min(1)
    dp[F]=dd; rad=np.hypot(X,Y)
    Z=Z-.10*np.exp(-(dp/1.0)**2)
    pm=np.maximum(np.exp(-(dp/.95)**4),np.exp(-(np.maximum(rad-3.6,0)/3.2)**2))
    keep=E_<.9; idx=-np.ones(X.shape,int); idx[keep]=np.arange(keep.sum())
    q=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4); q=q[(q>=0).all(1)]
    o=me('top',np.stack([X[keep],Y[keep],Z[keep]],1),q,None,True,c)
    at=o.data.attributes.new('path','FLOAT','POINT'); at.data.foreach_set('value',pm[keep].astype(np.float32))
    k=tex('M_top','aerial_grass_rock',9.,sat=.45,val=.55,nstr=1.,rough=.95,big=.05)
    at_=k.a('ShaderNodeAttribute',attribute_name='path'); tc=k.a('ShaderNodeTexCoord'); 
    def bx(t,f,sc,nc):
        mp=k.a('ShaderNodeMapping'); mp.inputs[3].default_value=(1/sc,)*3; k.c(tc.outputs['Object'],mp.inputs[0]); i=k.a('ShaderNodeTexImage',projection='BOX'); i.projection_blend=.3; i.image=img(A+f't/{t}/{f}.jpg',nc); k.c(mp.outputs[0],i.inputs[0]); return i.outputs[0]
    nz=k.a('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.6; nz.inputs['Detail'].default_value=6; k.c(tc.outputs['Object'],nz.inputs[0])
    pf=k.rng(k.math('ADD',at_.outputs['Fac'],k.math('MULTIPLY',k.math('SUBTRACT',nz.outputs[0],.5),.9)),.35,.62)
    pc=k.mix(1.,bx('rock_path','diffuse',2.6,False),(.62,.58,.52,1),'MULTIPLY'); near=bx('withered_grass','diffuse',1.9,False)
    g=k.mix(.5,k.col,k.mix(1.,near,(.20,.23,.14,1),'MULTIPLY')); gn=k.a('ShaderNodeNewGeometry'); gs=k.a('ShaderNodeSeparateXYZ'); k.c(gn.outputs['True Normal'],gs.inputs[0]); k.c(k.mix(k.rng(gs.outputs[2],.62,.42),k.mix(pf,g,pc),(.018,.019,.021,1)),k.b.inputs['Base Color']); k.b.inputs['Specular IOR Level'].default_value=.12; k.b.inputs['Roughness'].default_value=1.
    b1=k.b.inputs['Normal'].links[0].from_node; b2=k.a('ShaderNodeBump'); b2.inputs['Strength'].default_value=1.; b2.inputs['Distance'].default_value=.018; k.c(bx('rock_path','displacement',2.6,True),b2.inputs['Height']); k.c(b1.outputs[0],b2.inputs['Normal']); k.c(b2.outputs[0],k.b.inputs['Normal'])
    o.data.materials.append(k.m)
    return dict(X=X,Y=Y,D=D,dp=dp)
def topz(x,y,E_,SS):
    Z=ground(x,y); LZ=np.interp(SS,LIP[0],LIP[2]); k_=np.clip((E_+9)/7.5,0,1); k_=k_*k_*(3-2*k_); return Z*(1-k_)+np.clip(LZ-.22,Z-1.6,Z+.35)*k_-np.clip(E_+1.5,0,9)**1.3*2.2
def scatter(c):
    """instanced grass and stones through one geometry-nodes free way: collection instances on a point mesh"""
    G=load('grass_medium_01',[f'grass_medium_01_{s}_{l}_LOD1' for s in('tiny','small','medium','large','clump') for l in 'abcdef']); g2=load('grass_medium_02',[f'grass_medium_02_{x}' for x in 'abcde'])
    gs=list(G.values())+list(g2.values())
    gc=bpy.data.collections.new('grass_src'); 
    for o in gs: o.location=(0,0,0); gc.objects.link(o)
    mats={m for o in gs for m in o.data.materials if m}
    for m in mats:
        nt=m.node_tree; b=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED']
        if b and b[0].inputs['Base Color'].links:
            s=b[0].inputs['Base Color'].links[0].from_socket; h=nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=.55; h.inputs['Value'].default_value=.75; h.inputs['Hue'].default_value=.47; nt.links.new(s,h.inputs['Color']); nt.links.new(h.outputs[0],b[0].inputs['Base Color'])
    rc=bpy.data.collections.new('rock_src'); 
    for n in('namaqualand_boulder_05_LOD1',): 
        o=list(load('namaqualand_boulder_05',[n]).values())[0]; o.location=(0,0,0); rc.objects.link(o)
    for m in list(o.data.materials):
        nt=m.node_tree; pb=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'][0]; sc_=pb.inputs['Base Color'].links[0].from_socket; h=nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=.35; h.inputs['Value'].default_value=.38; nt.links.new(sc_,h.inputs['Color']); nt.links.new(h.outputs[0],pb.inputs['Base Color'])
    def cool(o,sa,va):
        for m in o.data.materials:
            nt=m.node_tree; pb=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'][0]; sc_=pb.inputs['Base Color'].links[0].from_socket; h=nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sa; h.inputs['Value'].default_value=va; nt.links.new(sc_,h.inputs['Color']); nt.links.new(h.outputs[0],pb.inputs['Base Color'])
    o=list(load('coast_rocks_05',['coast_rocks_05_LOD3']).values())[0]; o.location=(0,0,0); link(o,c); md=o.modifiers.new('d','DECIMATE'); md.ratio=.15; nm=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=nm; c.objects.unlink(o); rc.objects.link(o); cool(o,.22,.42)
    def pts(name,P,S,src,cullz=None):
        m=bpy.data.meshes.new(name); m.from_pydata([tuple(p) for p in P],[],[]); a=m.attributes.new('s','FLOAT','POINT'); a.data.foreach_set('value',np.asarray(S,np.float32)); r=m.attributes.new('rot','FLOAT','POINT'); r.data.foreach_set('value',rng.uniform(0,6.283,len(P)).astype(np.float32))
        ob=bpy.data.objects.new(name,m); link(ob,c); ng=bpy.data.node_groups.new(name,'GeometryNodeTree'); ng.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
        n=ng.nodes; L=ng.links; gi=n.new('NodeGroupInput'); go=n.new('NodeGroupOutput'); ip=n.new('GeometryNodeInstanceOnPoints'); ci=n.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value=src; ci.inputs['Separate Children'].default_value=True; ci.inputs['Reset Children'].default_value=True
        sa=n.new('GeometryNodeInputNamedAttribute'); sa.data_type='FLOAT'; sa.inputs['Name'].default_value='s'; ra=n.new('GeometryNodeInputNamedAttribute'); ra.data_type='FLOAT'; ra.inputs['Name'].default_value='rot'; cx=n.new('ShaderNodeCombineXYZ'); L.new(ra.outputs[0],cx.inputs[2]); ri=n.new('FunctionNodeRandomValue'); ri.data_type='INT'; ri.inputs['Min'].default_value=0; ri.inputs['Max'].default_value=len(src.objects)-1
        L.new(gi.outputs[0],ip.inputs['Points']); L.new(ci.outputs[0],ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value=True; L.new(ri.outputs[0],ip.inputs['Instance Index']); L.new(cx.outputs[0],ip.inputs['Rotation']); L.new(sa.outputs[0],ip.inputs['Scale']); L.new(ip.outputs[0],go.inputs[0]); md=ob.modifiers.new('gn','NODES'); md.node_group=ng; return ob
    n=330000; x=-110+rng.beta(1.7,1.0,n)*140; y=rng.uniform(-42,44,n); D,SS=dist_out(x,y,True); D=D-np.interp(SS,LIP[0],LIP[1]); pq=path_xy(np.linspace(0,PL,700))[0]; dp=np.concatenate([np.sqrt(((np.stack([x[i:i+4000],y[i:i+4000]],1)[:,None]-pq[None])**2).sum(2)).min(1) for i in range(0,n,4000)])
    dens=np.array([noise.noise(Vector((a*.12,b*.12,0))) for a,b in zip(x,y)]); r=np.hypot(x,y)
    ok=(D<-1.9)&(dp>1.05+rng.uniform(0,.5,n))&(r>6.3)&(dens+rng.uniform(-.5,.5,n)>-.30)&~((np.abs(x+13)<7.5)&(np.abs(y-14)<6)); x,y,D=x[ok],y[ok],D[ok]; z=ground(x,y)-.03
    pts('grass',np.stack([x,y,z],1),rng.uniform(1.3,3.1,len(x))*(.55+.45*np.clip((dp[ok]-1)/2.2,0,1)),gc); print('grass',len(x))
    # stones by the path and boulders at the foot
    u=rng.uniform(0,PL,260); p=path_xy(u)[0]; th=rng.uniform(0,6.28,260); rr=1.05+np.abs(rng.normal(0,.9,260)); q=p+np.stack([np.cos(th)*rr*.4,np.sign(np.sin(th))*rr],1); z=ground(q[:,0],q[:,1])-.04; pts('stones',np.stack([q[:,0],q[:,1],z],1),rng.uniform(.03,.13,260),rc)
    s=rng.uniform(OS[-1]*.25,OS[-1]*.72,240); e,o_=edge(s); out=rng.uniform(4.,13.,240); q=e+o_*out[:,None]; pts('foot',np.stack([q[:,0],q[:,1],np.full(240,SEA)-rng.uniform(.2,1.1,240)],1),rng.uniform(1.0,3.4,240)*np.clip(1.5-out/14,.4,1),rc)

H_T=21.0; R0,R1=3.35,2.35     # tower height to the gallery deck, radii
def build_tower(c):
    wp=tex('M_wall','whitewashed_brick',2.4,sat=.12,val=1.25,nstr=.7,rough=.85,big=.22)
    iron=paint('M_iron',(.018,.020,.022),.42); white=paint('M_whiteiron',(.62,.62,.58),.5,.25); gran=tex('M_granite','granite_wall',2.2,sat=.35,val=.8)
    # limewash over the brick
    tc=wp.a('ShaderNodeTexCoord'); nz=wp.a('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.9; nz.inputs['Detail'].default_value=10; nz.inputs['Roughness'].default_value=.68; st=wp.a('ShaderNodeMapping'); st.inputs[3].default_value=(1.6,1.6,.22); wp.c(tc.outputs['Object'],st.inputs[0]); wp.c(st.outputs[0],nz.inputs[0])
    wp.c(wp.mix(wp.rng(nz.outputs[0],.60,.44),wp.col,(.66,.655,.62,1)),wp.b.inputs['Base Color'])
    wp.b.inputs['Normal'].links[0].from_node.inputs['Distance'].default_value=.018
    prof=[(R0*1.24,-.6),(R0*1.24,.55),(R0*1.17,.75),(R0*1.06,.8)]; lathe('plinth',prof,96,gran,c)
    p=[(R0+(R1-R0)*(z/H_T)**.8,z) for z in np.linspace(.6,H_T-1.6,40)]; lathe('tower',p,128,wp,c)
    # corbelled gallery
    rg=R1+1.35; pr=[(R1,H_T-1.62),(R1+.10,H_T-1.55),(R1+.10,H_T-1.25),(R1+.22,H_T-1.1),(R1+.22,H_T-.9),(R1+.05,H_T-.85),(R1+.05,H_T-.35),(R1+.42,H_T-.2),(rg-.05,H_T-.16),(rg,H_T-.12),(rg,H_T),(rg-.04,H_T+.02),(1.2,H_T+.02)]; lathe('gallery',pr,128,iron,c)
    for i in range(20):
        a=2*math.pi*i/20; pts=[pol(a,R1+.06,H_T-.95),pol(a,R1+.35,H_T-.75),pol(a,R1+.8,H_T-.42),pol(a,rg-.12,H_T-.2)]; tube('brk',pts,.045,iron,c)
    n=28
    for i in range(n):
        a=2*math.pi*(i+.5)/n; tube('st',[pol(a,rg-.1,H_T),pol(a,rg-.1,H_T+1.08)],.017,iron,c); 
    for z,r in((1.1,.026),(.74,.013),(.40,.013)): ring('rail',rg-.1,H_T+z,r,iron,c)
    for i in range(n):
        a=2*math.pi*(i+.5)/n; bpy.ops.mesh.primitive_uv_sphere_add(radius=.036,segments=16,ring_count=8,location=pol(a,rg-.1,H_T+1.13)); o=bpy.context.object; o.data.materials.append(iron.m); o.data.shade_smooth(); [x.objects.unlink(o) for x in list(o.users_collection)]; link(o,c)
    # windows up the shaft and the door facing the path (-X)
    warm=N('M_window'); warm.b.inputs['Emission Color'].default_value=(1,.55,.2,1); warm.b.inputs['Emission Strength'].default_value=0.; warm.b.inputs['Base Color'].default_value=(.02,.02,.025,1); warm.b.inputs['Roughness'].default_value=.12
    for z,a in((6.2,math.pi*1.06),(11.2,math.pi*.92),(15.8,math.pi*1.1),(8.5,-math.pi/2),(13.6,-math.pi/2+.1)):
        r=R0+(R1-R0)*(z/H_T)**.8; M=Matrix.Rotation(a,4,'Z')
        for nm,s,l,mt in(('wf',(.34,.86,1.22),(r-.06,0,z),gran),('wd',(.36,.56,.92),(r-.03,0,z),warm),('wm',(.40,.035,.92),(r-.035,0,z),iron),('wm',(.40,.56,.035),(r-.035,0,z+.08),iron),('sill',(.42,1.0,.10),(r+.0,0,z-.64),gran)):
            o=box(nm,s,(0,0,0),mt,c,bev=.02); o.matrix_world=M@Matrix.Translation(l)
    wood=tex('M_door','dark_wooden_planks',1.6,tint=(.55,.75,.72,1),val=1.1,nstr=1.2)
    a=math.pi; M=Matrix.Rotation(a,4,'Z')
    for nm,s,l,mt in(('dj',(.6,.34,2.7),(R0+.05,.80,1.95),gran),('dj',(.6,.34,2.7),(R0+.05,-.80,1.95),gran),('dl',(.66,2.3,.42),(R0+.05,0,3.45),gran),('door',(.10,1.26,2.5),(R0+.16,0,1.95),wood),('step',(1.0,2.2,.24),(R0+1.15,0,.54),gran),('step',(1.0,2.7,.24),(R0+1.6,0,.32),gran),('step',(1.0,3.2,.24),(R0+2.05,0,.10),gran)):
        o=box(nm,s,(0,0,0),mt,c,bev=.03); o.matrix_world=M@Matrix.Translation(l)
    for z in(1.25,2.75): o=box('strap',(.03,1.1,.09),(0,0,0),iron,c,bev=.008); o.matrix_world=M@Matrix.Translation((R0+.22,.05,z))
    tube('ring',[pol(math.pi+.115+.0*q,R0+.26,1.9)[:0] or (-(R0+.25+.02*math.cos(q)),.42+.07*math.sin(q),1.9+.07*math.cos(q)) for q in np.linspace(0,2*math.pi,20,endpoint=False)],.011,iron,c,True)
    build_lantern(c,iron,white)
def flame(name,h,r,strength=1.):
    """kerosene flame: smooth teardrop, hollow blue base, bright body, edges that melt away"""
    pr=[(.0001,0.)]+[(r*(math.sin(math.pi*min(1,(u*1.02))**.62)**.9)*(1-.35*u),h*u) for u in np.linspace(.03,.97,26)]+[(.0001,h)]
    k=N('F_'+name); k.n.remove(k.b); tc=k.a('ShaderNodeTexCoord'); sx=k.a('ShaderNodeSeparateXYZ'); k.c(tc.outputs['Object'],sx.inputs[0]); u=k.math('DIVIDE',sx.outputs[2],h); lw=k.a('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; fc=k.math('POWER',k.math('SUBTRACT',1.,lw.outputs['Facing']),1.25)
    e=k.a('ShaderNodeEmission'); e.name='E'; t=k.a('ShaderNodeBsdfTransparent'); mx=k.a('ShaderNodeMixShader'); 
    cr=k.a('ShaderNodeValToRGB'); el=cr.color_ramp.elements; el[0].position=0.; el[0].color=(.05,.12,.55,1); el[1].position=1.; el[1].color=(1.,.30,.05,1)
    for p,c in((.14,(.30,.16,.12,1)),(.30,(1.,.46,.12,1)),(.62,(1.,.60,.22,1))): q=el.new(p); q.color=c
    k.c(u,cr.inputs[0]); k.c(cr.outputs[0],e.inputs[0]); v=k.a('ShaderNodeValue'); v.name='POW'; v.outputs[0].default_value=strength
    k.c(k.math('MULTIPLY',v.outputs[0],k.rng(u,.02,.45,.10,1.)),e.inputs[1]); op=k.math('MULTIPLY',fc,k.math('MULTIPLY',k.rng(u,1.,.72),k.rng(u,.0,.22,.25,1.))); k.c(op,mx.inputs[0]); k.c(t.outputs[0],mx.inputs[1]); k.c(e.outputs[0],mx.inputs[2]); k.c(mx.outputs[0],k.o.inputs[0]); return pr,k
def prism(name,prof,mat,c,seg=128,a0=0,a1=2*math.pi): 
    v=[];f=[];n=len(prof); full=abs(a1-a0-2*math.pi)<1e-6; S=seg if full else seg+1
    for i in range(S):
        a=a0+(a1-a0)*i/seg
        for r,z in prof: v.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(seg):
        j=(i+1)%S
        for k in range(n): f.append((i*n+k,j*n+k,j*n+(k+1)%n,i*n+(k+1)%n))
    if not full: f.append(tuple(range(n-1,-1,-1))); f.append(tuple((S-1)*n+k for k in range(n)))
    o=me(name,v,f,mat,False,c); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(25)); return o
ZF=H_T+.02; ZL=ZF+2.50   # lantern floor, focal plane
def build_lantern(c,iron,white):
    brass=N('M_brass'); brass.b.inputs['Metallic'].default_value=1; brass.b.inputs['Base Color'].default_value=(.72,.46,.17,1); tc=brass.a('ShaderNodeTexCoord'); nz=brass.a('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=9; nz.inputs['Detail'].default_value=9; brass.c(tc.outputs['Object'],nz.inputs[0]); brass.c(brass.rng(nz.outputs[0],.3,.75,.16,.42),brass.b.inputs['Roughness']); brass.c(brass.mix(brass.rng(nz.outputs[0],.48,.72),(.74,.47,.17,1),(.30,.17,.07,1)),brass.b.inputs['Base Color'])
    glass=N('M_pane'); glass.b.inputs['Base Color'].default_value=(1,1,1,1); glass.n.remove(glass.b); tr=glass.a('ShaderNodeBsdfTransparent'); gl=glass.a('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.03; fr=glass.a('ShaderNodeFresnel'); fr.inputs[0].default_value=1.45; mx=glass.a('ShaderNodeMixShader'); tr.inputs[0].default_value=(.93,.96,.95,1); glass.c(fr.outputs[0],mx.inputs[0]); glass.c(tr.outputs[0],mx.inputs[1]); glass.c(gl.outputs[0],mx.inputs[2]); glass.c(mx.outputs[0],glass.o.inputs[0]); glass.m.surface_render_method='BLENDED'
    RL=1.98; hw=.78; ht=3.25    # lantern radius, low wall, glazing height
    lathe('lwall',[(RL,ZF-.05),(RL,ZF+hw),(RL-.02,ZF+hw+.05),(RL-.12,ZF+hw+.05),(RL-.12,ZF-.02)],96,white,c)
    ns=12
    for i in range(ns):
        a=2*math.pi*(i+.5)/ns; a2=2*math.pi*(i+1.5)/ns
        o=box('mull',(.075,.05,ht),(0,0,0),iron,c,bev=.008); o.matrix_world=Matrix.Rotation(a,4,'Z')@Matrix.Translation((RL-.05,0,ZF+hw+ht/2))
        p,q=pol(a,RL-.05),pol(a2,RL-.05)
        for z,r in((.04,.03),(ht/3,.018),(2*ht/3,.018),(ht-.03,.035)): tube('bar',[(p[0],p[1],ZF+hw+z),(q[0],q[1],ZF+hw+z)],r,iron,c)
        me('pane',[(p[0],p[1],ZF+hw),(q[0],q[1],ZF+hw),(q[0],q[1],ZF+hw+ht),(p[0],p[1],ZF+hw+ht)],[(0,1,2,3)],glass,False,c)
    zt=ZF+hw+ht
    lathe('roof',[(RL-.1,zt-.02),(RL+.14,zt-.06),(RL+.16,zt+.04),(RL+.02,zt+.10),(RL*.86,zt+.42),(RL*.62,zt+.78),(RL*.36,zt+1.02),(.42,zt+1.12),(.40,zt+1.34),(.50,zt+1.38),(.46,zt+1.62),(.26,zt+1.80),(.08,zt+1.86),(.05,zt+1.95),(.0,zt+1.96)],96,iron,c)
    for i in range(12): a=2*math.pi*(i+.5)/12; tube('rib',[pol(a,RL+.03,zt+.11),pol(a,RL*.87,zt+.44),pol(a,RL*.63,zt+.80),pol(a,RL*.37,zt+1.04)],.022,iron,c)
    tube('rod',[(0,0,zt+1.9),(0,0,zt+3.4)],.012,iron,c)
    lathe('ceil',[(RL-.1,zt),(RL*.8,zt+.32),(RL*.4,zt+.72),(0,zt+.8)],64,white,c)
    # --- the lens: a rotating fourth-order style flash lens with 6 bull's-eye panels
    lens=bpy.data.collections.new('LENS'); c.children.link(lens); piv=bpy.data.objects.new('LENS_ROT',None); link(piv,lens)
    gm=N('M_lens'); b=gm.b; b.inputs['Transmission Weight'].default_value=1; b.inputs['IOR'].default_value=1.52; b.inputs['Roughness'].default_value=.02; b.inputs['Base Color'].default_value=(.90,.98,.94,1); gm.m.use_raytrace_refraction=True; gm.m.surface_render_method='DITHERED'
    lw=gm.a('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; em=gm.a('ShaderNodeValue'); em.name='GLOW'; em.outputs[0].default_value=0.
    # prisms glow from inside when the lamp burns: strongest where the glass faces the viewer
    ge=gm.a('ShaderNodeNewGeometry'); gm.c(gm.math('MULTIPLY',em.outputs[0],gm.rng(lw.outputs['Facing'],1.,.1,.12,1.)),b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value=(1.,.66,.28,1)
    lb=[]
    R=.70; NP=6
    def P(o): lb.append(o); o.parent=piv
    for p in range(NP):
        a0=2*math.pi*p/NP+.03; a1=2*math.pi*(p+1)/NP-.03; am=(a0+a1)/2
        # bull's-eye and rings, built flat then set tangent
        M=Matrix.Translation((0,0,ZL))@Matrix.Rotation(am,4,'Z')@Matrix.Translation((R*.98,0,0))@Matrix.Rotation(math.pi/2,4,'Y')
        def lathe2(pr,nm):
            o=prism(nm,pr,gm,lens,72); o.matrix_world=M; o.parent=piv; lb.append(o)
        o=lathe('bull',[(0.0001,.055),(.03,.054),(.06,.049),(.09,.040),(.11,.030),(.11,-.0),(.0001,0)],64,gm,lens); o.matrix_world=M; o.parent=piv
        for i in range(6):
            r0=.118+i*.036; r1=r0+.031; lathe2([(r0,0),(r1,0),(r1,.012),(r0+.004,.040-.001*i),(r0,.040-.001*i)],'ringp')
        # catadioptric prisms above and below
        for sgn in(1,-1):
            for i in range(9 if sgn>0 else 5):
                z=sgn*(.385+i*.066); rr=R-(.012*i**1.75 if sgn>0 else .010*i**1.6); h=.052; t=.075
                pr=[(rr,z-sgn*h/2),(rr+.004,z+sgn*h/2),(rr-t,z+sgn*h*.35)]
                if sgn<0: pr=pr[::-1]
                P(prism('cata',[(x,ZL+y) for x,y in pr],gm,lens,18,a0,a1))
        for a in(a0-.03,):
            pts=[(R-(.012*i**1.75 if i>0 else 0)+.012,ZL+.35+i*.066) for i in range(0,10)]; pts=[(R+.012,ZL-.64)]+pts
            tube('astr',[pol(a,r,z) for r,z in pts],.012,brass,lens).parent=piv
    for z,r in((.352,R+.006),(-.352,R+.006),(-.70,R),(1.0,R-.43)): ring('bring',r,ZL+z,.016,brass,lens).parent=piv
    lathe('lbase',[(R+.06,ZL-.70),(R+.06,ZL-.78),(R+.02,ZL-.80),(R-.02,ZL-.92),(.30,ZL-.95),(.30,ZL-1.05)],96,brass,lens).parent=piv
    g=[]; nt=96
    for i in range(nt*2):
        a=2*math.pi*i/(nt*2); r=(R+.085) if i%2 else (R+.055); g.append((r*math.cos(a),r*math.sin(a)))
    v=[(x,y,ZL-.80) for x,y in g]+[(x,y,ZL-.765) for x,y in g]; m_=len(g); f=[(i,(i+1)%m_,(i+1)%m_+m_,i+m_) for i in range(m_)]+[tuple(range(m_,2*m_)),tuple(range(m_-1,-1,-1))]
    me('gear',v,f,brass,False,lens).parent=piv
    for o in lens.objects:
        if o.type in('MESH','CURVE'): o.visible_shadow=False
    lathe('ped',[(.62,ZF),(.62,ZF+.08),(.52,ZF+.12),(.30,ZF+.22),(.22,ZF+.6),(.22,ZF+1.0),(.27,ZF+1.30),(.40,ZF+1.40),(.40,ZL-1.05)],64,iron,c)
    lathe('burner',[(.10,ZL-.95),(.10,ZL-.45),(.13,ZL-.42),(.13,ZL-.30),(.055,ZL-.26),(.055,ZL-.12),(.0,ZL-.12)],48,brass,c)
    fl=N('M_flame'); fl.b.inputs['Base Color'].default_value=(0,0,0,1); fl.b.inputs['Emission Color'].default_value=(1,.62,.24,1); fl.b.inputs['Emission Strength'].default_value=0.; 
    o=lathe('flame',[(.0001,-.13),(.035,-.10),(.050,-.04),(.044,.03),(.022,.11),(.0001,.17)],32,fl,c); o.location=(0,0,ZL)
    li=bpy.data.lights.new('LAMP','POINT'); li.energy=0; li.color=(1,.70,.38); li.shadow_soft_size=.09; lo=bpy.data.objects.new('LAMP',li); lo.location=(0,0,ZL); link(lo,c)
    fm=tex('M_deck','metal_plate_02',1.4,sat=.4,val=.55); lathe('lfloor',[(.6,ZF+.005),(RL-.1,ZF+.005)],64,fm,c)
    build_beams(c)
def build_beams(c):
    """narrow shafts, one per bull's-eye: brightest at the lamp, thinned by distance, broken by drifting mist (Pigeon Point photo)"""
    piv=bpy.data.objects.new('BEAM_ROT',None); link(piv,c); piv.location=(0,0,ZL)
    k=N('M_beam'); k.n.remove(k.b); e=k.a('ShaderNodeEmission'); t=k.a('ShaderNodeBsdfTransparent'); ad=k.a('ShaderNodeAddShader'); k.c(e.outputs[0],ad.inputs[0]); k.c(t.outputs[0],ad.inputs[1]); k.c(ad.outputs[0],k.o.inputs[0]); e.inputs[0].default_value=(1,.90,.72,1)
    g=k.a('ShaderNodeNewGeometry'); tc=k.a('ShaderNodeTexCoord'); sx=k.a('ShaderNodeSeparateXYZ'); k.c(tc.outputs['Object'],sx.inputs[0])
    d=k.math('ABSOLUTE',(lambda q:q)(k.a('ShaderNodeVectorMath',operation='DOT_PRODUCT').outputs['Value'])); vm=d.node.inputs[0].links[0].from_node; k.c(g.outputs['Normal'],vm.inputs[0]); k.c(g.outputs['Incoming'],vm.inputs[1])
    core=k.math('POWER',d,4.6); fall=k.math('DIVIDE',1.,k.math('ADD',1.,k.math('POWER',k.math('DIVIDE',sx.outputs[0],5.),1.12)))
    end=k.rng(sx.outputs[0],420.,120.); start=k.rng(sx.outputs[0],1.9,2.6)
    nz=k.a('ShaderNodeTexNoise',noise_dimensions='4D'); nz.name='MIST'; nz.inputs['Scale'].default_value=.085; nz.inputs['Detail'].default_value=6; k.c(g.outputs['Position'],nz.inputs[0]); mist=k.rng(nz.outputs[0],.32,.68,.12,1.75)
    v=k.a('ShaderNodeValue'); v.name='BEAM'; v.outputs[0].default_value=0.
    cdn=k.a('ShaderNodeCameraData'); nearf=k.rng(cdn.outputs['View Distance'],2.,26.,.10,1.); s=v.outputs[0]
    for q in(core,fall,end,start,mist,nearf): s=k.math('MULTIPLY',s,q)
    k.c(s,e.inputs[1]); k.m.surface_render_method='BLENDED'; k.m.use_transparent_shadow=True
    try: k.m.show_transparent_back=False
    except Exception: pass
    k.m.use_backface_culling=True
    for p in range(6):
        a=2*math.pi*(p+.5)/6; rows=[]; xs=np.r_[np.linspace(1.0,10,8),np.geomspace(12,430,26)]; sg=40; V=[]; F=[]
        for x in xs:
            r=.30+x*.0200
            for j in range(sg): b=2*math.pi*j/sg; V.append((x,r*math.cos(b),r*math.sin(b)))
        for i in range(len(xs)-1):
            for j in range(sg): F.append((i*sg+j,(i+1)*sg+j,(i+1)*sg+(j+1)%sg,i*sg+(j+1)%sg))
        o=me('beam',V,F,k,True,c); o.parent=piv; o.rotation_euler=(0,0,a); o.data.flip_normals(); o.visible_shadow=False; o.visible_diffuse=False
        l=bpy.data.lights.new('SPOT','SPOT'); l.energy=0; l.color=(1,.80,.52); l.spot_size=math.radians(3.6); l.spot_blend=1.; l.shadow_soft_size=.25; lo=bpy.data.objects.new('SPOT',l); lo.parent=piv; lo.location=pol(a,2.4,-.0); lo.rotation_euler=(0,math.radians(-92.6)+0*a,a); link(lo,c)
def build_house(c):
    wh=bpy.data.materials['M_wall']; H=type('H',(),{'m':wh}); slate=tex('M_slate','roof_planks',1.9,tint=(.24,.26,.30,1),sat=.15,val=.55,rough=.85,nstr=1.4); iron=type('I',(),{'m':bpy.data.materials['M_iron']}); gran=type('I',(),{'m':bpy.data.materials['M_granite']})
    ox,oy=-13.,14.; w,d,h=11.,6.,2.9; rh=2.5; z0=float(ground(ox,oy))-.3
    M=Matrix.Translation((ox,oy,z0))@Matrix.Rotation(.12,4,'Z')
    V=[(-w/2,-d/2,0),(w/2,-d/2,0),(w/2,d/2,0),(-w/2,d/2,0),(-w/2,-d/2,h),(w/2,-d/2,h),(w/2,d/2,h),(-w/2,d/2,h),(-w/2,0,h+rh),(w/2,0,h+rh)]
    o=me('house',V,[(0,1,5,4),(2,3,7,6),(1,2,6,9,5),(3,0,4,8,7)],H,False,c); o.matrix_world=M
    for s in(1,-1):
        L=math.hypot(d/2+.35,rh*(d/2+.35)/(d/2)); an=math.atan2(rh,d/2); o=box('rf',(w+.6,L,.10),(0,0,0),slate,c,bev=.01); o.matrix_world=M@Matrix.Translation((0,s*(d/2+.35)/2,h+rh-(d/2+.35)/2*rh/(d/2)+.04))@Matrix.Rotation(-s*an,4,'X')
    for x in(-w/2+.7,w/2-.7): 
        o=box('chim',(.75,.62,1.9),(0,0,0),H,c,bev=.03); o.matrix_world=M@Matrix.Translation((x,0,h+rh+.45)); o=box('chc',(.92,.78,.14),(0,0,0),gran,c,bev=.03); o.matrix_world=M@Matrix.Translation((x,0,h+rh+1.42))
        lp=lathe('pot',[(.11,0),(.13,.05),(.10,.4),(.12,.43),(.08,.43)],20,slate,c); lp.matrix_world=M@Matrix.Translation((x,0,h+rh+1.48))
    ww=N('M_hearth'); ww.b.inputs['Emission Color'].default_value=(1,.50,.17,1); ww.b.inputs['Emission Strength'].default_value=2.2; ww.b.inputs['Base Color'].default_value=(0,0,0,1)
    tc=ww.a('ShaderNodeTexCoord'); nz=ww.a('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.7; ww.c(tc.outputs['Object'],nz.inputs[0]); ww.c(ww.rng(nz.outputs[0],.3,.7,.7,3.2),ww.b.inputs['Emission Strength'])
    dark=bpy.data.materials['M_window']; D=type('D',(),{'m':dark}); wf=paint('M_frame',(.55,.55,.5),.5,.1)
    for x,mt in((-3.4,ww),(3.2,D),(1.5,D)):
        for nm,s,l,m in(('w',(1.0,.1,1.15),(x,-d/2-.0,1.65),mt),('f',(1.12,.12,.07),(x,-d/2-.03,2.26),wf),('f',(1.12,.16,.08),(x,-d/2-.05,1.04),gran),('f',(.05,.12,1.2),(x,-d/2-.03,1.65),wf),('f',(1.0,.12,.05),(x,-d/2-.03,1.70),wf),('f',(.07,.12,1.2),(x-.53,-d/2-.03,1.65),wf),('f',(.07,.12,1.2),(x+.53,-d/2-.03,1.65),wf)):
            o=box(nm,s,(0,0,0),m,c,bev=.01); o.matrix_world=M@Matrix.Translation(l)
    o=box('hd',(1.0,.12,2.1),(0,0,0),type('Q',(),{'m':bpy.data.materials['M_door']}),c,bev=.02); o.matrix_world=M@Matrix.Translation((-.9,-d/2-.0,1.3))
    li=bpy.data.lights.new('HEARTH','AREA'); li.energy=14; li.color=(1,.55,.22); li.size=1.0; lo=bpy.data.objects.new('HEARTH',li); lo.matrix_world=M@Matrix.Translation((-3.4,-d/2-.25,1.6))@Matrix.Rotation(math.radians(-60),4,'X'); link(lo,c)
    # post and rail fence along the seaward side of the path
    post=tex('M_post','dark_wooden_planks',.8,val=.9,sat=.5,rough=.95,nstr=1.6); post.b.inputs['Specular IOR Level'].default_value=.10; prev=None
    for i,u in enumerate(np.arange(18,PL-9,2.3)):
        p,q=path_xy(np.array([u,u+.1]))[0]; t=(q-p)/np.hypot(*(q-p)); n=np.array([t[1],-t[0]]); a=p+n*(2.1+.12*math.sin(i*1.7)); z=float(ground(*a)); lean=(rng.normal(0,.045),rng.normal(0,.045),rng.uniform(0,3)); hh=1.12+rng.normal(0,.04)
        box('post',(.11,.11,hh+.4),(a[0],a[1],z+hh/2-.2),post,c,lean,.012); cur=[(a[0],a[1],z+f*hh) for f in(.86,.48)]
        if prev and rng.random()>.06:
            for A_,B_ in zip(prev,cur):
                mid=[(A_[k]+B_[k])/2 for k in range(3)]; mid[2]-=.025; L_=(Vector(B_)-Vector(A_)); o=box('rl',(L_.length+.16,.032,.095),tuple(mid),post,c,bev=.008); o.rotation_euler=(rng.normal(0,.06),-math.asin(L_.z/L_.length),math.atan2(L_.y,L_.x))
        prev=cur
def build_sea(c):
    k=N('M_sea'); b=k.b; b.inputs['Base Color'].default_value=(.004,.010,.014,1); b.inputs['IOR'].default_value=1.333; b.inputs['Specular IOR Level'].default_value=.5
    g=k.a('ShaderNodeNewGeometry'); cd=k.a('ShaderNodeCameraData'); t=k.a('ShaderNodeValue'); t.name='TIME'
    def nz(sc,det,sp,st=(1,1,1),rough=.55):
        m=k.a('ShaderNodeMapping'); m.inputs[3].default_value=st; m.inputs[2].default_value=(0,0,.5); k.c(g.outputs['Position'],m.inputs[0]); x=k.a('ShaderNodeTexNoise',noise_dimensions='4D'); x.inputs['Scale'].default_value=sc; x.inputs['Detail'].default_value=det; x.inputs['Roughness'].default_value=rough; k.c(m.outputs[0],x.inputs['Vector']); k.c(k.math('MULTIPLY',t.outputs[0],sp),x.inputs['W']); return x.outputs[0]
    h1=nz(1.1,4,.55,(1,.55,1)); h2=nz(5.,4,1.5,(1,.6,1)); h3=nz(.22,3,.25,(1,.5,1))
    dist=cd.outputs['View Distance']; f2=k.rng(dist,8.,70.,1.,0.); f1=k.rng(dist,60.,600.,1.,.25)
    b3=k.a('ShaderNodeBump'); b3.inputs['Distance'].default_value=.55; k.c(h3,b3.inputs['Height']); k.c(k.rng(dist,40,300,.15,.55),b3.inputs['Strength'])
    b1=k.a('ShaderNodeBump'); b1.inputs['Distance'].default_value=.20; k.c(h1,b1.inputs['Height']); k.c(k.math('MULTIPLY',f1,.55),b1.inputs['Strength']); k.c(b3.outputs[0],b1.inputs['Normal'])
    b2=k.a('ShaderNodeBump'); b2.inputs['Distance'].default_value=.03; k.c(h2,b2.inputs['Height']); k.c(k.math('MULTIPLY',f2,.6),b2.inputs['Strength']); k.c(b1.outputs[0],b2.inputs['Normal'])
    at=k.a('ShaderNodeAttribute',attribute_name='foam'); fm=nz(.9,8,.35,(1,1,1),.72); fv=k.a('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); fv.inputs['Scale'].default_value=1.7; wn=k.a('ShaderNodeVectorMath',operation='ADD'); k.c(g.outputs['Position'],wn.inputs[0]); cx=k.a('ShaderNodeTexNoise'); cx.inputs['Scale'].default_value=.8; cx.inputs['Detail'].default_value=4; k.c(g.outputs['Position'],cx.inputs[0]); k.c(cx.outputs[1],wn.inputs[1]); k.c(wn.outputs[0],fv.inputs[0])
    lace=k.rng(fv.outputs[0],.16,.0); s=k.math('ADD',k.math('MULTIPLY',at.outputs['Fac'],1.25),k.math('SUBTRACT',k.math('ADD',k.math('MULTIPLY',fm,1.5),k.math('MULTIPLY',lace,.22)),1.55)); fo=k.rng(s,.05,.75)
    k.c(k.mix(fo,(.004,.010,.014,1),k.mix(k.rng(fm,.35,.7),(.16,.20,.23,1),(.60,.66,.70,1))),b.inputs['Base Color']); rf=k.rng(dist,30,900,.07,.24); mr=k.a('ShaderNodeMix',data_type='FLOAT'); k.c(fo,mr.inputs[0]); k.c(rf,mr.inputs[2]); mr.inputs[3].default_value=.85; k.c(mr.outputs[0],b.inputs['Roughness']); k.c(b2.outputs[0],b.inputs['Normal'])
    m=bpy.data.meshes.new('sea'); o=bpy.data.objects.new('SEA',m); m.materials.append(k.m); link(o,c); return o
NW=96; _w=np.random.default_rng(11); LAM=np.geomspace(1.6,95,NW); KW=2*np.pi/LAM; OM=np.sqrt(9.81*KW); TH=2.75+_w.normal(0,1,NW)*np.clip(.95-.0075*LAM,.28,.95); PH=_w.uniform(0,6.28,NW)
def spec(Hs,lp):
    """wind sea: equilibrium tail (amplitude ~ wavelength per band), peak at lp, cut above it"""
    a=LAM**1.02*np.exp(-(LAM/(1.35*lp))**3.2); return a*(Hs/4)/np.sqrt((a**2).sum()/2)
def sea_mesh(o,cam,t,Hs=.75,lp=38.,chop=.95,fov=1.2,rings=560,seg=520,foamk=1.):
    """camera-centred polar grid; waves shorter than the local grid are faded out (the shader's ripples take over)"""
    cx,cy,cz=cam.location; f=(cam.matrix_world.to_3x3()@Vector((0,0,-1))); az=math.atan2(f.y,f.x); hgt=max(1.,cz-SEA); down=-f.z
    r0=max(.6,hgt*.25) if down<.55 else 1.; wide=math.pi if down>.75 else min(math.pi,fov*.5*1.5+.25)
    r=np.r_[np.geomspace(r0,9000,rings)]; a=np.linspace(-wide,wide,seg)+az; A_,Rr=np.meshgrid(a,r); X=cx+Rr*np.cos(A_); Y=cy+Rr*np.sin(A_); dr=np.gradient(r)[:,None]; dl=np.maximum(dr,r[:,None]*(2*wide/seg)); amp=spec(Hs,lp)
    dist=None; D=np.full(X.shape,400.); near=(X>-430)&(X<260)&(np.abs(Y)<260); D[near]=dist_out_fast(X[near],Y[near]); shore=np.clip(D/26,0,1); shore=.35+.65*shore
    Z=np.zeros(X.shape,np.float32); DX=np.zeros_like(Z); DY=np.zeros_like(Z); J=np.zeros_like(Z); X3=X.astype(np.float32); Y3=Y.astype(np.float32); dl=dl.astype(np.float32)
    for i in range(NW):
        fade=np.clip((LAM[i]/dl-2.5)/3.5,0,1)
        n=int((fade[:,0]>0).sum()); 
        if n==0: continue
        c_,s_=math.cos(TH[i]),math.sin(TH[i]); p=np.float32(KW[i])*(X3[:n]*np.float32(c_)+Y3[:n]*np.float32(s_))-np.float32(OM[i]*t-PH[i]); q=np.float32(amp[i])*fade[:n]; S=np.sin(p)*q; C=np.cos(p)*q; Z[:n]+=C; DX[:n]-=np.float32(chop*c_)*S; DY[:n]-=np.float32(chop*s_)*S; J[:n]+=np.float32(KW[i]*chop)*C
    Z*=shore; sw=.5+.5*np.sin(2*np.pi*t/7.4-D*.16+1.7*np.sin(X*.05+Y*.07)); foam=np.clip(1-(D-3.5)/(4.5+7.5*sw),0,1)**1.3*(.72+.45*sw)
    foam=np.where(D<-2,0,foam)*foamk; foam=np.maximum(foam,np.clip((J-.40)/.30,0,1)*1.15); Z=Z+np.where(D<16,.35*(1-np.clip(D/16,0,1))*(sw-.4),0)
    P=np.stack([X+DX,Y+DY,Z+SEA],-1).reshape(-1,3).astype(np.float32); m=o.data
    if len(m.vertices)!=len(P):
        m.clear_geometry(); i=np.arange(rings*seg).reshape(rings,seg); F=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); m.vertices.add(len(P)); m.loops.add(F.size); m.polygons.add(len(F)); m.loops.foreach_set('vertex_index',F.ravel().astype(np.int32)); m.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32)); m.attributes.new('foam','FLOAT','POINT'); m.update(calc_edges=True); m.shade_smooth()
    m.vertices.foreach_set('co',P.ravel()); m.attributes['foam'].data.foreach_set('value',foam.astype(np.float32).ravel()); m.update()
    k=m.materials[0].node_tree.nodes['TIME']; k.outputs[0].default_value=t
_G=None
def dist_out_fast(x,y):
    global _G
    if _G is None:
        gx=np.arange(-440,270,2.); gy=np.arange(-270,270,2.); _G=(gx,gy,dist_out(*np.meshgrid(gx,gy,indexing='ij')))
    gx,gy,G=_G; i=np.clip((x-gx[0])/2,0,len(gx)-1.001); j=np.clip((y-gy[0])/2,0,len(gy)-1.001); a=i.astype(int); b=j.astype(int); u=i-a; v=j-b; return G[a,b]*(1-u)*(1-v)+G[a+1,b]*u*(1-v)+G[a,b+1]*(1-u)*v+G[a+1,b+1]*u*v
def world(name='calm',k=1.,rot=0.):
    """camera sees the sharp 8k upper hemisphere plus a drawn moon; everything else is lit by a small HDR"""
    s=bpy.context.scene; w=bpy.data.worlds.get('W') or bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); L=nt.links; n=nt.nodes.new
    def M(op,a,b=None,c=None,cl=False):
        x=n('ShaderNodeMath'); x.operation=op; x.use_clamp=cl
        for i,v in enumerate((a,b,c)):
            if v is None: continue
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: L.new(v,x.inputs[i])
        return x.outputs[0]
    tc=n('ShaderNodeTexCoord'); mp=n('ShaderNodeMapping'); mp.name='ROT'; mp.inputs[2].default_value=(0,0,rot); L.new(tc.outputs['Generated'],mp.inputs[0]); sp=n('ShaderNodeSeparateXYZ'); L.new(mp.outputs[0],sp.inputs[0]); x,y,z=sp.outputs
    u=M('ADD',M('MULTIPLY',M('ARCTAN2',y,x),-1/(2*math.pi)),.5); el=M('ARCSINE',z); v=M('MAXIMUM',M('DIVIDE',el,math.pi/2),.0012); cb=n('ShaderNodeCombineXYZ'); L.new(u,cb.inputs[0]); L.new(v,cb.inputs[1])
    im=n('ShaderNodeTexImage'); im.image=img(f'{ROOT}/sky/{name}.png'); im.interpolation='Cubic'; im.extension='EXTEND'; L.new(cb.outputs[0],im.inputs[0])
    dt=n('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; dt.inputs[1].default_value=(math.cos(EL),0,math.sin(EL)); L.new(mp.outputs[0],dt.inputs[0]); ang=M('DEGREES',M('ARCCOSINE',M('MINIMUM',dt.outputs[1],1.)))
    nz=n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=230; nz.inputs['Detail'].default_value=3; L.new(mp.outputs[0],nz.inputs[0]); disc=M('MULTIPLY',M('SUBTRACT',1.,M('MULTIPLY',M('SUBTRACT',ang,.36),9.,None,True)),M('ADD',M('MULTIPLY',nz.outputs[0],3.),.8)); on=0. if name=='squall' else 1.
    gl=M('ADD',M('MULTIPLY',M('EXPONENT',M('MULTIPLY',ang,-1/1.1)),.55*on),M('MULTIPLY',disc,on))
    ad=n('ShaderNodeMix'); ad.data_type='RGBA'; ad.blend_type='ADD'; ad.inputs[0].default_value=1.; L.new(im.outputs[0],ad.inputs[6]); cc=n('ShaderNodeCombineColor'); [L.new(M('MULTIPLY',gl,q),cc.inputs[i]) for i,q in enumerate((.92,.97,1.))]; L.new(cc.outputs[0],ad.inputs[7])
    e=n('ShaderNodeTexEnvironment'); e.image=img(f'{ROOT}/sky/{name}_s.hdr'); L.new(mp.outputs[0],e.inputs[0])
    b1=n('ShaderNodeBackground'); b1.name='BG'; b1.inputs[1].default_value=k; b2=n('ShaderNodeBackground'); b2.name='BG2'; b2.inputs[1].default_value=k; L.new(ad.outputs[2],b1.inputs[0]); L.new(e.outputs[0],b2.inputs[0])
    lp=n('ShaderNodeLightPath'); mx=n('ShaderNodeMixShader'); L.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); L.new(b2.outputs[0],mx.inputs[1]); L.new(b1.outputs[0],mx.inputs[2]); o=n('ShaderNodeOutputWorld'); L.new(mx.outputs[0],o.inputs[0])
def moon(energy=1.5):
    l=bpy.data.lights.new('MOON','SUN'); l.energy=energy; l.angle=math.radians(1.0); l.specular_factor=.40; l.color=(.74,.86,1.); o=bpy.data.objects.new('MOON',l); d=Vector((math.cos(EL+.10),0,math.sin(EL+.10))); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o
def set_light(on,t=0,beam=None,energy=None,glow=.30):
    """on 0..1"""
    bpy.data.materials['M_lens'].node_tree.nodes['GLOW'].outputs[0].default_value=glow*on; bpy.data.materials['M_flame'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=90*on; bpy.data.lights['LAMP'].energy=120*on
    bpy.data.materials['M_beam'].node_tree.nodes['BEAM'].outputs[0].default_value=(.62 if beam is None else beam)*on; bpy.data.materials['M_beam'].node_tree.nodes['MIST'].inputs['W'].default_value=t*.05
    for l in bpy.data.lights:
        if l.name.startswith('SPOT'): l.energy=on*(26000 if energy is None else energy)
def spin(a): bpy.data.objects['BEAM_ROT'].rotation_euler[2]=a; bpy.data.objects['LENS_ROT'].rotation_euler[2]=a
def camera(p,l,lens=35,roll=0.):
    s=bpy.context.scene; o=bpy.data.objects.get('CAM')
    if not o: d=bpy.data.cameras.new('CAM'); o=bpy.data.objects.new('CAM',d); s.collection.objects.link(o); d.sensor_fit='VERTICAL'; d.sensor_height=36; d.clip_start=.05; d.clip_end=20000
    s.camera=o; o.location=p; q=(Vector(l)-Vector(p)).to_track_quat('-Z','Y'); o.rotation_euler=(q.to_matrix().to_4x4()@Matrix.Rotation(roll,4,'Z')).to_euler(); o.data.lens=lens; bpy.context.view_layer.update(); return o
def build():
    reset(); s=bpy.context.scene; s.render.resolution_x=1080; s.render.resolution_y=1920; s.render.fps=24
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=1.35
    land=coll('LAND'); tw=coll('TOWER'); hs=coll('HOUSE'); sea=coll('SEA_C')
    build_land(land); scatter(land); build_tower(tw); build_house(hs); build_sea(sea); world(); moon()
if __name__=='__main__':
    build(); bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/ext.blend'); print('POLYS',sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'))
