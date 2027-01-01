"""SECOND HAND. Two hands on one pot, and it is going. The older hand comes off. The younger one slows the wheel, wets a thumb and brings the rim true. By then the teacher is on the next stool.
Metres. The pot is one wall of clay with its faults fixed in it, so it wobbles because it turns, and a hand held still feels every one go by. Its volume is held constant while the shape comes back.
The mark is the spokes of the flywheel: stem and two arms tie the hub to the rim, and it is the wheel she slows with her foot."""
import numpy as np,os
from math import *
from clock import *
ZW=.52; HP=.150; TW_=.0085; FR=.41; S8=FR/4.33; FZ=.115      # wheel head, pot height, wall, flywheel radius, mark scale, flywheel height
X2=-1.72                                                       # the next wheel along
import os
SHOTS=[('fight',0,100),('leave',100,184),('fold',184,284),('foot',284,326),('wet',326,380),('true',380,540),('next',540,796),('close',796,900)]
NX=540
CAPS=[(['Four hands','fought the *clay.*'],6,94,{'y':1555}),(['Two','let *go.*'],112,178,{'y':1555}),(['He was already','at the *next* one.'],704,792,{'y':1555})]
SHUT={'fight':.5,'foot':.5}; BLEND=0
def om(f):
    """radians a frame"""
    f=f%900; a=(.25-.07*sm(176,212,f))*(1-sm(292,332,f))+.095*sm(292,332,f); return a+.085*sm(384,436,f)-(0 if f<640 else 0)
_ph=np.r_[0,np.cumsum([om(i/4)/4 for i in range(4*1000)])]
def phi(f): return -(np.interp(f,np.arange(len(_ph))/4,_ph) if f>=0 else om(0)*f)      # before the start it is the pot the film ends on, still going
def off(f): return .018+.010*sm(-5,60,f)+.003*sm(130,220,f)-.0275*sm(396,514,f)     # how far the lip runs out
def buck(f): return .0140+.006*sm(10,92,f)+.001*sm(180,230,f)-.0205*sm(390,504,f)
def lipw(f): return .004+.0055*sm(10,96,f)-.0092*sm(398,522,f)
def fold(f): return ss(184,238,f)*(1-ss(392,486,f))     # one side of the wall giving in
def Rz(h):
    """outside radius, foot to lip"""
    u=np.clip(h/HP,0,1); return .061+.030*np.sin(np.clip(u,0,1)*2.35)**1.0*(1-.12*u)+.004*np.clip((u-.86)/.14,0,1)
def camera(f):
    s,a,b=shot(SHOTS,f); t=(f-a)/(b-a); w=wob(f)*.0022
    if s=='fight': return C((.17-.05*t+w[0],-.47+.03*t,ZW+.40+w[2]),(-.030,.012,ZW+.088),35,0,.600,5.)
    if s=='leave': return C((.26-.06*t+w[0],-.86,ZW+.40+w[2]),(-.05,.05,ZW+.10),36,0,.930,4.)
    if s=='fold': e=sm(0,1,t); return C((.06-.05*e+w[0],-.60+.03*e,ZW+.330+w[2]),(-.092,.0,ZW+.120),38,0,.655,4.5)
    if s=='foot': return C((.36-.10*t+w[0],-.92,.86-.05*t+w[2]),(-.02,.06,.13),33,0,1.20,5.)
    if s=='wet': return C((-.33+.03*t+w[0],-.50,ZW+.28+w[2]),(-.275,.03,ZW+.045),42,0,.590,4.)
    if s=='true': e=sm(.05,.95,t); return C((-.10+.16*e+w[0],-.42-.05*e,ZW+.215-.045*e+w[2]),(-.040-.006*e,-.005,ZW+.118-.026*e),44-5*e,0,lerp([.395],[.440],e)[0],4.5)
    if s=='close': return C((X2+.05+.12*t+w[0],-.52+.05*t,ZW+.40+w[2]),(X2-.030,.012,ZW+.088),35,0,.600,5.)
    e=ss(.22,.74,t); return C((lerp([.26],[X2+.42],e)[0]+w[0]*1.6,-1.28-.10*sin(pi*e)+.30*sm(.62,1.,t),ZW+.42+.10*sin(pi*e)-.03*e+w[2]*1.6),(lerp([-.10],[X2+.03],e)[0],.12,ZW+.18-.03*e),33+7*sm(.60,1.,t),0,lerp([1.32],[1.40-.30*sm(.62,1.,t)],e)[0],4.)
def look(f,x): return dict(ex={'foot':1.15,'next':1.0,'close':.95}.get(x.s,.92),bloom=.32,thr=1.15,tint=(1.,.96,.90),ca=.0006,streak=.03,grade=(1.0,1.0,1.0),sharp=.22)
def start(): return None
def air(f,x):
    s=x.s; x.fog(.012,.10,0,12,.7,.8,(.03,.01),(.020,.022,.025),(.16,.17,.18),(-.8,.5,.3),5); r=np.random.default_rng(6)
    if s in('next','foot'): x.shaft((-2.6,1.6,2.5),(.75,-.55,-.60),3.6,.35,.7,(.050,.052,.054),.35)
    n=420; p=r.uniform([-2.6,-1.0,.1],[1.0,1.6,1.7],(n,3)); v=r.normal(0,.0005,(n,3)); q=p+v*f; x.dust(q,q-v,np.tile([.95,.97,1.],(n,1))*r.uniform(.02,.14,(n,1)),np.full(n,.0008),x.c['foc'],.006,.02,.12)
    # slip thrown off the lip while it fights, and the drops off her thumb
    if f<284:
        m=300; k=np.arange(m); t0=r.uniform(-8,284,m); u=f-t0; a=np.array([phi(q) for q in t0]); R=.089; A=np.c_[R*np.cos(a),R*np.sin(a),np.full(m,ZW+HP)]; V=np.c_[np.sin(a),-np.cos(a),r.uniform(.1,.5,m)]*r.uniform(.010,.030,m)[:,None]; on=(u>0)&(u<16); P=lambda u:A+V*u[:,None]+np.c_[0*u,0*u,-.00545*u*u]; x.dust(P(u),P(np.maximum(u-.7,0)),np.tile([.62,.24,.11],(m,1))*on[:,None],r.uniform(.0008,.0022,m),x.c['foc'],.003,.001,.02)
    if s=='wet':
        for t0 in(338,345,351,358): 
            u=f-22-t0
            if 0<u<9: P=TH_+np.array([0,0,-.00545*u*u]); x.dust(P[None],(P+[0,0,.006])[None],np.array([[.9,.95,1.]])*.9,np.array([.0022]),x.c['foc'],.002,.001,.02)
TH_=np.array([-.29,.12,ZW+.12])
def ripple(f,x,y,c):
    """rings from where her fingers go in, come out, and from each drop that falls back"""
    z=0.*x
    for t0,A,dx in((313,.0024,0.),(337,.0020,0.),(343,.0013,.008),(350,.0012,-.006),(357,.0010,.004)):
        u=f-t0
        if u<=0: continue
        d=np.hypot(x-c[0]-dx,y-c[1]); q=d-.0042*u; z+=A*exp(-u/13)*np.cos(q/.0135*2*pi)*np.exp(-(q/.020)**2)*np.clip(1.2-d/.12,0,1)
    if 313<f<337: d=np.hypot(x-c[0],y-c[1]); z+=.0009*np.cos(d/.012*2*pi-f*1.15)*np.exp(-d/.030)
    return z
AO,HO=175.,.104      # her outside hand: where its palm is, degrees round and height
AT,HT_=248.,.046      # his, cupping the foot of it
def yld(f,ang,h,amp=.42):
    """how far a hand that is holding on lets itself be pushed: late, and not all the way"""
    return float(np.clip(runout(f-1.6,radians(ang),h)*amp,-.0085,.0085))
def her_y(f): t=f-111; return yld(f,AO,HO,.42+.22*sm(108,122,f))+(.0075*exp(-t/8.)*cos(t*.62) if t>0 else 0.)      # the push she gets when he lets go
def his_y(f): return yld(f,AT,HT_)
def far_y(f): return yld(f,FARA,FARH)
def press(f,who=None,mir=False):
    """(middle, height, half width, half height, strength, push) of each hand on the outside of the wall"""
    a=who if who is not None else 1-sm(100,111,f); return [(radians(AO+40),HO-.012,1.34,.080,1-sm(284,300,f),her_y(f)),(radians((180-AT-22) if mir else AT+22),HT_-.004,.98,.050,a,his_y(f))]+([(radians(FARA+16),FARH-.004,1.05,.062,a,far_y(f))] if mir else [])
LA=radians(196)
def pin(f): return float(np.clip(runout(f-1.2,LA,HP*.97)*.45,-.011,.011))*(1-.0*f)
def pinchp(f):
    k_=sm(394,404,f)*(1-sm(512,522,f)); return [(LA,HP*.82,.85,.100,k_,pin(f))] if k_>0 else []
