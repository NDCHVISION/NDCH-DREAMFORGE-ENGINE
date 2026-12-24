"""shared helpers for the made-object ads (canvas, ribbons, stitches, zipper mouths)"""
import bpy, numpy as np, math, os, cv2
from mathutils import Vector, Matrix, Euler
import char, dock
from sdf import *
from char import clay_mat, simple, part, obj, empty
from dock import text, lathe, bx, paint
def K(t,*k):
    if t<=k[0][0]: return np.array(k[0][1],float)
    for (a,u),(b,v) in zip(k,k[1:]):
        if t<=b: x=(t-a)/max(b-a,1e-6); x=x*x*(3-2*x); return np.array(u,float)*(1-x)+np.array(v,float)*x
    return np.array(k[-1][1],float)
def blink(t,*ts): return max([0]+[1-abs(t-b)/.13 for b in ts if abs(t-b)<.13])
def wob(i,s,a): return np.random.default_rng(i*97+s).normal(0,a)
def tex_weave(path,N=1024,n=40):
    yy,xx=np.mgrid[0:N,0:N]/N*n; rg=np.random.default_rng(3); wj=rg.uniform(.75,1.15,(n,2))
    a=np.abs(np.sin(np.pi*xx)); b=np.abs(np.sin(np.pi*yy)); ix=np.floor(xx).astype(int)%n; iy=np.floor(yy).astype(int)%n; ov=((ix+iy)%2==0)
    warp=a**.6*(.55+.45*np.cos((yy%1-.5)*np.pi)*np.where(ov,1,-.6))*wj[ix,0]; weft=b**.6*(.55+.45*np.cos((xx%1-.5)*np.pi)*np.where(ov,-.6,1))*wj[iy,1]
    h=np.maximum(warp,weft); h=(h-h.min())/(h.max()-h.min()); cv2.imwrite(path,(h*65535).astype(np.uint16))
def img(path,nm):
    i=bpy.data.images.get(nm) or bpy.data.images.load(os.path.abspath(path)); i.name=nm; i.colorspace_settings.name='Non-Color'; return i
def canvas_mat(name,rgb,rough=.62,scale=3.4,var=.16,bump=1.0,wax=.5):
    """waxed canvas: woven bump, slow mottling, pale crease marks where the wax has cracked"""
    m=clay_mat(name,rgb,rough,0,.35,var,2.2,.35); nt=m.node_tree;N=nt.nodes;L=nt.links;b=N['Principled BSDF']; off=N['BOIL']
    mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; L.new(off.outputs[0],mp.inputs['Vector']); im=N.new('ShaderNodeTexImage'); im.image=img('tex/weave.png','weave'); im.projection='BOX'; im.projection_blend=.15; L.new(mp.outputs[0],im.inputs[0])
    nsrc=b.inputs['Normal'].links[0].from_socket; bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55*bump; bp.inputs['Distance'].default_value=.006; L.new(im.outputs[0],bp.inputs['Height']); L.new(nsrc,bp.inputs['Normal']); L.new(bp.outputs[0],b.inputs['Normal'])
    src=b.inputs['Base Color'].links[0].from_socket; r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.55,.55,.55,1); r.color_ramp.elements[1].color=(1.18,1.18,1.18,1); L.new(im.outputs[0],r.inputs[0]); mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.8; L.new(src,mx.inputs[6]); L.new(r.outputs[0],mx.inputs[7])
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.3; n.inputs['Detail'].default_value=8; n.inputs['Distortion'].default_value=1.6; L.new(off.outputs[0],n.inputs['Vector']); r2=N.new('ShaderNodeValToRGB'); e=r2.color_ramp.elements; e[0].position=.485; e[0].color=(0,0,0,1); e[1].position=.515; e[1].color=(0,0,0,1); x=e.new(.50); x.color=(wax,)*3+(1,); L.new(n.outputs[0],r2.inputs[0])
    m2=N.new('ShaderNodeMix'); m2.data_type='RGBA'; L.new(r2.outputs[0],m2.inputs[0]); L.new(mx.outputs[2],m2.inputs[6]); m2.inputs[7].default_value=(*np.clip(V(rgb)*2.3+.02,0,1),1); L.new(m2.outputs[2],b.inputs['Base Color']); return m
def wood_mat(name,rgb,sc=1.0):
    m=clay_mat(name,rgb,.5,0,.5,.12,1.2,.4); nt=m.node_tree;N=nt.nodes;L=nt.links;b=N['Principled BSDF']; src=b.inputs['Base Color'].links[0].from_socket
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.9*sc,9*sc,9*sc); L.new(tc.outputs['Object'],mp.inputs['Vector']); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.2; n.inputs['Detail'].default_value=7; n.inputs['Distortion'].default_value=.8; L.new(mp.outputs[0],n.inputs['Vector']); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.30; r.color_ramp.elements[0].color=(.34,.30,.27,1); r.color_ramp.elements[1].position=.66; r.color_ramp.elements[1].color=(1.1,1.1,1.1,1); L.new(n.outputs[0],r.inputs[0])
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.85; L.new(src,mx.inputs[6]); L.new(r.outputs[0],mx.inputs[7]); L.new(mx.outputs[2],b.inputs['Base Color']); return m
def remesh(o,v,f):
    me=o.data; mats=[m for m in me.materials]; me.clear_geometry(); me.from_pydata(np.asarray(v,float).tolist(),[],f if isinstance(f,list) else f.tolist()); me.update(); me.shade_smooth()
