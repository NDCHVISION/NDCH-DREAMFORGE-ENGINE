"""Dressed people who can act. Everything is dressed once in one pose, taken back to rest space, and skinned from there every frame."""
import numpy as np,bpy
from math import *
import figure as F, dress as D
from figure import Body,BI,FACES,eul,nrm,rot,mixpose
from clock import *
def skinmat(K,name,a,b,ro=.42,ss=.05): return K.mat(name,lambda t:(lambda p,n:dict(col=t.mix(t.ramp(n,.35,.7),a,b),ro=t.add(ro-.08,t.mul(t.noise(p,40.,3),.18)),ss=ss,coat=.06,cr=.3,nor=t.bump(t.add(t.noise(p,380.,2),t.mul(t.noise(p,90.,3),.6)),.20,.0012)))(t.a('Attribute',attribute_name='rest').outputs['Vector'],t.noise(t.a('Attribute',attribute_name='rest').outputs['Vector'],13.,4)))
SKIN=dict(deep=((.105,.048,.028),(.175,.085,.050)),brown=((.20,.10,.060),(.32,.17,.105)),olive=((.33,.19,.12),(.46,.28,.19)),fair=((.48,.29,.21),(.60,.38,.29)))
NAIL=dict(deep=(.34,.19,.145),brown=(.42,.25,.19),olive=(.56,.36,.28),fair=(.70,.45,.37))
def handmaps(b):
    """per vertex, in the rest hand: where it lies on its nail (along, across, outward) and how far from the nearest finger joint (metres along the finger, how much it faces outward, finger or not)"""
    V=b.v0; n_=len(V); N=np.zeros((n_,3)); C=np.zeros((n_,3)); N[:,2]=-1; C[:,0]=.05
    for k in 'LR':
        n,f=b.palm(k)[:2]; side=nrm(np.cross(f,n))*(1 if k=='R' else -1)
        for i in range(1,6):
            B=[BI[f'finger{i}-{q}.{k}'] for q in(1,2,3)]; J=[b.h[x] for x in B]; J.append(J[2]+(J[2]-J[1])*.95); w=(b.bw*np.isin(b.bi,B)).sum(1); on=np.where(w>.5)[0]; P=V[on]; d=nrm(J[3]-J[2]); u=n
            if i==1: a2=nrm(np.cross(d,-side*1.+n*.4)); up=nrm(np.cross(d,a2))
            else: up=nrm(-n+d*(n@d))
            c=nrm(np.cross(d,up)); L=np.linalg.norm(J[3]-J[2]); q=P-J[2]; al=q@d; ac=q@c; ou=q@up; m=al>-.002; N[on[m]]=np.c_[al/L,ac/.0056,ou/.006][m]
            best=np.full(len(on),1e9); S=np.zeros(len(on)); D_=np.zeros(len(on))
            for j in((1,2) if i>1 else (1,2)):
                e=nrm(J[j+1]-J[j-1]); s_=(P-J[j])@e; r=(P-J[j])-s_[:,None]*e; r/=np.linalg.norm(r,axis=1)[:,None]+1e-9; b_=np.abs(s_)<best; best[b_]=np.abs(s_)[b_]; S[b_]=s_[b_]; D_[b_]=(r@up)[b_]
            C[on]=np.c_[S,D_,np.clip((w[on]-.5)*4,0,1)]
    return N,C
