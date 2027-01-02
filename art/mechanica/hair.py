"""Hair built from looking at real heads (Jan 2027): a scalp that is already dark under the hair, a hairline that thins into baby hairs,
cornrows that start thin and fatten as hair is fed in, clean parts between them, and a boy's cut that is velvet on top and fades into skin at the sides."""
import numpy as np,bpy
from math import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from figure import BI,FACES
import dress as D
class Head:
    def __init__(s,b,line,temple=.0125):
        s.b=b; s.u=b.H/1.7; v=b.v0; hd=D.wsum(['head'])>.5; s.top=v[hd][:,2].max(); s.hc=b.h[BI['head']]; s.c=np.array([0,s.hc[1],s.top-.105*s.u]); T=np.vstack([FACES[:,[0,1,2]],FACES[:,[0,2,3]]]) if FACES.shape[1]==4 else FACES
        OFF[0]=s.hc; s.T=T[hd[T].all(1)]; s.v=v; s.n=D.norms(b); s.tp=temple; s.t=BVHTree.FromPolygons([tuple(p) for p in v],[tuple(int(i) for i in f) for f in s.T])
        # hairline from the face, not a guess: a set share of the way from the eyes to the crown; the nape just under the ears
        ez=(b.h[BI['eye.L']][2]+b.h[BI['eye.R']][2])/2; z=ez+(line if line else .60)*(s.top-ez); p=s.t.ray_cast(Vector((0,-1.,z)),Vector((0,1.,0)))[0]; d=(np.array(p)-s.c)/s.u; s.k=d[2]*.80+d[1]*.62; s.zn=(ez-.052*s.u-s.c[2])/s.u; s.ez=ez
    def s_(s,P):
        """how far inside the hairline, in metres of a 1.7 m person"""
        d=(np.asarray(P)-s.c)/s.u; a=np.abs(d[...,0]); return np.minimum(d[...,2]*.80+d[...,1]*.62-s.k-.35*s.tp*np.clip(a/.040,0,1)**2*(d[...,1]<-.03)-s.tp*np.exp(-((a-.046)/.017)**2)*np.clip((-.030-d[...,1])/.03,0,1)+.0022*np.sin(a*210+1.)*(d[...,1]<-.03),(d[...,2]-s.zn)*.9)
    def ear(s,P): d=(np.asarray(P)-s.c)/s.u; return (abs(d[...,0])>.058)&(abs(d[...,1]-.014)<.034)&(d[...,2]<.004)
    def hit(s,q):
        q=np.asarray(q)/np.linalg.norm(q); p,n,_,_=s.t.ray_cast(Vector(s.c),Vector(q)); 
        if p is None: return s.c+q*.09*s.u,q
        n=np.array(n); n=n if n@q>0 else -n; return np.array(p),n
    def sample(s,N,rg):
        A=s.v[s.T]; ar=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1); k=rg.choice(len(s.T),N,p=ar/ar.sum()); w=rg.dirichlet((1,1,1),N); P=(A[k]*w[...,None]).sum(1); Q=(s.n[s.T[k]]*w[...,None]).sum(1); return P,Q/np.linalg.norm(Q,axis=1)[:,None]
OFF=[np.zeros(3)]   # the head bone at rest: hair is kept relative to it and rides on the head
def strands(name,X,rad,mat):
    X=X-OFF[0]
    M,K_=X.shape[:2]; cu=bpy.data.hair_curves.new(name); cu.add_curves([K_]*M); cu.points.foreach_set('position',X.astype('f4').ravel()); r=np.asarray(rad); r=np.broadcast_to(r if r.ndim==2 else r[None],(M,K_)); cu.points.foreach_set('radius',r.astype('f4').ravel()); o=bpy.data.objects.new(name,cu); cu.materials.append(mat); bpy.context.scene.collection.objects.link(o); return o
def hairmat(K,name,col=(.0045,.0034,.0030),ro=.40,sheen=.0):
    """near black, with the long soft highlight that lies along a braid"""
    return K.mat(name,col=col,ro=ro,spec=.32,sh=sheen)
def scalp(b,line,lo=-.004,hi=.006,amt=1.,parts=None,temple=.0125):
    """per vertex: how dark the scalp is under the hair. The edge is a gradient, never a line"""
    H=Head(b,line,temple); q=np.clip((H.s_(b.v0)-lo)/(hi-lo),0,1); q=q*q*(3-2*q)*amt; hd=D.wsum(['head'])>.5; q[~hd]=0; q[H.ear(b.v0)]=0; return q
