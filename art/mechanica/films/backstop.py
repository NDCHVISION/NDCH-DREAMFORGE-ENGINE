"""BACKSTOP. Tons of steel fall toward a man's face and one worn catch stops them. The pin beside it is empty. He makes the second catch, fits it and goes home. The next time, his old one breaks and the new one holds, and the man underneath never knows.
Metres. Two toothed racks. The mark is the carrier bolted under the platform: each arm holds the pin for one pawl. Pawl angles are solved each frame so the nose lies on the rack."""
import numpy as np,os
from math import *
from clock import *
PIT=.090; PX=.246; L=.128; A0=1.12; DEP=.030; RX=PX+L*cos(A0)+.0015; Z0=2.55
OVER=L*(sin(acos((RX-DEP-PX)/L))-sin(A0))   # how far past a tooth the lift must rise before the catch can swing over it   # pitch, pin, pawl length, tooth root, tooth depth, pin height
SHOTS=[('face',0,74),('one',74,176),('fit',176,372),('both',372,436),('next',436,552),('shear',552,608),('catch',608,636),('fall',636,726),('holds',726,796),('above',796,900)]
SH=606; BK=590   # the old catch breaks at BK, on screen; the cut to the new one goes back a few frames, to the start of the same fall
S=lambda f:BK if f<608 else SH
DR=.045; LAND=SH+4; LATE=14   # the two racks are cut half a tooth apart, as real ones are: the load falls half a tooth and lands on the new catch. The broken nose reaches the floor LATE, after we have seen that
CAPS=[(['One','*held.*'],84,168,{'y':1555}),(['He fitted','*another.*'],250,346,{'y':1555}),(['The next man','never *knew.*'],658,724,{'y':300})]
SHUT={'face':.5,'fit':.4,'shear':.5}; BLEND=0
PULLS=[]
UP=1+(OVER+.004)/PIT
def rise(f):
    h=0.
    for p in PULLS:
        t=f-p
        if t<=0: continue
        h+=PIT*(1. if t>25 else (sm(0,20,t)*UP if t<=20 else UP-(UP-1)*((t-20)/5.)**2))
    return h
def H(f):
    """height of the platform above the tooth that holds it: falling at frame one, chattering over three teeth, then stopped"""
    if f<11: return .31*(1-(f/11.)**2)
    y=.006*exp(-(f-11)/5.)*abs(sin((f-11)*1.05))
    if f>=S(f): y+=-DR*min(1.,((f-S(f))/4.)**2)+(.013*exp(-(f-(S(f)+4))/4.)*abs(sin((f-(S(f)+4))*.95)) if f>(S(f)+4) else 0.)
    return y
def tilt(f): return 0. if f<S(f) else radians(1.2)*(1-exp(-(f-S(f))/3.))+(radians(1.3)*exp(-(f-(S(f)+4))/8.)*sin((f-(S(f)+4))*.9) if f>(S(f)+4) else 0.)
def base(f): return 0.
def follow(f): return 0.
def rack(z): u=(z/PIT)%1.; u=0. if u>.9995 or u<1e-4 else u; return RX-DEP*u   # inner face of the right rack at height z above a ledge
def pawl(f,off=0.):
    """angle below horizontal. Seated: nose on the ledge, back against the root. Climbing or slipping: nose riding the slope of the tooth it last held."""
    y=(H(f)+off)%PIT if (0<=f<11 or off) else None
    if off and f>=(S(f)+4): y=max(0.,H(f)+off)
    if y is None or y>PIT+OVER: return A0
    lo,hi=A0,1.45   # more angle = more tucked in; find where the nose just touches the slope
    g=lambda a:PX+L*cos(a)-(RX-DEP*cl((L*sin(A0)+y-L*sin(a))/PIT))
    for _ in range(40):
        m=(lo+hi)/2
        if g(m)>0: lo=m
        else: hi=m
    return hi
SWAP=dict(come=186,on=252,tap=276,drop=296)
def camera(f):
    s,a,b=shot(SHOTS,f); t=(f-a)/(b-a); w=wob(f)*.004; z=Z0
    if s=='face': k=kicks(f,[(11,.045)],6.); e=sm(20,74,f); return C((.33-.05*e+w[0]+k[0],.26+.05*e+k[1]*.3,.74+w[2]+k[2]),(-.09,.90,1.30+.03*e),25,k[1]*.5,.78,4.5)
    if s=='one': e=sm(.30,.80,t); return C((PX*(1-2*e)+.02+w[0]*.4,-.78,z-.075),(PX*(1-2*e)+.012*(1-2*e),0,z-.050),46,0,.76,4.)
    if s=='fit': e=sm(0,.35,t); return C((-.40+.10*t+w[0]*.6,-.88+.10*e,z-.005+w[2]*.5),(-.205,0,z-.035),50,0,.86-.09*e,4.)
    if s=='both': return C((-.06+.10*t+w[0],-1.46-.08*t,z-.20+w[2]),(0,0,z+.0),42,0,1.46,4.)
    if s=='next': e=sm(0,1,t); return C((1.70-.10*e+w[0]*1.5,.34-.06*e,.62+w[2]),(-.30,.92,1.22+.05*e),19.5,0,1.75,4.)
    if s=='shear': k=kicks(f,[(S(f),.030)],6.); return C((PX-.07+w[0]*.4+k[0],-.74+.05*t,z-.045+k[2]),(PX+.028,0,z-.055+k[2]*.6),46-2*t,k[1]*.6,.72,4.)
    if s=='catch': k=kicks(f,[((S(f)+4),.050)],5.); return C((-.205+w[0]*.4+k[0],-.66,z-.055+k[2]),(-PX-.018,0,z-.075+k[2]*.5),47,k[1]*.6,.66,4.)
    if s=='fall': return C((.80+w[0],.13,.085),(.06,.66,.37),23,0,.40,5.6)
    if s=='above': e=sm(0,1,t); return C((.55-.25*e+w[0],-3.10+.25*e,.95+.45*e+w[2]),(.02,.45,1.62+.25*e),22,0,3.4,5.6)
    k=kicks(f,[(S(f),.0)],6.); e=ss(.25,1.,t); return C((-.24*(1-e)+.10*e+w[0],-.70-.90*e,z-.02-.20*e),(-.215*(1-e),0,z-.045+.02*e),46-4*e,0,.70+.92*e,4.)
