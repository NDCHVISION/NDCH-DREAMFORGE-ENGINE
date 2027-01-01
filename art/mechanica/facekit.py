"""Faces that carry a close shot. Masks come from the face's own movements, so they fit any head: where a pucker pulls is lip, where the brows lift is forehead."""
import numpy as np,bpy
from math import *
import figure as F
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
def faceskin(K,name,skin,age=.5,lip=(.62,.34,.30),wet=0.):
    a,b=SKIN[skin] if isinstance(skin,str) else skin
    def fn(t):
        M,A=t.mul,t.add; p=t.a('Attribute',attribute_name='rest').outputs['Vector']; x=t.xyz(p); lp,fo,un=t.xyz(t.a('Attribute',attribute_name='fm1').outputs['Vector']); cr,na,_=t.xyz(t.a('Attribute',attribute_name='fm2').outputs['Vector']); ex=t.xyz(t.a('Attribute',attribute_name='fx').outputs['Vector'])
        big=t.noise(p,11.,4); mott=t.noise(p,70.,4,.6); fine=t.noise(p,900.,3,.6); vor=t.a('TexVoronoi',{'Vector':p,'Scale':1150.},feature='DISTANCE_TO_EDGE').outputs['Distance']; pore=t.ramp(vor,.0,.12)
        warm=tuple(min(1.,c*k) for c,k in zip(b,(1.10,.74,.66))); dark=tuple(c*k for c,k in zip(a,(.55,.50,.55)))
        c=t.mix(t.ramp(big,.35,.7),a,b); c=t.mix(M(t.ramp(mott,.45,.8),.28),c,warm); c=t.mix(M(un,.30+.35*age),c,dark); c=t.mix(M(lp,.80),c,tuple(k*q for k,q in zip(b,lip))); c=t.mix(M(t.inv(pore),.10),c,dark)
        sp=t.ramp(t.noise(p,210.,2),.70,.76); c=t.mix(M(sp,.10+.25*age),c,dark)
        wob_=M(t.m('SUBTRACT',t.noise(p,45.,3),.5),.010)
        line=lambda per,ph: t.m('POWER',t.m('MAXIMUM',t.m('SINE',M(A(x[2],A(wob_,ph)),6.2832/per)),0.),6.)
        fl=M(M(line(.0125,0.),fo),A(.22*age,ex[0])); cl=M(M(t.m('POWER',t.m('MAXIMUM',t.m('SINE',M(A(x[2],M(wob_,.5)),6.2832/.0052)),0.),4.),cr),A(.30*age,ex[1])); ll=M(t.m('POWER',t.m('MAXIMUM',t.m('SINE',M(A(x[0],M(wob_,.12)),6.2832/.0024)),0.),3.),lp)
        h=A(A(A(M(pore,.22),M(fine,.22)),M(A(fl,cl),-1.9)),M(ll,-.55)); c=t.mix(M(A(fl,cl),.40),c,dark)
        return dict(col=c,ro=t.a('Mix',{0:lp,2:A(.40-.12*wet,M(fine,.22)),3:.30}).outputs[0],ss=.10,coat=.05+.35*wet,cr=.30,nor=t.bump(h,.55,.0007))
    return K.mat(name,fn)
def prep(s):
    """after Actor.body(): hang the masks on the mesh"""
    o=s.bo; b=s.b; A,B=masks(b)
    for n,Q in(('fm1',A),('fm2',B)): a=o.data.attributes.new(n,'FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',Q[s.keep].astype('f4').ravel())
    o.data.attributes.new('fx','FLOAT_VECTOR','POINT')
def drive(s):
    """every frame: how hard the forehead and the eyes are working"""
    w=s.b.fw; g=lambda *n:max([w.get(q,0) for q in n]+[0]); e=(g('browInnerUp','browOuterUp','browOuterUpLeft','browOuterUpRight'),g('mouthSmile','eyeSquint','cheekSquint','browDown')*.8,0.); d=s.bo.data.attributes['fx'].data; d.foreach_set('vector',np.tile(np.array(e,'f4'),len(d)))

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
            wh=t.mix(t.ramp(r,.55,.95),(.50,.44,.38),(.34,.20,.15)); return dict(col=t.mix(t.ramp(r,.435,.40),wh,ic),ro=.16,coat=1.,cr=.015,spec=.5)
        o=K.mesh('ball'+k+b.name,V,FC,K.mat('ball_'+b.name+k,em),180); s.balls.append((o,i))
    s._last=None
def noeyes(b): return sum((b.bw*(b.bi==F.BI['eye.'+k])).sum(1) for k in 'LR')>.5
def setballs(s,on=True):
    from mathutils import Matrix
    for o,i in s.balls: M=np.eye(4); M[:3,:3]=s.b.G[i]; M[:3,3]=s.b.P[i]; o.matrix_world=Matrix(M.tolist()); o.hide_render=not on
