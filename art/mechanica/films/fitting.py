"""THE FITTING. A tailor three inches tall, turned out of boxwood, makes a suit for his shadow. 1 unit = 10 cm. Wall y=0, table z=0.
The shadow is a real one: its size is (lamp to wall) / (lamp to him), so only moving the lamp can change it.
He works in the air. Where the shadow of his chalk or his needle touches the wall, the chalk line and the stitches are real.
The loop goes through the flame: the last frame and the first are inside it."""
import numpy as np
from math import *
from clock import *
SHOTS=[('rise',0,118),('chalk',118,226),('sew',226,372),('slide',372,470),('pull',470,520),('feet',520,558),('fit',558,742),('more',742,842),('walk',842,900)]
LOOPX=8
CAPS=[(['Three inches','*tall.*'],26,106,{'y':470}),(['He measured','his *shadow.*'],136,220,{'y':470}),(['He made it','*bigger.*'],798,841,{'y':470})]
SHUT={'rise':.45}; BLEND=0
CYC=dict(bounces=4,diffuse=3,trans=2,clamp=10.)
H=.76; YM=-5.0; LZ=.185; S0=8.0; D0=5.0/(S0-1)          # him, where he stands, height of the flame, the size the suit is cut to, how near the lamp is then
cap=lambda v,a,b:min(b,max(a,v))
HEAVE=[(486,.60),(522,.70),(562,.70),(604,.65),(642,.50)]   # when he throws his weight back, and what the lamp gives him
def gap(f):
    """lamp to him"""
    d=D0
    if f<372: return d
    d=D0+3.15*(1-exp(-max(0.,f-394.)/20.))*(f>394)
    if f>=470: d=D0+3.15-sum(a*sm(t0+6,t0+24,f) for t0,a in HEAVE)
    if f>=742: d=D0-.21*sm(782,804,f)
    return d
def lampx(f):
    """the spool hits it from the right, so it goes a little to the left as well; every pull brings it back in line"""
    if f<394: return 0.
    return -.55*(1-exp(-(f-394)/14.))*(1-sum(a*sm(t0+6,t0+24,f) for t0,a in HEAVE)/sum(a for _,a in HEAVE))
def lamp(f): return np.array([lampx(f),YM-gap(f),0.])
# the spool. He pulls the last stitch tight, the thread tips it over, it rolls into the lamp.
SP0=np.array([1.12,-4.30,0.]); SPM=np.array([-.80,-.60,0.]); SPA=np.array([.60,-.80,0.]); SPT,SPH=366,394   # where it stands, which way it rolls, which way it falls
def spool(f):
    """centre of its base, its axis, how far it has rolled"""
    th=pi/2*cap((f-SPT)/11.,0,1)**2 if f>SPT else -.24*sin(pi*cap((f-353)/13.,0,1))      # it rocks after the thread, then goes over the other way
    if f>SPT+11: th=pi/2-.05*abs(sin((f-SPT-11)*.9))*exp(-(f-SPT-11)/3.)
    run=float(np.linalg.norm((np.array([0.,YM-D0,0.])-SP0-SPA*.28)[:2]))-.44; d=run*cap((f-SPT-8)/(SPH-SPT-8.),0,1)**1.5
    if f>SPH: d=run-.62*(1-exp(-(f-SPH)/16.))
    ax=np.array([0,0,cos(th)])+SPA*sin(th); base=SP0+SPA*.20*(1-cos(th))*(1 if th>0 else -1)+np.array([0,0,.20*abs(sin(th))])+SPM*d
    return base,ax,d/.20
def flame(f): return lamp(f)+[0,0,LZ]
def onwall(p,f):
    L=flame(f); p=np.asarray(p,float); return L+(p-L)*(L[1]/(L[1]-p[1]))
def inair(w,f,y=YM+.05):
    """where the tool has to be for its shadow to fall on w"""
    L=flame(f); w=np.asarray(w,float); return L+(w-L)*((y-L[1])/(w[1]-L[1]))
