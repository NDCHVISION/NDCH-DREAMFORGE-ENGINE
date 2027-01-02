"""Faces that carry a close shot. Masks come from the face's own movements, so they fit any head: where a pucker pulls is lip, where the brows lift is forehead."""
import numpy as np,bpy
from math import *
import figure as F, dress as D
from cast import SKIN
def mag(b,*n): 
    o=np.zeros(len(b.v0))
    for q in n: o=np.maximum(o,np.linalg.norm(b.f[b.fn.index(q)].astype(float),axis=1))
    return o/(o.max()+1e-9)
def masks(b):
    u=b.H/1.7 if b.H>1.4 else b.H/1.45; ez=(b.h[F.BI['eye.L']]+b.h[F.BI['eye.R']])/2; v=b.v0-ez
    pk=b.f[b.fn.index('mouthRollLower')].astype(float); pu=b.f[b.fn.index('mouthRollUpper')].astype(float); lip=np.clip(np.maximum(np.linalg.norm(pk,axis=1)/np.linalg.norm(pk,axis=1).max(),np.linalg.norm(pu,axis=1)/np.linalg.norm(pu,axis=1).max())*2.6-1.15,0,1)
    L_=np.linalg.norm(pk,axis=1); zl=v[np.argsort(-L_)[:24],2].mean(); U_=np.linalg.norm(pu,axis=1); zu=v[np.argsort(-U_)[:24],2].mean(); zm=(zl+zu)/2; lip=lip*np.clip((v[:,2]-(zm-.0125*u))/(.0030*u),0,1)*np.clip(((zm+.0115*u)-v[:,2])/(.0030*u),0,1)
    fore=np.clip(mag(b,'browInnerUp','browOuterUpLeft','browOuterUpRight')*1.6-.1,0,1)*np.clip((v[:,2]-.022*u)/(.012*u),0,1)
    ex=abs(b.h[F.BI['eye.L']][0]); und=np.exp(-(((np.abs(v[:,0])-ex)/(.019*u))**2+((v[:,2]+.0165*u)/(.0085*u))**2))*(v[:,1]<.0)
    crow=np.exp(-(((np.abs(v[:,0])-ex-.026*u)/(.010*u))**2+((v[:,2]+.002*u)/(.014*u))**2)); naso=np.clip(mag(b,'mouthSmileLeft','mouthSmileRight')*1.3-.2,0,1)
    return np.c_[lip,fore,und],np.c_[crow,naso,np.zeros(len(v))]