def potmesh(f,seed=0,k=1.,nT=132,nH=30,P=()):
    """rest-frame vertices: outside up, over the lip, inside down"""
    e,b,l=off(f)*k,buck(f)*k,lipw(f)*k; th=np.arange(nT)/nT*2*pi; hs=np.r_[np.linspace(0,1,nH),[1.018,1.026,1.018],np.linspace(1,.09,nH-4),[.07,.07]]; wall=np.r_[np.zeros(nH),[.18,.5,.82],np.ones(nH-4),[1.,1.]]; V=np.zeros((len(hs),nT,3))
    for i,(h,w_) in enumerate(zip(hs,wall)):
        u=min(h,1.); g=sin(pi*min(1,u*.96)**1.25)**2*.75+.40*u**3; r=Rz(u*HP)-w_*TW_+b*g*(np.cos(3*th+.7+seed)+.45*np.cos(2*th+2.1+seed)-.35*np.cos(5*th+seed)*u); 
        if i>=len(hs)-1: r=r*0+.002
        z=HP*h+l*u*u*(np.cos(2*th+1.1+seed)+.5*np.cos(3*th))-.10*b*g; ex=e*u**1.25; c=fold(f)*k; gs=np.exp(-(np.angle(np.exp(1j*(th-2.2)))/.62)**2); r=np.maximum(r-c*.060*u**2.2*gs+c*.010*u**2*np.exp(-(np.angle(np.exp(1j*(th+.9)))/.8)**2),.012); z=z-c*.050*u**3*gs; V[i]=np.stack([r*np.cos(th)+ex,r*np.sin(th),z],-1)
    global PRS; PRS=np.zeros(V.shape[:2])
    for a0,h0,wa,wh,st,y in P:
        if st<=0: continue
        rh=np.hypot(V[...,0],V[...,1]); al=np.arctan2(V[...,1],V[...,0])+phi(f); da=np.abs(np.angle(np.exp(1j*(al-a0)))); z=V[...,2]; q=lambda x:x*x*(3-2*x); m=q(np.clip((wa*1.45-da)/(wa*.75),0,1))*q(np.clip((wh*1.5-np.abs(z-h0))/(wh*.8),0,1))*st*(hs<1.03)[:,None]*(hs>.075)[:,None]
        hold=Rz(np.clip(z,0,HP))-wall[:,None]*TW_-.0040*q(np.clip((wa-da)/(wa*.6),0,1))+y; n_=rh*(1-m)+hold*m; g_=n_/np.maximum(rh,1e-6); V[...,0]*=g_; V[...,1]*=g_; PRS=np.maximum(PRS,m)
    return V
def runout(f,ang,h):
    """what a still hand feels at this place: how far the wall stands out from true"""
    a=ang-phi(f); u=h/HP; g=sin(pi*min(1,u*.96)**1.25)**2*.75+.40*u**3; return off(f)*u**1.25*cos(a)+buck(f)*g*(cos(3*a+.7)+.45*cos(2*a+2.1)-.35*cos(5*a)*u)
def watdisc(K,old,nm):
    """the same water with enough skin on it to move"""
    global WAT
    th=np.arange(72)/72*2*pi; rs=np.linspace(.0015,.064,34); V=np.stack([np.outer(rs,np.cos(th)),np.outer(rs,np.sin(th)),np.full((34,72),.040)],-1).reshape(-1,3); F=[(i*72+j,i*72+(j+1)%72,(i+1)*72+(j+1)%72,(i+1)*72+j) for i in range(33) for j in range(72)]+[tuple(range(71,-1,-1))][::-1]
    o=K.mesh('watd',V,F,old.data.materials[0],180); o.location=old.location; old.hide_render=True; old.hide_viewport=True; WAT=(o,V); return o
