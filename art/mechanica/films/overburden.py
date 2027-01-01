"""OVERBURDEN. A post splits under a ceiling. The ceiling is an arch, its last stone is already in, and the timber was only ever there until it could stand.
Metres. The mark is the centering: its half-round carries the boards the stones were laid on, its Y stands on the post. The masonry is sized to it."""
import numpy as np,os
from math import *
from clock import *
RI=1.56; RO=2.10; SPR=2.45; DY=.62; NV=13; LAG=.045   # intrados, extrados, springing height, half depth, stones, boards
SHOTS=[('post',0,75),('wide',75,150),('stone',150,205),('grab',205,268),('see',268,304),('grab',304,335),('strike',335,424),('hold',424,462),('last',462,524),('gap',524,604),('palm',604,664),('alone',664,830),('next',830,900)]
OUT=604; NX=830      # the timber is gone from the cut to the palm on; the last shot is the next arch, and its post is the one the film opens on
CAPS=[(['The wood was','giving *way.*'],10,74),(['The last stone','was *in.*'],154,204,{'y':1555}),(['He said','*wait.*'],250,304,{'y':1555}),(['It stood','*alone.*'],690,806,{'y':1555})]
def st(f): return f-900 if f>=NX else f
SHUT={'post':.45,'strike':.5,'last':.5,'wedge':.45}; BLEND=0; ZSOFT={}
HITS=[354,396,484]; SPLIT=6; LAND=2000
def drop(f):
    """how far the timber has come down"""
    f=st(f)
    if f<0: f=0
    d=.008*(1-exp(-max(0,f-SPLIT)/7.))*(1+.25*exp(-max(0,f-SPLIT)/6.)*sin(max(0,f-SPLIT)*1.1)); t_=max(0.,f-532); d+=min(.30,.0032*t_*t_) if t_<9.7 else .30+.012*exp(-(t_-9.7)/6.)*sin((t_-9.7)*.9)
    for h in HITS[:-1]: t=f-h; d+=.004*(1-exp(-max(0,t)/2.6)*cos(max(0,t)*.9)) if t>0 else 0
    return d
def slid(f,last=True):
    """how far the wedge has been driven"""
    f=st(f)
    a=sum(.016*(1-exp(-(f-h)/2.)) for h in HITS[:-1] if f>h); t=f-HITS[-1]; return a+(.75*(1-exp(-t/6.)) if last and t>0 else 0.)
def under(f):
    """what the post stands on: the wedge while it is there, then the pad"""
    e=-.03+slid(f); fr=(.12-e)/.34; t=f-HITS[-1]; h=.05+.045+.055*cl(fr); return h if fr>0 else .052+.043*exp(-((max(0,t-1.)/2.2)**2))
def tip(f): f=st(f); return max(0.,(f-HITS[-1]-7)/33.)**2.1
def settle(f): return -.004*sm(HITS[-1],HITS[-1]+20,st(f))
def opened(f):
    f=st(f)
    if f<0: return max(0.,.010+.00022*f)
    return .010+.004*f/6. if f<=SPLIT else .014+.090*(1-exp(-(f-SPLIT)/5.))
def camera(f):
    s,a,b=shot(SHOTS,f); a,b=(205,335) if s=='grab' else (a,b); t=(f-a)/(b-a); w=wob(f)*.006; k=kicks(f,[(SPLIT,.030)]+[(h,.014) for h in HITS]+[(LAND,.010)],5.)
    if s=='post': return C((-.40+.08*t+w[0]+k[0],-1.16+.08*t,.74+w[2]+k[2]),(.05,-.08,.86),30,k[1]*.5,1.22,3.6)
    if s=='next':
        e=1-ss(0,1,(f-830)/44.); w=wob(f-900)*.006; t=(f-900)/75.; q=np.array([-.40+.08*t+w[0],-1.16+.08*t,.74+w[2]]); return C(tuple(q+np.array([-.55,-1.55,.42])*e),(.05,-.08,.86+.22*e),30,0,1.22+1.6*e,3.6)
    if s=='wide': return C((.62-.16*t+w[0],-4.75+.45*t,.92+w[2]),(-.10,0,1.92),25,0,3.4,5.6)
    if s=='grab': k_=kicks(f,[(246,.016),(309,.012)],6); e=ss(218,246,f); return C(tuple(lerp((.05,-3.15,1.02),(-.42-.10*t,-3.05+.20*t,1.56),e)+[w[0]+k_[0],0,w[2]+k_[2]]),tuple(lerp((-1.80,-.90,.98),(-2.18,-1.12,1.60),e)),lerp([27],[40],e)[0],0,2.6,3.2)
    if s=='see': return C((-.44+.14*t+w[0]*.4,-1.62+.16*t,SPR+RI-.40+w[2]*.3),(.012,-DY,SPR+RI-.03),40,0,1.10,5.6)
    if s=='hold': return C((-.36+.10*t+w[0]*.4,-1.70+.12*t,SPR+RI-.36+w[2]*.3),(.012,-DY,SPR+RI+.02),40,0,1.15,5.6)
    if s=='stone': e=ss(0,1,t); p=np.array([-.62+.42*e+w[0]*.4,-DY-2.30+1.45*e,SPR+RI-.62+.46*e+w[2]*.4]); q=np.array([.012,-DY,SPR+RI+.055]); return C(tuple(p),tuple(q),40+8*e,0,float(np.linalg.norm(q-p)),5.6)
    if s=='gap': return C((-.46+.20*t+w[0]*.5,-2.05+.15*t,SPR+RI-.075-.045*t+w[2]*.3),(.02,.30,SPR+RI-.035-.02*t),33,0,1.6,5.6)
    if s=='open': return C((.42-.20*t+w[0]*.5,-2.35+.10*t,2.95-.05*t+w[2]*.3+k[2]*.5),(-.02,.15,SPR+RI-.20-.10*t),25,0,2.4,5.6)
    if s=='strike': return C((-.10-.10*t+w[0]*.5+k[0],-2.75+.10*t,.62+w[2]*.4+k[2]),(-1.86,-.86,.98),27,k[1]*.4,2.4,4.)
    if s=='last': return C((.02+w[0]*.5+k[0],-2.45+.10*t,.40+w[2]*.4+k[2]),(-1.58,-.72,.74),29,k[1]*.5,2.2,4.)
    if s=='palm': tr=shake(f); return C((.86+.06*t+w[0]*.5+tr*.6,-1.42,1.50+w[2]*.4+tr),(1.86,-.88,1.49),42,0,1.05,3.2)
    if s=='alone': return C((.35-.25*t+w[0],-6.6+.9*sm(0,1,t),1.05+w[2]),(0,0,2.20),26,0,6.2,5.6)
    if s=='under': return C((.16-.08*t+w[0]*.4,-1.10+.10*t,3.12+.30*t+w[2]*.4),(.016,-DY-.01,SPR+RI+.012),44+8*t,0,1.02-.29*t,4.5)
    q=sm(LAND-26,LAND-4,f); return C((-1.18+w[0]*.5+k[0],-3.0,.42+w[2]*.5+k[2]*.6),(-1.72,-.62,lerp([1.55],[.55],q)[0]),32,0,2.4,4.)
def shake(f):
    """the arch taking its own weight: a tremble that dies away"""
    t=f-602; return 0. if t<0 or f>=NX else .0032*exp(-t/34.)*sin(t*2.3)