def look(f,x): return dict(ex={'above':1.9,'face':1.75,'next':2.15,'fall':2.2,'one':1.1,'shear':1.15}.get(x.s,1.05),bloom=.42,thr=1.15,tint=(1.,.84,.62),ca=.0008,streak=.12,grade=(.95,1.,1.06),sharp=.2)
def start(): return None
def air(f,x):
    x.fog(.020 if x.s in('next','face','above') else .010,.10,0,22,.8,.8,(.04,.03),(.009,.012,.017),(.050,.062,.080),(.2,.9,.3),4)
    if x.s in('next','face','fall','above'): x.shaft((.9,1.1,4.6),(-.25,-.35,-1.),5.,.25,.9,(.055,.070,.095),.35)
    r=np.random.default_rng(3); n=260
    for land,sg in ((11,1),(S(f),1),((S(f)+4),-1)):   # sparks off the tooth that takes it
        t=f-land
        if 0<=t<26 and x.s in('face','shear','catch','holds'):
            p0=np.array([sg*(RX-.012),-.004,Z0-L*sin(A0)-DR*(sg<0)]); sp=r.uniform(.25,1.5,(n,1)); v=(r.normal(size=(n,3))*[.018,.012,.016]+[-.012*sg,-.010,.014])*sp; P=lambda u:p0+v*u+np.c_[0*v[:,:2],-.0032*u*u*np.ones(n)]; e=np.exp(-t/r.uniform(1.5,10,n)); x.dust(P(t),P(max(0,t-.45)),np.stack([3.*e,1.35*e,.35*e],1)*7,r.uniform(.00025,.0008,n)*(1 if x.s!='face' else 3),x.c['foc'],.004,.001,.02)
    if x.s=='face' and f>=9:   # rust, straight down into his eyes
        m=900; q=r.uniform([-.55,.40,2.35],[.45,1.25,2.75],(m,3)); d=r.uniform(9,26,m); u=np.clip(f-d,0,None); z=q[:,2]-.0036*u*u*r.uniform(.55,1.,m); k=(u>0)&(z>.1); Q=np.c_[q[:,0]+.0012*u*r.normal(size=m),q[:,1]+.0012*u*r.normal(size=m),z]; x.dust(Q,Q+np.c_[0*u,0*u,np.minimum(.0072*u,.10)],np.tile([.50,.27,.13],(m,1))*k[:,None],r.uniform(.0006,.0022,m),x.c['foc'],.004,.001,.02)
    if x.s in('shear','catch','holds') and f>=S(f):
        m=260; q=r.uniform([-.42,-.05,Z0+.06],[.46,.12,Z0+.36],(m,3)); d=r.uniform(0,18,m); u=np.clip(f-S(f)-d,0,None); z=q[:,2]-.0009*u*u*r.uniform(.3,1.,m)-.0015*u; Q=np.c_[q[:,0]+.0009*u*r.normal(size=m),q[:,1],z]; x.dust(Q,Q+[0,0,.004],np.tile([.42,.24,.12],(m,1))*(u>0)[:,None],r.uniform(.0004,.0014,m),x.c['foc'],.004,.001,.02)
    m=500; p=r.uniform([-2,-4,0],[2,2,4.2],(m,3)); v=r.normal(0,.0012,(m,3)); Q=p+v*f; Q[:,2]=(Q[:,2]-.0006*f)%4.2; x.dust(Q,Q-v,np.tile([.45,.55,.68],(m,1))*r.uniform(.02,.14,(m,1)),np.full(m,.0013),x.c['foc'],.010,.02,.15)