def build(K):
    global POT,POT2,A1,A2,A3,PH_
    import bpy
    from cast import Actor,stand,clothmat,SKIN
    import dress as D
    from figure import eul,nrm,rot,BI
    r=np.random.default_rng(31); PH_={}
    clay=K.mat('clay',lambda t:(lambda p,x:(lambda n,rg:dict(col=t.mix(n,(.215,.050,.020),(.420,.115,.045)),ro=t.add(.27,t.mul(n,.20)),coat=.22,cr=.20,nor=t.bump(t.add(t.mul(t.mul(rg,t.m('SUBTRACT',1.,t.mul(t.a('Attribute',attribute_name='press').outputs['Fac'],.94))),t.add(.14,t.mul(n,.34))),t.mul(n,.30)),.40,.0016)))(t.noise(p,26.,5),t.m('SINE',t.add(t.mul(x[2],1150.),t.mul(t.m('ARCTAN2',x[1],x[0]),1.)))))(t.pos(),t.xyz(t.pos())))
    dry=lambda nm,a,b,ro=.9:K.mat(nm,lambda t:dict(col=t.mix(t.noise(t.pos(),14.,6),a,b),ro=ro,nor=t.bump(t.add(t.noise(t.pos(),40.,5),t.mul(t.m('SINE',t.mul(t.xyz(t.pos())[2],700.)),.3)),.35,.002)))
    steel=K.mat('whead',lambda t:(lambda p,x:dict(col=t.mix(t.ramp(t.noise(p,9.,6),.44,.62),(.40,.40,.40),(.26,.232,.205)),met=t.m('SUBTRACT',.9,t.mul(t.ramp(t.noise(p,9.,6),.44,.62),.85)),ro=.32,nor=t.bump(t.m('SINE',t.mul(t.m('SQRT',t.add(t.mul(x[0],x[0]),t.mul(x[1],x[1]))),2200.)),.15,.0005)))(t.pos(),t.xyz(t.pos())))
    iron=K.mat('iron',lambda t:dict(col=t.mix(t.ramp(t.noise(t.pos(),7.,7,.65),.46,.68),(.060,.058,.058),(.20,.095,.045)),met=.75,ro=t.add(.34,t.mul(t.noise(t.pos(),24.,4),.3)),nor=t.bump(t.noise(t.pos(),50.,4),.4,.002))); gm=K.gold('spokes',tone=(.80,.50,.19),dark=(.34,.18,.07),ro=.30,scale=5.,brush=.6,age=.30)
    wood=K.mat('wood',lambda t:dict(col=t.mix(t.noise(t.a('Mapping',{'Vector':t.pos(True),'Scale':(1.2,9.,9.)}).outputs[0],2.2,6,.65,.8),(.115,.070,.040),(.25,.165,.10)),ro=.7,nor=t.bump(t.noise(t.pos(True),14.,6),.4,.003))); slab=K.mat('slab',lambda t:dict(col=t.mix(t.noise(t.pos(True),1.9,7),(.085,.082,.080),(.18,.172,.165)),ro=t.add(.55,t.mul(t.noise(t.pos(True),3.,5),.3)),nor=t.bump(t.noise(t.pos(True),20.,5),.4,.004))); lime=K.mat('lime',lambda t:dict(col=t.mix(t.noise(t.pos(True),1.3,7),(.13,.138,.145),(.235,.245,.25)),ro=.95,nor=t.bump(t.noise(t.pos(True),9.,6),.5,.01)))
    # ---- two wheels, one build
    def station(x0,nm):
        W=bpy.data.objects.new('spin'+nm,None); K.COL.objects.link(W); parts=[]
        def P(o): o.parent=W; parts.append(o); return o
        P(K.lathe('head',[(0,-.022),(.150,-.022),(.156,-.018),(.156,-.004),(.152,0),(0,0)],steel,96,.004)).location=(0,0,ZW); P(K.lathe('shaft',[(0,0),(.018,0),(.018,ZW-.02),(0,ZW-.02)],iron,24,0)); P(K.lathe('hub',[(0,-.045),(.052,-.045),(.056,.0),(.052,.045),(.030,.060),(0,.060)],iron,40,.008)).location=(0,0,FZ); P(K.lathe('web',[(0,-.022),(.128,-.022),(.134,-.017),(.134,.017),(.128,.022),(0,.022)],iron,72,.004)).location=(0,0,FZ); K.lathe('step',[(0,.03),(.045,.03),(.075,.0),(0,0)],iron,32,.004).location=(x0,0,0)
        for a in np.arange(6)*pi/3+.3: b=P(K.lathe('wb',[(0,.010),(.008,.010),(.010,.006),(.010,0)],iron,6,0)); b.location=(.108*cos(a),.108*sin(a),FZ+.021)
        P(K.ring('rim',FR+.030,K.rprof(.034,.032,.010),iron,140)).location=(0,0,FZ); e=K.emblem('mark',8*S8,gm,.030,ridge=False); e.parent=W; e.rotation_euler=(-pi/2,0,0); e.location=(0,-(4-3.67)*S8*-1*-1,FZ); parts.append(e)
        # the foot of the stem stops short of the rim, so it is carried out to it on a shoe; the arch is bolted straight to it
        P(K.box('shoe',(.085,.075,.026),iron,.004,2)).location=(0,-3.72*S8-.028,FZ)
        for a in np.linspace(.25,pi-.25,7): b=P(K.lathe('bolt',[(0,.010),(.009,.010),(.011,.006),(.011,0)],iron,6,0)); b.location=(3.93*S8*cos(a),3.93*S8*sin(a),FZ+.016)
        K.mover(W,lambda f,x0=x0,nm=nm:K.M((x0,0,0),K.ax((0,0,1),phi(f) if nm=='1' else phi(f-900))))
        for sx in(-1,1):   # the bench: legs outside the flywheel, a splash board, a shelf for the water
            for yy in(-.34,.30): K.box('leg',(.055,.055,ZW-.05),wood,.005,2,org=(0,0,(ZW-.05)/2)).location=(x0+sx*.545,(-.04 if yy>0 and sx==(-1 if nm=='1' else 1) else yy),0)
            K.box('rl',(.055,.70,.06),wood,.005,2).location=(x0+sx*.545,-.02,ZW-.06)
        K.box('fr',(1.14,.05,.045),wood,.005,2).location=(x0,-.40,.024); K.box('sh',(.26,.27,.022),wood,.004,2).location=(x0-.33,.015,ZW-.035)      # clear of his thigh
        x0==0 and setattr(K.box('sh2',(.20,.42,.022),wood,.004,2),'location',(x0+.42,.09,ZW-.035)); K.tube('br',[(x0-.55,.24,.30),(x0+.55,.24,.30)],.012,iron) if 0 else None
        bw=K.lathe('bowl',[(0,.004),(.040,.004),(.062,.022),(.074,.052),(.070,.054),(.056,.026),(.036,.012),(0,.012)],dry('bw'+nm,(.24,.27,.29),(.36,.39,.40),.35),64,.004); bw.location=(x0-.285,.030,ZW-.024); wt=K.lathe('wat',[(0,.040),(.064,.040)],K.mat('wat'+nm,lambda t:dict(col=(.26,.085,.040),ro=.03,coat=1.,cr=.02,spec=.6,nor=t.bump(t.m('SINE',t.mul(t.m('SQRT',t.add(t.mul(t.xyz(t.pos())[0],t.xyz(t.pos())[0]),t.mul(t.xyz(t.pos())[1],t.xyz(t.pos())[1]))),t.add(300.,0.))),.06,.001))),64,0); wt.location=bw.location; wt=watdisc(K,wt,nm) if nm=='1' else wt; x0==0 and setattr(K.box('spg',(.07,.05,.032),dry('spg'+nm,(.46,.35,.17),(.62,.50,.28)),.014,3),'location',(x0+.42,.10,ZW-.008)); bw.scale=wt.scale=(1.35,1.35,1.)
        V=potmesh(0); n,m=V.shape[:2]; o=K.mesh('pot',V.reshape(-1,3),[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(n-1) for j in range(m)],clay,180); o.parent=W; o.location=(0,0,ZW); return o
    POT=station(0,'1'); POT2=station(X2,'2')
    # stools
    for x,y in((0,.56),(-.66,.34),(X2+.66,.34),(X2,.58)):
        K.lathe('stl',[(0,0),(.155,0),(.165,.012),(.160,.034),(0,.030)],wood,48,.006).location=(x,y,.455)
        for q in range(3): a=q*2*pi/3+pi/2; K.tube('sl',[(x+.09*cos(a),y+.09*sin(a),.46),(x+.17*cos(a),y+.17*sin(a),.0)],.014,wood)
    # ---- the room: shelves of what other hands got right
    K.box('floor',(8,6,.1),slab,0,org=(0,0,-.05)).location=(-.8,.8,0); K.box('wall',(8,.1,3.4),lime,0).location=(-.8,2.05,1.7); K.box('wall2',(.1,6,3.4),lime,0).location=(1.75,.8,1.7)
    gl=[dry('g%d'%i,a,b,q) for i,(a,b,q) in enumerate((((.44,.40,.35),(.58,.54,.48),.9),((.30,.20,.14),(.42,.29,.21),.85),((.20,.25,.27),(.31,.37,.38),.30),((.62,.60,.55),(.74,.72,.67),.45)))]
    for k,z in enumerate((.62,1.06,1.50,1.94)):
        K.box('shelf',(3.9,.30,.030),wood,.004,2).location=(-.95,1.86,z)
        x=-2.8
        while x<.9:
            q=r.uniform(.050,.085); h=r.uniform(.09,.26); a=r.uniform(.5,1.); pr=[(0,0),(q*.62,0),(q*.70,.006)]+[(q*(.70+.36*sin(pi*(.15+.75*u)*a)),h*u) for u in np.linspace(.08,1,9)]; pr+= [(p[0]-.006,p[1]) for p in pr[:2:-1]]+[(0,.01)]; o=K.lathe('pt',pr,gl[r.integers(4)],36,.003); o.location=(x+q,1.85+r.uniform(-.05,.05),z+.015); x+=2*q+r.uniform(.02,.09)
    # ---- people. Clay is on everybody to the wrist.
    def wetskin(nm,sk,hx): 
        a,b=SKIN[sk]
        def fn(t):
            q=t.a('Attribute',attribute_name='rest').outputs['Vector']; x=t.xyz(q); n=t.noise(q,13.,4); m=t.noise(q,55.,5); g=t.mul(t.ramp(t.m('ABSOLUTE',x[0]),hx+.004,hx+.066),t.ramp(t.add(m,t.mul(n,.4)),.48,.74)); return dict(col=t.mix(g,t.mix(t.ramp(n,.35,.7),a,b),t.mix(m,(.27,.075,.032),(.44,.155,.075))),ro=t.m('SUBTRACT',.50,t.mul(g,.10)),ss=.04,coat=t.mul(g,.14),cr=.30,nor=t.bump(t.add(t.add(t.noise(q,380.,2),t.mul(m,.6)),t.mul(g,1.2)),.22,.0013))
        return K.mat(nm,fn)
    rust=clothmat(K,'rust',(.34,.31,.255),(.50,.465,.39),.95,.2); indi=clothmat(K,'indi',(.045,.070,.125),(.085,.120,.19),.95,.25); ochr=clothmat(K,'ochr',(.40,.27,.10),(.52,.37,.16),.95,.2); den=clothmat(K,'den',(.065,.075,.095),(.12,.135,.16)); ap=clothmat(K,'apr',(.36,.34,.31),(.50,.475,.435),.97,.1); lea=K.mat('lea',lambda t:dict(col=t.mix(t.noise(t.pos(),18.,4),(.045,.030,.020),(.12,.080,.050)),ro=.6)); hrb=K.mat('hrb',lambda t:dict(col=(.012,.009,.008),ro=.6,nor=t.bump(t.noise(t.pos(),240.,3),.8,.003))); hrg=K.mat('hrg',lambda t:dict(col=t.mix(t.noise(t.pos(),60.,4),(.20,.195,.19),(.46,.45,.44)),ro=.6,nor=t.bump(t.noise(t.pos(),240.,3),.8,.003)))
    def sdf(x0): return lambda p:(lambda q,h:(hypot(q[0],q[1])-float(Rz(h))) if 0<=h<=HP else max(hypot(q[0],q[1])-.09,h-HP,-h))(np.array(p)-[x0,0,ZW],p[2]-ZW)
    def seat(b,x,y,face,lean,hz=.60,spread=.27,fwd=.36,feet=None):
        """on the stool, thighs either side of the wheel"""
        R=rot((0,0,1),radians(face)); b.reset((0,0,0),R); b.fk(); hip=(b.j('upperleg01.L')+b.j('upperleg01.R'))/2; b.loc=np.array([x,y,hz])-hip; b.set(spine05=(lean*.42,0,0),spine04=(lean*.25,0,0),spine03=(lean*.22,0,0),spine02=(lean*.16,0,0),neck01=(lean*.10,0,0),neck02=(lean*.10,0,0),head=(lean*.20,0,0)); b.fk(); fw=R@np.array([0,-1.,0]); sd=R@np.array([1.,0,0]); an=b.h[BI['foot.L']][2]+D.SOLE*b.H/1.7; o=np.array([x,y,0.])
        for k,s_ in(('L',1),('R',-1)): t=(o+fw*fwd+sd*s_*spread+[0,0,an]) if feet is None or k not in feet else np.array([an if q is None else q for q in feet[k][0]],float); b.leg(k,t,pole=fw*.8+sd*s_*.55+np.array([0,0,.6]),foot=(R@eul(0,0,s_*14)) if feet is None or k not in feet else R@feet[k][1])
        return b
    def cup(b,k,x0,ang,hc,down,pole,fw=1.,pad=.0045,rt=.030):
        """palm on the wall, fingers round it, thumb left free to find the lip"""
        n=np.array([cos(ang),sin(ang),0]); tg=np.array([-sin(ang),cos(ang),0])*fw; fg=nrm(tg-n*.30+np.array([0,0,-down])); R=float(Rz(hc)); c=np.array([x0,0,ZW+hc])+n*(R+rt); w=c-fg*.080; hand=b.handrot(k,nrm(-n+np.array([0,0,-.05])),fg); b.curl(k,(4,4,4,4)); b.arm(k,w,pole,hand); b.grasp(k,sdf(x0),pad=pad,mx=(62,66,44)); return dict(k=k,w=w,hand=b.G[BI['wrist.'+k]].copy(),n=n,ang=ang,h=hc,pole=pole,R=b.R.copy())
    def spread0(b,k,c,gap=1.):
        """four fingers side by side, touching"""
        best=(9,0)
        for sp in np.arange(-4,22.1,1.):
            b.curl(k,c,spread=sp); b.fk(); T=[b.tip(k,j) for j in(2,3,4,5)]; e=sum(abs(np.linalg.norm(T[j+1]-T[j])-b._fr()*2.02*gap) for j in range(3))
            if e<best[0]: best=(e,sp)
        b.curl(k,c,spread=best[1]); b.fk(); return best
    def adduct(b,k,F,rr=1.):
        """close the gaps: each finger swings in until it lies against the next one, and stays on the clay"""
        n,_=b.palm(k); fr=b._fr()
        def pts(j):
            B=[BI[f'finger{j}-{q}.{k}'] for q in(1,2,3)]; e_=b.h[B[2]]+(b.h[B[2]]-b.h[B[1]])*.9; P=[b.j(f'finger{j}-2.{k}'),b.j(f'finger{j}-3.{k}'),b.pt(f'finger{j}-3.{k}',e_)]; return np.array([P[0]*(1-t)+P[1]*t for t in(.5,1.)]+[P[1]*(1-t)+P[2]*t for t in(.5,1.)])
        def sd(A,B): return min(np.linalg.norm(a-(B[i]*(1-t)+B[i+1]*t)) for a in A[-2:] for i in range(3) for t in(0,.25,.5,.75,1.))
        for j,o in((2,3),(4,3),(5,4)):
            q=[BI[f'finger{j}-{u}.{k}'] for u in(1,2,3)]; R0=[b.R[i].copy() for i in q]; O=pts(o); ax=np.cross(b.h[q[1]]-b.h[q[0]],n); best=(9,None)
            for a_ in range(-24,25,3):
                for c_ in range(-24,25,4):
                    for c2 in(-14,0,14):
                        b.R[q[0]]=rot(n,radians(a_))@rot(ax,radians(c_))@R0[0]; b.R[q[1]]=rot(ax,radians(c2))@R0[1]; b.fk(); P=pts(j); r_=fr*(.86 if j==5 else 1); D_=[F(x_)-r_ for x_ in P[1:]]; e_=abs(sd(P,O)-fr*1.9)*1.0+sum(max(0,-x_)*2.5+max(0,x_-.001)*.8 for x_ in D_)+.00003*(abs(a_)+abs(c_)+abs(c2))
                        if e_<best[0]: best=(e_,b.R[q[0]].copy(),b.R[q[1]].copy(),[round(x_*1000,1) for x_ in D_],round(sd(P,O)*1000,1))
            b.R[q[0]],b.R[q[1]]=best[1],best[2]; b.fk(); print('finger',k,j,'off clay mm',best[3],'to next',best[4],'wants',round(fr*1900,1))
    def outer(b,k,x0,ang,hc,down,pole,fw=1.,yk='her',wr=.02,lift=.029):
        """the heel of the hand and four closed fingers along the outside of the wall"""
        a=radians(ang); n=np.array([cos(a),sin(a),0]); tg=np.array([-sin(a),cos(a),0])*fw; fg=nrm(tg-n*wr+np.array([0,0,-down])); R=float(Rz(hc)); hand=b.handrot(k,nrm(-n+np.array([0,0,-.06])),fg); F=sdf(x0); best=(9,None)
        for wr_,lf_ in [(x,y) for x in((.02,.14,.26,.38,.50) if yk=='her' else (wr,)) for y in np.arange(lift-.004,lift+.026,.003)]:
            fg=nrm(tg-n*wr_+np.array([0,0,-down])); hand=b.handrot(k,nrm(-n-tg*wr_*.9+np.array([0,0,-.06])),fg)
            w=np.array([x0,0,ZW+hc])+n*(R+lf_)-fg*.076; bs=spread0(b,k,((-8,-2,0),)*4); b.arm(k,w,pole,hand); b.grasp(k,F,pad=.0008,mx=(66,56,30),thumb=False,start=-26.); D_=[F(b.pt(f'finger{q}-3.{k}',b.h[BI[f'finger{q}-3.{k}']]*(1-z)+(b.h[BI[f'finger{q}-3.{k}']]*1.92-b.h[BI[f'finger{q}-2.{k}']]*.92)*z))-b._fr()*(.86 if q==5 else 1) for q in(2,3,4,5) for z in(0,.5,.9)]; KN=[F(b.j(f'finger{q}-{u}.{k}'))-b._fr()*1.25 for q in(2,3,4,5) for u in(1,2)]; e_=sum(max(0,-x-.001)*3+max(0,x-.003) for x in D_)+(sum(max(0,-x)*3+max(0,x-.004)*.8 for x in KN) if yk=='her' else 0)
            if e_<best[0]: best=(e_,(wr_,lf_),b.snap(),w)
        b.load(best[2]); w=best[3]; adduct(b,k,F); print('grip error mm',round(best[0]*1000,1),'lean, lift',best[1]); T=[b.tip(k,j) for j in(2,3,4,5)]; bt=(9e9,None); S_=b.snap()
        for x in range(-50,71,10):
            for y in range(-70,71,10):
                for z in(-6,8,22,36):
                    b.load(S_); b.curl_thumb(k,x,y,z); b.fk(); J_=[b.j(f'finger1-{q}.{k}') for q in(1,2,3)]; J_.append(b.pt(f'finger1-3.{k}',b.h[BI[f'finger1-3.{k}']]+(b.h[BI[f'finger1-3.{k}']]-b.h[BI[f'finger1-2.{k}']])*.9)); D_=[F(J_[u]*(1-v)+J_[u+1]*v)-b._fr()*1.12 for u in(1,2) for v in(.4,1.)]; t_=J_[3]; e_=sum((max(0,-q)*6+max(0,q-.0005)*2) for q in D_)+.10*np.linalg.norm(t_-b.tip(k,2)-np.array([0,0,.030]))+.02*(abs(x)+abs(y)+abs(z))/1000
                    if e_<bt[0]: bt=(e_,(x,y,z),[round(q*1000,1) for q in D_])
        b.load(S_); b.curl_thumb(k,*bt[1]); b.fk(); print('thumb',k,bt)
        print('outer',k,'gaps mm',[round(1000*np.linalg.norm(T[j+1]-T[j]),1) for j in range(3)],'tip off wall mm',[round(1000*(sdf(x0)(t)),1) for t in T],'spread',bs[1]); return dict(k=k,w=w,hand=b.G[BI['wrist.'+k]].copy(),n=n,yk=yk,pole=pole)
    def inner(b,k,x0,ang,h,fdir,pole,yk='her'):
        """four fingers down the inside, flat to the wall across from the hand outside, thumb hooked over the lip"""
        Fi=lambda p_:(lambda q_,h_:float(Rz(np.clip(h_,0,HP)))-TW_-hypot(q_[0],q_[1]))(np.array(p_)-[x0,0,ZW],p_[2]-ZW)
        a=radians(ang); n=np.array([cos(a),sin(a),0]); f_=nrm(fdir); f_=nrm(f_-n*(f_@n)*.62); best=(9,None)
        for tl in(-.05,.10,.25,.40):
            hand=b.handrot(k,nrm(n+np.array([0,0,tl])),f_)
            spread0(b,k,((6,12,8),(8,14,8),(9,15,8),(10,16,8))); tgt=np.array([x0,0,ZW+h])+n*(float(Rz(h))-TW_-b._fr()); w=tgt-f_*.15
            for _ in range(6): b.arm(k,w,pole,hand); w=w+tgt-(b.tip(k,2)+b.tip(k,3))/2
            mid=[Fi((b.j(f'finger{q}-{u}.{k}')))-b._fr() for q in(2,3,4,5) for u in(1,2,3)]; e_=sum(max(0,-x_)*3+max(0,x_-.004)*.6 for x_ in mid)
            if e_<best[0]: best=(e_,b.snap(),w,hand,tl)
        b.load(best[1]); w=best[2]; adduct(b,k,Fi); S_=b.snap(); am=radians(ang-4); rim=np.array([x0+cos(am)*(float(Rz(HP))+.006),sin(am)*(float(Rz(HP))+.006),ZW+HP-.004]); bt=(9,None); F=sdf(x0)
        for x in range(-60,71,10):
            for y in range(-70,71,10):
                for z in(-6,12,30,48):
                    b.load(S_); b.curl_thumb(k,x,y,z); b.fk(); J_=[b.j(f'finger1-{q}.{k}') for q in(1,2,3)]; t_=b.pt(f'finger1-3.{k}',b.h[BI[f'finger1-3.{k}']]+(b.h[BI[f'finger1-3.{k}']]-b.h[BI[f'finger1-2.{k}']])*.9); J_.append(t_); hit=sum(max(0,.0135-max(abs(np.hypot(*(q_[:2]-[x0,0]))-float(Rz(HP))+TW_/2)-TW_/2,q_[2]-ZW-HP)) for u in(0,1,2) for v in(.3,.65,1.) for q_ in[J_[u]*(1-v)+J_[u+1]*v]); e_=np.linalg.norm(t_-rim-nrm(rim-[x0,0,rim[2]])*b._fr())+hit*3
                    if e_<bt[0]: bt=(e_,(x,y,z))
        b.load(S_); b.curl_thumb(k,*bt[1]); b.fk(); fa_=nrm(b.j('wrist.'+k)-b.j('lowerarm01.'+k)); print('wrist bend',round(np.degrees(np.arccos(np.clip(fa_@b.palm(k)[1],-1,1))))); print('inner',k,'tilt',best[4],'wall err',round(best[0]*1000,1),'thumb miss mm',round(bt[0]*1000,1),'pads off mm',[round(1000*(Fi(b.tip(k,q))-b._fr()),1) for q in(2,3,4,5)],'reach left',round(np.linalg.norm(b.j('wrist.'+k)-w)*1000,1)); return dict(k=k,w=w,hand=b.G[BI['wrist.'+k]].copy(),n=n,yk=yk,pole=pole)
    def lean_off(b,o,sg):
        """turn and tip his head until there is clear air between the two of them"""
        hs=[(q,b.R[BI[q]].copy()) for q in('neck01','neck02','head')]; O=[o.j(q) for q in('head','neck02','upperarm01.R' if sg>0 else 'upperarm01.L','neck01')]; best=(-9,None)
        for x in(-14,-8,0,8):
            for y in(-16,-8,0,8,16):
                for z in(-16,-8,0,8,16):
                    b.set(**{q:R0@eul(x*c_,y*c_,z*c_) for (q,R0),c_ in zip(hs,(.5,.5,.6))}); b.fk(); h=b.G[BI['head']]@np.array([0,-.02,.09])+b.j('head'); d=min(np.linalg.norm(h-q-np.array([0,0,.09 if i==0 else 0])) for i,q in enumerate(O)); v=d-.0022*(abs(x)+abs(y)+abs(z))/3
                    if v>best[0]: best=(v,(x,y,z),d)
        x,y,z=best[1]; b.set(**{q:R0@eul(x*c_,y*c_,z*c_) for (q,R0),c_ in zip(hs,(.5,.5,.6))}); b.fk(); print('head clear by m',round(best[2],3),best[1])
    def onwrist(b,k,o,ok,pole,yk='her',at=.62,cr=.30):
        """his other hand, laid along the back of the pupil's forearm with the fingers toward the pupil's hand, so it reads as a hand from any side"""
        A,E=o.j('wrist.'+ok).copy(),o.j('lowerarm01.'+ok).copy(); ax=nrm(E-A); up=nrm(np.array([0,-.25,1.])-ax*(ax@np.array([0,-.25,1.]))); sd=nrm(np.cross(ax,up)); sd=sd if sd[0]*(1 if k=='L' else -1)>0 else -sd
        m=A+(E-A)*at; f_=nrm(-ax+sd*cr-up*.06); pn_=nrm(-up); hand=b.handrot(k,pn_,f_); cap=lambda p:(lambda t:np.linalg.norm(p-(A+(E-A)*t))-.029)(float(np.clip((np.array(p)-A)@(E-A)/((E-A)@(E-A)),0,1))); best=(9,None)
        for lf in np.arange(.040,.062,.003):
            w=m+up*lf-sd*cr*.07; spread0(b,k,((8,10,5),(8,10,5),(9,11,5),(10,12,6)),gap=1.12); b.arm(k,w,pole,hand); b.grasp(k,cap,pad=.001,mx=(40,44,30),thumb=False,start=-14.); D_=[cap(b.tip(k,q))-b._fr() for q in(2,3,4,5)]; e_=sum(max(0,-x-.001)*3+max(0,x-.002) for x in D_)
            if e_<best[0]: best=(e_,b.snap(),w,[round(x*1000,1) for x in D_])
        b.load(best[1]); w=best[2]; b.curl_thumb(k,14,-30,16); b.fk(); print('onwrist',k,'tips off arm mm',best[3],'reach left mm',round(1000*np.linalg.norm(b.j('wrist.'+k)-w),1)); return dict(k=k,w=w,hand=b.G[BI['wrist.'+k]].copy(),n=np.array([cos(radians(AO)),sin(radians(AO)),0]),yk=yk,pole=pole)
    hidehead=('spine','pelvis','upperleg','lowerleg','foot','toe','clavicle','shoulder01','breast')
    # her
    fL={'R':(np.array([-.255,.425,FZ+.034+.105]),eul(4,0,-10)),'L':(np.array([.405,.44,None]),eul(0,0,6))}      # one boot over the wheel, the other planted outside it
    cb=K.mat('cb',col=(.011,.008,.007),ro=.45); cg=K.mat('cg',col=(.20,.19,.185),ro=.5)
    A1=Actor(K,'woman',1.66,'brown',lambda b:stand(b,0,0,0,0,w=.12)); A1.b.dq=True; A1.skin=wetskin('sk1','brown',abs(A1.b.h[BI['wrist.L']][0])); b=A1.b
    def knee(b,k): q=b.j('lowerleg01.'+k); fw=b.Rw@np.array([0,-1.,0]); b.arm(k,q-fw*.085+np.array([0,0,.128]),pole=(b.Rw@np.array([1. if k=='L' else -1.,.5,0])),hand=((0,0,-1.),fw+np.array([0,0,-.2]))); b.curl(k,(14,18,22,26),thumb=(6,-6,10))
    def her(b,lean=30): return seat(b,0,.575,0,lean,feet=fL)
    A1.garment('shirt',rust,ease=.026,smooth=30,hem=.03,sleeve=.46,stiff=3.,cuffs=False); A1.collar(rust,h=.030,flare=.12,fall=.3); A1.garment('pants',den,ease=.030,leg=.94,top=.10); A1.belt(lea); A1.boots(lea,shaft=.5); A1.b.browlen=.7; A1.b.browfine=1; A1.body(sub=1); A1.coils(cb,N=24000,L=.030,r=.0022,line=-.022,wire=.00016,seed=2)
    her(b,37); g1=outer(b,'R',0,AO,HO,.10,(-.9,.5,.0)); g2=inner(b,'L',0,AO+9,.080,(-.42,-.36,-.80),(.75,.15,.95)); PH_['two']=(b.snap(),[g1,g2])
    # the lip between a wet thumb and one finger, the other hand steadying the wall outside
    her(b,40); g2=cup(b,'L',0,radians(-4),.082,.10,(.9,.5,.1),fw=-1.); La=radians(196); Rl=float(Rz(HP))-TW_/2; LIPP=np.array([Rl*cos(La),Rl*sin(La),ZW+HP-.010]); b.pinch('R',LIPP,nrm((.80,.10,-.58)),nrm((.34,-.62,-.72)),pole=(-.9,.6,.1),curl=((44,40,16),(56,52,26),(62,58,34),(66,62,36)),gap=TW_+.0165); rest_on(b,'R',La,sdf(0)); print('lip pinch miss mm',round(b.miss*1000,2)); PH_['lip']=(b.snap(),[dict(k='R',w=b.j('wrist.R').copy(),hand=b.G[BI['wrist.R']].copy(),n=np.array([cos(La),sin(La),0]),ang=La,h=HP*.97,pole=(-.9,.6,.1),R=b.R.copy()),g2])
    her(b,38); g2=cup(b,'L',0,radians(8),.070,.18,(.9,.5,.1),fw=-1.); b.pinch('R',np.array([-.285,.028,ZW+.016]),nrm((.55,-.10,-.80)),nrm((.10,-.42,-.90)),pole=(-.9,.6,.2),curl=((30,30,12),(50,48,24),(60,56,30),(64,60,34)),gap=.030); PH_['dip']=(b.snap(),[dict(k='R',w=b.j('wrist.R').copy(),hand=b.G[BI['wrist.R']].copy(),pole=(-.9,.6,.2),R=b.R.copy()),g2])
    her(b,40); knee(b,'R'); PH_['rest']=(b.snap(),[])
    # him
    A2=Actor(K,'elder',1.74,'deep',lambda b:stand(b,0,0,0,0,w=.12)); A2.b.dq=True; A2.skin=wetskin('sk2','deep',abs(A2.b.h[BI['wrist.L']][0])); b=A2.b; A2.garment('shirt',indi,ease=.030,smooth=30,hem=.03,sleeve=.62,stiff=3.,cuffs=True); A2.collar(indi,h=.034,flare=.12,fall=.3); A2.garment('pants',den,ease=.030,leg=.94,top=.10); A2.belt(lea); A2.boots(lea,shaft=.5); A2.b.browlen=.7; A2.b.browfine=1; A2.body(sub=1); A2.coils(cg,N=24000,L=.012,r=.0013,line=-.012,wire=.00016,seed=3)
    def him(b,x,face,lean=26,y=.34): return seat(b,x,y,face,lean,spread=.20,fwd=.09)
    him(b,-.60,74,38); g=outer(b,'R',0,AT,HT_,.02,(-.5,-.8,.2),yk='his'); A1.b.load(PH_['two'][0]); gL=onwrist(b,'L',A1.b,'R',(-.3,.9,.4)); lean_off(b,A1.b,1); PH_['old']=(b.snap(),[g,gL])
    him(b,-.62,78,14); knee(b,'L'); knee(b,'R'); PH_['off']=(b.snap(),[])
    him(b,-.62,78,27); knee(b,'L'); g=cup(b,'R',0,radians(236),.112,.02,(-.5,-.8,.3),fw=1.); PH_['near']=(b.snap(),[g])
    him(b,X2+.62,-78,16); knee(b,'L'); knee(b,'R'); PH_['sat']=(b.snap(),[])
    pass
    # and the next one, who is having the same day she was
    A3=Actor(K,'novice',1.72,'olive',lambda b:stand(b,0,0,0,0,w=.12)); A3.b.dq=True; A3.skin=wetskin('sk3','olive',abs(A3.b.h[BI['wrist.L']][0])); b=A3.b; A3.garment('shirt',ochr,ease=.028,smooth=30,hem=.03,sleeve=.46,stiff=3.,cuffs=False); A3.collar(ochr,h=.030,flare=.12,fall=.3); A3.garment('pants',den,ease=.030,leg=.94,top=.10); A3.belt(lea); A3.boots(lea,shaft=.5); A3.b.browlen=.7; A3.b.browfine=1; A3.body(sub=1); A3.coils(cb,N=24000,L=.016,r=.0015,line=-.020,wire=.00016,seed=4)
    f3={'R':(np.array([X2-.255,.425,FZ+.034+.105]),eul(4,0,-10)),'L':(np.array([X2+.405,.44,None]),eul(0,0,6))}; seat(b,X2,.575,0,37,feet=f3); g1=outer(b,'R',X2,AO,HO,.10,(-.9,.5,.0)); g2=inner(b,'L',X2,AO+9,.080,(-.42,-.36,-.80),(.75,.15,.95)); PH_['two2']=(b.snap(),[g1,g2]); b=A2.b
    him(b,X2+.61,-60,41,.24); g=outer(b,'L',X2,180-AT,HT_,.02,(.3,-.5,-.9),fw=-1.,yk='his'); g3=outer(b,'R',X2,FARA,FARH,.02,FARP,fw=1.,yk='his'); g3['yk']='far'; PH_['knee']=knee; lean_off(b,A3.b,-1); PH_['old2']=(b.snap(),[g,g3]); print('FAR clear mm',round(1000*clear(b,'R',A3.b,'L')),'reach',round(1000*np.linalg.norm(b.j('wrist.R')-g3['w']))); b=A3.b   # one hand on the clay this time; the other stays on his own knee (Astra, Jan 1: behind her arm it looked like hers)
    # ---- north light through a high window, a work lamp low on the right
    K.area('win',(-2.7,-.7,2.5),(-.3,.1,.6),1.1,120,(.84,.92,1.),sy=1.7); K.area('win2',(-.9,-1.6,2.7),(-1.3,.3,.5),1.0,20,(.88,.94,1.)); K.area('bulb',(.95,.75,1.15),(.05,.05,.60),.20,34,(1.,.66,.36)); K.area('floorb',(.30,-.9,1.1),(0,.05,.12),.5,12,(.9,.94,1.)); K.area('bk',(-.9,.6,2.8),(-.9,1.9,1.2),1.4,17,(.9,.94,1.)); K.world(lambda t,x,y,z:((.022,.025,.030,1),(.022,.025,.03,1)))