def look(f,x): return dict(ex={'post':1.10,'stone':.98,'swing':1.15,'strike':1.15,'last':.98,'open':.74,'alone':.56,'palm':.98,'gap':.82,'wide':1.0,'grab':1.1,'hold':.95,'see':1.0,'next':1.10,'under':.64,'wedge':.62}.get(x.s,.8),bloom=.42,thr=1.25,tint=(1.,.92,.78),ca=.0008,streak=.05,grade=(1.02,1.,.96),sharp=.2)
def start(): return None
def air(f,x):
    s=x.s; g=drop(f); day=.35+.65*sm(HITS[-1]+30,600,f) if s not in('post','stone','next','wide') else .3
    x.fog(.020 if s in('post','gap','next') else .014,.06,0,26,.9,.8,(.05,.02),(.016,.015,.014),(.34*day,.27*day,.18*day),(.05,1.,.28),6)
    r=np.random.default_rng(6)
    if s in('open','alone','palm','under','gap'): x.shaft((.6,3.6,5.6),(-.18,-1.,-.95),8.,.7,1.3,(.13*day,.105*day,.070*day),.45)
    n=1100; p=r.uniform([-2.4,-3.2,0],[2.4,1.6,4.6],(n,3)); v=np.c_[r.normal(.0006,.0014,n),r.normal(-.0006,.0012,n),r.normal(-.0009,.0007,n)]; Q=p+v*f; Q[:,2]%=4.6; x.dust(Q,Q-v,np.tile([1.,.86,.62],(n,1))*r.uniform(.02,.22,(n,1))*(1 if s!='post' else .6),np.full(n,.0016),x.c['foc'],.010,.02,.12)
    # grit out of the joints when the stones take their own weight, and out of the ceiling when the post goes
    m=900
    for t0,z0,sp in ((SPLIT,SPR+RI-.05,1.),(HITS[0],SPR+RI,.5),(HITS[1],SPR+RI,.9),(541,SPR+RI,.8)):
        t=f-t0
        if not 0<t<110: continue
        a=r.uniform(.05,pi-.05,m); d=r.uniform(0,46,m)*(1 if t0>100 else .6); u=np.clip(t-d,0,None); X=np.c_[(RI-.05)*np.cos(a),r.uniform(-DY,DY,m),SPR+(RI-.03)*np.sin(a)]; X=X+np.c_[u*r.normal(0,.0009,m),u*r.normal(0,.0009,m),-.5*.0109*u*u*r.uniform(.5,1,m)*.62]; X[:,2]=np.maximum(X[:,2],.004); x.dust(X,X+np.c_[0*u,0*u,np.minimum(.0065*u,.12)],np.tile([.95,.82,.62],(m,1))*(u>0)[:,None]*.55*sp,r.uniform(.0008,.0030,m),x.c['foc'],.006,.004,.05)
    if s in('see','grab'):   # a thread of grit from either side of the last stone, and then there is none
        m=1900; q0=np.random.default_rng(41); born=212+70*q0.random(m)**1.15; born=born[:]; u=f-born; on=(u>0)&(u<34); sd=q0.choice([-1,1],m); x0=sd*(.155+.011*q0.normal(size=m)); X=np.c_[x0+u*q0.normal(0,.0007,m),-DY-.015+q0.uniform(-.02,.03,m)-np.abs(q0.normal(0,.0010,m))*u,SPR+RI-.01-.5*.0109*np.clip(u,0,None)**2*.8]
        if s=='see': x.dust(X,X+np.c_[0*u,0*u,np.minimum(.0070*np.clip(u,0,None),.10)],np.tile([.92,.72,.46],(m,1))*on[:,None]*.85,q0.uniform(.0008,.0022,m),x.c['foc'],.006,.004,.05)
        else: Y=np.c_[-2.05+.9*q0.random(m),-1.0-.6*q0.random(m),2.9-.5*.0109*np.clip(u*1.0,0,None)**2*.62-.02*u]; x.dust(Y,Y+np.c_[0*u,0*u,np.minimum(.0070*np.clip(u,0,None),.12)],np.tile([1.,.86,.62],(m,1))*((u>0)&(u<40)&(np.arange(m)%3==0))[:,None]*.5,q0.uniform(.0008,.0022,m),x.c['foc'],.010,.004,.05)
    t=f-SPLIT
    if 0<t<60 and s=='post':
        m=240; v=r.normal(size=(m,3))*[.030,.016,.016]+[0,-.012,.012]; P=lambda u:np.array([0,-.09,.86])+r0*[.09,.02,.3]+v*u*np.exp(-u/40.)+np.c_[0*v[:,:2],-.00545*u*u*np.ones(m)*.6]; r0=np.random.default_rng(2).normal(size=(m,3)); x.dust(P(t),P(max(0,t-1)),np.tile([.95,.70,.42],(m,1))*.7,np.random.default_rng(3).uniform(.0010,.0036,m),x.c['foc'],.006,.002,.05)
    t=f-LAND
    if 0<t<32 and s=='wedge': m=900; v=r.normal(size=(m,3))*[.022,.018,.0045]+[0,-.004,.0055]; P=lambda u:np.array([WX,-.86,.02])+v*u*exp(-u/14.); x.dust(P(t),P(max(0,t-1)),np.tile([.62,.50,.36],(m,1))*exp(-t/11.)*r.uniform(.05,.45,(m,1)),r.uniform(.0006,.0018,m),x.c['foc'],.010,.004,.10)
    for h in HITS:   # lime and splinter dust knocked out of the stack
        t=f-h
        if 0<=t<26 and s in('strike','last'): m=700; q_=np.random.default_rng(h); v=q_.normal(size=(m,3))*[.016,.012,.007]+[0,.010,.010]; P=lambda u:np.array([-RI+.15,-DY+.10,.10])+q_.normal(size=1)*0+v*u*np.exp(-u/12.)*1.6+np.c_[0*v[:,:2],-.0016*u*u*np.ones(m)]; x.dust(P(t),P(max(0,t-1)),np.tile([.95,.74,.48],(m,1))*exp(-t/9.)*q_.uniform(.05,.6,(m,1)),q_.uniform(.0005,.0020,m),x.c['foc'],.008,.003,.08)