def build(K):
    global PLAT,OLD,NEW,MAN,HND,CH,STUMP,BIT,MAN2
    import bpy
    from cast import Actor,Clip,stand,clothmat
    import dress as D
    from figure import eul,nrm,rot,BI
    r=np.random.default_rng(7)
    paint=K.mat('paint',lambda t:(lambda p:(lambda n,s,e:dict(col=t.mix(t.ramp(t.add(n,t.mul(s,.35)),.62,.74),t.mix(n,(.052,.064,.076),(.090,.106,.122)),(.115,.066,.044)),ro=t.add(.38,t.mul(s,.35)),met=0.,nor=t.bump(t.add(t.mul(n,.6),t.mul(s,.5)),.35,.004)))(t.noise(p,3.4,7,.62),t.noise(p,21.,5),0))(t.pos()))
    iron=K.mat('iron',lambda t:(lambda p,n:dict(col=t.mix(t.ramp(n,.48,.72),(.052,.050,.050),(.17,.072,.032)),met=t.m('SUBTRACT',.9,t.mul(t.ramp(n,.48,.72),.7)),ro=t.add(.34,t.mul(n,.35)),nor=t.bump(t.add(t.noise(p,40.,5),t.mul(n,.5)),.4,.003)))(t.pos(),t.noise(t.pos(),5.,7,.65))); worn=K.mat('worn',lambda t:dict(col=(.40,.39,.385),met=1.,ro=t.add(.27,t.mul(t.noise(t.a('Mapping',{'Vector':t.pos(),'Scale':(1.,60.,1.)}).outputs[0],9.,4),.30)),nor=t.bump(t.noise(t.pos(),120.,3),.25,.0006)))
    fresh=K.mat('fresh',lambda t:dict(col=(1.,.62,.22),met=1.,ro=t.add(.24,t.mul(t.noise(t.pos(),60.,4),.12)),nor=t.bump(t.noise(t.a('Mapping',{'Vector':t.pos(),'Scale':(1.,1.,24.)}).outputs[0],20.,3),.15,.0006))); oldm=K.mat('oldm',lambda t:dict(col=t.mix(t.ramp(t.noise(t.pos(),26.,6),.44,.62),(.34,.32,.30),(.15,.070,.035)),met=.85,ro=t.add(.26,t.mul(t.noise(t.pos(),44.,4),.4)),nor=t.bump(t.noise(t.pos(),70.,5),.6,.0015))); gm=K.gold('carrier',tone=(.40,.42,.45),dark=(.12,.13,.15),ro=.34,scale=4.,brush=.5,age=.12)
    grease=K.mat('grease',lambda t:dict(col=(.030,.018,.008),ro=.10,coat=1.,cr=.05,nor=t.bump(t.noise(t.pos(),70.,5),.8,.002)))
    # ---- columns with the racks cut into them
    n=60; z0=-.9
    for sg in(1,-1):
        V=[];Fc=[];P=[]
        for k in range(n): z=Z0-L*sin(A0)+(k-28)*PIT; z-=DR*(sg<0); P+=[(RX,z),(RX-DEP,z+PIT-.0012)]   # ledge at z from the root, ramp in to the tip just below the next ledge
        P=[(p[0],p[1]) for p in P]; out=[(RX+.075,P[-1][1]),(RX+.075,P[0][1])]
        c=bpy.data.curves.new('rack','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=.030; c.bevel_depth=.0014; c.bevel_resolution=2; Q=P+out; q=c.splines.new('POLY'); q.points.add(len(Q)-1); [setattr(q.points[i],'co',(sg*x,z,0,1)) for i,(x,z) in enumerate(Q)]; q.use_cyclic_u=True; c.materials.append(worn); o=bpy.data.objects.new('rack',c); K.COL.objects.link(o); o.rotation_euler=(pi/2,0,0)
        K.box('col',(.17,.22,6.2),paint,.008,2,org=(0,0,3.1)).location=(sg*(RX+.150),.06,-.3)
        for zz in np.arange(.2,5.6,.42): 
            for yy in(-.052,): b=K.lathe('bolt',[(0,.012),(.013,.012),(.015,.009),(.015,0)],iron,6,0); b.rotation_euler=(pi/2,0,0); b.location=(sg*(RX+.105),yy,zz)
    # ---- platform, its load, chains
    PLAT=bpy.data.objects.new('plat',None); K.COL.objects.link(PLAT); up=.36
    for x in(-.88,.0,.88): b=K.box('beam',(.10,2.3,.16),paint,.006,2); b.location=(x,.95,up+.09); b.parent=PLAT
    for y in(-.02,1.0,2.02): b=K.box('beam2',(1.95,.12,.18),paint,.006,2); b.location=(0,y,up+.10); b.parent=PLAT
    b=K.box('deck',(2.1,2.4,.03),iron,.004,2); b.location=(0,.95,up+.20); b.parent=PLAT
    for i in range(5):
        for j in range(5):
            for kk in range(4-(i==4)):
                b=K.box('ingot',(.34,.42,.17),iron,.022,3); b.location=(-.74+.37*i+r.normal()*.008,.10+.44*j+r.normal()*.008,up+.305+.178*kk); b.rotation_euler=(0,0,r.normal()*.018); b.parent=PLAT
    CH=bpy.data.objects.new('chain',None); K.COL.objects.link(CH)
    for x in(-.90,.90):
        for y in (.02,1.9):
            for q in range(40):
                o=K.ring('link',.026,[(.0065*cos(a),.0065*sin(a)) for a in np.linspace(0,2*pi,8,endpoint=False)],iron,20); o.scale=(1,1.5,1); o.rotation_euler=(pi/2,0,pi/2*(q%2)); o.location=(x+.17*np.sign(x)*-1*sin(pi*q/26.),y-.14*sin(pi*q/19.),up+.25+.066*q); o.parent=PLAT   # slack: nothing is holding it up but the catch
    # ---- the carrier. Arms end under the pins; the stem is bolted to the front beam through a plate.
    EH=.50; s8=EH/8; pinz=.0; ez=pinz+.33*s8+.030; e=K.emblem('mark',EH,gm,.034); e.location=(0,-.010,ez); e.parent=PLAT
    pl=K.box('plate',(.40,.030,.40),iron,.005,2); pl.location=(0,.040,ez+4.0*s8-.14); pl.parent=PLAT; pl=K.box('hanger',(.12,.030,.5),iron,.005,2); pl.location=(0,.062,ez+.05); pl.parent=PLAT
    for x,z in ((-.13,.05),(.13,.05)): b=K.lathe('cb',[(0,.016),(.014,.016),(.017,.012),(.017,0)],iron,6,0); b.rotation_euler=(pi/2,0,0); b.location=(x,.024,ez+4.0*s8-.02+z); b.parent=PLAT
    for sg in(1,-1):
        lug=K.lathe('lug',[(0,-.030),(.030,-.030),(.032,-.026),(.032,.030),(0,.030)],gm,40,0); lug.rotation_euler=(pi/2,0,0); lug.location=(sg*PX,.022,0); lug.parent=PLAT
        pin=K.lathe('pin',[(0,-.058),(.0095,-.058),(.0115,-.054),(.0115,.04),(0,.04)],worn,32,0); pin.rotation_euler=(-pi/2,0,0); pin.location=(sg*PX,.0,0); pin.parent=PLAT
        K.tube('web',[(sg*PX,.020,0),(sg*PX*.98,.018,.05)],.018,gm).parent=PLAT
    K.mover(PLAT,lambda f:K.M((0,0,Z0+H(f)),K.ax((0,1,0),tilt(f)+1e-9)))
    # ---- the pawls: profile in x-z, pin at the origin, nose along +x
    def mk(name,m,chip):
        hub=[(.027*cos(a),.027*sin(a)) for a in np.linspace(radians(70),radians(290),26)]; nose=[(.055,-.0165),(L-.018,-.0125),(L-.004,-.0105),(L+.0005,-.0060),(L,.0035),(L-.006,.0120),(.060,.0175)]
        if chip: nose=[(.055,-.0165),(L-.028,-.0125),(L-.019,-.0060),(L-.009,-.0085),(L-.001,-.0045),(L-.0015,.0020),(L-.010,.0095),(.060,.0165)]
        Q=hub+nose; c=bpy.data.curves.new(name,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=.0125; c.bevel_depth=.0018; c.bevel_resolution=3
        for S_ in (Q,[(.0120*cos(a),.0120*sin(a)) for a in np.linspace(0,2*pi,30,endpoint=False)]): q=c.splines.new('POLY'); q.points.add(len(S_)-1); [setattr(q.points[i],'co',(x,y,0,1)) for i,(x,y) in enumerate(S_)]; q.use_cyclic_u=True
        c.materials.append(m); o=bpy.data.objects.new(name+'_c',c); K.COL.objects.link(o); o.rotation_euler=(pi/2,0,0); em=bpy.data.objects.new(name,None); K.COL.objects.link(em); o.parent=em; k=K.tube(name+'tab',[(-.014,-.004,.016),(-.030,-.012,.038)],.0065,m); k.parent=em; return em
    OLD=mk('old',oldm,True); NEW=mk('new',fresh,False)
    def bit(name,Q,hole):
        c=bpy.data.curves.new(name,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=.0125; c.bevel_depth=.0014; c.bevel_resolution=2
        for S_ in [Q]+([[(.0120*cos(a),.0120*sin(a)) for a in np.linspace(0,2*pi,30,endpoint=False)]] if hole else []): q=c.splines.new('POLY'); q.points.add(len(S_)-1); [setattr(q.points[i],'co',(x,y,0,1)) for i,(x,y) in enumerate(S_)]; q.use_cyclic_u=True
        c.materials.append(oldm); o=bpy.data.objects.new(name+'_c',c); K.COL.objects.link(o); o.rotation_euler=(pi/2,0,0); em=bpy.data.objects.new(name,None); K.COL.objects.link(em); o.parent=em; return em
    jag=[(.064,-.0160),(.070,-.0095),(.062,-.0040),(.071,.0030),(.065,.0095),(.069,.0172)]
    STUMP=bit('stump',[(.027*cos(a),.027*sin(a)) for a in np.linspace(radians(70),radians(290),26)]+jag,True); BIT=bit('bit',[(L-.028,-.0125),(L-.019,-.0060),(L-.009,-.0085),(L-.001,-.0045),(L-.0015,.0020),(L-.010,.0095)]+[(x+.002,y) for x,y in jag[::-1]],False)
    FL=np.array([.515,.300,.0125])   # where the broken nose ends up: beside his knee
    def bitp(f):
        t=f-S(f)-(LATE if f>=636 else 0); A=np.array([PX,-.018,Z0]); 
        if t<=0: return K.M(tuple(A),K.ax((0,1,0),A0))
        T_=sqrt(2*(Z0-FL[2])/.0109); 
        if t<T_: q=t/T_; p=A*(1-q)+np.array([FL[0]+.16,FL[1]-.10,0])*q; p[2]=Z0-.5*.0109*t*t; return K.M(tuple(p),K.ax((.35,1,.2),A0+.62*t))
        u=t-T_; h=.055*abs(sin(u*.30))*exp(-u/7.); g=1-exp(-u/7.); p=np.array([FL[0]+.16*(1-g),FL[1]-.10*(1-g),FL[2]+h]); return K.M(tuple(p),K.ax((1,0,0),pi/2)@K.ax((0,0,1),.6+2.2*g))
    K.mover(BIT,bitp); K.mover(STUMP,lambda f:(lambda t:K.M((PX,-.018,Z0+H(f)),K.ax((0,1,0),A0+(1.95-A0)*(1-exp(-t/5.)*cos(t*.55)) if t>0 else A0)))(f-S(f)))
    def oldp(f): return K.M((PX,-.018,Z0+H(f)),K.ax((0,1,0),pawl(f)))
    def newp(f):
        a=pawl(f,DR) if f>=SWAP['drop']+4 else .30; z=Z0+H(f)
        if f<176: return K.M((0,3,-3))
        q=1-sm(SWAP['come'],SWAP['on'],f); tp=.010*(1-sm(SWAP['on'],SWAP['tap'],f)); 
        if SWAP['drop']<=f<SWAP['drop']+4: a=.30+(pawl(f,DR)-.30)*((f-SWAP['drop'])/4)**2
        elif f<SWAP['drop']: a=.30
        return K.M((-PX-.14*q,-.018-tp-.26*q,z-.10*q),K.ax((0,0,1),pi)@K.ax((0,1,0),a))
    # the left pawl is the right one turned about the vertical, so the same angle works
    K.mover(OLD,oldp); K.mover(NEW,newp)
    # after the swap the left pawl carries the lift, and the loop's first frame hands over to the right one off camera
    # ---- pit
    conc=K.stone('conc',(.046,.050,.056),(.13,.142,.155),.86,.5,.45,world=True,dist=.02); K.box('floor',(9,9,.2),conc,0,org=(0,0,-.1)); 
    for i in range(6): K.box('bw',(6,.3,1.1),conc,.02,2,org=(0,.15,.55)).location=(0,2.75,1.12*i)
    for sg in(-1,1): K.box('sw',(.3,9,7),conc,.02,2).location=(sg*2.5,0,3.4)
    for zz in (.9,1.05): K.tube('pipe',[(-2.3,2.55,zz),(2.3,2.55,zz)],.035,iron)
    K.box('pump',(.34,.26,.24),paint,.02,3).location=(.02,.34,.12); K.lathe('flange',[(0,0),(.10,0),(.10,.03),(.06,.035),(.06,.10),(.085,.105),(.085,.13),(0,.13)],iron,40,.004).location=(.02,.34,.24); 
    for q in range(6): b=K.lathe('fb',[(0,.014),(.010,.014),(.012,0)],worn,6,0); b.location=(.02+.071*cos(q*pi/3),.34+.071*sin(q*pi/3),.37)
    lad=K.mat('lad',lambda t:dict(col=t.mix(t.noise(t.pos(),7.,6),(.20,.125,.060),(.34,.22,.11)),ro=.75,nor=t.bump(t.noise(t.a('Mapping',{'Vector':t.pos(),'Scale':(14.,14.,1.)}).outputs[0],6.,5),.5,.003))); la,lb=np.array([-.98,-.95,0.]),np.array([-.80,-.16,2.95])
    for sx in(-.19,.19): K.tube('rail',[tuple(la+[sx,0,0]),tuple(lb+[sx,0,0])],.024,lad)
    for q in np.arange(.09,.98,.092): c_=la+(lb-la)*q; K.tube('rung',[tuple(c_+[-.20,0,0]),tuple(c_+[.20,0,0])],.015,lad)
    # ---- the man underneath
    ov=clothmat(K,'overall',(.030,.045,.070),(.060,.085,.125),.9,.2); sh=clothmat(K,'under',(.30,.27,.22),(.42,.38,.31),.95,.15); lea=K.mat('lea',lambda t:dict(col=t.mix(t.noise(t.pos(),18.,4),(.030,.017,.010),(.085,.048,.028)),ro=.5)); hr=K.mat('hair',lambda t:dict(col=(.020,.011,.006),ro=.55,nor=t.bump(t.noise(t.pos(),220.,3),.8,.003))); helm=K.mat('helm',lambda t:dict(col=t.mix(t.ramp(t.noise(t.pos(),9.,5),.5,.75),(.42,.44,.46),(.22,.21,.20)),ro=.35,coat=.3))
    wr=np.array([.02+.071,.34,.392])
    def kneel(b):
        b.reset((-.04,1.02,0),rot((0,0,1),0)); b.loc=np.array([-.10,.98,0.]); b.fk(); hip=b.j('pelvis.L')[2]; b.loc[2]=.50-hip; b.set(root=(10,0,0),spine05=(14,0,0),spine04=(10,0,0),spine03=(12,0,4),spine02=(10,0,4),neck01=(8,0,0),neck02=(6,0,-4),head=(10,0,-6)); b.fk(); an=b.h[BI['foot.L']][2]+D.SOLE*b.H/1.7
        b.leg('L',[.10,.60,an],pole=(.25,-1,.8),foot=eul(0,0,10)); b.leg('R',[-.20,1.32,.10],pole=(-.15,-1,-.35),foot=eul(62,0,0))
        b.arm('R',wr+np.array([-.20,.10,.075]),pole=(-.9,.5,-.4),hand=((.25,-.35,-.9),(.88,-.45,-.08))); b.curl('R',(62,64,66,68),thumb=(30,-10,30)); b.arm('L',[.18,.40,.36],pole=(.9,.5,-.5),hand=((-.3,0,-.95),(-.35,-.9,-.1))); b.curl('L',(20,22,26,30),spread=6,thumb=(6,-10,8)); return b
    MAN=Actor(K,'worker',1.80,'fair',kneel); MAN.garment('shirt',sh,ease=.024,smooth=34,hem=.05,sleeve=.45,stiff=2.5,mass=.25,cuffs=False); MAN.collar(sh,h=.03,flare=.1,fall=.3); MAN.garment('pants',ov,ease=.030,leg=.95,top=.17); MAN.belt(ov,h=.05); MAN.boots(lea,shaft=.7); MAN.hair(hr,vol=.012,noise=.003,line=-.01)
    MAN2=Actor(K,'novice',1.76,'deep',kneel); ov2=clothmat(K,'overall2',(.050,.052,.056),(.095,.098,.105),.9,.2); MAN2.garment('shirt',ov2,ease=.024,smooth=34,hem=.05,sleeve=.80,stiff=2.5,mass=.25,cuffs=False); MAN2.collar(ov2,h=.03,flare=.1,fall=.3); MAN2.garment('pants',ov2,ease=.030,leg=.95,top=.17); MAN2.belt(lea,h=.04); MAN2.boots(lea,shaft=.7); MAN2.body(); MAN2.coils(K.mat('hair2',col=(.010,.008,.007),ro=.55),N=24000,L=.010,r=.0014,line=-.016,wire=.00015,seed=5); MAN2.home=MAN2.b.snap(); MAN2.wr=wr; MAN2.sg=-1
    b=MAN.b; u=b.H/1.7; hc=b.h[BI['head']]; top=b.v0[:,2].max(); c=np.array([0,hc[1]-.003,top-.085*u]); V=[];n1,n2=48,14
    for i in range(n2+1):
        p=pi/2*i/n2
        for j in range(n1): a=2*pi*j/n1; rr=1+(.10 if i==n2 else 0)+(.16*max(0,-sin(a))**3 if i==n2 else 0); V.append(c+np.array([.100*rr*sin(p)*cos(a),.122*rr*sin(p)*sin(a),.112*cos(p)])*u)
    o=K.mesh('helmet',D.s_carry(b,BI['head'],np.array(V)),[(i*n1+j,(i+1)*n1+j,(i+1)*n1+(j+1)%n1,i*n1+(j+1)%n1) for i in range(n2) for j in range(n1)],helm,60); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=.004; MAN.rigid(o,'head'); MAN.body(); MAN.home=b.snap()
    MAN.S=K.tube('spanner',[(0,0,0),(-.24,.10,.012)],.0095,worn); hd=K.lathe('sph',[(0,-.012),(.021,-.012),(.021,.010),(0,.010)],worn,24,0); hd.parent=MAN.S; hd.location=(0,0,0); MAN.S.location=tuple(wr+np.array([0,0,.004])); MAN.wr=wr
    # ---- his arms at the carrier, seen from the front
    def fitp(b):
        b.reset((0,0,0),rot((0,0,1),pi)); b.fk(); b.loc=np.array([-.50,-.46,Z0+0.-.20])-b.j('upperarm01.L'); b.fk(); b.arm('R',b.j('upperarm01.R')+np.array([.05,-.12,-.46])); g=np.array([-PX+.010,-.040,Z0+0.+.036]); b.pinch('L',g,nrm((.30,.55,-.72)),nrm((.62,.72,.18)),pole=(-.7,-.2,-1.),curl=((38,40,14),(42,44,16),(50,50,22),(56,54,28)),gap=.013); return b
    HND=Actor(K,'mason',1.78,'fair',lambda b:(b.slimhands(1.13),fitp(b))[1]); b=HND.b
    HND.skin=K.mat('glove',lambda t:(lambda q:dict(col=t.mix(t.ramp(t.noise(q,26.,5),.38,.66),(.150,.088,.046),(.245,.150,.080)),ro=t.add(.55,t.mul(t.noise(q,60.,3),.3)),spec=.35,sh=.1,nor=t.bump(t.add(t.add(t.mul(t.noise(q,55.,4),1.),t.mul(t.a('TexVoronoi',{'Vector':q,'Scale':520.}).outputs[0],.35)),t.mul(t.noise(t.mul3(q,(1.,1.,4.)) if hasattr(t,'mul3') else q,24.,3),1.2)),.55,.0028)))(t.a('Attribute',attribute_name='rest').outputs['Vector'])); print('fit grip miss mm',round(b.miss*1000,2)); HND.off=(b.j('wrist.L')-np.array([-PX+.010,-.040,Z0+0.+.036]),b.G[BI['wrist.L']].copy()); HND.garment('coat',sh,ease=.020,sleeve=.90,smooth=22,stiff=3.,frames=26,arms=True,cuffs=False); HND.body(hide=('spine','pelvis','upperleg','lowerleg','foot','toe','clavicle','shoulder01','breast','head','neck','upperarm'),eyes=False,sub=2); HND.K=b.snap(); b.curl('L',((12,16,10),(18,22,14),(24,28,18),(30,32,20)),spread=5); b.curl_thumb('L',8,-20,6); HND.O=b.snap(); b.load(HND.K)
    b.fk(); b.loc=b.loc+np.array([.46,-.50,Z0+0.-.24])-b.j('upperarm01.R'); b.fk(); b.arm('L',b.j('upperarm01.L')+np.array([-.05,-.12,-.46])); gr=np.array([PX-.010,-.040,Z0+0.+.036]); b.pinch('R',gr,nrm((-.30,.55,-.72)),nrm((-.62,.72,.18)),pole=(.7,-.2,-1.),curl=((38,40,14),(42,44,16),(50,50,22),(56,54,28)),gap=.013); print('take grip miss mm',round(b.miss*1000,2)); HND.R=b.snap(); HND.offR=(b.j('wrist.R')-gr,b.G[BI['wrist.R']].copy()); b.load(HND.K)
    # ---- light: a caged lamp above, spill from the shaft, the lamp he works by
    K.area('shaft',(1.0,1.6,5.4),(0,.2,1.5),.9,560,(.66,.82,1.)); K.area('keyc',(-1.5,-1.7,Z0+.95),(0,0,Z0+.2),.45,34,(.74,.86,1.),.9); K.area('kick',(1.6,-.9,Z0-.7),(.1,0,Z0),.5,22,(.55,.74,1.)); K.area('kick2',(-.2,-1.3,Z0+.75),(-PX,0,Z0),.5,9,(1.,.72,.42)); K.area('facel',(.5,.05,1.75),(-.08,.85,1.2),.35,7,(.66,.82,1.)); lp=(.62,-.16,.42); K.point('work',lp,34,(1.,.70,.38),.05,True); bl=K.lathe('bulb',[(0,-.04),(.028,-.02),(.030,.02),(.012,.05),(0,.055)],K.emit('bulb',(1.,.72,.40),14.),20,0); bl.location=lp; bl.visible_shadow=False
    for q in range(6): a=q*pi/3; K.tube('cage',[(lp[0]+.012*cos(a),lp[1]+.012*sin(a),lp[2]+.07),(lp[0]+.045*cos(a),lp[1]+.045*sin(a),lp[2]+.02),(lp[0]+.045*cos(a),lp[1]+.045*sin(a),lp[2]-.03),(lp[0]+.01*cos(a),lp[1]+.01*sin(a),lp[2]-.07)],.0022,iron)
    K.tube('lstand',[(lp[0],lp[1],lp[2]-.07),(lp[0],lp[1],.02)],.008,iron); K.lathe('lbase',[(0,.02),(.09,.018),(.095,0)],iron,32,0).location=(lp[0],lp[1],0); K.area('front',(-1.2,-3.6,1.4),(0,.6,.9),1.4,20,(.62,.80,.82),glossy=False)
    global LM; LM=K.area('manl',(-.05,-1.1,1.25),(0,.75,.55),.25,26,(1.,.76,.48))
    K.world(lambda t,x,y,z:((.010,.014,.014,1),(.003,.004,.004,1)))
def pose(K,f):
    from figure import eul,rot
    s,a,b=shot(SHOTS,f); m1=s=='face'; m2=s in('next','fall','above'); MAN.show(m1); MAN2.show(m2); MAN.S.hide_render=not(m1 or m2)
    for o in MAN.S.children: o.hide_render=MAN.S.hide_render
    def vis(e,on):
        for o in e.children_recursive: o.hide_render=not on
    vis(OLD,f<S(f)); vis(STUMP,f>=S(f)); vis(BIT,f>=S(f)); vis(NEW,f>=176)
    if m1:   # it stops. He has already thrown his arm up; then he finds out he is alive
        q=MAN.b.load(MAN.home); u=ss(-7,6,f); d=sm(34,66,f); q.set(spine05=q.R[BI_('spine05')]@eul(-16*u,0,0),spine03=q.R[BI_('spine03')]@eul(-16*u,0,0),spine02=q.R[BI_('spine02')]@eul(-10*u,0,0),neck01=q.R[BI_('neck01')]@eul(-16*u,0,0),neck02=q.R[BI_('neck02')]@eul(-12*u,0,3),head=q.R[BI_('head')]@eul(-14*u-3*sin(f*1.1)*exp(-max(0,f-11)/8.)*(f>11),0,4)); q.fk()
        sh=q.j('upperarm01.R'); up=sh+np.array([-.20,-.22,.44]); lo=sh+np.array([-.10,-.36,.02]); r0=q.j('wrist.R').copy(); g=r0*(1-u)+(up*(1-d)+lo*d)*u; q.arm('R',g,pole=(-.9,.2,-.6),hand=q.handrot('R',np.array([.05,-.35,.95]),np.array([.35,-.70,.55]))); q.arm('L',np.array([.18,.40,.36])*(1-u)+np.array([.26,.80,.52])*u,pole=(.9,.5,-.3),hand=q.handrot('L',np.array([-.3,0,-.95]),np.array([-.2,-.9,-.3]))); q.curl('R',(14,16,18,22),spread=9,thumb=(4,-14,6))
        bl=max(0,1-abs(f-13)/4.)+.9*max(0,1-abs(f-27)/3.)+max(0,1-abs(f-44)/3.); q.fw=dict(eyeWide=.95*u*(1-.5*d),browInnerUp=.7*u,jawOpen=.42*u*(1-.6*d)+.08*d,eyeBlink=min(1.,bl),mouthPress=.0); MAN.pose()
    if m2:
        q=MAN2.b.load(MAN2.home); th=.34*sin(f*.13)+.08*sin(f*.26); c=MAN2.wr; w0=np.array([-.20,.10,.075]); R=rot((0,0,1),th); q.arm('R',c+R@w0,pole=(-.9,.5,-.4),hand=R@q.handrot('R',np.array([.25,-.35,-.9]),np.array([.88,-.45,-.08]))); q.set(spine02=q.R[BI_('spine02')]@eul(3.2*sin(f*.13),0,3.*sin(f*.13)),head=q.R[BI_('head')]@eul(4*sin(f*.26),0,3*sin(f*.13))); q.fw=dict(eyeSquint=.3,browDown=.2,mouthPress=.2); MAN2.pose(); MAN.S.rotation_euler=(0,0,th)
    LM.data.energy=26. if s=='above' else 0.
    h=s=='fit'; HND.show(h)
    if h:
        q=HND.b; z=Z0+H(f); e=1-sm(SWAP['come'],SWAP['on'],f); tp=.010*(1-sm(SWAP['on'],SWAP['tap'],f)); go=sm(SWAP['drop']+6,SWAP['drop']+44,f); g=np.array([-PX+.010,-.040-tp,z+.036])+np.array([-.14,-.26,-.10])*e+np.array([-.10,-.24,-.12])*go; rel=sm(SWAP['drop']-7,SWAP['drop'],f); q.load(HND.K); letgo(q,rel); q.arm('L',g+HND.off[0]+np.array([-.012,-.040,.012])*rel,pole=(-.7,-.2,-1.),hand=HND.off[1]); HND.pose()
def letgo(q,k):
    # the fingers open first, and only then does the pawl fall
    if k<=0: return
    from scipy.spatial.transform import Rotation as Ro,Slerp
    for i in range(1,6):
        for j in range(1,4):
            n=BI_(f'finger{i}-{j}.L'); q.R[n]=Slerp([0,1],Ro.from_matrix([HND.K[0][n],HND.O[0][n]]))(k).as_matrix()
def BI_(n):
    from figure import BI
    return BI[n]
def score(M):
    """A yard at night: a real anvil for the tons, a ratchet for the teeth, an iron drum bowed for the strain. High in the shaft something hollow knocks as it swings, and closes in as the old catch tires. One note on a tenor saxophone, once, over a man who will never know. No tune: a tune tells people what to feel (both reviewers, Jan 1)."""
    import real as R
    q=np.random.default_rng(3); SR=M.SR; P=lambda x,f,g,pan=0,w=.3:M.put(x,f,g,pan,w); SX='Tenor Saxophone'
    def slam(f,g=1.): P(R.hit('Anvil','Hit1_v3',-19,0,3.2,None,None,1.5),f,1.15*g,0,.45); P(R.hit('Brake Drum','Drum2_Hammer1_v2',-14,0,1.6),f,.85*g,.15,.4); P(R.hit('Bass Drum 1','_v7_rr1',-7,0,1.4),f,1.0*g,0,.4)
    for i,f in enumerate((1,4.3,7.4)): P(R.hit('Anvil','Hit3_v3',-15-2*i,0,.20,None,1800,.12),f,1.0,.2,.3); P(R.hit('Ratchet','Ratchet2_Fast',-10,0,.12),f,.5,.2,.3)
    slam(11,1.15); slam(LAND,1.35); P(R.hit('Bass Drum 1','_v7_rr2|_v7',-14,0,2.6,None,140,1.5),11,1.25,0,.4); P(R.hit('Bass Drum 1','_v7',-14,0,2.6,None,140,1.5),LAND+.2,1.4,0,.4); P(R.hit('Anvil','Hit2_v3',-12,0,.7,None,2200,.5),BK,1.25,.2,.35); P(R.hit('Cajon','hit1_fff',4,0,.3,None,5200,.2),BK-.1,1.35,.1,.3); P(R.hit('Bass Drum 1','_v7_rr1',-15,1,1.9,None,130,1.2),BK,1.35,0,.4); P(R.hit('Brake Drum','Bowed',-27,1,.62,34,600,.3),BK+4,1.0,0,.4); P(R.hit('Slapstick','',-9,0,.3),BK-.2,.95,.2,.3) if R.glob.glob(R.ROOT+'/**/Slapstick/*.wav',recursive=True) else None
    for b in(0,LAND-5):
        for k in range(13): f=b+17+k*3.1+4*q.random(); P(R.hit('Shaker, Small','',-12+8*q.random(),k,.09,500,3200,.06),f,.30*(1-k/15),q.uniform(-.6,.6),.5)      # rust and small parts
    strain=lambda f,s_,g,d=1.9:P(R.hit('Brake Drum','Drum1_Bowed',s_,0,d,60,1400,.7),f,g,0,.45); strain(18,-17,.62); strain(556,-19,.38,1.6); strain(LAND+8,-15,.60)
    for f,g in((24,.16),(52,.12)): u=M.tt(.8); P(M.bp(q.normal(size=len(u)),420,2200)*np.sin(pi*u/.8)**1.6,f,g,0,.15)      # he breathes
    # the shaft: something hollow and heavy a long way up, knocking as it swings. It closes in as the old catch tires, and stops dead when it goes
    def knock(f,g,s_=0,pan=0): P(R.hit('Slit Drum','',-19+s_,int(f)%3,.9,None,700,.5),f,g,pan,.5); P(R.hit('Brake Drum','Drum2_YarnM|Drum1_YarnM',-22+s_,int(f)%2,1.1,None,520,.6),f+.4,g*.8,-pan,.5); P(R.hit('Bass Drum 2','hit_',-12,int(f)%2,.6,None,120,.4),f,g*.55,0,.25)
    f=34.; k=0
    while f<BK-3:
        gap=float(np.interp(f,[34,250,440,BK-60,BK],[31,29,26,16,8])); g=float(np.interp(f,[34,110,180,300,440,BK-60,BK],[.62,.50,.42,.42,.55,.85,1.0]))
        knock(f,g*(1 if k%2==0 else .68),(0,3)[k%2],(-.25,.25)[k%2]); f+=gap+q.normal()*.7; k+=1
    for f,s_,g,d in((60,-24,.55,2.2),(150,-26,.42,2.4),(430,-25,.50,2.2),(500,-23,.62,2.2),(545,-19,.80,1.9),(575,-15,.95,1.1)): P(R.hit('Brake Drum','Bowed',s_,int(f)%2,d,34,800,.5),f,g,q.uniform(-.3,.3),.45)      # steel under load, climbing
    for f in(BK-22,BK-15,BK-9.5,BK-5.5,BK-3): P(R.hit('Claves','',-10-int(f)%3,0,.05,300,2600,.03),f,.50,.2,.3)      # it starts to tick
    # one held
    for f,s_,g in((120,-19,.34),(148,-21,.26)): P(R.hit('Anvil','Hit1_v1',s_,0,1.6,None,900),f,g,.2,.5)
    # he brings the second one, seats it, and lets it fall home
    for f,g in((SWAP['on'],.45),(SWAP['tap']-9,.50),(SWAP['tap'],.72)): P(R.hit('Anvil','Hit3_v2',-12,0,.25,None,1900,.18),f,g,-.25,.3); P(R.hit('Brake Drum','Drum1_YarnM_v2',-4,0,.3,None,1600),f,g*.7,-.25,.3)
    f=SWAP['drop']+4; P(R.hit('Anvil','Hit2_v3',-15,0,1.5,None,1500,1.),f,1.15,-.2,.4); P(R.hit('Bass Drum 1','_v7_rr1',-10,0,1.,None,220,.7),f,.8,0,.35); P(R.hit('Brake Drum','Drum2_Hammer3_v2',-9,0,.9),f,.7,-.2,.35)
    # the next man: a spanner, that is all he knows about
    turn=lambda f,g:P(R.hit('Ratchet','Ratchet1_Crank',-9,int(f)%2,.42,None,2400),f,g,.15,.35)
    for f in(440,468,496,524,662,688,712): turn(f,.34)
    P(R.hit('Brake Drum','Drum2_Susp_v1',-7,0,.5),628,.0) ; 
    for f,g in((641.5,.75),(652,.42),(662,.25),(669,.14)): P(R.hit('Anvil','Hit3_v2',-9,0,.3,None,2000,.2),f,g,.3,.5)
    M.hush(BK-10,BK-.6,.6); M.hush(BK+7,LAND-.3,.9)
    for f,s_,g in((742,-20,.26),(766,-21,.20)): strain(f,s_,g,1.4)
    for k,f in enumerate((700,742,785,829,874)): knock(f,.44-.04*k+(.18 if f>796 else 0),-2+2*(k%2),(-.2,.2)[k%2])
    # wide: him, and what is over him
    for k in range(5): turn(802+23*k,.30)
    P(R.play(SX,'D2','vl2',d=3.0,att=.35,rel=1.3,scoop=25,drift=6,swell=.6,breath=.03,seed=3),806,.40,.05,.75)      # the only note anybody plays: him, and what is over him
    M.hush(888,899.6,.6); ph=2*pi*np.cumsum(47+0*M.t)/SR; M.extra=M.nz(60,300)*.022
NT=lambda s:34.65*2**(s/12)
ROOM=(2.4,.55)