def segd(a,b,c,d):
    u=np.linspace(0,1,9)[:,None]; P=a+(b-a)*u; Q=c+(d-c)*u; return float(np.min(np.linalg.norm(P[:,None]-Q[None],axis=2)))
def clear(u,k,o,ok):
    """least air, in metres, between his sleeve and the pupil's arm and body; the last of his forearm is meant to touch"""
    S_,E_,W_=[u.j(q+'.'+k) for q in('upperarm01','lowerarm01','wrist')]; s_,e_,w_=[o.j(q+'.'+ok) for q in('upperarm01','lowerarm01','wrist')]; M_=E_+(W_-E_)*.55
    return min(min(segd(A,B,s_,e_)-.098 for A,B in((S_,E_),(E_,M_))),min(segd(A,B,e_,w_)-.074 for A,B in((S_,E_),(E_,M_))),min(segd(A,B,o.j('spine01'),o.j('spine04'))-.185 for A,B in((S_,E_),(E_,W_))),segd(S_,E_,o.j('neck01'),o.j('head'))-.13)
def bestpole(b,S,q,o,ok,w=None,hd=None):
    best=(-9,None)
    for az in range(0,360,20):
        for el in(-20,5,30,55,80):
            p=(cos(radians(az))*cos(radians(el)),sin(radians(az))*cos(radians(el)),sin(radians(el))); b.load(S); b.arm(q['k'],q['w'] if w is None else w,p,q['hand'] if hd is None else hd); c=clear(b,q['k'],o,ok)-.25*max(0,np.linalg.norm(b.j('wrist.'+q['k'])-(q['w'] if w is None else w))-.004)*10
            if c>best[0]: best=(c,p)
    return best