WX=-1.80
def build(K):
    mover=lambda o,fn:K.mover(o,lambda f:fn(st(f)))
    global LANT,CEN,POST,SPL,PROPS,WED,M1,M2,LW,SL,ARC
    import bpy
    from cast import Actor,Clip,stand,clothmat
    import dress as D
    from figure import eul,nrm,rot,BI
    r=np.random.default_rng(12)
    lime=lambda nm,tn=1.:K.mat(nm,lambda t:(lambda p,o:(lambda n,q,g,to:dict(col=t.mix(t.mul(t.ramp(n,.45,.7),.5),t.mix(q[2],(.23*tn,.195*tn,.15*tn),(.41*tn,.355*tn,.275*tn)),(.13,.105,.078)),ro=.92,nor=t.bump(t.add(t.add(t.mul(n,.8),t.mul(g,.35)),t.mul(t.mul(to,n),.10)),.55,.012)))(t.noise(p,3.2,7,.6),t.tex(p,.9),t.noise(p,46.,4),t.m('SINE',t.mul(t.add(t.xyz(p)[0],t.mul(t.xyz(p)[2],.55)),150.))))(t.pos(True),0))
    stone_=lime('lime'); dirt=K.mat('ground',lambda t:(lambda p:dict(col=t.mix(t.noise(p,2.3,7),(.13,.105,.080),(.30,.25,.19)),ro=.97,nor=t.bump(t.add(t.noise(p,5.,7),t.mul(t.noise(p,40.,4),.4)),.8,.03)))(t.pos(True)))
    def timb(nm,a,b): return K.mat(nm,lambda t:(lambda p,o:(lambda n,k:dict(col=t.mix(t.mul(k,.6),t.mix(n,a,b),tuple(c*.35 for c in a)),ro=.82,nor=t.bump(t.add(n,t.mul(k,.4)),.55,.004)))(t.noise(t.a('Mapping',{'Vector':p,'Scale':(16.,16.,1.1)}).outputs[0],2.1,7,.66,1.2),t.ramp(t.noise(t.a('Mapping',{'Vector':p,'Scale':(5.,5.,1.6)}).outputs[0],2.,3),.62,.72)))(t.pos(),0))
    oak=timb('oak',(.17,.092,.040),(.38,.225,.105)); pale=timb('pale',(.50,.33,.18),(.70,.50,.30)); brd=timb('brd',(.10,.060,.031),(.23,.145,.076)); iron=K.mat('iron',lambda t:dict(col=(.05,.048,.047),met=.8,ro=.42,nor=t.bump(t.noise(t.pos(),40.,4),.4,.003)))
    # ---- voussoirs, keystone in place. A thumb pressed in lime dust sits on its front lower edge, so it reads from the face and from underneath.
    ARC=[]; TH=np.array([.020,-DY-.035,SPR+RI+.012])
    def key(t):
        p=t.pos(True); n=t.noise(p,3.2,7,.6); q=t.tex(p,.9); d=t.a('VectorMath',{0:p,1:tuple(TH)},operation='SUBTRACT').outputs[0]; x,y,z=t.xyz(d); zz=t.add(z,t.mul(y,-1.)); xx=x   # carries over the edge: on the underside, depth reads as height
        wx=t.add(xx,t.mul(t.m('SUBTRACT',t.noise(p,38.,2),.5),.006)); rr=t.m('SQRT',t.add(t.mul(t.mul(wx,wx),1.9),t.mul(zz,zz))); rd=t.m('SINE',t.mul(t.add(rr,t.mul(xx,.18)),1250.)); body=t.ramp(rr,.040,.031); pr=t.mul(body,t.add(.30,t.mul(t.ramp(rd,-.35,.35),.70))); halo=t.mul(t.ramp(rr,.075,.03),.35); c=t.mix(t.mul(t.ramp(n,.45,.7),.5),t.mix(q[2],(.17,.145,.11),(.29,.25,.195)),(.11,.09,.065)); c=t.mix(halo,c,(.10,.082,.060)); c=t.mix(pr,c,(.93,.89,.80)); return dict(col=c,ro=.95,nor=t.bump(t.add(t.add(t.mul(n,.8),t.mul(t.noise(p,46.,4),.35)),t.mul(pr,.5)),.5,.010))
    keym=K.mat('keym',key); da=pi/NV
    for i in range(NV):
        a0,a1=i*da+.0045,(i+1)*da-.0045; k=(i==NV//2); ro=RO+(.16 if k else 0)+(0 if k else r.uniform(-.02,.02)); y0,y1=-DY-(.035 if k else r.uniform(-.008,.008)),DY+r.uniform(-.01,.01); n=5; V=[]
        for y in (y0,y1):
            for q in range(n+1): a=a0+(a1-a0)*q/n; V.append((RI*cos(a),y,SPR+RI*sin(a)))
            for q in range(n+1): a=a1+(a0-a1)*q/n; V.append((ro*cos(a),y,SPR+ro*sin(a)))
        N=2*(n+1); Fc=[tuple(range(N)),tuple(range(2*N-1,N-1,-1))]+[(q,N+q,N+(q+1)%N,(q+1)%N) for q in range(N)]; o=K.mesh('vous',V,Fc,keym if k else stone_,30); bv=o.modifiers.new('b','BEVEL'); bv.width=.011; bv.segments=2; bv.limit_method='ANGLE'; bv.angle_limit=.6; ARC.append(o)
    mo=[];mr=K.mat('mortar',lambda t:dict(col=t.mix(t.noise(t.pos(True),9.,5),(.15,.13,.10),(.27,.235,.185)),ro=.97)); m_=60   # lime mortar in the joints: no daylight through a standing arch
    for y in(-DY+.02,DY-.02):
        for rr_ in(RI+.012,RO-.03): mo+=[(rr_*cos(pi*k/m_),y,SPR+rr_*sin(pi*k/m_)) for k in range(m_+1)]
    n_=m_+1; Fm=[]
    for k in range(m_): Fm+=[(k,k+1,n_+k+1,n_+k),(2*n_+k,3*n_+k,3*n_+k+1,2*n_+k+1),(k,2*n_+k,2*n_+k+1,k+1),(n_+k,n_+k+1,3*n_+k+1,3*n_+k)]
    ARC.append(K.mesh('mortar',mo,Fm,mr,30))
    for sg in(-1,1):   # piers and imposts, and the wall that leans in over the haunches
        for j in range(5): o=K.box('pier',(1.02+r.uniform(-.02,.02),2*DY+.05,SPR/5-.010),stone_,.014,2,org=(0,0,SPR/10)); o.location=(sg*(RI+.51-.0),0,j*SPR/5)
        for j in range(13):
            z=SPR+j*.36
            if z-SPR>RO+.10:
                if sg>0: continue
                x=-5.4-.4*(j%2)
                while x<5.4: w=r.uniform(.5,.95); K.box('wall',(w-.012,2*DY-.12+r.uniform(-.03,.03),.348),stone_,.016,2,org=(w/2,0,.174)).location=(x,0,z); x+=w
                continue
            xin=sqrt(max(0,(RO+.02)**2-min(RO,(z-SPR+.0))**2)) if z-SPR<RO else 0; x=xin+.02
            while x<5.4: w=r.uniform(.5,.95); K.box('wall',(w-.012,2*DY-.12+r.uniform(-.03,.03),.348),stone_,.016,2,org=(sg*w/2,0,.174)).location=(sg*x,0,z); x+=w
        for j in range(7):
            x=RI+1.03
            while x<5.4: w=r.uniform(.5,.95); K.box('wall',(w-.012,2*DY-.12+r.uniform(-.03,.03),.338),stone_,.016,2,org=(sg*w/2,0,.17)).location=(sg*x,0,j*.35); x+=w
    n=150; X=np.linspace(-9,9,n); Y=np.linspace(-9,14,n); gx,gy=np.meshgrid(X,Y); z=.035*np.sin(gx*1.3+gy)*np.sin(gy*.9)+.02*np.sin(gx*3.1)*np.sin(gy*2.7)-.03; K.mesh('grd',np.c_[gx.ravel(),gy.ravel(),z.ravel()],[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(n-1) for j in range(n-1)],dirt,180)
    for k,(yy,h,c) in enumerate(((22,2.6,(.30,.30,.29)),(34,5.2,(.52,.54,.55)))):
        X=np.linspace(-40,40,240); z=h*(.55+.25*np.sin(X*.13+k*2)+.14*np.sin(X*.31+1.3*k)+.05*np.sin(X*.9)+.02*np.sin(X*2.7)); K.mesh('hill',[(x,yy,-1) for x in X]+[(x,yy+.5,q) for x,q in zip(X,z)],[(i,i+1,241+i,240+i) for i in range(239)],K.mat('hill%d'%k,col=(0,0,0),em=c,es=1.0,ro=1.))
    # ---- the centering: two marks, boards bent over them, bolted ties
    CEN=bpy.data.objects.new('cen',None); K.COL.objects.link(CEN); s8=(RI-LAG)/4.33; EH=8*s8; ez=SPR-(3.67-4)*s8
    ribm=K.mat('rib',lambda t:(lambda p,n:dict(col=t.mix(n,(.20,.105,.038),(.46,.26,.10)),ro=.62,coat=.12,cr=.4,nor=t.bump(n,.4,.004)))(t.pos(),t.noise(t.a('Mapping',{'Vector':t.pos(),'Scale':(9.,9.,9.)}).outputs[0],1.1,7,.62,2.2)))
    for y in(-DY+.10,DY-.10): e=K.emblem('mark',EH,ribm,.07,ridge=False); e.location=(0,y,ez); e.parent=CEN
    nb=34
    for i in range(nb):
        a=(i+.5)*pi/nb; w=pi*(RI-LAG/2)/nb-.010; o=K.box('lag',(w,2*DY+.10+r.uniform(-.04,.04),LAG-.006),brd,.003,2); o.location=((RI-LAG/2)*cos(a),r.uniform(-.015,.015),SPR+(RI-LAG/2)*sin(a)); o.rotation_euler=(0,pi/2-a,0); o.parent=CEN
    rr=np.random.default_rng(31); x=-RI+LAG+.01
    while x<RI-LAG-.02:
        w=min(rr.uniform(.13,.19),RI-LAG-.01-x); xm=max(abs(x),abs(x+w)); zt=SPR+sqrt(max(0,(RI-LAG)**2-xm*xm)); o=K.box('hoard',(w-.004,.022,zt+1.0),brd,.002,1,org=(w/2,0,(zt+1.0)/2-1.0)); o.location=(x,DY+.075+.012*(int(x*50)%2),0); o.parent=CEN; x+=w
    foot=ez-4*s8; o=K.box('sill',(.46,2*DY-.02,.14),oak,.010,2); o.location=(0,0,foot-.07); o.parent=CEN
    for (x,zz) in ((-.93,3.6),(.93,3.6),(0,1.2)): o=K.tube('tie',[(x*s8*3.6 if x else 0,-DY+.02,ez+(zz-4)*s8+(.35 if x else 0)),(x*s8*3.6 if x else 0,DY-.02,ez+(zz-4)*s8+(.35 if x else 0))],.016,iron); o.parent=CEN
    for sg in(-1,1): o=K.box('shoe',(.20,2*DY-.04,.10),oak,.008,2); o.location=(sg*(RI-.15),0,SPR-.06); o.parent=CEN
    cz=foot-.14-drop(OUT); CART=bpy.data.objects.new('cart',None); K.COL.objects.link(CART)   # lowered onto a cart and hauled out the back on a rope
    for x in(-.62,.62): o=K.box('cbeam',(.14,2.6,.14),oak,.008,2); o.location=(x,.15,cz-.07); o.parent=CART
    for y in(-.85,.15,1.15): o=K.box('cdeck',(2.1,.16,.06),oak,.006,2); o.location=(0,y,cz-.17); o.parent=CART
    for x in(-.86,.86):
        for y in(-.62,.95): o=K.lathe('wheel',[(0,-.045),(.05,-.05),(.06,-.03),(cz*.47,-.03),(cz*.50,-.02),(cz*.50,.02),(cz*.47,.03),(.06,.03),(.05,.05),(0,.045)],oak,40,0); o.rotation_euler=(0,pi/2,0); o.location=(x,y,cz*.50-.03); o.parent=CART
    for y in(-.62,.95): o=K.tube('axle',[(-.92,y,cz*.50-.03),(.92,y,cz*.50-.03)],.035,iron); o.parent=CART; o=K.box('bol',(1.3,.12,max(.05,cz*.50-.16)),oak,.006,2); o.location=(0,y,cz*.75-.10); o.parent=CART
    for x in(-.5,.5): o=K.tube('rope',[(x,1.4,cz-.10),(x*.6,4.,cz*.62),(x*.2,9.,.55),(0,16.,.75)],.014,lim_ if 0 else pale); o.parent=CART
    way=lambda f:(0,60,0) if f>=OUT else (0,0,0)   # already out and parked; nothing here moves by itself
    mover(CEN,lambda f:K.M((way(f)[0],way(f)[1],-drop(min(f,OUT))))); mover(CART,lambda f:K.M(way(f) if OUT<=f else (0,60,0)))
    # ---- the post that goes: two halves of one stick, bowing apart along the grain
    PH=foot-.14; nz_,nx_=64,8; POST=[]
    for sg in(-1,1):
        me=[];Fc=[]; ring=[(0,-.085),(.045,-.087),(.085,-.080),(.087,0),(.085,.080),(.045,.087),(0,.085),(0,.04),(0,0),(0,-.04)]; m=len(ring); V=np.zeros((nz_*m,3)); Fc=[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(nz_-1) for j in range(m)]+[tuple(range(m))[::-1],tuple((nz_-1)*m+j for j in range(m))]; o=K.mesh('post',V,Fc,oak,60); o.data.materials.append(pale); mi=np.zeros(len(o.data.polygons),int)
        for i in range(nz_-1):
            for j in (6,7,8,9): mi[i*m+j]=1
        o.data.polygons.foreach_set('material_index',mi); POST.append((o,sg,np.array(ring),PH))
    # splinters along the break
    q=170; V=np.zeros((q*4,3)); SPL=dict(o=K.mesh('spl',V,[f for i in range(q) for f in ((i*4,i*4+1,i*4+3),(i*4+1,i*4+2,i*4+3),(i*4+2,i*4,i*4+3))],pale,1),z=r.uniform(.12,.88,q)*PH,y=r.uniform(-.085,.085,q),sg=r.choice([-1,1],q),L=r.uniform(.06,.42,q),w=r.uniform(.0025,.0095,q),a=r.normal(0,.35,q),up=r.choice([-1,1],q),h=r.uniform(.2,1.,q))
    for k_,(xx,yy,aa) in enumerate(((.72,-1.55,.35),(.98,-1.30,.22))): o=K.box('half',(1.15,.085,.09),pale if k_ else oak,.012,2,org=(0,0,.045)); mover(o,lambda f,xx=xx,yy=yy,aa=aa:K.M((xx,yy,-.045) if f>=OUT else (0,-60,0),K.ax((0,0,1),aa)))
    K.box('pad',(.34,.34,.05),oak,.006,2,org=(0,0,.025)).location=(0,0,-.01)
    # ---- side props on folding wedges
    PROPS=[];WED=[]
    for sg in(-1,1):
        p=K.box('prop',(.15,.15,SPR-.11-.17),oak,.008,2,org=(0,0,(SPR-.11-.17)/2)); mover(p,lambda f,sg=sg:K.M((sg*(RI-.15)+(.10*tip(f) if sg<0 else 0),-DY+.12,under(f)+(.035*min(1,tip(f)*2) if sg<0 else 0)),K.ax((0,1,0),1.52*tip(f) if sg<0 else -.006*sm(200,440,f))) if f<OUT else K.M((2.05+.24*sg,-DY-.55-.22*sg,.045 if sg>0 else -9.),K.ax((0,0,1),.10*sg)@K.ax((0,1,0),pi/2))); PROPS.append(p)
        for k in(0,1):
            if k==0: o=K.box('pad2',(.24,.26,.05),pale,.005,2,org=(0,0,.025))
            else: V=[(-.07,-.17,0),(.07,-.17,0),(.07,.17,0),(-.07,.17,0),(-.07,-.17,.045),(.07,-.17,.045),(.07,.17,.10),(-.07,.17,.10)]; o=K.mesh('wdg',V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],pale,30); o.modifiers.new('b','BEVEL').width=.004
            def wm(f,sg=sg,k=k):
                if f>=OUT: return K.M((sg*(RI-.35)+.26*k*sg,-DY-.10-.30*k*(1.2+sg),0),K.ax((0,0,1),.7*sg+1.9*k))
                if k==0: return K.M((sg*(RI-.15),-DY+.12,0),None)
                q=slid(f) if sg<0 else 0.; off=max(0.,q-.30); return K.M((sg*(RI-.15),-DY+.12+.02+q,.05-.05*cl(off/.10)),K.ax((0,0,1),1.1*cl(off/.45)))
            mover(o,wm); WED.append(o)
    # the last wedge, forgotten on the ledge
    V=[(-.17,-.07,-.03),(.17,-.07,-.03),(.17,.07,-.03),(-.17,.07,-.03),(-.17,-.07,.055),(.17,-.07,-.012),(.17,.07,-.012),(-.17,.07,.055)]; LW=K.mesh('last',V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],pale,30); LW.modifiers.new('b','BEVEL').width=.004; led=2.02; K.box('ledge',(.70,.30,.09),stone_,.012,2,org=(0,0,-.045)).location=(-1.98,-DY-.10,led)
    def last(f):
        t0=LAND-19.5; x,y=WX,-DY-.19; zr=led+.031
        if f<806: return K.M((x-.02,y,zr))
        if f<t0: u=(f-806)/(t0-806); return K.M((x-.02+.02*u,y-.085*u*u,zr+.004*u),K.ax((1,0,0),.30*u*u*u))
        u=min(f,LAND)-t0; z=zr+.004-.5*9.81*(u/30)**2*((zr+.014)/(.5*9.81*(19.5/30)**2)); an=.30+(2*pi-.30)*u/19.5
        if f<LAND: return K.M((WX,y-.085-.0045*u,max(z,-.010)),K.ax((1,0,0),an))
        t=f-LAND; e=exp(-t/5.); return K.M((WX+.03*(1-e),y-.17-.02*(1-e),-.010+.075*abs(sin(min(t,18)*pi/9.))*exp(-t/4.5)),K.ax((0,0,1),.5*(1-e))@K.ax((1,0,0),.35*e*sin(t*.8)))
    mover(LW,last)
    # ---- two people who have done this before
    lin=clothmat(K,'lin',(.30,.25,.18),(.44,.38,.29),.95,.15); vest=clothmat(K,'vest',(.075,.050,.034),(.13,.090,.062),.9,.2); tr=clothmat(K,'tr',(.060,.055,.050),(.12,.11,.10)); tr2=clothmat(K,'tr2',(.10,.080,.055),(.18,.145,.10)); red=clothmat(K,'red',(.24,.060,.030),(.34,.10,.055),.95,.2); lea=K.mat('lea',lambda t:dict(col=t.mix(t.noise(t.pos(),18.,4),(.040,.022,.012),(.12,.070,.040)),ro=.6)); blk=K.mat('hair1',lambda t:dict(col=(.010,.008,.007),ro=.6,nor=t.bump(t.noise(t.pos(),240.,3),.8,.003)))
    gry=K.mat('hair2',lambda t:dict(col=t.mix(t.noise(t.pos(),200.,3),(.16,.15,.14),(.40,.38,.36)),ro=.7,nor=t.bump(t.noise(t.pos(),240.,3),.8,.003)))
    hx=RI-.15; tgt=np.array([-hx-.01,-DY-.09,.075]); PHI=radians(122); F_=np.array([sin(PHI),-cos(PHI),0]); S_=np.array([cos(PHI),sin(PHI),0]); HP=tgt*[1,1,0]-F_*.50-S_*.42
    LH=.92; hd0=nrm(F_*.78+[0,0,-.62]); HP=(tgt+np.array([0,0,.055])-hd0*LH)*[1,1,0]-F_*.24
    def ham(b,u):
        """u=0 at the strike, 1 at the top. A long sledge in both hands, swung in one upright plane, so every joint only ever turns one way"""
        stand(b,HP[0],HP[1],0,122,w=.17,step=.30,crouch=.17-.14*u,lean=40-37*u,toe=12,look=(0,-14+10*u)); b.set(spine05=b.R[BI['spine05']]@eul(9-9*u,0,0),spine03=b.R[BI['spine03']]@eul(12-14*u,0,-6*u)); b.fk()
        a=radians(lerp([-38.5],[122],u)[0]); hd=F_*cos(a)+np.array([0,0,sin(a)]); fg=F_*sin(a)-np.array([0,0,cos(a)])
        g0=tgt+np.array([0,0,.055])-hd0*LH; g1=HP+F_*.27+np.array([0,0,1.37]); butt=g0*(1-u)+g1*u+F_*.20*sin(pi*u)
        for k,at,pn,sg in(('R',.25-.07*u,S_,-1),('L',.09,-S_,1)): b.arm(k,butt+hd*at-pn*.036-fg*.082,pole=S_*sg*.8-F_*.25+[0,0,-.7],hand=(pn,fg)); b.curl(k,(68,72,74,76),thumb=(34,-10,34))
        b.fk(); b.handle=(butt,butt+hd*LH); return b
    M1=Actor(K,'mason',1.82,'brown',lambda b:stand(b,0,0,0,0,w=.13)); M1.garment('shirt',lin,ease=.026,smooth=34,hem=.095,sleeve=.42,stiff=2.5,mass=.25,cuffs=False); M1.collar(lin,h=.03,flare=.12,fall=.3); M1.garment('pants',tr,ease=.030,leg=.95,top=.16); M1.belt(lea); M1.boots(lea,shaft=.7); M1.hair(gry,vol=.008,noise=.0018,line=-.01); M1.body(); M1.ham=ham
    SL=bpy.data.objects.new('sledge',None); K.COL.objects.link(SL); o=K.tube('hnd',[(0,0,0),(0,0,LH+.02)],.0165,oak); o.parent=SL; o=K.box('hd',(.115,.19,.115),oak,.014,3); o.location=(0,0,LH); [K.ring('band',.0,[(.044,.0),(.046,.0),(.046,.01),(.044,.01)],iron,8) for _ in ()]; o.parent=SL
    def steady(b): 
        stand(b,.62,-DY-.78,0,180,w=.15,step=.22,crouch=.05,lean=10,toe=10,look=(4,-20)); b.fk()
        for k,sg in(('L',-1),('R',1)): c=np.array([.055*sg*1.0+.0,-DY+.045,1.50-.10*(k=='L')]); b.arm(k,c+np.array([sg*.02+.03,-.115,-.075]),pole=(sg*.8,-.3,-.7),hand=((0,1,.0),(-.15*sg,.05,1.))); b.curl(k,(10,12,14,18),spread=6,thumb=(4,-16,6))
        return b
    def steady2(b,x=.42,cr=.05,ln=13): 
        stand(b,x,-DY-.60,0,180,w=.15,step=.34,crouch=cr,lean=ln,toe=10,look=(6,-24)); b.fk()
        for k,sg in(('L',-1),('R',1)): c=np.array([.0+.15*sg+.0,-DY+.022,1.62]); b.arm(k,c+np.array([sg*.02,-.045,-.105]),pole=(sg*.8,-.3,-.7),hand=((0,1,.12),(-.10*sg,-.10,1.))); b.curl(k,(6,8,10,14),spread=6,thumb=(2,-16,6))
        return b
    M2=Actor(K,'woman',1.70,'deep',lambda b:steady2(b,.0)); M2.garment('shirt',red,ease=.020,smooth=34,hem=.095,sleeve=.42,stiff=2.5,mass=.25,cuffs=False); M2.collar(red,h=.03,flare=.12,fall=.3); M2.garment('pants',tr2,ease=.040,leg=.95,top=.16); M2.belt(lea); M2.boots(lea,shaft=.7); M2.hair(blk,vol=.018,noise=.004,scale=60); M2.body(); M2.st=steady2
    global LH_; LH_=LH; M2.ham=ham; M2.HP,M2.F,M2.S=HP,F_,S_
    global HN,TIM
    M2.palm=lambda b,tr=0.:(stand(b,1.68,-DY-.50,0,176,w=.13,step=.16,crouch=.02,lean=3,toe=9,look=(26,-7)),b.fk(),b.arm('R',np.array([1.90,-DY-.055+0*tr,1.47])+np.array([.0,-.012,-.085]),pole=(.5,-.2,-1.),hand=((0,1,.12),(-.12,-.12,1.))),b.curl('R',(5,6,8,11),spread=8,thumb=(2,-22,4)),b.fk(),b)[-1]
    HN=Actor(K,'worker',1.80,'deep',lambda b:holdpost(b,0.),close=True); HN.garment('coat',lin,ease=.020,sleeve=.80,smooth=22,stiff=3.,frames=26,arms=True); HN.body(hide=('spine','pelvis','upperleg','lowerleg','foot','toe','clavicle','shoulder01','breast','head','neck'),sub=1,eyes=False,more=lambda b:b.v0[:,0]>-.02)
    TIM=K.box('carry',(.15,.15,SPR-.28),oak,.008,2)
    # thumb for the stone shot
    def thumbp(b): b.reset((0,0,0),rot((0,0,1),pi)); b.fk(); b.loc=np.array([.26,-DY-.50,SPR+RI-.20])-b.j('upperarm01.R'); return b
    K.box('roof',(14,9.4,.3),brd,0).location=(0,-DY-4.7,5.9); [K.box('side',(.3,9.6,7),stone_,0).__setattr__('location',(q*5.2,-DY-4.7,3)) for q in(-1,1)]; K.box('backw',(12,.3,7),stone_,0).location=(0,-9.9,3)
    # ---- day behind, dusk under the timber
    K.area('sun',(1.8,8.5,6.0),(0,0,1.6),.9,4200,(1.,.84,.60)); K.area('skyb',(0,6.5,3.0),(0,0,2.2),4,420,(.80,.89,1.)); LANT=K.area('lant',(-2.7,-2.7,1.25) if 0 else (-.9,-3.1,.75),(-.2,-.1,1.35),.30,120,(1.,.62,.30)); K.area('rimw',(1.6,-2.4,3.3),(0,-.3,2.6),.5,40,(.62,.76,1.)); K.area('face',(-1.3,-2.2,SPR+RI-.55),(0,-DY,SPR+RI+.1),.22,16,(1.,.78,.50)); K.area('fr',(-1.5,-8.5,3.4),(0,0,1.6),2.,150,(.55,.68,.95),glossy=False)
    global LEN; LEN=LANT.data.energy
    K.bakeworld(lambda az,el:np.stack([np.where((np.abs(az)<1.5),1.,0.)*c*(np.where(el>0,1.6+2.2*np.exp(-np.abs(el)*3.),.25)) for c in (1.,.95,.86)],-1)*.9+.004)