def grow(H,N,L,rg,keep,dirn,coil=0.,turns=0.,K_=8,lay=0.,jit=.25):
    P,Q=H.sample(N*4,rg); s=H.s_(P); on=(rg.uniform(size=len(P))<keep(P,s))&~H.ear(P); P,Q,s=P[on][:N],Q[on][:N],s[on][:N]; M=len(P); L_=(L(P,s) if callable(L) else np.full(M,L))*H.u*rg.uniform(.75,1.15,M)
    d=dirn(P,Q)*lay+Q*(1-lay)+rg.normal(size=(M,3))*jit; d/=np.linalg.norm(d,axis=1)[:,None]; t=np.linspace(0,1,K_); X=P[:,None]-Q[:,None]*.0006*H.u+d[:,None]*(L_[:,None]*t)[...,None]
    if coil: a=np.cross(d,rg.normal(size=(M,3))); a/=np.linalg.norm(a,axis=1)[:,None]; bb=np.cross(d,a); ph=rg.uniform(0,2*pi,M)[:,None]+t[None]*2*pi*turns*rg.uniform(.8,1.2,M)[:,None]; ra=coil*H.u*np.clip(t*4,0,1)[None]; X+=a[:,None]*(ra*np.cos(ph))[...,None]+bb[:,None]*(ra*np.sin(ph))[...,None]
    return X
def velvet(act,mat,line=.60,N=90000,seed=5,top=.0066,side=.0011):
    """a boy's cut: dense and even on top, shorter and shorter down the sides until it is only shadow"""
    H=Head(act.b,line); rg=np.random.default_rng(seed); back=lambda P,Q:np.tile([0.,.3,.6],(len(P),1))
    hgt=lambda P:np.clip(((P-H.c)[:,2]/H.u-.018)/.050,0,1); keep=lambda P,s:np.clip((s+.0015+rg.normal(size=len(P))*.0026)/.0115,0,1)**.8*(.34+.66*np.clip(hgt(P)*1.6,0,1))
    from scipy.spatial import cKDTree; ce=H.sample(5200,rg)[0]; ct=cKDTree(ce); cl=rg.uniform(.72,1.22,len(ce)); base=back
    def back(P,Q): c=ce[ct.query(P)[1]]-P; return c/(np.linalg.norm(c,axis=1)[:,None]+1e-6)*np.clip(np.linalg.norm(c,axis=1)/(.0016*H.u),0,1)[:,None]*1.2+Q*.6
    X=grow(H,N,lambda P,s:cl[ct.query(P)[1]]*(side+(top-side)*hgt(P)**1.1*np.clip(.45+s/.03,0,1)),rg,keep,back,coil=.0009,turns=2.4,K_=10,lay=.42,jit=.10); o=strands('velvet',X,np.linspace(1.,.55,10)*.000105*H.u,mat); act.heads=getattr(act,'heads',[])+[o]; return o
def braid(C,N_,w,hgt,per,n=34,rg=None,core=.72):
    """a three strand braid along C (k,3) with normals N_, half width w (k,). Returns hair curves and three core paths"""
    k=len(C); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N_=N_-(N_*T).sum(1)[:,None]*T; N_/=np.linalg.norm(N_,axis=1)[:,None]; S=np.cross(T,N_); ds=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; ph=2*pi*ds/per; X=[]; cores=[]
    for j in range(3):
        a=ph+2*pi*j/3; c=C+S*(w*.56*np.sin(a))[:,None]+N_*(w*hgt*(.55+.34*np.cos(2*a)))[:,None]; rb=w*.50; cores.append((c,rb*core)); q=rg.uniform(0,2*pi,n); r=np.sqrt(rg.uniform(.45,1.,n)); tw=rg.uniform(-.5,.5,n)
        Tc=np.gradient(c,axis=0); Tc/=np.linalg.norm(Tc,axis=1)[:,None]; A=np.cross(Tc,N_); A/=np.linalg.norm(A,axis=1)[:,None]; B=np.cross(Tc,A)
        for i in range(n): u=q[i]+tw[i]*ph*.35; X.append(c+(A*np.cos(u)[:,None]+B*np.sin(u)[:,None])*(rb*r[i]*(1+.05*np.sin(ph*1.7+i)))[:,None])
    return np.array(X),cores