def rest_on(b,k,La,sd,pole=(-.9,.6,.1),pd=(-.0027,-.0007,.0022,.0022,.0022)):
    """tip the hand about its thumb until the fingertips are on the wall as well, and nothing is inside it"""
    from figure import BI,rot as rot_; ta=np.array([-sin(La),cos(La),0]); n=np.array([cos(La),sin(La),0]); h0=b.G[BI['wrist.'+k]].copy(); w0=b.j('wrist.'+k).copy(); T=b.tip(k,1).copy(); T=T+n*(pd[0]-sd(T)); best=(9,0)
    def put(a):
        H=rot_(ta,radians(a))@h0; w=w0
        for _ in range(3): b.arm(k,w,pole,H); w=w+T-b.tip(k,1)
        b.arm(k,w,pole,H)
    for a in range(-60,61,2):
        put(a); q=[sd(b.tip(k,i)) for i in(2,3,4,5)]; e=abs(q[0]-pd[1])+.3*abs(q[1]-pd[2])+40*sum(max(0,y-.0015-x) for x,y in zip(q,pd[1:]))+.00004*abs(a)
        if e<best[0]: best=(e,a)
    put(best[1])
    for i in(2,3,4,5):     # each finger opens or shuts until its own tip is there
        R0=[b.R[BI[f'finger{i}-{j}.{k}']].copy() for j in(1,2,3)]; bb=(9,0)
        for c in range(-40,41,2):
            for j,wt in((1,1.),(2,.6),(3,.3)): b.R[BI[f'finger{i}-{j}.{k}']]=bend(b,k,i,radians(c*wt))@R0[j-1]
            b.fk(); d=sd(b.tip(k,i)); e=abs(d-pd[i-1])+(1 if d<pd[i-1]-.0012 else 0)+.00003*abs(c)
            if e<bb[0]: bb=(e,c)
        for j,wt in((1,1.),(2,.6),(3,.3)): b.R[BI[f'finger{i}-{j}.{k}']]=bend(b,k,i,radians(bb[1]*wt))@R0[j-1]
        b.fk()
    print('REST tilt',best[1],'tips off the clay mm',[round(1000*(sd(b.tip(k,i))-pd[i-1]),1) for i in(1,2,3,4,5)])