# ================= the tailor
DIM=dict(ank=.045,knee=.27,hip=.505,sh=.785,neck=.835,head=.905,hx=.062,sx=.128,ua=.168,fa=.158)
def rz(a): return np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1.]])
def rx(a): return np.array([[1.,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
def nrm(v): v=np.asarray(v,float); return v/(np.linalg.norm(v)+1e-12)
def limb(A,T,l1,l2,pole):
    d=T-A; n=min(np.linalg.norm(d),(l1+l2)*.997); t=nrm(d); p=np.asarray(pole,float); p=nrm(p-t*(p@t)); c=cap((l1*l1+n*n-l2*l2)/(2*l1*n),-1,1); return A+t*l1*c+p*l1*sqrt(1-c*c),A+t*n
P0=dict(x=0.,y=YM,yaw=0.,hz=.492,lean=0.,hl=0.,hr=0.,fl=(-.10,0,0),fr=(.10,0,0),al=(-.33,.03,.47),ar=(.33,.03,.47),abs=0.,sway=0.)
KEYS=[]
def key(f,**k): KEYS.append((f,{**(KEYS[-1][1] if KEYS else P0),**k}))
# hands and feet are given in his own frame (right, forward, up) in units of his height unless abs=1: then the hands are on the lamp
STAND=dict(hz=.494,lean=0.,hl=0.,hr=0.,fl=(-.105,0,0),fr=(.105,0,0),al=(-.345,.02,.475),ar=(.345,.02,.475),abs=0.)
PULL=dict(yaw=pi,abs=1.,hz=.40,lean=-26.,hl=-8.,fl=(-.12,.24,0),fr=(.12,.06,0))
key(0,**STAND); key(118,**STAND)
key(119,hz=.33,lean=22.,hl=6.); key(140,hz=.33,lean=20.); key(186,hz=.494,lean=0.); key(216,hz=.494,lean=-3.,hl=-16.); key(226,**STAND)
key(350,**STAND); key(357,lean=-9.,hz=.47); key(366,**STAND); key(392,hl=-14.); key(398,hz=.46,lean=6.,hl=4.); key(410,hz=.492,lean=0.,hl=0.); key(428,yaw=pi*.55,hl=0.); key(452,yaw=pi*.12,hl=-24.); key(469,yaw=pi*.05,hl=-28.)
key(470,**{**PULL,'hz':.44,'lean':-8.})
for t0,_ in HEAVE: key(t0,lean=-10.,hz=.435); key(t0+16,lean=-33.,hz=.375); key(t0+24,lean=-30.,hz=.38); key(t0+33,lean=-11.,hz=.43)
key(690,**{**STAND,'yaw':2*pi,'hl':-6.}); key(706,hl=-24.); key(741,hl=-24.)
key(742,yaw=2*pi,hl=-22.); key(752,hl=0.); key(770,**{**PULL,'lean':-8.,'hz':.42}); key(780,lean=-18.,hz=.41); key(798,lean=-40.,hz=.345); key(808,lean=-16.,hz=.42); key(828,**{**STAND,'yaw':2*pi,'hl':-26.}); key(842,hl=-26.); key(850,hl=0.); key(858,yaw=1.5*pi,**{k:v for k,v in STAND.items()}); key(900)
def plain(f):
    for (a,A),(b,B) in zip(KEYS,KEYS[1:]):
        if f<b:
            t=0. if f<=a else (f-a)/(b-a); t=t*t*(3-2*t); return {k:(np.array(A[k],float)*(1-t)+np.array(B[k],float)*t) for k in A}
    return {k:np.array(v,float) for k,v in KEYS[-1][1].items()}
def walkx(f):
    """he crosses from the left into the light, and at the end he goes on out of it"""
    if f<118: return -1.05*(1-sm(-30,92,f))
    if f>=850: return 1.35*sm(846,930,f)
    return 0.
def heave(f): return sum(sm(t0+2,t0+20,f)*(1-sm(t0+24,t0+36,f)) for t0 in [h[0] for h in HEAVE]+[781])
def slipy(f):
    """his feet go before the lamp does"""
    return .35*sum(a*sm(t0+3,t0+10,f)*(1-sm(t0+17,t0+32,f)) for t0,a in((486,.07),(522,.12),(562,.08),(604,.07),(642,.06),(784,.09)))
HEAD_=[]
_c={}
def tailor(f):
    k=round(f*1000)
    if k in _c: return _c[k]
    q=plain(f); u=H; x=walkx(f); R=rz(float(q['yaw'])); fw=R@np.array([0,1.,0]); ri=R@np.array([1.,0,0]); W=lambda v:np.array([x,YM,0])+u*(ri*v[0]+fw*v[1])+np.array([0,0,u*v[2]])
    wk=(f<104) or f>=852; hz=float(q['hz']); lean=radians(float(q['lean'])); fl,fr=W(q['fl']),W(q['fr']); st=0.
    if wk:   # walking: the feet are planted, the body passes over them
        R=rz(-pi/2); fw=np.array([1.,0,0]); ri=np.array([0,-1.,0]); 
        if f<104: e=sm(84,104,f); R=rz(-pi/2*(1-e)); fw=R@np.array([0,1.,0]); ri=R@np.array([1.,0,0])
        s=.21*u*2; ph=(x+3.)/s; fe=[]
        for i,o in((0,0.),(1,.5)):
            p=ph+o; n=floor(p); r=p-n; sw=cap((r-.5)/.5,0,1); e=sw*sw*(3-2*sw); px=(n+e-o)*s-3.+s*.25; fe.append(np.array([px,YM,0])+ri*(-.055 if i==0 else .055)*u+np.array([0,0,.075*u*sin(pi*sw)]))
        g=1. if f>=852 else 1-sm(80,100,f); fl=fl*(1-g)+fe[0]*g; fr=fr*(1-g)+fe[1]*g; hz=hz-.012*g*abs(cos(2*pi*ph))-.008*g; lean=lean+radians(5)*g; st=g*sin(2*pi*ph)
    hip=np.array([x,YM,0])+np.array([0,0,hz*u])
    if q['abs']>.0: hip=hip-fw*(.10+.20*sin(-lean))*u*float(q['abs'])
    sl=slipy(f)*u/.76; fl=fl+fw*sl*.6; fr=fr+fw*sl
    for ft_ in(fl,fr):   # never ask a leg to be longer than it is: the hips come down instead
        for s_ in(-1,1):
            d=ft_[:2]-(hip+R@np.array([s_*DIM['hx'],0,0])*u)[:2]; dd=min(d@d,(.42*u)**2)
            if (s_<0)==(ft_ is fl): hip[2]=min(hip[2],ft_[2]+DIM['ank']*u+sqrt((.462*u)**2-dd)+.004*u)
    T=R@rx(-lean); up=T@np.array([0,0,1.]); ft=T@np.array([0,1.,0]); J={}
    J['hip']=hip; J['wai']=hip+up*.075*u; J['che']=hip+up*.20*u; J['nek']=hip+up*(DIM['neck']-DIM['hip'])*u; hp=radians(float(q['hl'])); Hh=R@rx(-lean*.35-hp); J['Hh']=Hh; J['hed']=J['nek']+Hh@np.array([0,.004,.052])*u; J['T']=T; J['R']=R
    al,ar=W(q['al']),W(q['ar'])
    if wk: g=1. if f>=852 else 1-sm(80,100,f); al=al*(1-g)+(hip+up*.005*u-ri*.15*u+fw*(.13*st)*u)*g; ar=ar*(1-g)+(hip+up*.005*u+ri*.15*u-fw*(.13*st)*u)*g
    if q['abs']>0:
        a=float(q['abs']); hv=heave(f); G=hip+up*.17*u+fw*(.300-.13*hv)*u; al=al*(1-a)+(G+fw*.055*u+ri*-.012*u)*a; ar=ar*(1-a)+(G-fw*.02*u+ri*.012*u)*a
    if 119<=f<226: 
        c=chalkhead(f); g=sm(119,124,f)*(1-sm(214,225,f))
        if c is not None: ar=ar*(1-g)+inair(c[1],f)*g; al=al*(1-g)+inair(c[0],f)*g
    if 226<=f<364:
        c=needlehead(f); g=sm(226,232,f)*(1-sm(352,363,f)); d=.018*sin(f*1.15); ar=ar*(1-g)+(inair(c,f)+np.array([.0,d,abs(d)*.6]))*g
    for k_,s_,ft_,ha in(('l',-1,fl,al),('r',1,fr,ar)):
        a=hip+T@np.array([s_*DIM['hx'],0,-.012])*u; an=ft_+np.array([0,0,DIM['ank']*u]); J['h'+k_]=a; J['k'+k_],J['a'+k_]=limb(a,an,.232*u,.232*u,fw+ri*s_*.12); J['f'+k_]=fw if not wk else nrm(fw+np.array([0,0,0]))
        s=hip+T@np.array([s_*DIM['sx'],0,DIM['sh']-DIM['hip']])*u; J['s'+k_]=s; J['e'+k_],J['w'+k_]=limb(s,ha,DIM['ua']*u,DIM['fa']*u,-fw*.6+ri*s_*.55-np.array([0,0,.5]))
    _c[k]=J
    if len(_c)>4000: _c.clear(); _c[k]=J
    return J
# ================= the suit, on the wall
def ref():
    """where the shadow of him standing straight falls"""
    f=720; J=tailor(f); return {k:onwall(v,f) for k,v in J.items() if np.ndim(v)==1 and k[0] in 'hkasew' or k in('hip','nek','wai','che')}
def contour(sg):
    """one side of the coat and trousers, from the table up to the neck, on the wall"""
    J=ref(); m=S0*H; hx,hz=J['hip'][0],J['hip'][2]; P=[(.185,.02),(.175,1.2),(.185,hz-.35),(.215,hz-.05),(.185,hz+.75),(.205,J['sr'][2]-.55),(.190,J['sr'][2]+.10),(.115,J['nek'][2]-.06),(.055,J['nek'][2]+.02)]
    return np.array([[sg*a*m,-.012,z] for a,z in P])
def spl(P,n): return np.array([cr(P,t) for t in np.linspace(0,1,n)])
CH0,CH1=124,214
_ct=None
def chalkhead(f):
    global _ct
    if _ct is None: _ct=[spl(contour(s),240) for s in(-1,1)]
    t=ss(CH0-14,CH1+6,f); t=cap((t-.02)/.96,0,1); i=t*239; return [np.array([np.interp(i,np.arange(240),c[:,k]) for k in range(3)]) for c in _ct]
SEAMS=None
def seams():
    """the run of the needle: up one side of the coat, round the armhole, down the front, up the other side"""
    global SEAMS
    if SEAMS is None:
        J=ref(); m=S0*H; z0=J['hip'][2]-.25; s=J['sr'][2]; n=J['nek'][2]
        P=[(.165,z0),(.150,z0+.95),(.168,s-.50),(.130,s-.02),(.075,s-.35),(.012,s-1.30),(.010,z0+.35),(-.075,z0+.10),(-.165,z0),(-.150,z0+.95),(-.168,s-.50),(-.130,s-.02),(-.060,n-.12)]; SEAMS=spl([[a*m,-.20,z] for a,z in P],700); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(SEAMS,axis=0),axis=1))]; SEAMS=(SEAMS,L)
    return SEAMS