def faceskin(K,name,skin,age=.5,lip=(.50,.30,.29),wet=0.,sheen=.20):
    a,b=SKIN[skin] if isinstance(skin,str) else skin
    def fn(t):
        M,A=t.mul,t.add; p=t.a('Attribute',attribute_name='rest').outputs['Vector']; x=t.xyz(p); lp,fo,un=t.xyz(t.a('Attribute',attribute_name='fm1').outputs['Vector']); lp=t.ramp(lp,.22,.62); zr,zd,zu=t.xyz(t.a('Attribute',attribute_name='zn').outputs['Vector']); cr,na,_=t.xyz(t.a('Attribute',attribute_name='fm2').outputs['Vector']); ex=t.xyz(t.a('Attribute',attribute_name='fx').outputs['Vector'])
        big=t.noise(p,11.,4); mott=t.noise(p,70.,4,.6); fine=t.noise(p,900.,3,.6); vor=t.a('TexVoronoi',{'Vector':p,'Scale':1150.},feature='DISTANCE_TO_EDGE').outputs['Distance']; pore=t.ramp(vor,.0,.12)
        warm=tuple(min(1.,c*k) for c,k in zip(b,(1.10,.74,.66))); dark=tuple(c*k for c,k in zip(a,(.55,.50,.55)))
        c=t.mix(t.ramp(big,.35,.7),a,b); c=t.mix(M(t.ramp(mott,.45,.8),.28),c,warm); c=t.mix(M(un,.30+.35*age),c,dark); c=t.mix(M(zr,.34),c,tuple(k*q for k,q in zip(b,(1.12,.66,.60)))); c=t.mix(M(zd,.42),c,dark); c=t.mix(M(lp,.70),c,t.mix(zu,tuple(k*q for k,q in zip(b,(.84,.64,.66))),tuple(k*q for k,q in zip(a,(.72,.62,.70))))); c=t.mix(M(t.inv(pore),.10),c,dark)
        sp=t.ramp(t.noise(p,210.,2),.70,.76); c=t.mix(M(sp,.10+.25*age),c,dark)
        hm=t.a('Attribute',attribute_name='hm').outputs['Fac']; c=t.mix(M(hm,.93),c,(.012,.008,.0065)); wob_=M(t.m('SUBTRACT',t.noise(p,45.,3),.5),.010)
        line=lambda per,ph: t.m('POWER',t.m('MAXIMUM',t.m('SINE',M(A(x[2],A(wob_,ph)),6.2832/per)),0.),6.)
        fl=M(M(line(.0125,0.),fo),A(.22*age,ex[0])); cl=M(M(t.m('POWER',t.m('MAXIMUM',t.m('SINE',M(A(x[2],M(wob_,.5)),6.2832/.0052)),0.),4.),cr),A(.30*age,M(ex[1],.15+.60*age))); ll=M(t.m('POWER',t.m('MAXIMUM',t.m('SINE',M(A(x[0],M(wob_,.12)),6.2832/.0024)),0.),3.),lp)
        h=A(A(A(M(pore,.20+.14*age),M(fine,.22)),M(A(fl,cl),-1.9)),M(ll,-.30)); c=t.mix(M(A(fl,cl),.40),c,dark)
        return dict(col=c,ro=t.a('Mix',{0:lp,2:A(.49-.12*wet,M(fine,.20)),3:.30}).outputs[0],ss=.10,coat=A(M(pore,sheen),.35*wet),cr=.36,nor=t.bump(h,.55,.0007))
    return K.mat(name,fn)