def bend(b,k,i,a):
    from figure import BI,rot as rot_,nrm as nrm_
    n,f=b.palm(k); d=b.h[BI[f'finger{i}-2.{k}']]-b.h[BI[f'finger{i}-1.{k}']]; return rot_(nrm_(np.cross(d,n)),a)
def ride(b,g,f,x0=0.,amp=1.,out=0.,up=0.):
    """each hand is pushed about by whatever part of the pot is under it"""
    for q in g:
        d=q['n']*(her_y(f) if q['yk']=='her' else far_y(f) if q['yk']=='far' else his_y(f))+q['n']*out if 'yk' in q else np.zeros(3) if 'n' not in q else q['n']*(runout(f,q['ang'],q['h'])*amp+out); b.arm(q['k'],q['w']+d+np.array([0,0,up]),q['pole'],q['hand'])
def brake(h,f):
    """her boot comes off the floor side, over the iron rim, and leans on it until the wheel gives"""
    a=1.; p=sm(284,298,f); buzz=.0012*sin(f*2.3)*(1-sm(302,330,f))*p; t=np.array([-.215,.275,FZ+.137])*(1-a)+np.array([-.255,.425,FZ+.034+.105])*a+np.array([0,0,.045*(1-p)*a+buzz]); from figure import eul
    h.leg('R',t,pole=np.array([-.55,-.8,.6]),foot=eul(4+9*(1-p)*a,0,-10))
def setpot(o,f,k=1.,P=()):
    o.data.vertices.foreach_set('co',potmesh(f,k=k,P=P).astype('f4').ravel()); at=o.data.attributes.get('press') or o.data.attributes.new('press','FLOAT','POINT'); v=np.zeros(len(at.data),'f4'); q=PRS.astype('f4').ravel(); v[:len(q)]=q[:len(v)]; at.data.foreach_set('value',v); o.data.update()
