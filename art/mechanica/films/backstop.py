"""BACKSTOP. A loaded lift slips one tooth and a catch the size of a thumb stops it. Metres.
Two toothed racks, one on each side. The mark is the carrier bolted under the platform: each arm holds the pin for one pawl. One pin has stood empty. A man fits the missing catch, goes back to work underneath, and the next time the lift slips there are two.
Every pawl angle is solved each frame so its nose lies on the rack; nothing is keyed by eye."""
import numpy as np,os
from math import *
from clock import *
PIT=.090; PX=.246; L=.128; A0=1.12; DEP=.030; RX=PX+L*cos(A0)+.0015; Z0=2.55
OVER=L*(sin(acos((RX-DEP-PX)/L))-sin(A0))   # how far past a tooth the lift must rise before the catch can swing over it   # pitch, pin, pawl length, tooth root, tooth depth, pin height
SHOTS=[('catch',0,92),('wide',92,196),('hold',196,300),('under',300,396),('fit',396,606),('both',606,706),('under2',706,786),('pull',786,900)]
SL=762   # the second slip starts here; the platform lands 34 frames later
CAPS=[(['Nothing','*happened.*'],14,88),(['Somebody','made *sure.*'],106,190,{'y':1555}),(['It has to hold','*every* time.'],206,294,{'y':1555}),(['Look after what','*catches* you.'],806,892,{'y':1555})]
SHUT={'catch':.55,'fit':.4,'pull':.55}; BLEND=0
PULLS=[204,250,308,350,616,658]
UP=1+(OVER+.004)/PIT
def rise(f):
    h=0.
    for p in PULLS:
        t=f-p
        if t<=0: continue
        h+=PIT*(1. if t>25 else (sm(0,20,t)*UP if t<=20 else UP-(UP-1)*((t-20)/5.)**2))
    return h
def H(f):
    """height of the platform above its first tooth"""
    if f<0: f+=900; 
    if f<30:   # already falling at frame one; lands on frame four
        t=f; T_=4.0; y=.072*(1-(t/T_)**2) if t<T_ else .0045*exp(-(t-T_)/4.)*abs(sin((t-T_)*1.15)); return y
    if SL<=f<SL+64 or f>=870:
        t0=SL if f<870 else 870; b=rise(870); t=f-t0
        if t>=30: t-=30; T_=4.0; return b+(.072*(1-(t/T_)**2) if t<T_ else .0045*exp(-(t-T_)/4.)*abs(sin((t-T_)*1.15)))
        return b+(PIT*.95*sm(0,24,t) if t<=24 else PIT*.95-(PIT*.95-.072)*((t-24)/6.)**2)
    return rise(f)
def base(f): return PIT*round(H(f)/PIT) if not 870<=f else rise(870)
def follow(f): 
    """the camera's idea of where the platform is: it lags"""
    g=min(f,869); return np.mean([rise(max(0,g-k)) for k in range(0,26,2)])
def rack(z): u=(z/PIT)%1.; u=0. if u>.9995 or u<1e-4 else u; return RX-DEP*u   # inner face of the right rack at height z above a ledge
def pawl(f):
    """angle below horizontal. Seated: nose on the ledge, back against the root. Climbing or slipping: nose riding the slope of the tooth it last held."""
    y=None
    if 0<=f<4: y=H(f)
    elif f>=870 or SL<=f<SL+34: y=H(f)-rise(870)
    else:
        for p in PULLS:
            if 0<f-p<=20: y=H(f)-rise(p)
    if y is None or y>PIT+OVER: return A0
    lo,hi=A0,1.45   # more angle = more tucked in; find where the nose just touches the slope
    g=lambda a:PX+L*cos(a)-(RX-DEP*cl((L*sin(A0)+y-L*sin(a))/PIT))
    for _ in range(40):
        m=(lo+hi)/2
        if g(m)>0: lo=m
        else: hi=m
    return hi