_kn=np.r_[0,np.cumsum(np.random.default_rng(77).choice([.025,.04,.06,.09,.15],60))]; _am=np.random.default_rng(78).uniform(.010,.046,60); _sg=np.random.default_rng(79).choice([-1,1],60)
def SAW(t):
    i=int(np.searchsorted(_kn,t,'right'))-1; q=(t-_kn[i])/(_kn[i+1]-_kn[i]); return float(_am[i]*_sg[i]*(q**1.6-.35))
def holdpost(b,k):
    """right palm flat against the post. k: 0 holding, 1 snatched away"""
    from figure import rot,nrm
    b.reset((0,0,0),rot((0,0,1),pi-radians(30))); b.fk(); b.loc=np.array([.43,-.50,.99])-b.j('upperarm01.R'); b.fk()
    T_=np.array([.030,-.104,.80])*(1-k)+np.array([.26,-.38,.92])*k+np.array([0,0,.05])*sin(pi*k); b.arm('R',T_+np.array([.078,-.012,-.040])*(1-k)+np.array([.06,0,-.04])*k,pole=(.5,-.5,-.9),hand=((-.05-.4*k,1.-.5*k,.05+.2*k),(-.88+.2*k,-.02-.2*k,.44+.1*k))); c=k; b.curl('R',(8+44*c,10+50*c,12+52*c,16+50*c),spread=9*(1-c),thumb=(2+20*c,-20+12*c,4+20*c)); b.fk(); return b