def pose(K,f):
    from cast import mixpose
    s,a,b=shot(SHOTS,f); n=s in('next','close'); setpot(POT,f if f<NX else NX-1,P=press(f) if f<300 else pinchp(f)); setpot(POT2,f-900,P=press(f-900,ss(778,790,f),True) if n else ())
    for q in (A2,): q.show(s in('fight','leave','fold','next','close'))
    A3.show(n); A1.show(s!='close'); h=A1.b
    import figure as Fg
    if s=='fold':      # his hand starts back for it, stops an inch away, shuts
        S,g=PH_['two']; h.load(S); fc=fold(f); ride(h,g,f); h.fw=dict(browDown=.3+.2*fc,browInnerUp=.2+.5*fc,mouthPress=.4); u=A2.b; T,_=PH_['off']; N_,g=PH_['near']; e=ss(208,219,f)*(1-ss(268,290,f)); blendto(u,T,N_,e); q=g[0]; w0=u.j('wrist.R').copy(); sh=ss(230,242,f)
        if e>.02:
            w=q['w']+q['n']*(.125+.0015*sin(f*2.1)*(1-sh)); hd=u.G[Fg.BI['wrist.R']].copy(); u.arm('R',w0*(1-e)+w*e,q['pole'],hd); c=.15+.85*sh; u.curl('R',tuple((18+58*c,20+66*c,12+34*c) for _ in range(4)),thumb=(8+24*c,-8,8+26*c)); u.fk()
    elif f<184:   # both of them; then only her, with a pot that is still going
        S,g=PH_['two']; h.load(S); ride(h,g,f); h.fw=dict(browDown=.3,browInnerUp=.2)
        S,g=PH_['old']; T,_=PH_['off']; e=ss(116,156,f); u=A2.b; lf=sm(103,121,f); u.load(S); ride(u,g,f)
        if lf>0:
            u.load(T); Rt=u.R.copy(); blendto(u,S,T,e); c=ss(106,124,f); from figure import BI
            for q_ in(1,2,3,4,5):
                for v_ in(1,2,3): i_=BI[f'finger{q_}-{v_}.L']; u.R[i_]=slerpm(S[0][i_],Rt[i_],max(e,lf))
            u.fk()
            for q in g:
                k_=q['k']; w0=q['w']+q['n']*(his_y(f) if q['yk']=='his' else her_y(f))*(1-lf)+((q['n']*.046+np.array([-.066,-.012,.026]))*lf if k_=='R' else np.array([-.030,.0,.088])*lf); w1=u.j('wrist.'+k_).copy(); hd=slerpm(q['hand'],u.G[Fg.BI['wrist.'+k_]].copy(),e); u.arm(k_,w0*(1-e)+w1*e+np.array([0,0,.06*sin(pi*e)]),q['pole'],hd)
    elif s=='foot': S,g=PH_['two']; h.load(S); brake(h,f); ride(h,g,f)
    elif s=='wet':
        S,g=PH_['dip']; h.load(S); brake(h,f); d=sm(324,344,f)*(1-sm(355,374,f)); q=dict(g[0]); lift=np.array([.035*(1-d),-.01*(1-d),.085*(1-d)]); h.arm('R',q['w']+lift,q['pole'],q['hand']); ride(h,g[1:],f,amp=.9,out=.004); global TH_; TH_=h.tip('R',1).copy()-np.array([0,0,.006])
    else:
        S,g=PH_['lip']; h.load(S); out=.030*(1-sm(380,402,f)); up=.05*(1-sm(380,400,f)); q=g[0]; done=sm(512,536,f) if f<NX else 1.; 
        if s=='true': kk=sm(394,404,f)*(1-sm(512,522,f)); d=q['n']*(runout(f,q['ang'],q['h'])*(1-kk)+pin(f)*kk); h.arm('R',q['w']+d+np.array([0,0,up+lipz(f,q['ang'])+.030*done])+q['n']*.010*done,q['pole'],q['hand']); ride(h,g[1:],f,amp=.92,out=.018*done)
        else:
            rr=sm(552,606,f); Rr,_=PH_['rest']; from figure import BI
            for q_ in(1,2,3,4,5):
                for v_ in(1,2,3): i_=BI[f'finger{q_}-{v_}.R']; h.R[i_]=slerpm(S[0][i_],Rr[0][i_],sm(544,580,f))
            h.fk(); hr=h.R.copy(); hl=np.array(h.loc).copy(); h.load(Rr); wr=h.j('wrist.R').copy(); gr=h.G[BI['wrist.R']].copy(); h.load(S); h.R=hr; h.fk(); h.arm('R',(q['w']+np.array([-.05,.02,.045]))*(1-rr)+wr*rr+np.array([-.03,0,.03])*sin(pi*rr),tuple(np.array(q['pole'])*(1-rr)+np.array([-1.,.5,0])*rr),slerpm(q['hand'],gr,rr)); ride(h,g[1:],NX-1,amp=0,out=.030+.02*sm(NX,NX+60,f)); lk=ss(558,578,f); br=sin(2*pi*(f-540)/80.); h.set(spine03=h.R[bi_('spine03')]@eul_(-3*sm(544,566,f)+.9*br,0,0),neck01=h.R[bi_('neck01')]@eul_(-7*lk,0,-13*lk),neck02=h.R[bi_('neck02')]@eul_(-6*lk,0,-13*lk),head=h.R[bi_('head')]@eul_(-8*lk,0,-16*lk)); h.fw=dict(mouthSmile=.78*sm(566,594,f),eyeSquint=.22*sm(572,596,f),jawOpen=.07*sm(546,558,f)*(1-sm(566,580,f)),eyeBlink=max(max(0,1-abs(f-560)/3.5),max(0,1-abs(f-612)/3.)),browInnerUp=.2*lk)
    o,V=WAT; W=V.copy(); W[:,2]+=ripple(f-22,V[:,0]*1.35,V[:,1]*1.35,(TH_[0]+.285,TH_[1]-.030)) if s=='wet' else 0.; o.data.vertices.foreach_set('co',W.astype('f4').ravel()); o.data.update()
    if n:
        S,g=PH_['two2']; A3.b.load(S); ride(A3.b,g,f-900); u=A2.b; S0,_=PH_['sat']; S1,g=PH_['old2']; e=sm(722,788,f)
        if f>=796:
            u.load(S1); ride(u,g,f-900)
        else: u.load(S0); R0,l0=u.R.copy(),u.loc.copy(); u.load(S1); R1,l1=u.R.copy(),u.loc.copy(); u.R=np.array([slerpm(R0[i],R1[i],e) for i in range(len(R0))]); u.loc=l0*(1-e)+l1*e; u.fk()
        if f<722: PH_['knee'](u,'R'); u.fk()
        elif f<796: farhand(u,f,e,g[1])
        if f>=715: CLR[f]=clear(u,'R',A3.b,'L')
        A3.pose()

    if s!='close': A1.pose()
    if s in('fight','leave','fold','next','close'): A2.pose()
def blendto(u,S,T,e):
    u.load(S); R0,l0=u.R.copy(),u.loc.copy(); u.load(T); R1,l1=u.R.copy(),u.loc.copy()
    if e<=0: u.load(S); return
    if e>=1: return
    u.R=np.array([slerpm(R0[i],R1[i],e) for i in range(len(R0))]); u.loc=l0*(1-e)+l1*e; u.fk()
CLR={}; PLAN={}
FARA,FARH,FARP=26,.078,(.8,.1,-.6)      # his other hand: under her forearm, on the far side of the wall, where nobody can take it for hers
def sitpose(u,e):
    S0,S1=PH_['sat'][0],PH_['old2'][0]; u.load(S0); R0,l0=u.R.copy(),u.loc.copy(); u.load(S1); R1,l1=u.R.copy(),u.loc.copy(); u.R=np.array([slerpm(R0[i],R1[i],e) for i in range(len(R0))]); u.loc=l0*(1-e)+l1*e; u.fk()
def farw(u,f,q):
    """where the far wrist is: off his own knee, up over her elbow, down on to her forearm"""
    er=sm(734,790,f); T_=q['w']+q['n']*far_y(f-900); kn_=u.j('lowerleg01.R'); fw=u.Rw@np.array([0,-1.,0]); W0=kn_-fw*.085+np.array([0,0,.128]); v1=np.array([W0[0]*.6+T_[0]*.4,W0[1]*.5+T_[1]*.5+.02,T_[2]+PLAN.get('up',.26)]); t=er
    w_=W0*(1-t)**3+3*(W0+np.array([0,0,.24]))*t*(1-t)**2+3*v1*t*t*(1-t)+T_*t**3; H0=u.handrot('R',np.array([0,0,-1.]),nrm_(fw+np.array([0,0,-.2]))); return er,w_,slerpm(H0,q['hand'],er)