def needlehead(f):
    P,L=seams(); x=L[-1]*cap((f-236)/116.,0,1); return np.array([np.interp(x,L,P[:,k]) for k in range(3)])
def rolled(f,a,b): return ss(a,b,f)
ROLL=dict(tr=(230,262),bd=(248,288),sl=(286,316),sr=(306,338),lp=(330,352))
def camera(f):
    s,a,b=shot(SHOTS,f); t=(f-a)/(b-a); w=wob(f)*.012; k=kicks(f,[(394,.05)],7)
    if s in('rise','walk'):
        T=f if f<118 else f-900; e=ss(-6,96,T) if T>=0 else ss(0,58,-T); F=flame(f); p0=F+np.array([.004,-.085,.035]); p1=np.array([-1.30,-9.4,1.0]) if T>=0 else np.array([-.75,-8.7,.95]); q=e**2.0; p=p0*(1-q)+p1*q; g0=F+np.array([.0,1.,.06]); g1=np.array([.20,0,2.45]) if T>=0 else np.array([.55,0,2.35]); r=min(1,e*1.25); return C(p+w*q,g0*(1-r)+g1*r,26+2*e)
    if s=='chalk': e=sm(0,1,t); return C(np.array([-1.45+.35*e,-8.7,.72+.2*e])+w,(.12,0,2.35+.25*e),28)
    if s=='sew': e=sm(0,1,t); return C(np.array([1.65-.35*e,-7.6-.35*e,.62+.35*e])+w,(-.05,0,2.55+.25*e),26)
    if s=='slide': return C(np.array([-2.15+.12*t,-11.0+.25*t,1.15])+w+k,(.35,-.4,2.35),27.5)
    if s=='pull': e=sm(0,1,t); return C(np.array([-1.28+.12*e,-6.05,.30])+w*.4,(.06,-5.02,.37),31,0,1.65,3.2)
    if s=='pull0': e=sm(0,1,t); return C(np.array([-1.65+.2*e,-6.35-.15*e,.30])+w*.4,(.02,-5.62+.10*e,.36),33,0,1.8,2.6)
    if s=='feet': return C(np.array([-.62+.04*t,-5.42,.075])+w*.15,(.02,-5.08,.10),34,0,.71,2.6)
    if s=='fit': e=sm(0,1,t); return C(np.array([-1.05+.95*e,-10.4+.5*e,.62+.22*e])+w,(.04*(1-e),0,2.42),28.5)
    e=sm(0,1,t); return C(np.array([.95-.2*e,-7.75-.25*e,.42+.10*e])+w,(.0,0,2.72+.22*e),23.5)
def look(f,x): return dict(ex={'pull':1.25,'feet':1.25}.get(x.s,1.42),thr=1.9,bloom=.30,tint=(1.,.72,.42),lift=(.006,.0055,.008),sharp=.2,ca=.0006,streak=.03)
def flick(f): return 1+.035*sin(f*.91)+.028*sin(f*1.73+1)+.02*sin(f*.37+2)-.16*exp(-max(0,f-394)/5.)*(f>=394)
def air(f,x):
    r=np.random.default_rng(3); m=420; p=r.uniform([-3.5,-8,.1],[3.5,-1.,5.5],(m,3)); v=np.c_[r.normal(.0012,.002,m),r.normal(0,.002,m),r.normal(.002,.002,m)]; q=p+v*f; F=flame(f); d=np.linalg.norm(q-F,axis=1); x.dust(q,q-v,np.tile([1.,.62,.30],(m,1))*(1.6/(1+d*d*.35))[:,None]*r.uniform(.05,.5,(m,1)),np.full(m,.0035)*r.uniform(.5,1.6,m),x.c['foc'],2.8)
    if 372<=f<470 and f>394:   # plaster shaken loose
        n=260; t=f-394-r.uniform(0,16,n); u=np.clip(t,0,None); P=np.c_[r.uniform(-4,4,n),r.uniform(-.6,-.05,n),r.uniform(3.,7.5,n)-.5*.036*u*u*.5]; k=(t>0)&(P[:,2]>0); x.dust(P,P+np.c_[0*u,0*u,np.minimum(.018*u,.3)],np.tile([.9,.66,.42],(n,1))*k[:,None]*.5,r.uniform(.004,.013,n),x.c['foc'],2.8)