def handskin(K,name,skin,wear=0.):
    """skin for a hand that fills the frame: pores, lines that cross the joints, warmer knuckles, real nails with a pale moon and an edge"""
    a,b=SKIN[skin]; nl=NAIL[skin]; hot=tuple(min(1.,x*k) for x,k in zip(b,(1.12,.80,.76))) if skin in('fair','olive') else tuple(x*k for x,k in zip(a,(.62,.58,.60)))
    def fn(t):
        at=lambda n_:t.xyz(t.a('Attribute',attribute_name=n_).outputs['Vector']); p=t.a('Attribute',attribute_name='rest').outputs['Vector']; M=t.mul; A=t.add; ab=lambda x:t.m('ABSOLUTE',x)
        u,v,w=at('nl'); s_,dr,fg=at('kn')
        wob_=M(t.m('SUBTRACT',t.noise(p,160.,2),.5),.0022); s1=A(s_,wob_)
        near=M(fg,t.m('EXPONENT',M(M(s1,s1),-1/(.0052**2)))); back=t.ramp(dr,.05,.55); front=t.ramp(dr,-.05,-.45)
        ln=t.m('POWER',t.m('MAXIMUM',t.m('SINE',M(s1,2*pi/.0021)),0.),3.); fold=t.m('EXPONENT',M(M(s1,s1),-1/(.0006**2)))
        crease=A(M(M(ln,near),back),M(M(fold,fg),front))
        vor=t.a('TexVoronoi',{'Vector':p,'Scale':2300.},feature='DISTANCE_TO_EDGE').outputs['Distance']; pore=t.ramp(vor,.0,.10); fine=t.noise(p,1500.,3,.6); mott=t.noise(p,60.,4,.6); big=t.noise(p,13.,4)
        # nail: a rounded plate seen in the finger's own coordinates
        cu=A(u,M(M(v,v),.16)); nm=M(M(t.ramp(cu,.44,.49),t.ramp(u,1.10,1.04)),M(t.ramp(ab(v),1.02,.90),t.ramp(w,.10,.35))); moon=M(nm,t.ramp(cu,.62,.54)); tipw=M(nm,t.ramp(u,.96,1.0)); rim=M(M(t.ramp(cu,.36,.46),t.ramp(ab(v),1.28,1.02)),M(t.inv(nm),t.ramp(w,.05,.3)))
        c=t.mix(t.ramp(big,.35,.7),a,b); c=t.mix(M(t.ramp(mott,.45,.75),.30),c,hot); c=t.mix(M(M(near,back),.55),c,hot); c=t.mix(M(crease,.42),c,tuple(x*.42 for x in a)); c=t.mix(M(t.inv(pore),.05),c,tuple(x*.55 for x in a)); c=t.mix(M(rim,.35),c,hot)
        c=t.mix(nm,c,nl); c=t.mix(M(moon,.45),c,tuple(min(1.,x*1.45) for x in nl)); c=t.mix(M(tipw,.6),c,(.74,.68,.60))
        h=A(A(M(pore,.13),M(fine,.20)),A(M(crease,-1.5),M(nm,.55))); h=t.mix(nm,h,M(t.m('SINE',M(v,38.)),.03)) if 0 else h
        return dict(col=c,ro=t.a('Mix',{0:nm,2:A(.44,M(fine,.20)),3:.27}).outputs[0],ss=.09,coat=.03,cr=.35,nor=t.bump(h,.55,.00045))
    return K.mat(name,fn)