def farhand(u,f,e,q):
    if 'f' not in PLAN:
        fs=list(range(722,797,6)); C=[(cos(radians(z))*cos(radians(l)),sin(radians(z))*cos(radians(l)),sin(radians(l))) for z in range(0,360,20) for l in(-30,-5,20,45,70)]; C=np.array(C); bT=None
        for up in(-.04,.02,.08):
            PLAN['up']=up; G_=[]
            for f_ in fs:
                sitpose(u,sm(722,788,f_)); SS=u.snap(); er,w,hd=farw(u,f_,q); v=[]
                for p in C: u.load(SS); u.arm('R',w,tuple(p),hd); v.append(clear(u,'R',A3.b,'L')-5*max(0,np.linalg.norm(u.j('wrist.R')-w)-.006))
                G_.append(np.minimum(np.array(v),.03))
            ang=np.degrees(np.arccos(np.clip(C@C.T,-1,1))); sc=G_[0]*1; bk=[]
            for g_ in G_[1:]: M=sc[None]-np.maximum(0,ang-18)*.0025; j=M.argmax(1); bk.append(j); sc=M.max(1)+g_
            i=int(sc.argmax()); path=[i]
            for j in bk[::-1]: path.append(int(j[path[-1]]))
            path=path[::-1]; lo=min(G_[k][path[k]] for k in range(len(fs)))
            print('FAR up',up,'score',round(float(sc.max()),3),'least mm',round(1000*lo),[round(1000*G_[k][path[k]]) for k in range(len(fs))])
            if bT is None or sc.max()>bT[0]: bT=(sc.max(),up,[C[k] for k in path])
        PLAN.update(f=fs,up=bT[1],p=np.array(bT[2])); sitpose(u,e)
    er,w,hd=farw(u,f,q); p=np.array([np.interp(f,PLAN['f'],PLAN['p'][:,i]) for i in range(3)]); u.arm('R',w,tuple(nrm_(p)),hd); u.fk()
def polend(q): return tuple(nrm_(PLAN['p'][-1])) if 'p' in PLAN else q['pole']
def nrm_(v): v=np.array(v,float); return v/np.linalg.norm(v)
def bi_(n):
    from figure import BI
    return BI[n]
def eul_(*a):
    from figure import eul
    return eul(*a)
def lipz(f,ang): a=ang-phi(f); return lipw(f)*(cos(2*a+1.1)+.5*cos(3*a))
def slerpm(A,B,t):
    from mathutils import Matrix
    q0,q1=Matrix(A.tolist()).to_quaternion(),Matrix(B.tolist()).to_quaternion(); return np.array(q0.slerp(q1,t).to_matrix())
def score(M):
    """Two wet glass rims are the wheel. While the clay is off centre they are out of tune and beat against each other; as it comes true they slide into one note. Fingertips on a darbuka are the clay going past the hands. An mbira, one tine at a time, and only once she has it. No pad, no drone, no chime."""
    import real as R
    q=np.random.default_rng(4); SR=M.SR; ff=M.t*30; P=lambda x,f,g,pan=0,w=.3:M.put(x,f,g,pan,w); lin=lambda X,Y:np.interp(ff,X,Y)
    w=np.array([om(x) for x in range(901)]); ph=np.cumsum(np.interp(ff,np.arange(901),w)*30)/SR; wob=np.interp(ff,np.arange(901),[off(x)+buck(x) if x<NX else .001 if x<700 else .03*sm(700,790,x) for x in range(901)])/.040
    def rim(name,semi,pan):      # a long bowed glass, read at a speed that follows the wheel
        x=R.load([p for p in R.files('Wine Glasses') if name in p and 'Slow' in p and 'Main' in p][0]); x=x[int(1.5*SR):int(21*SR)]; n_=len(x); fa=int(1.5*SR); x=x.copy(); x[:fa]=x[:fa]*np.linspace(0,1,fa)+x[-fa:]*np.linspace(1,0,fa); x=x[:-fa]
        pos=np.cumsum(2**(semi/12.)*np.ones(len(ff)))%(len(x)-2); y=np.interp(pos,np.arange(len(x)),x); return np.stack([y*(1-pan),y*(1+pan)],1)
    beat=np.clip(wob,0,1.3); det=-1.15*beat*(1+.35*np.cos(ph)); lv=lin([0,100,150,186,284,300,330,392,410,520,560,640,720,796,880,900],[.8,.8,.5,.62,.62,.22,.05,.04,.4,.8,.62,.25,.30,.6,.8,.8])
    a=rim('D#4',-12+0*ff[0],-.25); b=rim('D#4',-12+det,.25); c=rim('A#4',-12-.6*beat,.1); shimmer=1-.55*beat*(.5+.5*np.cos(ph*1.))
    M.extra=(a*.85+b*.85*shimmer[:,None]+c*(.16+.55*np.clip(1-beat,0,1))[:,None]*(lin([0,400,520,700,780,900],[.3,.3,1.,.8,.3,.3]))[:,None])*lv[:,None]*.25
    # the wall going past: every high side of the clay knocks a fingertip
    for k in range(int(ph[-1]/(2*pi))+1):
        for off_,tk,g0 in((0,'_1_hit_vl1',.9),(2.2,'_3_hit_vl1',.55),(4.1,'_4_hit_vl1',.35)):
            i=int(np.searchsorted(ph,2*pi*k+off_)); 
            if i>=len(ph): continue
            f=i/SR*30; z=wob[i]
            if f<284 or f>780: f<900 and P(R.hit('Darbuka',tk,-9+3*q.random(),k%2,.20,None,1900),f+q.normal()*(.55+.75*z),g0*(.22+.5*min(1,z))*(.45+.95*q.random()),.3*np.sin(k*1.7),.18)
            elif 396<f<530 and off_==0: P(R.hit('Darbuka',tk,-10,k%2,.16,None,1100),f,.34*min(1,z+.12),-.15,.15)
    # wet hands on wet clay, pressing harder on the high side of every turn
    o=R.hit('Ocean Drum','Sus_2',-4,0,None,420,3600); o=np.resize(o,len(ff)); gr=lin([0,106,118,212,222,284,300,395,410,530,545,780,800,900],[1.,1.,.75,1.1,.35,.5,0,0,.9,.9,0,0,1.,1.])*(.38+.62*np.clip(np.cos(ph)*.6+.4,0,1)**2)*(1+.35*np.interp(ff,np.arange(0,901,7),q.normal(size=len(np.arange(0,901,7))))); M.extra=M.extra+(o*gr*.085)[:,None]
    P(R.hit('Darbuka','_2_hit_vl2',-10,0,.5),111,.95,-.4,.35); P(R.hit('Ocean Drum','Sus_2',-3,0,1.1,500,5200,.8)*np.linspace(0,1,int(1.1*SR))[:None] if 0 else R.hit('Darbuka','_5_hit_vl1',-6,1),118,.30,-.45,.35)      # two hands come off
    P(R.hit('Darbuka','_2_hit_vl2',-15,1,.9,None,900),218,1.1,0,.35)      # the wall folds
    # his hand nearly helps: nothing but the glass holding its breath
    M.hush(228,244,.75)
    # her boot on the rim: iron under leather, slowing
    for i,f in enumerate((296,300.5,305.5,311.5,318.5,327)): P(R.hit('Brake Drum','Drum1_YarnM_v1',-8-i,0,.5,None,1300),f,.24-.025*i,.1,.3)
    # water
    for f,g,s_ in((334,.85,0),(357,.65,3)): P(R.hit('Ocean Drum','Sus_1',s_+4,0,.7,700,6000,.5),f,g,-.25,.2)
    for f,s_,g in((366,7,.22),(371,12,.16),(379,9,.12)): P(R.hit('Darbuka','_5_hit_vl1',s_+4,0,.08),f,g,-.2,.3)
    # she has it. One tine for each thing she gets right, slowly, unevenly, a person playing
    for f,nt,g in((402,'D#2',.55),(428,'A#1',.50),(451,'D#3',.50),(470,'F3',.42),(488,'G#3',.46),(507,'A#2',.46),(524,'D#4',.55),(527,'D#2',.60)): P(R.note('Mbira dzaVadzimu Nyamaropa, Zimbabwe, Low B',nt,'',0),f,g,q.uniform(-.25,.25),.35)
    for f,nt,g in((566,'F4',.42),(578,'D#4',.38),(592,'A#3',.44),(594,'D#2',.40),(622,'G#3',.34)): P(R.note('Mbira dzaVadzimu Nyamaropa, Zimbabwe, Low B',nt,'',0),f,g,.1,.4)
    # she looks up. The tune goes on without its last note, because he has gone
    for f,nt,g in((656,'F3',.34),(686,'D#3',.30),(716,'G#2',.36)): P(R.note('Mbira dzaVadzimu Nyamaropa, Zimbabwe, Low B',nt,'',0),f,g,.3,.45)
    for f,g in((752,.30),(778,.45),(789,.40)): P(R.hit('Darbuka','_2_hit_vl1',-9,0,.4,None,1500),f,g,.3,.25)
NT=lambda s:46.25*2**(s/12)
ROOM=(1.3,.28)
if __name__=='__main__':
    for f in(0,90,200,450,539): V=potmesh(f); o,i=V[:30],V[33:-2]; A=lambda Q:.5*np.abs((Q[:,:,0]*np.roll(Q[:,:,1],-1,1)-np.roll(Q[:,:,0],-1,1)*Q[:,:,1]).sum(1)); print(f,'clay volume cm3 %.1f'%((np.trapezoid(A(o),o[:,:,2].mean(1))+np.trapezoid(A(i),i[:,:,2].mean(1)))*1e6))