SWAP=dict(come=414,on=484,tap=508,drop=528)
def camera(f):
    s,a,b=shot(SHOTS,f); t=(f-a)/(b-a); w=wob(f)*.004; k=kicks(f,[(4,.020 if s=='catch' else .0)],6.)+kicks(f,[(p+25,.0016) for p in PULLS]+([(SL+34,.030)] if s=='pull' else []),5.); z=Z0+follow(f)
    if s=='catch': e=sm(30,92,f); return C((PX+.02-.05*e+w[0]*.4+k[0],-.60-.16*e,Z0-.055+k[2]),(PX+.030-.02*e,0,Z0-.068+k[2]*.6),50,k[1]*.6,.60+.16*e,4.)
    if s=='wide': e=sm(0,1,t); return C((.62-.1*e+w[0]*2,-5.0-.5*e,.70+w[2]*2),(-.04,.35,1.56-.06*e),28,0,5.2,5.6)
    if s=='hold': return C((-.10+.06*t+w[0],-1.32+.10*t,z-.10+w[2]),(0,0,z+.055),50,0,1.27,4.)
    if s=='both': return C((-.06+.12*t+w[0],-1.40-.10*t,z-.16+w[2]),(0,0,z+.0),42,0,1.44,4.)
    if s in('under','under2'): return C((1.95-.12*t+w[0]*1.5,-.25+.05*t,.46+w[2]),(.0,.66,1.16),20.5,0,1.95,4.)
    if s=='fit': e=sm(0,.35,t); return C((-.40+.10*t+w[0]*.6,-.88+.10*e,z-.005+w[2]*.5),(-.205,0,z-.035),50,0,.86-.09*e,4.)
    return C((.10-.06*t+w[0]+k[0],-1.62+.30*t,z-.26+k[2]),(0,0,z-.02+k[2]*.5),42,k[1]*.5,1.64-.30*t,4.)
def look(f,x): return dict(ex={'wide':1.7,'under':1.7,'under2':1.7,'catch':1.15}.get(x.s,1.0),bloom=.45,thr=1.1,tint=(1.,.86,.66),ca=.0008,streak=.15,grade=(.98,1.02,.96),sharp=.2)
def start(): return None
def air(f,x):
    x.fog(.030 if x.s=='wide' else .012,.10,0,22,.8,.8,(.04,.03),(.010,.014,.014),(.10,.085,.050),(.2,.9,.3),4)
    if x.s in('wide','under','under2'): x.shaft((.9,1.1,4.6),(-.25,-.35,-1.),5.,.25,.9,(.10,.095,.060),.35)
    r=np.random.default_rng(3); n=240; land=4 if f<400 else SL+34; t=f-land; zl=Z0+(0 if f<400 else rise(870)); sides=(1,) if x.s=='catch' else (1,-1)
    if 0<=t<26 and x.s in('catch','pull'):
        for sg in sides:
            p0=np.array([sg*(RX-.012),-.004,zl-L*sin(A0)]); sp=r.uniform(.25,1.5,(n,1)); v=(r.normal(size=(n,3))*[.018,.012,.016]+[-.012*sg,-.010,.014])*sp; P=lambda u:p0+v*u+np.c_[0*v[:,:2],-.0032*u*u*np.ones(n)]; e=np.exp(-t/r.uniform(1.5,10,n)); x.dust(P(t),P(max(0,t-.45)),np.stack([3.*e,1.35*e,.35*e],1)*7,r.uniform(.00025,.0008,n),x.c['foc'],.004,.001,.02)
    if 0<=t<120 and x.s in('catch','pull','under2'):   # rust shaken loose
        m=260; q=r.uniform([-.42,-.05,zl+.06],[.46,.12,zl+.36],(m,3)); d=r.uniform(0,18,m); u=np.clip(t-d,0,None); z=q[:,2]-.0009*u*u*r.uniform(.3,1.,m)-.0015*u; Q=np.c_[q[:,0]+.0009*u*r.normal(size=m),q[:,1],z]; x.dust(Q,Q+[0,0,.004],np.tile([.42,.24,.12],(m,1))*(u>0)[:,None],r.uniform(.0004,.0014,m),x.c['foc'],.004,.001,.02)
    m=500; p=r.uniform([-2,-4,0],[2,2,4.2],(m,3)); v=r.normal(0,.0012,(m,3)); Q=p+v*f; Q[:,2]=(Q[:,2]-.0006*f)%4.2; x.dust(Q,Q-v,np.tile([.6,.55,.40],(m,1))*r.uniform(.02,.14,(m,1)),np.full(m,.0013),x.c['foc'],.010,.02,.15)