def prep(s,line=None,lo=-.004,hi=.006,amt=1.,temple=.0125):
    """after Actor.body(): hang the masks on the mesh"""
    o=s.bo; b=s.b; A,B=masks(b)
    for n,Q in(('fm1',A),('fm2',B)): a=o.data.attributes.new(n,'FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',Q[s.keep].astype('f4').ravel())
    o.data.attributes.new('fx','FLOAT_VECTOR','POINT')
    v=b.v0; u=b.H/1.7; eL,eR=(b.h[F.BI['eye.'+k]] for k in 'LR'); ez=(eL[2]+eR[2])/2; ex_=abs(eL[0]); lp=A[:,0]>.5; mz=(v[lp]*A[lp,:1]).sum(0)/A[lp,0].sum(); mid=(abs(v[:,0])<.004*u)&(v[:,2]<ez-.01*u)&(v[:,2]>mz[2]+.006*u); nt=v[mid][np.argmin(v[mid][:,1])]; g=lambda c,r:np.exp(-(((v-c)/u/np.array(r))**2).sum(1))
    red=np.zeros(len(v)); dk=np.zeros(len(v))
    for sd in(1,-1): red+=g((sd*ex_*1.25,nt[1]+.030*u,nt[2]+.004*u),(.020,.03,.016))+g((sd*.074*u,eL[1]+.05*u,ez-.02*u),(.012,.03,.03)); dk+=g((sd*ex_,eL[1]-.012*u,ez),(.019,.03,.011))+.7*g((sd*.026*u,mz[1]+.01*u,mz[2]),(.007,.02,.010))+.6*g((sd*.060*u,eL[1],ez+.035*u),(.012,.03,.03))
    red+=.9*g(nt,(.013,.016,.011)); a=o.data.attributes.new('zn','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.clip(np.stack([red,dk,1/(1+np.exp(-(v[:,2]-mz[2])/(.0008*u)))],1),0,1)[s.keep].astype('f4').ravel())
    import hair; a=o.data.attributes.new('hm','FLOAT','POINT'); a.data.foreach_set('value',(hair.scalp(b,line,lo,hi,amt,temple=temple) if line is not None else np.zeros(len(b.v0)))[s.keep].astype('f4'))
def drive(s):
    """every frame: how hard the forehead and the eyes are working"""
    w=s.b.fw; g=lambda *n:max([w.get(q,0) for q in n]+[0]); e=(g('browInnerUp','browOuterUp','browOuterUpLeft','browOuterUpRight'),g('mouthSmile','eyeSquint','cheekSquint','browDown')*.8,0.); d=s.bo.data.attributes['fx'].data; d.foreach_set('vector',np.tile(np.array(e,'f4'),len(d)))
    for o,X,tr,ba in getattr(s,'facehair',[]):   # brows and lashes go where the skin goes
        dv=sum((s.b.f[s.b.fn.index(q)][tr].astype(float)*a for n_,a in w.items() for q in([n_] if n_ in s.b.fn else [n_+'Left',n_+'Right'])),np.zeros(tr.shape+(3,))); Y=X+(dv*ba[...,None]).sum(1)[:,None]; o.data.points.foreach_set('position',Y.astype('f4').ravel()); o.data.update_tag()
def facehair(s,mat,brow=1.,thick=1.,lash=1.,seed=3,n=520,gap=.0115,arch=.0050,drop=0.,lr=.00011):
    """brows that start soft, run up and then flatten and thin out at the tail; lashes set on the real edge of the lid. Call after prep()."""
    import hair,bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
    b=s.b; u=b.H/1.7; v=b.v0; rg=np.random.default_rng(seed); hc=b.h[F.BI['head']]; H=hair.Head(b,None); T=H.T; eye=sum((b.bw*(b.bi==F.BI['eye.'+k])).sum(1) for k in 'LR')>.5; T=T[~eye[T].any(1)]; tree=BVHTree.FromPolygons([tuple(p) for p in v],[tuple(int(i) for i in f) for f in T]); N=D.norms(b)
    if hasattr(s,'brows'): s.P=[q for q in s.P if q[0] is not s.brows]; bpy.data.objects.remove(s.brows)
    def put(x,z):
        h=tree.ray_cast(Vector((x,-1.,z)),Vector((0,1.,0)))
        if h[0] is None: return None
        p=np.array(h[0]); t=T[h[2]]; A=v[t]; w=np.linalg.lstsq(np.vstack([A.T,np.ones(3)*.1]),np.r_[p,.1],rcond=None)[0]; m=(N[t]*w[:,None]).sum(0); m/=np.linalg.norm(m); return p,(m if m[1]<0 else -m),t,w
    def make(R,name,rad):
        X=np.array([r[0] for r in R]); o=hair.strands(name,X,rad,mat); s.heads=getattr(s,'heads',[])+[o]; s.facehair=getattr(s,'facehair',[])+[(o,X-hc,np.array([r[1] for r in R]),np.array([r[2] for r in R]))]
    EB=[];LA=[]; K_=6; q_=np.linspace(0,1,K_)
    for sd,k in((1,'L'),(-1,'R')):
        e=b.h[F.BI['eye.'+k]]; sd=np.sign(e[0]); ex=abs(e[0]); w_=(b.bw*(b.bi==F.BI['eye.'+k])).sum(1)>.5; Rb=np.percentile(np.linalg.norm(v[w_]-e,axis=1),70)
        for _ in range(int(n*brow)):
            t=rg.beta(1.15,1.25); x=gap*u+t*(ex*1.62-gap*u); z=e[2]+Rb*1.30+(.0035-drop)*u+arch*u*sin(pi*min(1,.10+t*.80))-.0045*u*max(0,t-.62)/.38+rg.uniform(-1,1)*.0030*u*thick*(1-.72*t**1.6)*(.75+.25*min(1,t*6)); h=put(sd*x,z)
            if h is None or rg.uniform()>min(1,.22+t*3.2)*min(1,(1.02-t)*4): continue
            p,m,tr,ba=h; an=radians(78*(1-min(1,t*2.1))+(-16*t)+rg.normal()*9); d=np.array([sd*cos(an),0,sin(an)]); d-=m*(d@m); d/=np.linalg.norm(d); L=.0062*u*rg.uniform(.7,1.15)*(1-.25*t); X=p+d[None]*(L*q_)[:,None]+m[None]*(.00025*u+.0006*u*np.sin(pi*q_*.8))[:,None]; EB.append((X,tr,ba))
        for a in np.linspace(-.92,.95,int(64*lash)):
            x=e[0]+sd*a*Rb*.88; best=None
            for z in np.arange(e[2]+Rb*.95,e[2]-Rb*.3,-.00025*u):
                h=put(x,z); ball=e[1]-np.sqrt(max(0,Rb**2-(x-e[0])**2-(z-e[2])**2))
                if h is None or h[0][1]>ball+.0006*u: break
                best=h
            if best is None: continue
            p,m,tr,ba=best; d=np.array([sd*(.25+a*.55),-1.,.10]); d/=np.linalg.norm(d); L=.0080*u*(.62+.38*(a+1)/2)*rg.uniform(.85,1.1); X=p+d[None]*(L*q_)[:,None]+np.array([0,0,1.])[None]*(L*.62*q_**2)[:,None]; LA.append((X,tr,ba))
    make(EB,'brow',np.linspace(1,.35,K_)*.000085*u); make(LA,'lash',np.linspace(1,.2,K_)*lr*u); print('brow',len(EB),'lash',len(LA))

def eyeballs(s,iris=(.07,.034,.015),warm=1.):
    """real eyes: a round ball with a cornea that stands proud of it, turned by the eye bone. Call after body(more=noeyes)."""
    K=s.K; b=s.b; s.balls=[]
    for k in 'LR':
        i=F.BI['eye.'+k]; c=b.h[i]; w=(b.bw*(b.bi==i)).sum(1)>.5; R=np.percentile(np.linalg.norm(b.v0[w]-c,axis=1),70) if w.any() else .0152*b.H/1.7
        n,m=96,72; V=[];FC=[]
        for a in range(m+1):
            th=pi*a/m; r_=R*.985; ir=R*.44; q=R*np.sin(th) ; bulge=.055*R*max(0,1-(q/ir)**2) if th<pi/2 and q<ir else 0.
            for j in range(n): ph=2*pi*j/n; V.append((sin(th)*cos(ph)*(r_),-cos(th)*(r_)-bulge,sin(th)*sin(ph)*(r_)))
        for a in range(m):
            for j in range(n): FC.append((a*n+j,a*n+(j+1)%n,(a+1)*n+(j+1)%n,(a+1)*n+j))
        def em(t,R=R):
            M,A=t.mul,t.add; x=t.xyz(t.obj()) if hasattr(t,'obj') else t.xyz(t.a('TexCoord').outputs['Object']); r=t.m('DIVIDE',t.m('SQRT',A(M(x[0],x[0]),M(x[2],x[2]))),R); an=t.m('ARCTAN2',x[0],x[2]); fi=t.noise(t.a('CombineXYZ',{'X':M(an,6.),'Y':M(r,3.),'Z':0.}).outputs[0],1.8,4)
            ic=t.mix(fi,tuple(c*.45 for c in iris),tuple(min(1,c*2.3) for c in iris)); ic=t.mix(t.ramp(r,.33,.41),ic,tuple(c*.10 for c in iris)); ic=t.mix(t.ramp(r,.175,.155),ic,(.002,.002,.002))
            wh=t.mix(t.ramp(r,.55,.95),(.40,.35,.30),(.28,.16,.12)); return dict(col=t.mix(t.ramp(r,.435,.40),wh,ic),ro=.16,coat=1.,cr=.015,spec=.5)
        o=K.mesh('ball'+k+b.name,V,FC,K.mat('ball_'+b.name+k,em),180); s.balls.append((o,i))
    s._last=None
def noeyes(b): return sum((b.bw*(b.bi==F.BI['eye.'+k])).sum(1) for k in 'LR')>.5
def setballs(s,on=True):
    from mathutils import Matrix
    for o,i in s.balls: M=np.eye(4); M[:3,:3]=s.b.G[i]; M[:3,3]=s.b.P[i]; o.matrix_world=Matrix(M.tolist()); o.hide_render=not on