def walk(b,x,y,face=180,carry=False):
    """a man going away from us with his feet planted: the body passes over each one"""
    from cast import stand
    from figure import rot,eul,BI
    import dress as D
    u=b.H/1.7; R=rot((0,0,1),radians(face)); fw=R@np.array([0,-1.,0]); sd=R@np.array([1.,0,0]); s_=.70*u; ph=y/(2*s_)
    stand(b,x,y,0,face,w=.09,crouch=.028+.014*cos(4*pi*ph),lean=5 if carry else 3,toe=6,look=(0,-4)); an=b.h[BI['foot.L']][2]+D.SOLE*u; b.set(root=(0,2.2*sin(2*pi*ph),5*sin(2*pi*ph)),spine03=(3,0,-6*sin(2*pi*ph))); b.fk()
    for k,sg,o in(('L',1,0.),('R',-1,.5)):
        q=ph+o; n=floor(q); r=q-n; sw=cl((r-.58)/.42); e=sw*sw*(3-2*sw); fy=(n-o+e)*2*s_+s_*.58; up=.10*sin(pi*sw)**.9; tp=(26*sin(pi*min(1,sw*1.6))*(sw<.62)-14*sin(pi*cl((sw-.55)/.45))) if sw>0 else 18*sm(.40,.58,r)
        b.leg(k,np.array([x,fy,an+up+.05*max(0,sin(radians(tp)))])+sd*sg*.085*u,pole=fw+sd*sg*.10,foot=R@eul(tp,0,0))
    sh=b.j('upperarm01.L')+b.j('upperarm01.R'); a=sin(2*pi*ph)
    b.arm('L',b.j('upperarm01.L')+np.array([0,0,-.53*u])+fw*(.05-.20*a)+sd*.05,pole=-fw*.6+sd*.4-np.array([0,0,.2]),hand=(-sd,np.array([0,0,-1.])+fw*.2)); b.curl('L',(26,30,34,38),thumb=(10,0,16))
    if carry: g=b.j('upperarm01.R')+fw*.30+np.array([0,0,.150]); b.arm('R',g+np.array([0,0,-.02])-sd*.09,pole=-sd*.7-np.array([0,0,1.]),hand=(sd,fw*.3+np.array([0,0,1.]))); b.curl('R',(48,52,54,56),thumb=(20,-10,20))
    else: b.arm('R',b.j('upperarm01.R')+np.array([0,0,-.53*u])+fw*(.05+.20*a)-sd*.05,pole=-fw*.6-sd*.4-np.array([0,0,.2]),hand=(sd,np.array([0,0,-1.])+fw*.2)); b.curl('R',(26,30,34,38),thumb=(10,0,16))
    b.fk(); return b