def clothmat(K,name,a,b,ro=.9,sh=.3,weave=1500.,st=(.7,.75,.9),bump=.35): return K.mat(name,lambda t:(lambda q:dict(col=t.mix(t.noise(q,11.,5),a,b),ro=ro,sh=sh,sr=.45,st=st,nor=t.bump(t.add(t.noise(q,70.,4),t.mul(t.m('SINE',t.mul(t.add(t.xyz(q)[0],t.xyz(q)[2]),weave)),.12)),bump,.003)))(t.a('Attribute',attribute_name='rest').outputs['Vector']))
from mathutils import Matrix
class Actor:
    def __init__(s,K,name,height,skin='brown',pose=None,look=(0,0),iris=(.09,.045,.02),brow=(.012,.008,.006),close=False):
        s.K=K; s.b=Body(name,height); s.P=[]; s.look=look; s.iris=iris; s.browc=brow; s.off=np.zeros(3); s.close=close; s.skin=(handskin(K,'hand_'+name+skin,skin) if close else skinmat(K,'skin_'+name+skin,*SKIN[skin])); s.hid=np.zeros(len(s.b.v0),bool); s._last=None
        if pose: pose(s.b)
        s.b.fk()
    def _add(s,o,W,bi,bw,rest=None): s.P.append([o,W if rest is not None else s.b.unskin(np.array(W,float),bi,bw),bi,bw]) if rest is None else s.P.append([o,rest,bi,bw]); return o
    def _coords(s,o): v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',v); return v.reshape(-1,3)
    def _near(s,W): 
        """weights for loose pieces: those of the closest skin"""
        from scipy.spatial import cKDTree
        d,i=cKDTree(s.b.verts()).query(W); return s.b.bi[i],s.b.bw[i]
    def garment(s,kind,m,sub=1,thick=.004,frames=40,stiff=6.,mass=.35,cuffs=True,col=(),key='',arms=False,**k):
        g=D.cut(s.b,kind,**k); g['kind']='pants' if kind=='pants' else 'coat'; g['cuffs']=cuffs; w=D.drape(s.b,g,frames,stiff=stiff,mass=mass,col=col,key=key)
        if arms:   # only the sleeves are ever in frame
            ids=[i for i,n in enumerate(F.BN) if any(n.startswith(q) for q in ('upperarm','lowerarm','wrist'))]; q=(g['bw']*np.isin(g['bi'],ids)).sum(1)>.55; mp=np.cumsum(q)-1; g=dict(v=g['v'][q],f=[tuple(int(mp[i]) for i in f) for f in g['f'] if all(q[i] for i in f)],bi=g['bi'][q],bw=g['bw'][q],bd=g['bd'][q]); w=w[q]
        o=D.cloth_obj(s.K,kind,w,g,m,thick,sub); s._add(o,w,g['bi'],g['bw']); s.last=(g,w); return o
    def collar(s,m,**k): o=D.collar(s.K,s.b,*s.last,m,**k); W=s._coords(o); n=len(W); j=BI['neck01']; i=BI['spine01']; s._add(o,W,np.tile([i,j],(n,1)),np.tile([.6,.4],(n,1))); return o
    def belt(s,m,**k):
        # hands hang beside the hips when people are dressed: a belt must never take its weights from them
        from scipy.spatial import cKDTree
        o=D.belt(s.K,s.b,*s.last,m,**k); W=s._coords(o); no=np.array([any(q in n for q in ('arm','wrist','finger','metacarpal','hand')) for n in F.BN]); ok=np.where((s.b.bw*no[s.b.bi]).sum(1)<.02)[0]; d,i=cKDTree(s.b.verts()[ok]).query(W); i=ok[i]; s._add(o,W,s.b.bi[i],s.b.bw[i]); return o
    def rigid(s,objs,bone):
        for o in (objs if isinstance(objs,list) else [objs]):
            if o.type=='CURVE': continue
            W=s._coords(o); s._add(o,W,np.full((len(W),1),BI[bone]),np.ones((len(W),1)))
    def boots(s,m,sole=None,laces=None,shaft=.6):
        n0=set(bpy.data.objects); D.boots(s.K,s.b,m,sole,shaft,laces=None)
        for o in [x for x in bpy.data.objects if x not in n0]:
            k=o.name.split('.')[0][-1]; W=s._coords(o)
            if o.name.startswith('boot'): h=s.b.h[BI['foot.'+k]][2]; Z=((W-s.b.P[BI['foot.'+k]])@s.b.G[BI['foot.'+k]]+s.b.h[BI['foot.'+k]])[:,2]; w=np.clip((Z-h*.75)/(.055*s.b.H/1.7),0,1); s._add(o,W,np.tile([BI['foot.'+k],BI['lowerleg02.'+k]],(len(W),1)),np.c_[1-w,w])
            else: s.rigid(o,'foot.'+k)
    def hair(s,m,**k): o=D.hair(s.K,s.b,m,**k); s.rigid(o,'head'); return o
    def coils(s,m,**k):
        # strand hair on a moving head: grown once around the rest head, then carried as one rigid object
        o=D.coils(s.K,s.b,m,rest=True,**k); s.heads=getattr(s,'heads',[])+[o]; s._last=None; return o
    def body(s,hide=('spine','pelvis','upperleg','lowerleg','foot','toe','clavicle','shoulder01','breast'),sub=1,eyes=True,more=None):
        K=s.K; b=s.b; o=K.mesh('body_'+b.name,b.verts(),FACES,s.skin,180); a=o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',b.v0.astype('f4').ravel())
        if s.close:
            for n_,Q in zip(('nl','kn'),handmaps(b)): a=o.data.attributes.new(n_,'FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',Q.astype('f4').ravel())
        if sub: sd=o.modifiers.new('d','SUBSURF'); sd.levels=sd.render_levels=sub
        if eyes:
            n0=set(bpy.data.objects); D.eyes(K,b,o,look=s.look,iris=s.iris,brow=s.browc); bo=[x for x in bpy.data.objects if x not in n0 and x.name.startswith('brows')][0]; W=s._coords(bo); bi,bw=s._near(W); s._add(bo,W,bi,bw); s.brows=bo
        if 'head' in hide: hide=tuple(hide)+('eye','neck')
        hid=D.wsum(list(hide))>.7
        if more is not None: hid|=more(b)
        if hid.any():
            import bmesh
            bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[v for v in bm.verts if hid[v.index]],context='VERTS'); bm.to_mesh(o.data); bm.free()
        s.keep=~hid; s.bo=o; return o
    def pose(s):
        """push the current pose of s.b into every mesh"""
        b=s.b; b.fk(); k=(b.R.tobytes(),b.loc.tobytes(),b.Rw.tobytes(),repr(sorted(b.fw.items())))
        if k==s._last: return
        s._last=k; V=b.verts(); s.bo.data.vertices.foreach_set('co',V[s.keep].astype('f4').ravel()); s.bo.data.update()
        for o,R,bi,bw in s.P: o.data.vertices.foreach_set('co',b.verts(R,bi,bw).astype('f4').ravel()); o.data.update()
        for o in getattr(s,'heads',[]): M=np.eye(4); M[:3,:3]=b.G[BI['head']]; M[:3,3]=b.P[BI['head']]; o.matrix_world=Matrix(M.tolist())
    def show(s,on):
        for o in getattr(s,'heads',[])+[s.bo]+[p[0] for p in s.P]: o.hide_render=not on