def cornrows(K,act,mat,line=.60,rows=29,span=120,seed=2,w0=.0054,bun=(0,.50,.86),bunr=.030,grey=None,temple=.0045):
    """rows fed back from the hairline into a bun at the crown"""
    H=Head(act.b,line,temple); u=H.u; rg=np.random.default_rng(seed); B=np.array(bun); B/=np.linalg.norm(B); out=[]; CO=[]; paths=[]; refs=[]; W_=[]; ks=170
    for i in range(rows):
        f=radians(-span+2*span*i/(rows-1)+(rg.uniform(-.45,.45) if 0<i<rows-1 else 0)); best=None; edge=None; st=rg.uniform(.0045,.0080); wv=rg.uniform(.86,1.04); W_.append(wv)
        for e in np.linspace(radians(85),radians(-40),160):
            q=np.array([sin(f)*cos(e),-cos(f)*cos(e),sin(e)]); p,n=H.hit(q)
            s0=H.s_(p)
            if s0>=st and edge is None: best=q
            elif s0<st and edge is None: edge=q
            if s0<-.003: break
            edge=q if s0<st else edge
        if best is None: continue
        om=acos(np.clip(best@B,-1,1)); tt=np.linspace(0,1-.021*u/(.095*u)/om,ks); sl=(np.sin((1-tt)*om)[:,None]*best+np.sin(tt*om)[:,None]*B)/sin(om); side=np.cross(best,B); side/=np.linalg.norm(side); sl=sl+side[None]*(.10*np.sin(pi*tt)*np.sign(f)*min(1,abs(f)))[:,None]; PN=[H.hit(q) for q in sl]; C=np.array([p for p,_ in PN]); N_=np.array([n for _,n in PN])
        for _ in range(6): C[1:-1]=(C[:-2]+2*C[1:-1]+C[2:])/4; N_[1:-1]=(N_[:-2]+2*N_[1:-1]+N_[2:])/4
        paths.append(C); ec=np.array([H.hit(edge*(1-x)+best*x)[0] for x in np.linspace(0,1,14)[:-1]]) if edge is not None else C[:1]; refs.append(np.vstack([ec,C]))
    for i,C in enumerate(paths):
        gap=np.full(ks,1e9)
        for j in(i-1,i+1):
            if 0<=j<len(paths): gap=np.minimum(gap,np.linalg.norm(C[:,None]-paths[j][None],axis=2).min(1))
        tt=np.linspace(0,1,ks); w=np.minimum(w0*u,gap*.47)*W_[i]*(.18+.82*np.clip((tt-.01)/.18,0,1)**.85)*(1+.05*np.sin(tt*23+i*1.7)); N_=np.array([H.hit(p-H.c)[1] for p in C]); X,c=braid(C-N_*(.0016*u*np.exp(-tt/.05)+.0002*u)[:,None],N_,w,.62,.0125*u,rg=rg); out.append(X); CO+=c
    # the bun: one rope of braid wound on itself
    p0,n0=H.hit(B); n0=B; e1=np.cross(n0,[1.,0,0]); e1/=np.linalg.norm(e1); e2=np.cross(n0,e1); a=np.linspace(0,2*pi*3.3,520); R=bunr*u*np.interp(a/(2*pi),[0,1.2,2.2,3.3],[1.,.98,.66,.18]); z=.010*u+u*np.interp(a/(2*pi),[0,1.2,2.2,3.3],[0.,.013,.029,.036]); C=p0+e1[None]*(R*np.cos(a))[:,None]+e2[None]*(R*np.sin(a))[:,None]+n0[None]*z[:,None]; N_=(e1[None]*np.cos(a)[:,None]+e2[None]*np.sin(a)[:,None])*.75+n0[None]*.66; X2,c=braid(C,N_,np.full(520,.0125*u),.9,.030*u,n=120,rg=rg); CO+=c
    rad=np.linspace(1,1,ks)*.000085*u; obs=[strands('rows',np.concatenate(out),rad,mat),strands('bun',X2,np.full(520,.000095*u),mat)]
    core=K.mat('hcore',col=(.0045,.0032,.0028),ro=.55)
    for c,r in CO:
        cu=bpy.data.curves.new('core','CURVE'); cu.dimensions='3D'; cu.bevel_depth=1.; cu.bevel_resolution=3; sp=cu.splines.new('POLY'); sp.points.add(len(c)-1); sp.points.foreach_set('co',np.c_[c-OFF[0],np.ones(len(c))].astype('f4').ravel()); sp.points.foreach_set('radius',np.asarray(r,'f4')*np.ones(len(c),'f4')); o=bpy.data.objects.new('core',cu); cu.materials.append(core); bpy.context.scene.collection.objects.link(o); obs.append(o)
    # between the rows: cropped roots, thinner along the parts; then the baby hairs
    A=np.concatenate(paths); from scipy.spatial import cKDTree; tr=cKDTree(A); aw=lambda P:tr.query(P)[0]/u
    to=lambda P,Q:(lambda q:q/np.linalg.norm(q,axis=1)[:,None])((p0-P)-((p0-P)*Q).sum(1)[:,None]*Q)
    # dark between the rows: every hair is combed from the part into its own row; only a thin line of skin shows at the part
    rt=[cKDTree(q) for q in refs]; order=[0]
    def near(P): d_=np.stack([t_.query(P)[0] for t_ in rt]); o_=np.sort(d_,0); return d_.argmin(0),(o_[1]-o_[0])/u
    def gather(P,Q):
        a=to(P,Q); w_,_=near(P); tg=np.zeros_like(P)
        for n_,(q,t_) in enumerate(zip(refs,rt)): m=w_==n_; tg[m]=q[np.minimum(t_.query(P[m])[1]+24,len(q)-1)] if m.any() else 0
        g=(tg-P)/(np.linalg.norm(tg-P,axis=1)[:,None]+1e-9)+(1.1+.9*near(P)[1]/.006)[:,None]*a; g-=(g*Q).sum(1)[:,None]*Q; return g/(np.linalg.norm(g,axis=1)[:,None]+1e-9)
    wob=lambda P:.0011+.0005*np.sin(P[:,1]*900/u)+.0004*np.sin(P[:,2]*1300/u)
    cl=lambda P:.0009*np.sin(P[:,0]*520/u+1.3)*np.sin(P[:,0]*233/u+.4)+.0005*np.sin(P[:,2]*610/u)
    kp=lambda P,s:np.clip((s+.0002+cl(P)+rg.normal(size=len(P))*.0022)/.0095,0,1)**1.15*(lambda g:np.clip((g-.55*wob(P))/.0008,.02,1))(near(P)[1])
    for nm,N_,mt in(('roots',300000,mat),)+((('silver',5200,grey),) if grey else ()):
        X=grow(H,N_,lambda P,s:.0062+.0045*np.clip(1-s/.02,0,1),rg,(lambda P,s:kp(P,s)*(np.exp(-((abs(P[:,0])/u-.056)/.016)**2)+.05)) if nm=='silver' else kp,gather,K_=7,lay=.955,jit=.05); obs.append(strands(nm,X,np.linspace(1,.45,7)*(.000080 if nm=='roots' else .00009)*u,mt))
    P,Q=H.sample(60000,rg); s=H.s_(P); on=(s>-.0055)&(s<.0045)&~H.ear(P)&(rg.uniform(size=len(P))<.30*np.exp(-((s-.0012)/.0036)**2)*np.clip(.5+1.1*np.sin(P[:,0]*410/u),0,1.4)); P,Q=P[on],Q[on]; M=len(P); d=to(P,Q); sd=np.cross(Q,d); sg=np.sign(P[:,0]+1e-6)[:,None]; t=np.linspace(0,1,12); L=rg.uniform(.003,.0095,M)*u; cv=rg.uniform(.10,.75,M)
    X=P[:,None]+d[:,None]*(L[:,None]*t)[...,None]+(sd*sg)[:,None]*(L[:,None]*cv[:,None]*(t-t*t*.6))[...,None]+Q[:,None]*(.0005*u*np.sin(pi*t))[None,:,None]; obs.append(strands('edges',X,np.linspace(1,.25,12)*.000045*u,mat))
    if grey is not None: X,_=braid(paths[0],np.array([H.hit(p-H.c)[1] for p in paths[0]]),np.full(ks,w0*u*.8),.95,.0150*u,n=3,rg=rg) ; obs.append(strands('grey',X,np.full(ks,.00006*u),grey))
    M=420; q=rg.normal(size=(M,3)); q/=np.linalg.norm(q,axis=1)[:,None]; c0=p0+n0*.022*u; P=c0+q*[.040*u,.040*u,.030*u]; t=np.linspace(0,1,9); d=q*.5+rg.normal(size=(M,3))*.5; d/=np.linalg.norm(d,axis=1)[:,None]; L=rg.uniform(.004,.014,M)*u; X=P[:,None]+d[:,None]*(L[:,None]*t)[...,None]+rg.normal(size=(M,3))[:,None]*(.0022*u*np.sin(t*7+rg.uniform(0,6,M)[:,None])*t)[...,None]; obs.append(strands('fly',X,np.linspace(1,.3,9)*.00005*u,mat))
    act.heads=getattr(act,'heads',[])+obs; act.rows=paths; return obs

def studs(K,act,mat,r=.0030):
    """small gold studs in the lobes"""
    H=Head(act.b,None); v=H.v; hd=np.unique(H.T); P=v[hd]; u=H.u
    for sd in(1,-1):
        q=P[(P[:,0]*sd>0)&(abs(P[:,2]-H.ez)<.07*u)&(P[:,1]>H.c[1]-.05*u)]; e=q[q[:,0]*sd>np.max(q[:,0]*sd)-.012*u]; p=e[np.argmin(e[:,2])]+[sd*.0015*u,-.002*u,.006*u]; bpy.ops.mesh.primitive_uv_sphere_add(radius=r*u,location=tuple(p-OFF[0]),segments=24,ring_count=16); o=bpy.context.object; bpy.ops.object.shade_smooth(); bpy.ops.object.transform_apply(location=True); o.data.materials.append(mat); act.heads.append(o)