def build(K):
    global THW,COIL,PC,LMP,LIGHT,FLM,CHK,ST,SUIT,NDL,TH,CHT,ROPE
    import bpy
    rng=np.random.default_rng(2027)
    plaster=K.mat('plaster',lambda t:(lambda p:(lambda q,q2,q3,big,crk:dict(col=t.mix(t.mul(t.mul(t.ramp(crk,.007,.0),.7),t.ramp(t.noise(p,.21,2),.5,.62)),(.20,.13,.085),t.mix(t.ramp(big,.35,.68),t.mix(t.ramp(q[2],.3,.7),(.62,.46,.31),(.74,.58,.41)),(.50,.355,.23))),ro=.93,nor=t.bump(t.add(t.add(t.mul(q[2],.7),t.mul(q2[2],.35)),t.add(t.mul(q3[2],.18),t.mul(t.ramp(crk,.0,.007),.18))),.55,.05)))(t.tex(p,.045),t.tex(p,.19,(.3,.6,.1)),t.tex(p,.9,(.7,.1,.3)),t.noise(p,.33,3),t.a('TexVoronoi',{'Vector':t.a('Mapping',{'Vector':t.a('VectorMath',{0:p,1:t.a('TexNoise',{'Vector':p,'Scale':1.1,'Detail':5.}).outputs[1]},operation='ADD').outputs[0]}).outputs[0],'Scale':.23},feature='DISTANCE_TO_EDGE').outputs[0]))(t.pos()))
    wood=K.mat('wood',lambda t:(lambda p:(lambda st,n,sc,q:dict(col=t.mix(t.ramp(n,.32,.72),t.mix(st,(.075,.034,.016),(.20,.095,.042)),t.mix(st,(.045,.021,.011),(.13,.060,.028))),ro=t.add(.34,t.mul(sc,.4)),coat=.25,cr=.22,nor=t.bump(t.add(t.mul(st,.5),t.mul(sc,.8)),.30,.02)))(t.noise(t.a('Mapping',{'Vector':p,'Scale':(.9,14.,14.)}).outputs[0],1.3,7,.62,.9),t.noise(p,.6,3),t.ramp(t.noise(t.a('Mapping',{'Vector':p,'Rotation':(0,0,.5),'Scale':(1.2,46.,1.)}).outputs[0],1.7,2),.66,.72),t.tex(p,.3)))(t.pos()))
    def wool(name,a,b,sheen=.55):
        def fn(t):
            uvw=t.a('UVMap').outputs[0]; x,y,_=t.xyz(uvw); w1=t.m('SINE',t.mul(t.add(x,y),330.)); w2=t.m('SINE',t.mul(t.m('SUBTRACT',x,y),330.)); tw=t.add(t.mul(w1,.35),t.mul(w2,.12)); q=t.tex(t.pos(),1.6); n=t.noise(t.pos(),2.2,4)
            return dict(col=t.mix(t.add(t.mul(q[1],.5),t.mul(n,.5)),a,b),ro=.82,sh=sheen,sr=.42,st=(.36,.46,.82),nor=t.bump(t.add(tw,t.mul(q[1],.8)),.28,.012))
        return K.mat(name,fn)
    cloth=wool('midnight',(.0075,.011,.034),(.022,.032,.080)); lap=wool('lapel',(.006,.008,.020),(.012,.017,.042),1.); lining=K.mat('lining',col=(.34,.035,.030),ro=.32,sh=.5)
    goldm=K.gold('g',tone=(1.,.66,.25),dark=(.66,.35,.09),ro=.19,scale=14,brush=.3); gdark=K.gold('gd',tone=(.72,.38,.12),dark=(.22,.10,.03),ro=.30,scale=14,brush=.3); brass=K.gold('brass',tone=(.98,.70,.30),dark=(.62,.38,.13),ro=.17,scale=9,brush=.5)
    eye=K.mat('eye',col=(.004,.003,.003),ro=.03,coat=1.); steel=K.mat('steel',lambda t:dict(col=t.mix(t.tex(t.pos(),.5)[1],(.42,.42,.44),(.72,.72,.74)),met=1.,ro=t.add(.16,t.mul(t.tex(t.pos(),.9)[2],.22)),nor=t.bump(t.noise(t.a('Mapping',{'Vector':t.pos(),'Scale':(1.,40.,1.)}).outputs[0],3.,2),.12,.01)))
    bright=K.mat('needle',col=(.88,.87,.85),met=1.,ro=.24,em=(1.,.93,.8),es=.05); black=K.mat('blk',col=(.012,.011,.012),ro=.28,coat=.6); silk=K.mat('silk',col=(1.,.80,.42),em=(1.,.66,.26),es=.42,ro=.35); reel=K.mat('reel',col=(.72,.52,.24),ro=.5,sh=.4); chalk=K.mat('chalk',col=(.82,.82,.80),ro=1.); baste=K.mat('baste',col=(.86,.80,.66),ro=.8,em=(.9,.8,.6),es=.018)

    K.box('wall',(60,1,40),plaster,0,org=(0,.5,18))
    for i in range(12): K.box(f'pl{i}',(40,1.38,.5),wood,.025,3,org=(0,-.70-i*1.40,-.25))
    # ---- the chamberstick: a dish, a stub of candle, one low flame. The mark is its grip.
    LMP=bpy.data.objects.new('LMP',None); K.COL.objects.link(LMP)
    def add(o,P=LMP): o.parent=P; return o
    add(K.lathe('dish',[(0,.004),(.17,.0),(.215,.012),(.235,.040),(.228,.044),(.205,.022),(.16,.014),(.070,.014),(.064,.022),(.064,.075),(.054,.075),(.054,.03),(0,.03)],brass,96,.004)); wax=K.mat('wax',lambda t:dict(col=t.mix(t.noise(t.pos(),9.,4),(.80,.66,.44),(.90,.79,.58)),ro=.42,ss=.25,coat=.2,em=(1.,.42,.10),es=.10)); add(K.lathe('stub',[(0,.03),(.050,.03),(.050,.105),(.046,.118),(.036,.112),(.020,.108),(0,.107)],wax,64,.004))
    for a in(.5,2.1,3.9): add(K.tube('drip',[(.050*cos(a),.050*sin(a),.112),(.053*cos(a),.053*sin(a),.090),(.053*cos(a),.053*sin(a),.062+.01*sin(a*5))],.006,wax,rad=[.7,1.,1.35]))
    add(K.tube('wick',[(0,0,.10),(.002,0,.135)],.0045,black)).visible_shadow=False
    fl=K.emit('flame',(1.,.50,.13),24.); core=K.emit('fcore',(1.,.76,.36),52.); FLM=[]
    for nm,m,s in (('fl',fl,1.),('fc',core,.52)): o=add(K.lathe(nm,[(.0004+.0205*s*sin(pi*q**.62)**1.15*(1-.30*q),.125*s*q) for q in np.linspace(0,1,50)],m,64,0)); o.location=(0,0,.128); o.visible_shadow=False; o.visible_diffuse=False; FLM.append(o)
    e=K.emblem('mark',.30,goldm,.022); e.location=(0,.150,.165); e.parent=LMP; add(K.box('lug',(.10,.05,.035),brass,.006,2)).location=(0,.175,.018)
    K.mover(LMP,lambda f:K.M(lamp(f)+np.array([0,0,.004*abs(sin(f*2.2))*exp(-max(0,f-394)/9.)*(f>394)]),K.ax((0,0,1),.05*sin(f*.35)*exp(-abs(f-420)/30.)+1e-5)))
    LIGHT=K.point('lamp',(0,0,LZ),520,(1.,.56,.22),.016); d=LIGHT.data; d.use_nodes=True; nt=d.node_tree; em=[n for n in nt.nodes if n.type=='EMISSION'][0]; fo=nt.nodes.new('ShaderNodeLightFalloff'); fo.inputs['Strength'].default_value=.30; nt.links.new(fo.outputs['Linear'],em.inputs['Strength'])
    K.mover(LIGHT,lambda f:K.M(flame(f)+np.array([.0035*sin(f*.8),0,.003*sin(f*1.3)])))
    sky=K.area('sky',(-9,-15,15),(2,0,4),9,900,(.42,.58,1.),glossy=True); K.area('rim',(12,-9,7),(0,-5,.5),3,60,(.55,.68,1.)); K.world(lambda t,x,y,z:((.0045,.0055,.0095,1),(.002,.002,.003,1)))
    # ---- him: turned boxwood, brass at every joint
    def grain(nm,a,b,ro): return K.mat(nm,lambda t:(lambda p:(lambda st,n:dict(col=t.mix(t.ramp(n,.60,.74),t.mix(st,a,b),tuple(x*.45 for x in a)),ro=t.add(ro,t.mul(n,.25)),coat=.25,cr=.25,nor=t.bump(t.add(st,t.mul(n,.4)),.25,.0016)))(t.noise(t.a('Mapping',{'Vector':p,'Scale':(9.,9.,1.2)}).outputs[0],9.,6,.6,.8),t.noise(p,16.,5)))(t.pos()))
    box=grain('boxw',(.34,.175,.070),(.60,.37,.17),.36); dk=grain('walnut',(.085,.040,.018),(.17,.085,.040),.34); bj=brass; u=H; PC=[]
    def pc(o,fn): PC.append(o); K.mover(o,fn); return o
    from mathutils import Vector,Matrix
    def between(o,A,B,yv=None):
        def m(f):
            J=tailor(f); a,b=J[A],J[B]; v=Vector(tuple(b-a)); return K.M(a,v.to_track_quat('Z','Y'))
        return pc(o,m)
    def fix(o,A,Rk,off): return pc(o,lambda f:(lambda J:K.M(J[A]+J[Rk]@np.array(off)*u,Matrix(J[Rk].tolist())))(tailor(f)))
    lt=lambda nm,P,m,n=40:K.lathe(nm,[(r*u,z*u) for r,z in P],m,n,.0)
    ball=lambda nm,r,m:K.lathe(nm,[(max(1e-5,r*u*sin(a)),-r*u*cos(a)) for a in np.linspace(0,pi,18)],m,28,0)
    for k in 'lr':
        between(lt('thigh',[(0,.004),(.022,.010),(.036,.045),(.038,.085),(.030,.150),(.024,.200),(.026,.212),(.020,.224),(0,.226)],box),'h'+k,'k'+k); between(lt('shin',[(0,.006),(.022,.012),(.027,.030),(.031,.070),(.027,.120),(.018,.185),(.019,.200),(.016,.216),(0,.218)],box),'k'+k,'a'+k)
        between(lt('uarm',[(0,.004),(.018,.010),(.026,.040),(.024,.085),(.017,.135),(.018,.148),(0,.158)],box),'s'+k,'e'+k); between(lt('farm',[(0,.006),(.017,.012),(.021,.035),(.019,.080),(.012,.135),(.013,.146),(0,.150)],box),'e'+k,'w'+k)
        for j,r in(('h',.030),('k',.023),('a',.018),('s',.027),('e',.019),('w',.0145)): fix(ball('jt',r,bj),j+k,'R',(0,0,0))
        # a shoe with a heel; a mitten hand with a thumb
        V=K.box('shoe',(.062*u,.135*u,.034*u),dk,.013*u,4); fix(V,'a'+k,'R',(0,.030,-.026)); fix(K.box('heel',(.050*u,.040*u,.014*u),dk,.003*u,2),'a'+k,'R',(0,-.020,-.0385))
        sg=-1 if k=='l' else 1
        def hand(f,k=k): J=tailor(f); d=J['w'+k]-J['e'+k]; return K.M(J['w'+k]+nrm(d)*.026*u,Vector(tuple(d)).to_track_quat('Z','Y'))
        if k=='l': COIL=[]
        for z_ in(-.006,.008): o_=K.tube('coil',[(.0205*u*cos(a_),.0175*u*sin(a_),z_*u+.003*u*sin(a_)) for a_ in np.linspace(0,2*pi,26)],.0065,silk); COIL.append(o_); pc(o_,hand)      # the cord is wrapped once round each fist
        pc(K.lathe('palm',[(0,-.030*u),(.012*u,-.024*u),(.0175*u,-.004*u),(.016*u,.014*u),(.009*u,.030*u),(0,.033*u)],box,24,0),hand)
        def thumb(f,k=k): J=tailor(f); d=nrm(J['w'+k]-J['e'+k]); s=nrm(np.cross(d,[0,1,.2])); return K.M(J['w'+k]+(d*.024+s*.014)*u,Vector(tuple(d+s*.5)).to_track_quat('Z','Y'))
        pc(K.lathe('thumb',[(0,-.010*u),(.0065*u,-.004*u),(.0060*u,.014*u),(0,.020*u)],box,16,0),thumb)
    fix(lt('pelv',[(0,-.050),(.050,-.045),(.080,-.020),(.082,.010),(.060,.045),(.040,.058),(0,.060)],box,56),'hip','T',(0,0,0)); fix(ball('waist',.043,bj),'wai','T',(0,0,.002))
    c=fix(lt('chest',[(0,-.080),(.045,-.075),(.078,-.030),(.098,.035),(.104,.080),(.080,.118),(.040,.135),(0,.138)],box,64),'che','T',(0,0,0)); 
    fix(ball('nk',.026,bj),'nek','T',(0,0,0)); fix(lt('head',[(0,-.052),(.026,-.046),(.046,-.022),(.054,.008),(.052,.036),(.038,.058),(.018,.068),(0,.070)],box,56),'hed','Hh',(0,0,.010)); fix(K.lathe('nose',[(0,0),(.008*u,.002*u),(.006*u,.020*u),(0,.026*u)],box,16,0),'hed','Hh',(0,.052,.0))
    # a thimble for a hat
    thm=K.mat('thim',lambda t:dict(col=(.93,.68,.32),met=1.,ro=.24,nor=t.bump(t.m('MULTIPLY',t.m('SINE',t.mul(t.xyz(t.pos())[2],900.)),t.m('SINE',t.mul(t.m('ARCTAN2',t.xyz(t.pos())[1],t.xyz(t.pos())[0]),26.))),.5,.0012))); fix(lt('hat',[(.062,.0),(.064,.004),(.052,.008),(.049,.050),(.042,.072),(.024,.080),(0,.081),],thm,72),'hed','Hh',(0,-.004,.045))
    # his tape, round his neck
    tp=K.mat('tape',lambda t:(lambda y:dict(col=t.mix(t.m('GREATER_THAN',t.m('SINE',t.mul(y,420.)),.86),(.80,.60,.20),(.05,.03,.02)),ro=.7))(t.xyz(t.pos())[2]))
    P=[(-.050,.092,-.10),(-.052,.108,.0),(-.050,.098,.085),(-.040,.030,.138),(-.024,-.045,.142),(.0,-.062,.136),(.024,-.045,.142),(.040,.030,.138),(.050,.098,.085),(.052,.108,-.03),(.050,.090,-.155)]; Q=spl(P,60)*u; wv=np.array([.011,0,0])*u; o=K.mesh('tape',np.vstack([Q-wv,Q+wv]),[(i,i+1,60+i+1,60+i) for i in range(59)],tp,180); m_=o.modifiers.new('s','SOLIDIFY'); m_.thickness=.0015; fix(o,'che','T',(0,0,0))
    # tools
    CHT=[]
    for k in 'lr': o=K.box('chk',(.013,.013,.040),chalk,.002,2); CHT.append(o); pc(o,lambda f,k=k:(lambda J,d:K.M(J['w'+k]+d*.052*u+np.array([0,.006,0]),Vector(tuple(d)).to_track_quat('Z','Y')))(*(lambda J:(J,nrm(J['w'+k]-J['e'+k])))(tailor(f))))
    NDL=K.lathe('ndl',[(0,-.06),(.0022,-.058),(.0030,-.04),(.0026,.03),(0,.085)],bright,12,0); pc(NDL,lambda f:(lambda J:K.M(J['wr']+np.array([0,.012,.010])+nrm(J['wr']-J['er'])*.045*u,Vector((.35+.3*sin(f*1.15),.75,.55)).to_track_quat('Z','Y')))(tailor(f)))
    # ---- chalk on the wall
    CHK=[]
    for s in(-1,1):
        P=spl(contour(s),240)
        for i in range(0,232,6): CHK.append((K.tube('ck',[P[i]+[rng.normal()*.008,0,0],P[i+3]+[rng.normal()*.006,0,0],P[i+4]],.021,chalk,res=1),(i+4)/239.))
    # ---- the suit
    SUIT=[]; J=ref(); m=S0*H; z0=J['hip'][2]
    ns=lambda a,b,c=0:.5*np.sin(a*1.7+b*.9+c)+.3*np.sin(a*3.1-b*2.3+c*1.7+1)+.2*np.sin(a*5.3+b*4.1+2.2+c)
    def panel(name,A,B,hf,mt,grp,nu=44,nv=170,thick=.022):
        """cloth between two edges, unrolled along its length"""
        A,B=spl(A,nv),spl(B,nv); s=np.linspace(0,1,nu); X=A[:,None]*(1-s)[:,None]+B[:,None]*s[:,None]; T=np.linspace(0,1,nv)[:,None]; h=hf(s[None],T,X[...,0],X[...,1]); V=np.stack([X[...,0],-(h+0*X[...,0]),X[...,1]],-1)
        o=K.mesh(name,V.reshape(-1,3),[(i*nu+j,i*nu+j+1,(i+1)*nu+j+1,(i+1)*nu+j) for i in range(nv-1) for j in range(nu-1)],mt,180); l=o.data.uv_layers.new(name='UVMap'); vi=np.empty(len(o.data.loops),int); o.data.loops.foreach_get('vertex_index',vi); l.data.foreach_set('uv',(X*.1).reshape(-1,2).astype('f4')[vi].ravel()); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=thick; md.offset=0; o.data.materials.append(lining); SUIT.append((o,V,ROLL[grp])); return o
    edge=lambda s:np.sqrt(np.maximum(0,1-(2*s-1)**2*.985))
    def tube_(nm,C_,w,grp,hh=.16,sd=0):
        C_=np.array(C_); d=np.gradient(C_,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; N=np.c_[-d[:,1],d[:,0]]; w=np.array(w)[:,None]
        return panel(nm,C_+N*w,C_-N*w,lambda s,t,x,y:.03+hh*edge(s)+.030*edge(s)*np.sin(34*t+3*s+sd)*np.exp(-((t-.5)/.22)**2)+.018*ns(x*2,y*2,sd),cloth,grp)
    for k,sg in(('l',-1),('r',1)):
        h_,kn,an=J['h'+k],J['k'+k],J['a'+k]; tube_('leg',[(sg*.082*m,z0+.35),(sg*.092*m,z0-.9),(sg*.103*m,max(.9,kn[2])),(sg*.106*m,.45),(sg*.108*m,.02)],[.088*m,.082*m,.072*m,.068*m,.070*m],'tr',.15,sg)
        S_,E,W=J['s'+k],J['e'+k],J['w'+k]; tube_('slv',[(S_[0]*.90,S_[2]+.02),(S_[0]*.6+E[0]*.4,S_[2]*.6+E[2]*.4),(E[0],E[2]),(E[0]*.4+W[0]*.6,E[2]*.4+W[2]*.6),(W[0]*.98+E[0]*.02,W[2]+.02)],[.052*m,.049*m,.043*m,.039*m,.037*m],'s'+k,.16,sg*2)
    s_=J['sr'][2]; nk=J['nek'][2]; hb=z0-.62; bodyh=lambda s,t,x,y:.10+.13*np.sin(np.pi*np.clip(s,0,1))**.6+.022*ns(x*1.9,y*1.7)+.03*np.sin(x*9+np.abs(y-z0-.6)*3)*np.exp(-((y-z0-.6)/.7)**2)
    for sg in(-1,1): panel('front',[(sg*.200*m,hb),(sg*.185*m,z0+.15),(sg*.162*m,z0+.80),(sg*.182*m,s_-.55),(sg*.165*m,s_+.12)],[(-sg*.018*m,hb+.05),(-sg*.02*m,z0+.15),(-sg*.02*m,z0+.80),(sg*.0*m,s_-.6),(sg*.050*m,nk-.10)],lambda s,t,x,y,sg=sg:bodyh(s if sg<0 else s,t,x,y)+.03*(sg>0),cloth,'bd',60)
    for sg in(-1,1): panel('lapel',[(-sg*.006*m,z0+.95),(sg*.018*m,z0+1.35),(sg*.040*m,s_-.25),(sg*.036*m,nk+.06)],[(-sg*.002*m,z0+.93),(sg*.078*m,z0+1.45),(sg*.098*m,s_-.35),(sg*.070*m,nk+.0)],lambda s,t,x,y,sg=sg:.31+.05*np.sin(np.pi*s)+.02*(sg>0),lap,'lp',24,80)
    ST=[]; P,L=seams(); x=.05
    while x<L[-1]-.12: a,b=[np.array([np.interp(q,L,P[:,k]) for k in range(3)]) for q in(x,x+.115)]; ST.append((K.tube('dash',[a+[0,-.05,0],(a+b)/2+[0,-.075,0],b+[0,-.05,0]],.013,baste,res=1),236+116*x/L[-1])); x+=.20
    for i,z in enumerate((z0+.72,z0+.28,z0-.16)): o=K.lathe('btn',[(0,.03),(.055,.028),(.072,.014),(.070,0),(0,0)],goldm,32,0); o.rotation_euler=(pi/2,0,0); o.location=(.004*m,-.36,z); ST.append((o,340+i*5))
    # thread, from the eye of the needle to the spool
    TH=K.mesh('thr',np.zeros((60*6,3)),[(i*6+j,i*6+(j+1)%6,i*6+6+(j+1)%6,i*6+6+j) for i in range(59) for j in range(6)],silk,180)
    from mathutils import Quaternion
    def spm(f):
        b,a,ro=spool(f); v=Vector(tuple(a)); return K.M(b,Quaternion(v,-ro)@Vector((0,0,1)).rotation_difference(v))
    for o in(K.lathe('spool',[(0,0),(.20,0),(.20,.05),(.11,.09),(.11,.47),(.20,.51),(.20,.56),(0,.56)],wood,48,.01),K.lathe('wind',[(.11,.095),(.17,.12),(.175,.28),(.17,.44),(.11,.465)],reel,48,0)): K.mover(o,spm)
    THW=K.mesh('thw',np.zeros((60*6,3)),[(i*6+j,i*6+(j+1)%6,i*6+6+(j+1)%6,i*6+6+j) for i in range(59) for j in range(6)],silk,180)
    ROPE=K.mesh('rope',np.zeros((70*6,3)),[(i*6+j,i*6+(j+1)%6,i*6+6+(j+1)%6,i*6+6+j) for i in range(69) for j in range(6)],silk,180)
    # pins and snips on the boards: they jump when the table does
    for i in range(16):
        a=rng.uniform(0,pi); p=np.array([rng.uniform(-1.9,1.9),rng.uniform(-6.6,-3.4),.008]); 
        if abs(p[0])<.35: continue
        o=K.tube('pin',[(-.13*cos(a),-.13*sin(a),0),(.13*cos(a),.13*sin(a),0)],.0045,steel,res=1); t0=394+rng.uniform(0,2); hh=rng.uniform(.05,.14); K.mover(o,lambda f,p=p,t0=t0,hh=hh:K.M(p+[0,0,hh*abs(sin(max(0,f-t0)*.42))*exp(-max(0,f-t0)/5.)],K.ax((0,0,1),.5*(1-exp(-max(0,f-t0)/6.))+1e-5)))
    col=bpy.data.collections.new('noblock')
    for o in K.COL.objects:
        if o.name.startswith(('dish','stub','drip','mark','lug','wick','fl','fc')): col.objects.link(o)
    LIGHT.light_linking.blocker_collection=col
    for c in col.collection_objects: c.light_linking.link_state='EXCLUDE'
def pose(K,f):
    s,a,b=shot(SHOTS,f); g=flick(f); LIGHT.data.energy=520*g
    for o,k in zip(FLM,(1.,.8)): o.scale=(1+.05*sin(f*1.1),1+.05*cos(f*1.4),(.96+.10*sin(f*.83)+.06*sin(f*1.9))*(1-.35*exp(-max(0,f-394)/5.)*(f>=394)))
    ch=119<=f<222
    for o in CHT: o.hide_render=not ch
    NDL.hide_render=not(228<=f<360); TH.hide_render=NDL.hide_render; THW.hide_render=not(236<=f<360)
    t=ss(CH0-14,CH1+6,f); t=cap((t-.02)/.96,0,1)
    for o,q in CHK: o.hide_render=not bool(f>=118 and (q<=t or f>=222))
    for o,q in ST: o.hide_render=bool(f<q)
    for o,V,(r0,r1) in SUIT:
        r=ss(r0,r1,f); o.hide_render=bool(r<=0)
        if r>0:
            nv=V.shape[0]; T=np.linspace(0,1,nv); i=np.minimum(T,r)*(nv-1); lo=np.floor(i).astype(int); fr=(i-lo)[:,None,None]; hi=np.minimum(lo+1,nv-1); W=V[lo]*(1-fr)+V[hi]*fr
            if r<1: d=np.maximum(0,r-T); W[...,1]-=(.20*np.exp(-(d/.035)**2)*np.minimum(1,(1-r)*8))[:,None]
            o.data.vertices.foreach_set('co',W.astype('f4').ravel()); o.data.update()
    near=1-sm(8,44,f)*(1-sm(852,892,f)); K.setv('flame',24.-16*near); K.setv('fcore',52.-38*near)
    ROPE.hide_render=not(226<=f<836)
    for o in COIL: o.hide_render=ROPE.hide_render or float(plain(f)['abs'])<.6
    if not ROPE.hide_render:   # tied to the grip of the lamp; the loose end lies by his feet until he picks it up
        A=lamp(f)+np.array([0,.150,.262]); u=np.linspace(0,1,70)[:,None]; J=tailor(f); a=float(plain(f)['abs']); G0=np.array([.22,YM-.10,.008]); B=G0*(1-a)+(J['wl']*.5+J['wr']*.5)*a; hv=heave(f); L=np.linalg.norm(B-A); sag=max(0.,1-1.02*hv)*(.07 if a>.5 else .6); P=A*(1-u)+B*u; P[:,2]-=sag*4*(u*(1-u))[:,0]*min(1,L); n=18; k=np.linspace(0,1,n)[:,None]; tail=B*(1-k)+(np.array([.26,YM+.34,.006]))*k; tail[:,2]-=.10*4*(k*(1-k))[:,0]*a; tail[:,0]+=.06*np.sin(k[:,0]*9); P[-n:]=tail; P[:-n]=np.stack([np.interp(np.linspace(0,1,70-n),u[:,0],(A*(1-u)+B*u-np.array([0,0,1.])*sag*4*(u*(1-u))*min(1,L))[:,c]) for c in range(3)],-1); P[:,2]=np.maximum(P[:,2],.007); d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; s1=np.cross(d,[0,0,1.]); s1/=np.linalg.norm(s1,axis=1)[:,None]+1e-9; s2=np.cross(s1,d); an=np.arange(6)*pi/3
        W=P[:,None]+.0065*(s1[:,None]*np.cos(an)[None,:,None]+s2[:,None]*np.sin(an)[None,:,None]); ROPE.data.vertices.foreach_set('co',W.astype('f4').ravel()); ROPE.data.update()
    if not TH.hide_render:
        J=tailor(f); A=J['wr']+np.array([0,.0,.0]); B=SP0+np.array([-.15,-.09,.30]); u=np.linspace(0,1,60)[:,None]; P=A*(1-u)+B*u; P[:,2]-=(.22*(1-sm(350,358,f))*4*(u*(1-u))[:,0]); P[:,2]=np.maximum(P[:,2],.006); an=np.arange(6)*pi/3; W=P[:,None]+.0024*np.stack([0*an,np.cos(an),np.sin(an)],-1)[None]; TH.data.vertices.foreach_set('co',W.astype('f4').ravel()); TH.data.update()
        w=needlehead(f)+np.array([0,-.06,0]); P=A*(1-u)+w*u; P[:,2]-=.16*(1-sm(350,358,f))*4*(u*(1-u))[:,0]; W=P[:,None]+(.0024+.006*u)[:,None]*np.stack([np.cos(an),0*an,np.sin(an)],-1); THW.data.vertices.foreach_set('co',W.astype('f4').ravel()); THW.data.update()
def score(M):
    """Everything is the size of the man who makes it: claves for his feet, a tiny shaker for his chalk, sleigh bells held in the fist for pins. His tune is a three-string strumstick, a folk thing a small man could play. The lamp is the only big sound here, a real snare drum dragged on its side, and it gets heavier every time he pulls."""
    import real as R
    q=np.random.default_rng(8); P=lambda x,f,g,pan=0,w=.3:M.put(x,f,g,pan,w); SK='Strumstick'; RS='Snare Drum, Rope Tension'
    st=lambda n_,f,g,d=1.6,vl='vl2',pan=-.1:P(R.note(SK,n_,vl,d=d,rel=.5),f,g,pan,.45)
    foot=lambda f,g,pan=0.:P(R.hit('Claves','',(-5,-8)[int(f*2)%2],int(f),.07,None,4200,.04),f,g,pan,.4)
    def steps(a,b,g):
        X=[walkx(f)for f in range(a,b)]; ph=[(x+3.)/(.42*H) for x in X]; n=0
        for i in range(1,len(ph)):
            for o in(0.,.5):
                if floor(ph[i]+o)>floor(ph[i-1]+o): foot(a+i,g,-.4+.8*i/len(ph)); n+=1
    steps(0,104,.50); steps(846,900,.48)
    # he looks up at himself
    for f,n_,g in((56,'D2',.50),(62,'A2',.40),(68,'D3',.44),(86,'F#3',.30),(96,'E3',.30)): st(n_,f,g,2.2)
    for k in range(14): f=126+6.4*k+q.uniform(-1,1); P(R.hit('Shaker, Small','',2+5*q.random(),k,.14,1200,8000,.08),f,.34,(-1)**k*.45,.3)      # chalk
    for k in range(5): P(R.hit('Woodblock','',9+2*(k%2),k,.05,None,5000,.03),138+17*k,.18,.3,.35)      # knots in the tape
    TUNE=['D3','F#3','A3','F#3','E3','D3','B2','A2','D3','F#3','A3','B3','A3','F#3','E3','D3']
    for i,n_ in enumerate(TUNE): st(n_,238+8.4*i,.34+.08*(i%4==0),.8)
    for k in range(34): f=236+3.4*k; P(R.hit('Sleigh Bells','Sleighbells_Hit',6+3*(k%3),k,.035,2500,None,.025),f,.10,.2,.3)      # the needle
    for g in('tr','bd','sl','sr','lp'): a,b=ROLL[g]; d=(b-a)/30.; x=R.hit('Cabasa','',-6,len(g),min(d,.5),300,3200,.2); P(x,a,.22,{'sl':-.4,'sr':.4}.get(g,0),.4)
    for i in range(3): P(R.hit('Woodblock','',3,i,.08,None,4500),340+5*i,.34,0,.35)
    # he pulls it tight, and his own thread does it
    P(R.note(SK,'A3','vl3',d=.5,rel=.2),355,.42,.1,.3); P(R.hit('Cajon','hit1_f',-3,0,.30,None,2200),377,.70,.35,.35); P(R.hit('Claves','',-14,1,.14,None,2400,.1),377.5,.55,.35,.35)
    for k in range(9): f=379+1.75*k-.05*k*k; P(R.hit('Cajon','hit2_mp',-2+2*(k%2),k,.10,None,1800,.07),f,.22+.05*k,.35-.03*k,.3)
    # the lamp goes
    M.hush(391.6,393.4,.4)
    def drag(f,d,g,s_=-10): 
        x=R.hit('Guiro','Slow',s_-6,int(f)%2,d,120,2000,.25); P(x,f,g,0,.4); P(R.hit(RS,'low_sn.*vl1',s_,int(f)%3,d,70,1500,.35),f,g*1.1,0,.4)
    P(R.hit(RS,'low_ns.*vl3',-10,0,1.1,None,1600),394,1.15,0,.45); P(R.hit('Sleigh Bells','sleighbell2_hit_loud',-3,0,.5,900,None),395,.5,.2,.45); drag(396,1.5,.75,-9)
    for k in range(14): P(R.hit('Sleigh Bells','Sleighbells_Hit',8*q.random(),k,.04,2000,None,.03),398+34*q.random()**1.6,.20*q.random(),q.uniform(-.8,.8),.5)
    # so he pulls. Five times, and the strings climb with him
    for i,(a,n1,n2) in enumerate(((491,'D2','A2'),(527,'E2','B2'),(567,'F#2','C#3'),(609,'G2','D3'),(647,'A2','E3'))):
        drag(a,.75,.52+.05*i,-9+i); st(n1,a-2,.52,1.5,'vl3'); st(n2,a+1,.44,1.5,'vl3')
    for f in(672,679,687): foot(f,.40)
    for i,(n_,g) in enumerate((('D2',.66),('A2',.52),('D3',.52),('F#3',.56),('A3',.60))): st(n_,690+2.2*i,g,2.6,'vl3')      # it fits
    for f,n_ in((720,'B3'),(729,'A3'),(738,'F#3')): st(n_,f,.34,1.2)
    for f in(754,762): foot(f,.40)
    M.hush(768,780,.35); drag(782,.7,.85,-5); P(R.hit(RS,'low_ns.*vl3',-12,1,1.2,None,1500),800,1.1,0,.5)      # and then a little more than fits
    for i,(n_,g) in enumerate((('D2',.74),('A2',.60),('D3',.60),('F#3',.60),('A3',.62),('D4',.62))): st(n_,800+1.7*i,g,3.,'vl3')
    for f in(812,820): foot(f,.38)
    for i,n_ in enumerate(('D3','F#3','A3','B3','A3','F#3','D3')): st(n_,842+8.2*i,.44-.02*i,.8)
    M.extra=M.nz(200,900)*.006
NT=lambda s:36.7*2**(s/12)
ROOM=(2.0,.5)