def build(K):
    global PLAT,OLD,NEW,MAN,HND,CH
    import bpy
    from cast import Actor,Clip,stand,clothmat
    import dress as D
    from figure import eul,nrm,rot,BI
    r=np.random.default_rng(7)
    paint=K.mat('paint',lambda t:(lambda p:(lambda n,s,e:dict(col=t.mix(t.ramp(t.add(n,t.mul(s,.35)),.62,.74),t.mix(n,(.050,.085,.070),(.085,.130,.105)),(.17,.075,.035)),ro=t.add(.38,t.mul(s,.35)),met=0.,nor=t.bump(t.add(t.mul(n,.6),t.mul(s,.5)),.35,.004)))(t.noise(p,3.4,7,.62),t.noise(p,21.,5),0))(t.pos()))
    iron=K.mat('iron',lambda t:(lambda p,n:dict(col=t.mix(t.ramp(n,.48,.72),(.052,.050,.050),(.17,.072,.032)),met=t.m('SUBTRACT',.9,t.mul(t.ramp(n,.48,.72),.7)),ro=t.add(.34,t.mul(n,.35)),nor=t.bump(t.add(t.noise(p,40.,5),t.mul(n,.5)),.4,.003)))(t.pos(),t.noise(t.pos(),5.,7,.65))); worn=K.mat('worn',lambda t:dict(col=(.40,.39,.385),met=1.,ro=t.add(.27,t.mul(t.noise(t.a('Mapping',{'Vector':t.pos(),'Scale':(1.,60.,1.)}).outputs[0],9.,4),.30)),nor=t.bump(t.noise(t.pos(),120.,3),.25,.0006)))
    fresh=K.mat('fresh',lambda t:dict(col=(.22,.36,.56),met=1.,ro=t.add(.24,t.mul(t.noise(t.pos(),60.,4),.12)),nor=t.bump(t.noise(t.a('Mapping',{'Vector':t.pos(),'Scale':(1.,1.,24.)}).outputs[0],20.,3),.15,.0006))); oldm=K.mat('oldm',lambda t:dict(col=t.mix(t.ramp(t.noise(t.pos(),26.,6),.44,.62),(.34,.32,.30),(.15,.070,.035)),met=.85,ro=t.add(.26,t.mul(t.noise(t.pos(),44.,4),.4)),nor=t.bump(t.noise(t.pos(),70.,5),.6,.0015))); gm=K.gold('carrier',tone=(.84,.50,.17),dark=(.40,.21,.07),ro=.27,scale=4.,brush=.5,age=.12)
    grease=K.mat('grease',lambda t:dict(col=(.030,.018,.008),ro=.10,coat=1.,cr=.05,nor=t.bump(t.noise(t.pos(),70.,5),.8,.002)))
    # ---- columns with the racks cut into them
    n=60; z0=-.9
    for sg in(1,-1):
        V=[];Fc=[];P=[]
        for k in range(n): z=Z0-L*sin(A0)+(k-28)*PIT; P+=[(RX,z),(RX-DEP,z+PIT-.0012)]   # ledge at z from the root, ramp in to the tip just below the next ledge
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
                o=K.ring('link',.026,[(.0065*cos(a),.0065*sin(a)) for a in np.linspace(0,2*pi,8,endpoint=False)],iron,20); o.scale=(1,1.5,1); o.rotation_euler=(pi/2,0,pi/2*(q%2)); o.location=(x,y,up+.25+.066*q); o.parent=PLAT
    # ---- the carrier. Arms end under the pins; the stem is bolted to the front beam through a plate.
    EH=.50; s8=EH/8; pinz=.0; ez=pinz+.33*s8+.030; e=K.emblem('mark',EH,gm,.034); e.location=(0,-.010,ez); e.parent=PLAT
    pl=K.box('plate',(.40,.030,.40),iron,.005,2); pl.location=(0,.040,ez+4.0*s8-.14); pl.parent=PLAT; pl=K.box('hanger',(.12,.030,.5),iron,.005,2); pl.location=(0,.062,ez+.05); pl.parent=PLAT
    for x,z in ((-.13,.05),(.13,.05)): b=K.lathe('cb',[(0,.016),(.014,.016),(.017,.012),(.017,0)],iron,6,0); b.rotation_euler=(pi/2,0,0); b.location=(x,.024,ez+4.0*s8-.02+z); b.parent=PLAT
    for sg in(1,-1):
        lug=K.lathe('lug',[(0,-.030),(.030,-.030),(.032,-.026),(.032,.030),(0,.030)],gm,40,0); lug.rotation_euler=(pi/2,0,0); lug.location=(sg*PX,.022,0); lug.parent=PLAT
        pin=K.lathe('pin',[(0,-.058),(.0095,-.058),(.0115,-.054),(.0115,.04),(0,.04)],worn,32,0); pin.rotation_euler=(-pi/2,0,0); pin.location=(sg*PX,.0,0); pin.parent=PLAT
        K.tube('web',[(sg*PX,.020,0),(sg*PX*.98,.018,.05)],.018,gm).parent=PLAT
    K.mover(PLAT,lambda f:K.M((0,0,Z0+H(f))))
    # ---- the pawls: profile in x-z, pin at the origin, nose along +x
    def mk(name,m,chip):
        hub=[(.027*cos(a),.027*sin(a)) for a in np.linspace(radians(70),radians(290),26)]; nose=[(.055,-.0165),(L-.018,-.0125),(L-.004,-.0105),(L+.0005,-.0060),(L,.0035),(L-.006,.0120),(.060,.0175)]
        if chip: nose=[(.055,-.0165),(L-.028,-.0125),(L-.019,-.0060),(L-.009,-.0085),(L-.001,-.0045),(L-.0015,.0020),(L-.010,.0095),(.060,.0165)]
        Q=hub+nose; c=bpy.data.curves.new(name,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=.0125; c.bevel_depth=.0018; c.bevel_resolution=3
        for S_ in (Q,[(.0120*cos(a),.0120*sin(a)) for a in np.linspace(0,2*pi,30,endpoint=False)]): q=c.splines.new('POLY'); q.points.add(len(S_)-1); [setattr(q.points[i],'co',(x,y,0,1)) for i,(x,y) in enumerate(S_)]; q.use_cyclic_u=True
        c.materials.append(m); o=bpy.data.objects.new(name+'_c',c); K.COL.objects.link(o); o.rotation_euler=(pi/2,0,0); em=bpy.data.objects.new(name,None); K.COL.objects.link(em); o.parent=em; k=K.tube(name+'tab',[(-.014,-.004,.016),(-.030,-.012,.038)],.0065,m); k.parent=em; return em
    OLD=mk('old',oldm,True); NEW=mk('new',fresh,False)
    def oldp(f): return K.M((PX,-.018,Z0+H(f)),K.ax((0,1,0),pawl(f)))
    def newp(f):
        a=pawl(f) if f>=SWAP['drop']+4 else .30; z=Z0+H(f)
        if f<396: return K.M((0,3,-3))
        q=1-sm(SWAP['come'],SWAP['on'],f); tp=.010*(1-sm(SWAP['on'],SWAP['tap'],f)); 
        if SWAP['drop']<=f<SWAP['drop']+4: a=.30+(A0-.30)*((f-SWAP['drop'])/4)**2
        elif f<SWAP['drop']: a=.30
        return K.M((-PX-.14*q,-.018-tp-.26*q,z-.10*q),K.ax((0,0,1),pi)@K.ax((0,1,0),a))
    # the left pawl is the right one turned about the vertical, so the same angle works
    K.mover(OLD,oldp); K.mover(NEW,newp)
    # after the swap the left pawl carries the lift, and the loop's first frame hands over to the right one off camera
    # ---- pit
    conc=K.stone('conc',(.050,.050,.048),(.15,.145,.135),.86,.5,.45,world=True,dist=.02); K.box('floor',(9,9,.2),conc,0,org=(0,0,-.1)); 
    for i in range(6): K.box('bw',(6,.3,1.1),conc,.02,2,org=(0,.15,.55)).location=(0,2.75,1.12*i)
    for sg in(-1,1): K.box('sw',(.3,9,7),conc,.02,2).location=(sg*2.5,0,3.4)
    for zz in (.9,1.05): K.tube('pipe',[(-2.3,2.55,zz),(2.3,2.55,zz)],.035,iron)
    K.box('pump',(.34,.26,.24),paint,.02,3).location=(.02,.34,.12); K.lathe('flange',[(0,0),(.10,0),(.10,.03),(.06,.035),(.06,.10),(.085,.105),(.085,.13),(0,.13)],iron,40,.004).location=(.02,.34,.24); 
    for q in range(6): b=K.lathe('fb',[(0,.014),(.010,.014),(.012,0)],worn,6,0); b.location=(.02+.071*cos(q*pi/3),.34+.071*sin(q*pi/3),.37)
    lad=K.mat('lad',lambda t:dict(col=t.mix(t.noise(t.pos(),7.,6),(.20,.125,.060),(.34,.22,.11)),ro=.75,nor=t.bump(t.noise(t.a('Mapping',{'Vector':t.pos(),'Scale':(14.,14.,1.)}).outputs[0],6.,5),.5,.003))); la,lb=np.array([-.98,-.95,0.]),np.array([-.80,-.16,2.95])
    for sx in(-.19,.19): K.tube('rail',[tuple(la+[sx,0,0]),tuple(lb+[sx,0,0])],.024,lad)
    for q in np.arange(.09,.98,.092): c_=la+(lb-la)*q; K.tube('rung',[tuple(c_+[-.20,0,0]),tuple(c_+[.20,0,0])],.015,lad)
    # ---- the man underneath
    ov=clothmat(K,'overall',(.030,.045,.070),(.060,.085,.125),.9,.2); sh=clothmat(K,'under',(.30,.27,.22),(.42,.38,.31),.95,.15); lea=K.mat('lea',lambda t:dict(col=t.mix(t.noise(t.pos(),18.,4),(.030,.017,.010),(.085,.048,.028)),ro=.5)); hr=K.mat('hair',lambda t:dict(col=(.020,.011,.006),ro=.55,nor=t.bump(t.noise(t.pos(),220.,3),.8,.003))); helm=K.mat('helm',lambda t:dict(col=t.mix(t.ramp(t.noise(t.pos(),9.,5),.5,.75),(.62,.36,.045),(.30,.16,.03)),ro=.35,coat=.3))
    wr=np.array([.02+.071,.34,.392])
    def kneel(b):
        b.reset((-.04,1.02,0),rot((0,0,1),0)); b.loc=np.array([-.10,.98,0.]); b.fk(); hip=b.j('pelvis.L')[2]; b.loc[2]=.50-hip; b.set(root=(10,0,0),spine05=(14,0,0),spine04=(10,0,0),spine03=(12,0,4),spine02=(10,0,4),neck01=(8,0,0),neck02=(6,0,-4),head=(10,0,-6)); b.fk(); an=b.h[BI['foot.L']][2]+D.SOLE*b.H/1.7
        b.leg('L',[.10,.60,an],pole=(.25,-1,.8),foot=eul(0,0,10)); b.leg('R',[-.20,1.32,.10],pole=(-.15,-1,-.35),foot=eul(62,0,0))
        b.arm('R',wr+np.array([-.20,.10,.075]),pole=(-.9,.5,-.4),hand=((.25,-.35,-.9),(.88,-.45,-.08))); b.curl('R',(62,64,66,68),thumb=(30,-10,30)); b.arm('L',[.18,.40,.36],pole=(.9,.5,-.5),hand=((-.3,0,-.95),(-.35,-.9,-.1))); b.curl('L',(20,22,26,30),spread=6,thumb=(6,-10,8)); return b
    MAN=Actor(K,'worker',1.80,'fair',kneel); MAN.garment('shirt',sh,ease=.024,smooth=34,hem=.05,sleeve=.45,stiff=2.5,mass=.25,cuffs=False); MAN.collar(sh,h=.03,flare=.1,fall=.3); MAN.garment('pants',ov,ease=.030,leg=.95,top=.17); MAN.belt(ov,h=.05); MAN.boots(lea,shaft=.7); MAN.hair(hr,vol=.012,noise=.003,line=-.01)
    b=MAN.b; u=b.H/1.7; hc=b.h[BI['head']]; top=b.v0[:,2].max(); c=np.array([0,hc[1]-.003,top-.085*u]); V=[];n1,n2=48,14
    for i in range(n2+1):
        p=pi/2*i/n2
        for j in range(n1): a=2*pi*j/n1; rr=1+(.10 if i==n2 else 0)+(.16*max(0,-sin(a))**3 if i==n2 else 0); V.append(c+np.array([.100*rr*sin(p)*cos(a),.122*rr*sin(p)*sin(a),.112*cos(p)])*u)
    o=K.mesh('helmet',D.s_carry(b,BI['head'],np.array(V)),[(i*n1+j,(i+1)*n1+j,(i+1)*n1+(j+1)%n1,i*n1+(j+1)%n1) for i in range(n2) for j in range(n1)],helm,60); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=.004; MAN.rigid(o,'head'); MAN.body(); MAN.home=b.snap()
    MAN.S=K.tube('spanner',[(0,0,0),(-.24,.10,.012)],.0095,worn); hd=K.lathe('sph',[(0,-.012),(.021,-.012),(.021,.010),(0,.010)],worn,24,0); hd.parent=MAN.S; hd.location=(0,0,0); MAN.S.location=tuple(wr+np.array([0,0,.004])); MAN.wr=wr
    # ---- his arms at the carrier, seen from the front
    def fitp(b):
        b.reset((0,0,0),rot((0,0,1),pi)); b.fk(); b.loc=np.array([-.50,-.46,Z0+rise(396)-.20])-b.j('upperarm01.L'); b.fk(); b.arm('R',b.j('upperarm01.R')+np.array([.05,-.12,-.46])); g=np.array([-PX+.010,-.040,Z0+rise(396)+.036]); b.pinch('L',g,nrm((.30,.55,-.72)),nrm((.62,.72,.18)),pole=(-.7,-.2,-1.),curl=((38,40,14),(42,44,16),(50,50,22),(56,54,28)),gap=.013); return b
    HND=Actor(K,'mason',1.78,'fair',lambda b:(b.slimhands(1.13),fitp(b))[1]); b=HND.b
    HND.skin=K.mat('glove',lambda t:(lambda q:dict(col=t.mix(t.ramp(t.noise(q,26.,5),.38,.66),(.150,.088,.046),(.245,.150,.080)),ro=t.add(.55,t.mul(t.noise(q,60.,3),.3)),spec=.35,sh=.1,nor=t.bump(t.add(t.add(t.mul(t.noise(q,55.,4),1.),t.mul(t.a('TexVoronoi',{'Vector':q,'Scale':520.}).outputs[0],.35)),t.mul(t.noise(t.mul3(q,(1.,1.,4.)) if hasattr(t,'mul3') else q,24.,3),1.2)),.55,.0028)))(t.a('Attribute',attribute_name='rest').outputs['Vector'])); print('fit grip miss mm',round(b.miss*1000,2)); HND.off=(b.j('wrist.L')-np.array([-PX+.010,-.040,Z0+rise(396)+.036]),b.G[BI['wrist.L']].copy()); HND.garment('coat',sh,ease=.020,sleeve=.90,smooth=22,stiff=3.,frames=26,arms=True,cuffs=False); HND.body(hide=('spine','pelvis','upperleg','lowerleg','foot','toe','clavicle','shoulder01','breast','head','neck','upperarm'),eyes=False,sub=2); HND.K=b.snap(); b.curl('L',((12,16,10),(18,22,14),(24,28,18),(30,32,20)),spread=5); b.curl_thumb('L',8,-20,6); HND.O=b.snap(); b.load(HND.K)
    b.fk(); b.loc=b.loc+np.array([.46,-.50,Z0+rise(396)-.24])-b.j('upperarm01.R'); b.fk(); b.arm('L',b.j('upperarm01.L')+np.array([-.05,-.12,-.46])); gr=np.array([PX-.010,-.040,Z0+rise(396)+.036]); b.pinch('R',gr,nrm((-.30,.55,-.72)),nrm((-.62,.72,.18)),pole=(.7,-.2,-1.),curl=((38,40,14),(42,44,16),(50,50,22),(56,54,28)),gap=.013); print('take grip miss mm',round(b.miss*1000,2)); HND.R=b.snap(); HND.offR=(b.j('wrist.R')-gr,b.G[BI['wrist.R']].copy()); b.load(HND.K)
    # ---- light: a caged lamp above, spill from the shaft, the lamp he works by
    K.area('shaft',(1.0,1.6,5.4),(0,.2,1.5),.9,520,(.80,.95,.90)); K.area('keyc',(-1.5,-1.7,Z0+.95),(0,0,Z0+.2),.45,40,(1.,.84,.60),.9); K.area('kick',(1.6,-.9,Z0-.7),(.1,0,Z0),.5,26,(.50,.80,.86)); K.area('kick2',(-.2,-1.3,Z0+.75),(0,0,Z0+.3),.8,12,(1.,.80,.55)); lp=(.62,-.16,.42); K.point('work',lp,34,(1.,.70,.38),.05,True); bl=K.lathe('bulb',[(0,-.04),(.028,-.02),(.030,.02),(.012,.05),(0,.055)],K.emit('bulb',(1.,.72,.40),14.),20,0); bl.location=lp; bl.visible_shadow=False
    for q in range(6): a=q*pi/3; K.tube('cage',[(lp[0]+.012*cos(a),lp[1]+.012*sin(a),lp[2]+.07),(lp[0]+.045*cos(a),lp[1]+.045*sin(a),lp[2]+.02),(lp[0]+.045*cos(a),lp[1]+.045*sin(a),lp[2]-.03),(lp[0]+.01*cos(a),lp[1]+.01*sin(a),lp[2]-.07)],.0022,iron)
    K.tube('lstand',[(lp[0],lp[1],lp[2]-.07),(lp[0],lp[1],.02)],.008,iron); K.lathe('lbase',[(0,.02),(.09,.018),(.095,0)],iron,32,0).location=(lp[0],lp[1],0); K.area('front',(-1.2,-3.6,1.4),(0,.6,.9),1.4,20,(.62,.80,.82),glossy=False)
    K.world(lambda t,x,y,z:((.010,.014,.014,1),(.003,.004,.004,1)))
def pose(K,f):
    from figure import eul,rot
    s,a,b=shot(SHOTS,f); m=s in('wide','under','under2'); MAN.show(m)
    if m:
        # he works; he does not look up
        q=MAN.b.load(MAN.home); th=.20*sin(f*.105)+.06*sin(f*.21); c=MAN.wr; w0=np.array([-.20,.10,.075]); R=rot((0,0,1),th); q.arm('R',c+R@w0,pole=(-.9,.5,-.4),hand=R@q.handrot('R',np.array([.25,-.35,-.9]),np.array([.88,-.45,-.08]))); q.set(spine02=q.R[BI_('spine02')]@eul(1.6*sin(f*.105),0,1.5*sin(f*.105))); q.fw=dict(eyeSquint=.3,browDown=.35); MAN.pose(); MAN.S.rotation_euler=(0,0,th)
    h=s=='fit'; HND.show(h)
    if h:
        q=HND.b; z=Z0+H(f)
        if s=='fit':
            e=1-sm(SWAP['come'],SWAP['on'],f); tp=.010*(1-sm(SWAP['on'],SWAP['tap'],f)); go=sm(SWAP['drop']+6,SWAP['drop']+44,f); g=np.array([-PX+.010,-.040-tp,z+.036])+np.array([-.14,-.26,-.10])*e+np.array([-.10,-.24,-.12])*go; rel=sm(SWAP['drop']-7,SWAP['drop'],f); q.load(HND.K); letgo(q,rel); q.arm('L',g+HND.off[0]+np.array([-.012,-.040,.012])*rel,pole=(-.7,-.2,-1.),hand=HND.off[1])
            if rel: q.set(**{'finger2-1_L':q.R[BI_('finger2-1.L')]@rot(axf(q,'L'),-.25*rel)}) if 0 else None
        HND.pose()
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
    q=np.random.default_rng(3); fr=M.F_
    # the slip and the catch
    M.put(M.boom(150,34,3.0,.85,1.),SL+34,1.05,0,.4); [ (M.put(M.knock(310+40*i,.09),SL+34+i*.4,.85,pn,.45),M.put(M.knock(2150+350*i,.035),SL+34+i*.4,.6,pn,.5)) for i,pn in enumerate((-.4,.4))]; M.put(M.bell(172,4.5,1.1),SL+34,.42,0,.6)
    M.put(M.boom(150,34,3.4,.85,1.),4,1.15,0,.4); M.put(M.knock(310,.09),4,1.,.2,.45); M.put(M.knock(2150,.035),4,.7,.25,.5); M.put(M.bell(172,4.5,1.1),4,.42,0,.6); M.put(M.crack(.07,300,7000),4,.6,0,.5)
    for k in range(14): M.put(M.knock(1300+900*q.random(),.012),9+k*2.6+3*q.random(),.10*(1-k/16),q.uniform(-.6,.6),.5)
    u=M.tt(2.4); M.put(M.edge(M.bp(q.normal(size=len(u)),70,520)*(1+.9*np.sin(2*pi*np.cumsum(11-3*u/2.4)/M.SR))*np.exp(-u/.9),900),8,.34,0,.5)
    # the click: small, dry, closer than anything else in the film
    def click(f,g=1.): M.put(M.knock(2700,.011),f,.95*g,.12,.22); M.put(M.knock(980,.028),f+.35,.55*g,.12,.25); M.put(M.crack(.006,3000,14000),f,.40*g,.12,.2); M.put(M.boom(92,46,.9,.16,.3),f+.4,.42*g,0,.25); M.put(M.bell(1180,1.6,.30),f,.10*g,.12,.5)
    mot=np.zeros(M.NS)
    for p in PULLS+[SL,870]: mot=np.maximum(mot,np.clip((fr-p)/3,0,1)*np.clip((p+21-fr)/3,0,1)); (p<SL) and click(p+25,1.)
    ph=2*pi*np.cumsum(47+9*mot)/M.SR; hum=(np.sin(ph)+.5*np.sin(2*ph+.4)+.35*np.sin(3*ph)+.18*np.sin(5*ph))*(.012+.055*mot); rat=M.nz(300,2400)*(mot*(.5+.5*np.abs(np.sin(2*pi*13*M.t))))[:,None]*.075
    for f,g in ((SWAP['on'],.5),(SWAP['tap']-9,.6),(SWAP['tap'],.8)): M.put(M.knock(1450,.022),f,g*.6,-.25,.3); M.put(M.knock(520,.03),f,g*.4,-.25,.3); M.put(M.crack(.005,3500,12000),f,g*.35,-.25,.15); M.put(M.knock(3100,.009),f+.8,g*.30,-.2,.15)
    click(SWAP['drop']+4,1.25)
    for k in range(9): f=120+k*28.; (f<196 or 300<f<396 or 706<f<786) and M.put(M.knock(640+70*(k%3),.018),f,.13,.1,.5)
    M.hush(868+22,899.6,.5); M.hush(SL+24,SL+33.6,.5)
    for f,s,g in ((4,0,.30),(566,12,.16),(566,19,.12),(566,24,.09),(812,12,.26),(850,19,.22)): M.put(M.fork(NT(s+12),8,3.),f,g,0,.6)
    M.extra=np.stack([hum,np.roll(hum,90)],1)+rat+M.drone(M.D1*.944,[(0,.8),(100,.42),(232,.34),(470,.28),(532,.50),(790,.60),(890,.75),(900,.8)],[(0,.55),(104,.20),(470,.12),(532,.35),(890,.4),(900,.55)])+M.nz(60,300)*.05
    M.chord([NT(s) for s in (12,19,22)],92,240,.36); M.chord([NT(s) for s in (8,15,20)],290,430,.34); M.chord([NT(s) for s in (12,15,22,27)],560,740,.42,30,20); M.chord([NT(s) for s in (10,17,24,29)],800,896,.55,20,14)
NT=lambda s:34.65*2**(s/12)
ROOM=(2.4,.55)

if __name__=='__main__':   # proof, not faith: nose height against the ledge at every rest, and never inside the rack
    print('overtravel %.1f mm'%(1000*OVER))
    for f in (4,30,120,232,250,257,300,380,600,860,869,880,894,899.9): a=pawl(f); h=H(f); z=L*sin(A0)+h-L*sin(a); x=PX+L*cos(a); print(f,'h %.4f angle %.1f nose x %.4f z above its ledge %.4f'%(h,degrees(a),x,z%PIT if z%PIT<PIT-1e-6 else 0))