def setmesh(o,V): o.data.vertices.foreach_set('co',V.astype('f4').ravel()); o.data.update()
def pose(K,f):
    s,a,b=shot(SHOTS,f); o_=opened(f); d=drop(f); r=np.random.default_rng(1)
    f0=f; f=st(f); LANT.data.energy=LEN*(1 if f<OUT else .16)
    for (o,sg,ring,PH) in POST:
        o.hide_render=f>=OUT; nz=64; zz=np.linspace(0,1,nz); top=PH-d; m=len(ring); V=np.zeros((nz,m,3)); fail=sm(HITS[1],HITS[-1]+30,f)
        for i,t in enumerate(zz):
            bow=sin(pi*t)**.8*(.62+.38*sin(pi*(t*1.3+.1))); jag=SAW(t); g=o_*bow*(1.25 if sg>0 else .85)+fail*.12*t*(1-t)*4; x=ring[:,0]*sg+sg*g; inner=(ring[:,0]<1e-6); x=x+np.where(inner,jag*(1 if o_>0 else 0)*min(1,o_/.02),0); mush=1+.05*(1-exp(-max(0,f-2)/8.))*exp(-((t-.97)/.035)**2); V[i]=np.stack([x*mush+.02*fail*t*sg,ring[:,1]*mush,np.full(m,.015+t*(top-.015))],-1)
        V=V if sg>0 else V[:,::1]; setmesh(o,V.reshape(-1,3))
    S=SPL; k=sm(.006,.05,o_); t=S['z']/POST[0][3]; g=o_*np.sin(pi*t)**.8*np.where(S['sg']>0,1.25,.85); x0=S['sg']*g; L=S['L']*k; out=-S['sg']*(.03+.16*S['h']**2)*k; tip=np.stack([x0+out*L*1.0,S['y']-.10*k*S['h']*S['L'],S['z']+S['up']*L],-1); base=np.stack([x0,S['y'],S['z']],-1); w=S['w']*(k>0); V=np.stack([base+np.c_[0*w,w,0*w],base-np.c_[0*w,w,0*w],base+np.c_[S['sg']*w,0*w,0*w],tip],1); setmesh(S['o'],V.reshape(-1,3)); S['o'].hide_render=f>=OUT
    for o in ARC: o.location[2]=settle(f)+(shake(f)*.5 if s=='palm' else 0)
    from mathutils import Vector,Quaternion
    u=0.
    for h in HITS:
        t=f-h
        if -9<t<=0: u=max(u,1-((t+9)/9.)**2.2)
        elif -30<t<=-9: u=max(u,sm(-30,-11,t))
        elif 0<t<6: u=max(u,.03*sin(pi*t/6))
    sw=s in('strike','last'); al=s=='alone'; two=s in('wide','grab'); M1.show(al or two); M2.show(s=='palm' or al or two or sw); HN.show(s in('post','next')); [setattr(c,'hide_render',s not in('strike','last','alone','wide','grab')) for c in SL.children]; TIM.hide_render=True
    if s in('post','next'): k=ss(9,17,f); holdpost(HN.b,k); a_=1-ss(-32,-16,f); HN.b.loc=HN.b.loc+np.array([1.15,-.10,.03])*a_; HN.b.fk(); HN.pose()
    if s in('post','next'):   # only the right arm is in this shot
        from figure import BN
        L_=[i for i,n in enumerate(BN) if n.endswith('.L')]
        for o_c,_,bi,bw in HN.P:
            m_=(bw*np.isin(bi,L_)).sum(1)>.3
            if m_.any(): v_=np.empty(len(o_c.data.vertices)*3,'f4'); o_c.data.vertices.foreach_get('co',v_); v_=v_.reshape(-1,3); v_[m_]=(0,60,0); o_c.data.vertices.foreach_set('co',v_.ravel()); o_c.data.update()
    def hold_(b_):
        q0,q1=[np.array(z) for z in b_.handle]; v=Vector(tuple(q1-q0)); SL.rotation_mode='QUATERNION'; SL.rotation_quaternion=v.to_track_quat('Z','X'); SL.location=tuple(q0)
    if sw:
        tq=f-HITS[-1]
        if s=='last' and tq>0: u=.13*sin(pi*cl(tq/13.))*(tq<13)+.035*sin(pi*cl((tq-13)/9.))
        b_=M2.ham(M2.b,u); M2.b.fw=dict(browDown=.6*(1-u)+.2,eyeSquint=.4,mouthPress=.5*(1-u))
        if s=='last' and tq>4:      # the blow goes through him; then his head comes up after the timber
            lk=ss(5,20,tq); gv=sin(pi*cl(tq/16.)); b_.set(spine01=b_.R[bi_('spine01')]@eul_(5*gv-7*lk,0,0),neck01=b_.R[bi_('neck01')]@eul_(-9*lk,0,-5*lk),neck02=b_.R[bi_('neck02')]@eul_(-9*lk,0,-5*lk),head=b_.R[bi_('head')]@eul_(-17*lk,0,-10*lk)); W_={k:b_.j('wrist.'+k).copy() for k in 'LR'}; G_={k:b_.G[__import__('figure').BI['wrist.'+k]].copy() for k in 'LR'}; E_={k:b_.j('lowerarm01.'+k)-b_.j('upperarm01.'+k) for k in 'LR'}; b_.fk()
            for k in 'LR': b_.arm(k,W_[k],pole=tuple(E_[k]),hand=G_[k])
            b_.fk(); b_.fw=dict(browDown=.2,browInnerUp=.5*lk,eyeWide=.5*lk,jawOpen=.12*lk)
        M2.pose(); hold_(b_)
    if s=='wide':
        from cast import stand
        from figure import BI
        b=M2.b; br=sin(2*pi*f/80.); stand(b,-.62,-DY-1.15,-.006,176,w=.15,step=.10,look=(8*sm(100,125,f),-24+4*br),lean=2); b.fk(); hb=b.j('upperarm01.R')*[1,1,0]+np.array([.10,.22,0]); hb[2]=.115; b.arm('R',hb+np.array([.02,-.03,LH_-.02]),pole=(.8,-.5,-.4),hand=((0,.25,-1.),(-.1,1.,.15))); b.curl('R',(60,62,66,70),thumb=(24,-10,24)); b.fk(); b.fw=dict(browInnerUp=.4,mouthPress=.4); M2.pose(); SL.rotation_mode='XYZ'; SL.rotation_euler=(pi,0,.3); SL.location=(hb[0],hb[1],hb[2]+LH_-.04)
        b=M1.b; q=[ss(96,110,f),ss(110,126,f)]; e=(q[0]+q[1])/2; y=-DY-1.05; stand(b,.52,y-.46*e,-.006,186,w=.15,step=.06,look=(-10,-30+8*e),lean=1-7*sin(pi*e)); ft={k:(b.j('foot.'+k).copy(),b.G[BI['foot.'+k]].copy()) for k in 'LR'}
        for k,qq in zip('LR',q): t_=ft[k][0]*[1,0,1]+[0,ft[k][0][1]+.46*e-.46*qq,.07*sin(pi*qq)]; b.leg(k,t_,pole=(0,1,.05),foot=ft[k][1])
        rz=ss(92,112,f)
        for k,sg in(('L',-1),('R',1)): h0=b.j('wrist.'+k).copy(); b.arm(k,h0+np.array([.10*sg,.16,.20 if k=='R' else .14])*rz,pole=(sg*.8,-.4,-.7),hand=((sg*.2,.8,-.5),(sg*.2,.3,1.)) if rz>.5 else None); b.curl(k,(14,18,22,28),spread=6)
        b.fk(); b.fw=dict(eyeWide=.5,browInnerUp=.6,jawOpen=.15); M1.pose()
    if s=='grab':
        from cast import stand
        g=ss(236,247,f)*(1-ss(306,313,f)); sl=ss(305,312,f)*(1-ss(324,345,f)); yk=ss(302,309,f)*(1-ss(312,326,f)); u=.30+.56*ss(207,244,f)+.02*sin(f*1.9)*g+.10*ss(318,334,f); up=ss(258,274,f)*(1-ss(286,300,f)); hm=ss(292,304,f)
        b=M2.ham(M2.b,u); b.set(spine03=b.R[bi_('spine03')]@eul_(4*yk,0,-13*yk),spine01=b.R[bi_('spine01')]@eul_(0,0,-9*yk),head=b.R[bi_('head')]@eul_(-26*up,0,-34*up+16*yk)); b.fw=dict(browDown=.5*(1-up),browInnerUp=.5*up,mouthPress=.5,eyeWide=.3*up); b.fk(); W=b.j('wrist.R').copy(); E_=b.j('lowerarm01.R').copy(); M2.pose(); hold_(b)
        m=M1.b; X=M2.HP-M2.F*.42+M2.S*.40; face=degrees(atan2(M2.F[0],-M2.F[1])); stand(m,X[0],X[1],-.006,face-22,w=.16,step=.18,crouch=.02,lean=5,look=(-16,2)); m.fk(); h0=m.j('wrist.R').copy(); SH=b.j('upperarm01.'+NEAR).copy(); d_=SH-m.j('upperarm01.R'); d_[2]=0; d_/=np.linalg.norm(d_); G_=SH-d_*.055+np.array([0,0,.088]); off=G_-d_*.16+np.array([0,0,.10])
        m.arm('R',(h0*(1-g)+G_*g+np.array([0,0,.10])*sin(pi*g))*(1-sl)+off*sl,pole=(-.3,-.3,-1.),hand=(np.array([0,0,-1.])+d_*.25*sl,d_+np.array([0,0,-.22+.5*sl])) if g>.25 or sl>.2 else None); c=ss(.8,1.,g); m.curl('R',(14+14*c,16+16*c,18+18*c,22+20*c),spread=6,thumb=(8+8*c,-18,8)); m.fk(); nd=sm(300,309,f)*(1-sm(313,324,f)); lu=ss(252,266,f)*(1-ss(296,306,f)); m.set(head=m.R[bi_('head')]@eul_(9*nd-22*lu,0,-16*lu)); m.fk(); m.fw=dict(browDown=.5,browInnerUp=.3,eyeWide=.35*(1-hm),mouthPress=.3); M1.pose()
    if s=='palm':
        tr=shake(f); b_=M2.palm(M2.b,tr); b_.loc=b_.loc+np.array([tr*.6,0,tr*.5]); q=sm(624,642,f); b_.set(spine03=b_.R[bi_('spine03')]@eul_(-2.5*sin(pi*cl((f-622)/40.)),0,0),head=b_.R[bi_('head')]@eul_(-9*sm(642,662,f),0,-6*sm(642,662,f))); b_.fw=dict(browInnerUp=.5*(1-q),mouthPress=.5*(1-q),eyeBlink=max(max(0,1-0*f+1.),sm(604,607,f)*(1-sm(628,636,f))),browDown=.2*(1-q),mouthSmile=.25*sm(640,660,f)); M2.pose()
    if al:
        from cast import stand
        from figure import BI,eul
        SL.rotation_mode='XYZ'; SL.rotation_euler=(pi/2,0,radians(38)); SL.location=(-1.42,-DY-1.95,.058)      # laid down where he stopped
        up_=sm(706,766,f)
        for A_,x_,y_,fa,st_,lk,ph in((M2,-.28,-DY-1.10,176,.06,(-6,-4-18*up_),1.9),(M1,-.90,-DY-1.22,186,.05,(4,-6-20*up_),0.)):
            b=A_.b; stand(b,x_,y_,-.006,fa,w=.13,step=st_,look=lk); br=sin(2*pi*f/88.+ph); sg_=sm(676,700,f)*(1-sm(700,744,f)); ft={k:(b.j('foot.'+k).copy(),b.G[BI['foot.'+k]].copy()) for k in 'LR'}      # a breath goes out of both of them
            b.loc=b.loc+np.array([.010*sin(2*pi*f/190.+ph),0,.003*br]); b.set(spine03=b.R[BI['spine03']]@eul(-1.3*br-3*sg_,0,0),spine02=b.R[BI['spine02']]@eul(-.8*br-2*sg_,0,.8*sin(2*pi*f/230.+ph))); b.fk()
            for k in 'LR': b.leg(k,ft[k][0],pole=(0,1,.05),foot=ft[k][1])
            b.fk()
            if A_ is M1:
                q=sm(722,752,f); S_h=M2.b.j('upperarm01.L').copy(); d_=S_h-b.j('upperarm01.R'); d_[2]=0; d_/=np.linalg.norm(d_); w0=b.j('wrist.R').copy(); T=S_h-d_*.050+np.array([0,-.02,.084]); b.arm('R',w0*(1-q)+T*q+np.array([0,-.10,.02])*sin(pi*q),pole=(-.1,-.7,-.9),hand=(np.array([-.3*(1-q),0,-1.*q-.1]),d_*q+np.array([0,.05,-1.+.85*q]))); b.curl('R',(20,24,28,32),spread=5,thumb=(8,-14,8)); b.fk()
            A_.pose()