def sheet(A,B,th,m=6,bulge=0):
    """thick cloth between curves A and B (n,3); th offsets along -Y"""
    n=len(A); u=np.linspace(0,1,m); P=A[:,None]*(1-u)[None,:,None]+B[:,None]*u[None,:,None]; P[...,1]-=bulge*np.sin(np.pi*u)[None,:]
    Q=P.copy(); Q[...,1]-=th; v=np.concatenate([P.reshape(-1,3),Q.reshape(-1,3)]); f=[]; o=n*m; ix=lambda i,j:i*m+j
    for i in range(n-1):
        for j in range(m-1): f.append((ix(i,j),ix(i+1,j),ix(i+1,j+1),ix(i,j+1))); f.append(tuple(o+k for k in (ix(i,j),ix(i,j+1),ix(i+1,j+1),ix(i+1,j))))
        for j,s in((0,1),(m-1,-1)): q=(ix(i,j),ix(i+1,j),o+ix(i+1,j),o+ix(i,j)); f.append(q if s<0 else q[::-1])
    for i,s in((0,1),(n-1,-1)):
        for j in range(m-1): q=(ix(i,j),ix(i,j+1),o+ix(i,j+1),o+ix(i,j)); f.append(q if s>0 else q[::-1])
    return v,f
def bez(p,n=40):
    p=[np.array(x,float) for x in p]; t=np.linspace(0,1,n)[:,None]
    if len(p)==4: return (1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t*t*p[2]+t**3*p[3]
    return (1-t)**2*p[0]+2*(1-t)*t*p[1]+t*t*p[2]
def ribbon(C,W,w,th):
    """flat webbing along C with width direction W (n,3 or 3)"""
    n=len(C); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; W=np.broadcast_to(np.asarray(W,float),C.shape); W=W-T*(W*T).sum(1)[:,None]; W=W/np.linalg.norm(W,axis=1)[:,None]; N=np.cross(T,W); v=[];f=[]
    prof=[(-1,-.6),(-.94,-1),(0,-1.12),(.94,-1),(1,-.6),(1,.6),(.94,1),(0,1.12),(-.94,1),(-1,.6)]; m=len(prof)
    for i in range(n):
        for a,b in prof: v.append(C[i]+W[i]*a*w/2+N[i]*b*th/2)
    for i in range(n-1):
        for j in range(m): f.append((i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j))
    f.append(tuple(range(m))[::-1]); f.append(tuple((n-1)*m+j for j in range(m))); return np.array(v),f
def tube(C,r,m=12,closed=False):
    n=len(C); r=np.broadcast_to(r,(n,)); T=np.gradient(C,axis=0) if not closed else np.roll(C,-1,0)-np.roll(C,1,0); T/=np.maximum(np.linalg.norm(T,axis=1),1e-9)[:,None]; up=np.array([0,1.,0]); v=[];f=[]
    for i in range(n):
        a=np.cross(T[i],up); 
        if np.linalg.norm(a)<1e-3: a=np.cross(T[i],[1.,0,0])
        a/=np.linalg.norm(a); b=np.cross(T[i],a)
        for j in range(m): q=2*math.pi*j/m; v.append(C[i]+r[i]*(a*math.cos(q)+b*math.sin(q)))
    for i in range(n if closed else n-1):
        k=(i+1)%n
        for j in range(m): f.append((i*m+j,i*m+(j+1)%m,k*m+(j+1)%m,k*m+j))
    if not closed: f.append(tuple(range(m))[::-1]); f.append(tuple((n-1)*m+j for j in range(m)))
    return np.array(v),f
_ell=None
def blob_unit(a=8,b=5):
    v=[];f=[]
    for i in range(b+1):
        th=math.pi*i/b
        for j in range(a): p=2*math.pi*j/a; v.append((math.cos(th),math.sin(th)*math.cos(p),math.sin(th)*math.sin(p)))
    for i in range(b):
        for j in range(a): f.append((i*a+j,i*a+(j+1)%a,(i+1)*a+(j+1)%a,(i+1)*a+j))
    return np.array(v),f
def stitches(name,C,mat,parent=None,L=.026,gap=.016,w=.0055,lift=.004):
    """thread dashes along a polyline"""
    C=np.asarray(C,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; U,F=blob_unit(); vv=[];ff=[];n=0; x=0; rg=np.random.default_rng(len(C))
    at=lambda q:np.array([np.interp(q,s,C[:,k]) for k in range(3)])
    while x+L<s[-1]:
        a,b=at(x),at(x+L); d=b-a; d/=np.linalg.norm(d); y=np.array([0,-1.,0]); y=y-d*(y@d); y/=max(np.linalg.norm(y),1e-6); z=np.cross(d,y); c=(a+b)/2+y*lift; h=L/2*rg.uniform(.9,1.08)
        vv.append(c+U[:,:1]*h*d+U[:,1:2]*w*y+U[:,2:]*w*z); ff+=[tuple(i+n for i in q) for q in F]; n+=len(U); x+=L+gap
    return obj(name,np.concatenate(vv),ff,mat,parent)
def front_y(fn,xs,zs,y0=-1.2,y1=.2,n=240):
    """first hit of the SDF seen from -Y"""
    X,Z=np.meshgrid(xs,zs,indexing='ij'); Y=np.linspace(y0,y1,n); P=np.stack([np.broadcast_to(X[...,None],X.shape+(n,)),np.broadcast_to(Y,X.shape+(n,)),np.broadcast_to(Z[...,None],X.shape+(n,))],-1); D=fn(P); k=np.argmax(D<0,-1); k=np.where((D<0).any(-1),k,n-1); d1=np.take_along_axis(D,k[...,None],-1)[...,0]; d0=np.take_along_axis(D,np.maximum(k-1,0)[...,None],-1)[...,0]; return Y[k]-(Y[1]-Y[0])*np.clip(-d1/np.maximum(d0-d1,1e-6),0,1)
class Surf:
    def __init__(s,fn,lo,hi,step=.012):
        from scipy.interpolate import RegularGridInterpolator as R; s.x=np.arange(lo[0],hi[0],step); s.z=np.arange(lo[1],hi[1],step); s.Y=front_y(fn,s.x,s.z); s.i=R((s.x,s.z),s.Y,bounds_error=False,fill_value=None)
    def on(s,x,z,lift=0): x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float)); y=np.asarray(s.i(np.stack([x,z],-1))).reshape(x.shape); return np.stack([x,y-lift,z],-1)
