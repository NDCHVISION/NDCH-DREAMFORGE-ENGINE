"""Anansi in gold: two body sections, eight legs of six jointed segments, eight eyes, fangs, palps, spinnerets. Units: leg span about 1."""
import numpy as np
from math import *
from mathutils import Vector
def seg(K,name,a,b,r0,r1,m,bulge=.18,n=20,flute=0.):
    a=np.array(a,float);b=np.array(b,float);d=b-a;L=np.linalg.norm(d);d/=L;u=np.cross(d,[0.13,.21,.97]);u/=np.linalg.norm(u);w=np.cross(d,u);R=14;V=[];Fc=[]
    for i in range(R+1):
        t=i/R; r=(r0*(1-t)+r1*t)*(1+bulge*sin(pi*min(1,t*1.25))**2)
        for e,c in ((t<.06,(t/.06)),(t>.94,(1-t)/.06)):
            if e: r*=.55+.45*sqrt(max(0,min(1,c)))
        for k in range(n):
            q=2*pi*k/n; rr=r*(1+flute*cos(6*q)); V.append(a+d*L*t+(u*cos(q)+w*sin(q))*rr)
    Fc=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(R) for k in range(n)]+[tuple(range(n))[::-1],tuple(R*n+k for k in range(n))]
    return K.mesh(name,V,Fc,m,50)
def ell(K,name,c,r,m,rot=None,seg_=48,fn=None):
    from mathutils import Euler
    V=[];n=seg_;h=n//2;E=(rot or Euler((0,0,0))).to_matrix()
    for i in range(h+1):
        p=pi*i/h
        for k in range(n):
            q=2*pi*k/n; s=Vector((sin(p)*cos(q),sin(p)*sin(q),cos(p))); f=1. if fn is None else fn(p,q); V.append(tuple(Vector(c)+E@Vector((s.x*r[0]*f,s.y*r[1]*f,s.z*r[2]*f))))
    return K.mesh(name,V,[(i*n+k,(i+1)*n+k,(i+1)*n+(k+1)%n,i*n+(k+1)%n) for i in range(h) for k in range(n)],m,60)
def leg(K,nm,P,rad,g,dark,hairs,rng):
    """P: joint points hip..tip (7 points: coxa femur patella tibia metatarsus tarsus)"""
    o=[]
    for i in range(len(P)-1):
        o.append(seg(K,f'{nm}s{i}',P[i],P[i+1],rad[i],rad[i+1]*.86,g,.22 if i in(1,3) else .05))
        if i: o.append(ell(K,f'{nm}j{i}',P[i],(rad[i]*1.12,)*3,dark,seg_=20))
        a,b=np.array(P[i],float),np.array(P[i+1],float); L=np.linalg.norm(b-a); d=(b-a)/L
        for _ in range(int(hairs*L)):
            t=rng.uniform(.08,.95); s=rng.normal(size=3); s-=d*s.dot(d); s/=np.linalg.norm(s); r=rad[i]*(1-t)+rad[i+1]*t; p=a+d*L*t+s*r*.8; h.append((p,p+(s*.8+d*.75)*r*rng.uniform(.8,1.7)))
    return o
h=[]
def spider(K,loc,yaw,scale,g,dark,eye,tips,lift=.42,hairs=70,seed=3,pitch=0.):
    """tips: 8 foot targets in world space, order L1..L4,R1..R4. Knees rise above the back like a real spider's. Returns body frame helper."""
    rng=np.random.default_rng(seed); h.clear(); loc=np.array(loc,float); f=np.array([cos(yaw),sin(yaw),0.]); s=np.array([-sin(yaw),cos(yaw),0.]); up=np.array([0,0,1.]); f2=f*cos(pitch)+up*sin(pitch); u2=-f*sin(pitch)+up*cos(pitch); W=lambda a,b,c:loc+(f2*a+s*b+u2*c)*scale
    from mathutils import Matrix
    R=Matrix((f2,s,u2)).transposed().to_euler()
    ell(K,'ceph',W(.10,0,0),(.150*scale,.118*scale,.080*scale),g,R,56,lambda p,q:1+.05*cos(8*q)*sin(p)**3-.10*(cos(q)>.5)*0)
    ell(K,'headplate',W(.205,0,.022),(.075*scale,.075*scale,.060*scale),g,R,40)
    ell(K,'waist',W(-.055,0,.0),(.042*scale,.034*scale,.034*scale),dark,R,24)
    ell(K,'abd',W(-.265,0,.055),(.225*scale,.165*scale,.155*scale),g,R,96,lambda p,q:1+.018*cos(14*q)*sin(p)**2+.012*cos(26*p))
    for k in range(5): 
        a=-.40+.075*k; rr=sqrt(max(0,1-((a+.265)/.225)**2)); K.tube(f'band{k}',[W(a,.168*rr*sin(t),.055+.158*rr*cos(t)) for t in np.linspace(-1.9,1.9,60)],.0055*scale,dark)
    for k in(-1,1): seg(K,'spin',W(-.48,k*.022,.045),W(-.525,k*.03,.03),.016*scale,.006*scale,dark)
    for (a,b,c,r) in ((.268,.018,.052,.0155),(.250,.045,.055,.011),(.225,.030,.083,.010),(.215,.060,.070,.0095)):
        for k in(-1,1): ell(K,'eye',W(a,k*b,c),(r*scale,)*3,eye,seg_=20)
    for k in(-1,1):
        seg(K,'chel',W(.255,k*.026,-.005),W(.292,k*.03,-.062),.026*scale,.020*scale,g); seg(K,'fang',W(.292,k*.03,-.062),W(.283,k*.012,-.105),.011*scale,.002*scale,dark)
        P=[W(.22,k*.06,-.02),W(.30,k*.10,.015),W(.37,k*.085,-.03),W(.395,k*.06,-.085)]
        for i in range(3): seg(K,'palp',P[i],P[i+1],.017*scale,.014*scale,g)
    out=[]
    for i,t in enumerate(tips):
        k=1 if i<4 else -1; j=i%4; a=[.19,.12,.05,-.015][j]; hip=W(a,k*.085,-.012); t=np.array(t,float); d=t-hip; dh=d*[1,1,0]; L=np.linalg.norm(d); dh/=np.linalg.norm(dh)+1e-9
        cx=hip+dh*.05*scale; kn=hip+d*.36+up*lift*L*1.05; pt=hip+d*.46+up*lift*L*1.0; ti=hip+d*.78+up*lift*L*.40; mt=t+(ti-t)*.30+up*.012*scale
        P=[hip,cx,kn,pt,ti,mt,t]; q=[.030,.030,.027,.022,.0165,.0115,.0055]; leg(K,f'L{i}',P,[x*scale for x in q],g,dark,hairs/scale,rng); out.append(P)
    V=[];Fc=[]
    for a,b in h:
        d=b-a; u=np.cross(d,[.3,.5,.8]); u/=np.linalg.norm(u); w=np.cross(d,u)/np.linalg.norm(d); r=.0016*scale; i=len(V); V+=[a+u*r,a-(u*.5-w*.87)*r,a-(u*.5+w*.87)*r,b]; Fc+=[(i,i+1,i+3),(i+1,i+2,i+3),(i+2,i,i+3)]
    if V: K.mesh('hairs',V,Fc,g)
    return W,out