def bi_(n):
    from figure import BI
    return BI[n]
def eul_(*a):
    from figure import eul
    return eul(*a)
NEAR='R'
def hxx(): return RI-.15
def score(M):
    """The ensemble is what is on the site: slit drums and woodblock for timber, a guiro slowed down until it groans for the load, a cabasa for grit, a hand on a skin for hands and feet. One breath instrument, and it waits until the arch is alone. No pad, no drone, no boom."""
    import real as R
    q=np.random.default_rng(8); P=lambda x,f,g,pan=0,w=.3:M.put(x,f,g,pan,w); G=lambda f,semi,g,pat='Slow|guiro_long',n=0,d=None,hi=1500,pan=0:P(R.hit('Guiro',pat,semi,n,d,None,hi),f,g,pan,.35)
    # the post: fibres first, then the crack, then it goes on complaining
    def split(f0,k=1.):
        P(R.hit('Woodblock','_ff',-15),f0+SPLIT,.95*k,.1,.3); P(R.hit('Slit Drum','Lo.*v3',-9),f0+SPLIT,1.1*k,0,.35); P(R.hit('Woodblock','_f_rr1',-9),f0+SPLIT+1.3,.6*k,-.2,.3); G(f0+SPLIT-5,-17,.9*k,d=1.5); G(f0+22,-22,.55*k,n=1,d=2.)
        for i,(f,g) in enumerate(((2,.35),(4.2,.5),(12,.5),(17,.42),(26,.3),(39,.24),(54,.16))): P(R.hit('Woodblock','click3|_mp',-6-3*(i%3)),f0+f,g*k,(-.35,.3,.05)[i%3],.3)
    split(0)
    G(834,-21,.34,d=2.2); G(868,-19,.42,n=1,d=1.5); [P(R.hit('Woodblock','_pp|click3_vl1',-7-2*i),f,.12+.05*i,(-.2,.25)[i%2],.3) for i,f in enumerate((846,861,874,884,892))]
    # the count: two low logs carry the load between them, closer and closer, until a hand stops it
    f=78.; gap=21.; i=0
    while f<243:
        hi_=i%3==2; P(R.hit('Slit Drum',('Hi' if hi_ else 'Lo')+'.*v'+('1' if i<5 else '2'),-7 if hi_ else -5),f,(.50 if hi_ else .72)*(.75+.5*(f-78)/165),.28 if hi_ else -.25,.35); f+=gap*(1. if not hi_ else .62); gap*=.955; i+=1
    for f,g in((110,.55),(126,.6),(214,.5)): P(R.hit('Frame Drum','HitMuted_v2',-7,int(f)%2),f,g,.25,.3)      # feet on packed earth
    G(150,-24,.45,d=2.2,hi=900)
    for f,sm_ in((154,0),(170,-2)): P(R.note('Balafon',55+sm_,'vl2'),f,.34,.1,.45)
    # "wait": everything stops but the grit
    P(R.hit('Frame Drum','HitMuted_v3',-4),247,.95,-.15,.25); P(R.hit('Slit Drum','Lo.*v2',-5,d=.12),246.5,.5,0,.1)
    f=249.
    while f<291: z=(291-f)/42.; P(R.hit('Cabasa','Rub_v1',7-9*q.random(),q.integers(2),.10+.16*q.random(),1400,9000,.06),f,(.85 if f>266 else .40)*(.35+.65*z)*(.6+.6*q.random()),.35*(1 if q.random()>.5 else -1),.2); f+=2.1+2.6*q.random()+5.*(1-z)**2
    for f,g in((292.5,.30),(296.2,.22)): P(R.hit('Cabasa','Hit',5,0,.08,1800),f,g,.3,.2)      # the last two grains
    P(R.hit('Frame Drum','HitMuted_v2',0,1,.14),308,.28,-.15,.15)
    # three blows, and the wood rings higher each time it is driven
    for i,h in enumerate(HITS):
        P(R.hit('Woodblock','_ff',-19+2.5*i,0,.16,None,1500),h,1.7,-.3,.22); P(R.hit('Cajon','hit1_fff',-9+2*i,i%2,.5,None,2600),h,1.15,-.3,.35); P(R.hit('Slit Drum','Hi.*v3',-8+2.5*i),h,1.15,-.3,.35); P(R.hit('Bass Drum 2','hit_f.wav',0,0,.55),h+.3,.75,0,.25); G(h+4,-16+2*i,.34,'Med|Slow',i,.9,pan=-.25)
        if i<2: P(R.hit('Frame Drum','HitMuted_v2',-5,i),h-16,.30,-.35,.2)
    G(426,-25,.62,d=1.9,hi=800)
    for i,f in enumerate((430,437,443,452,459,466,471)): P(R.hit('Woodblock','_pp|_mp',-2-i%4),f,.14+.02*i,q.uniform(-.5,.5),.3)
    P(R.hit('Woodblock','click2|_f_rr2',-4),491,.55,-.35,.3); P(R.hit('Woodblock','_mp',-7),498,.3,-.5,.35)
    # the prop goes over, and the timber follows it down
    P(R.hit('Slit Drum','Lo.*v3',-12),519,1.05,-.25,.4); P(R.hit('Woodblock','_f_rr2',-17),519,.7,-.25,.3); P(R.hit('Slit Drum','Hi.*v1',-10),526,.35,-.3,.3)
    G(528,-13,.5,'Fast|short',0,.5); P(R.hit('Bass Drum 2','hit_ff',-3,0,1.6),542,1.05,0,.45); P(R.hit('Slit Drum','Lo.*v3',-15),542,.85,.1,.4)
    # fingertips on the stone: it is still trembling, then it is not
    for k in range(26): f=603+1.25*k*(1+.035*k); g=.55*exp(-k/8.); g>.012 and P(R.hit('Frame Drum','HitMuted_v2',-14,k%2,.35,None,420),f,g,.15*sin(k),.3)
    # alone. One player, one breath at a time
    for f,nt,g,d in((662,'D3',.62,2.1),(716,'A3',.66,1.5),(754,'G3',.55,1.0),(781,'D4',.60,2.2)): P(R.note('Baroque Bass Recorder',nt,'SusVib',d=d,att=.05,rel=.55),f,g*.42,-.08,1.)
    for f,nt,g in((664,'D3',.36),(718,'D3',.28),(754,'B2',.24),(783,'D3',.34)): P(R.note('Balafon',nt,'vl1'),f,g*.9,.2,.6)
    P(R.hit('Frame Drum','Hand',-3),752,.30,-.12,.25)      # the same hand, resting
    air=M.nz(250,2600); M.extra=air*(.005+.030*np.interp(M.F_,[0,540,604,664,800,836,900],[.2,.2,.7,1.,1.,.25,.2]))[:,None]*(1+.5*np.sin(2*pi*M.t/7.5))[:,None]
NT=lambda s:38.9*2**(s/12)
ROOM=(2.8,.62)