def area(n,loc,tgt,e,sz,c,col):
    l=bpy.data.lights.new(n,'AREA'); l.energy=e; l.size=sz; l.color=c; o=bpy.data.objects.new(n,l); col.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
class Base:
    FPS=12
    def __init__(s):
        os.makedirs('tex',exist_ok=True); os.makedirs('cache',exist_ok=True)
        if not os.path.exists('tex/fp.png'): char.tex_fingerprint('tex/fp.png')
        if not os.path.exists('tex/weave.png'): tex_weave('tex/weave.png')
        bpy.ops.wm.read_factory_settings(use_empty=True); s.sc=bpy.context.scene; c=s.col=bpy.data.collections.new('AD'); s.sc.collection.children.link(c); char.COL=c; s.build()
        s.cam=bpy.data.cameras.new('cam'); s.co=bpy.data.objects.new('cam',s.cam); s.sc.collection.objects.link(s.co); s.sc.camera=s.co; s.cam.dof.use_dof=True; s.cam.dof.aperture_blades=7; s.cam.clip_start=.02
        s.boil=[m.node_tree.nodes['BOIL'] for m in bpy.data.materials if m.use_nodes and 'BOIL' in m.node_tree.nodes and m.name.startswith(('clay_','cloth_'))]
    def doboil(s,i,a=.005):
        for k,m in enumerate(s.boil): m.inputs['Location'].default_value=tuple(np.random.default_rng((i//2)*31+k).normal(0,a,3))
    def camera(s,l,tg,lens,foc,fs):
        s.co.location=l; s.co.rotation_euler=(Vector(tg)-Vector(l)).to_track_quat('-Z','Y').to_euler(); s.cam.lens=lens; s.cam.dof.focus_distance=(Vector(foc)-Vector(l)).length; s.cam.dof.aperture_fstop=fs
    def setup(s,W,spp):
        sc=s.sc; sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=spp; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; cy.use_denoising=True; cy.max_bounces=6; cy.diffuse_bounces=2; cy.glossy_bounces=2; cy.transmission_bounces=5; cy.caustics_reflective=False; cy.transparent_max_bounces=24; cy.caustics_refractive=False; cy.sample_clamp_indirect=4
        sc.render.use_persistent_data=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.resolution_x=W; sc.render.resolution_y=W*16//9; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_depth='8'
    def main(s,argv):
        import time
        out,W,spp=argv[1],int(argv[2]),int(argv[3]); L=[int(x) for x in argv[4].split(',') if x] if ',' in argv[4] or len(argv)==5 else range(int(argv[4]),min(int(argv[5]),s.N),int(argv[6]) if len(argv)>6 else 1)
        os.makedirs(out,exist_ok=True); s.setup(W,spp)
        for i in L: s.sc.cycles.seed=i; s.set(i); s.sc.render.filepath=os.path.join(os.path.abspath(out),'f%04d.png'%i); t=time.time(); bpy.ops.render.render(write_still=True); print('FRAME',i,round(time.time()-t,1),flush=True)
class Lips:
    def __init__(s,f,VO): import json; s.L=json.load(open(f)); s.VO=VO
    def __call__(s,t):
        for n,a in s.VO.items():
            L=s.L[n]; i=(t-a)*12+.5
            if 0<=i<len(L['env']): return min(1,max(0,(L['env'][int(i)]-.10)*1.2)),(L['hi'][int(i)]-.42)*2.2
        return 0,0