class Clip:
    """poses at frames, blended joint by joint with ease"""
    def __init__(s,keys): s.k=sorted(keys,key=lambda q:q[0])
    def at(s,f):
        k=s.k
        if f<=k[0][0]: return k[0][1]
        for (a,A,*_),(b,B,*e) in zip(k,k[1:]):
            if f<=b:
                t=(f-a)/(b-a); t=t*t*(3-2*t) if not e else e[0](t); return mixpose(A,B,t)
        return k[-1][1]
def stand(b,x=0,y=0,z=0,face=0,w=.11,step=0.,crouch=0.,lean=0.,toe=8,look=(0,0),sole=True):
    """feet flat on z, facing -y turned by face degrees"""
    u=b.H/1.7; R=rot((0,0,1),radians(face)); b.reset((x,y,z),R); an=b.h[BI['foot.L']][2]; so=D.SOLE*u if sole else 0; b.loc[2]=z+so-crouch-.006*u; b.set(spine05=(lean*.4,0,0),spine03=(lean*.3,0,0),spine02=(lean*.3,0,0),neck01=(look[1]*.3,0,look[0]*.3),neck02=(look[1]*.2,0,look[0]*.2),head=(look[1]*.5,0,look[0]*.5)); fw=R@np.array([0,-1,0.]); sd=R@np.array([1,0,0.]); o=np.array([x,y,0.])
    for k,s in(('L',1),('R',-1)): t=o+sd*s*w*u+fw*s*step*.5+np.array([0,0,z+so+an]); b.leg(k,t,pole=fw+sd*s*.12,foot=R@eul(0,0,s*toe))
    for k,s in(('L',1),('R',-1)): b.arm(k,o+sd*s*.245*u+fw*.02*u+np.array([0,0,z+so-crouch+.865*u]),pole=-fw*.6+sd*s*.5+np.array([0,0,-.2]),hand=(-sd*s*.9-fw*.25,np.array([0,0,-1.])+fw*.08)); b.curl(k,(18,22,26,30),thumb=(8,0,14))
    b.fk(); return b
