"""THE TAKE. Her top string goes in the middle of the tune. Under the chairs his foot has been keeping the same time all along, and his viola has the next note before anyone could call it a gap.
Metres. 100 beats a minute: 18 frames a beat, 50 beats, so the tune closes on itself. One list of notes drives the sound, both bows (length, direction, which string) and every finger.
The mark is the bracket of the music stand they share: its stem sits in the post and its arch is what the desk leans on."""
import numpy as np,os
from math import *
from clock import *
BT=18; SNAP=25
SHOTS=[('snap',0,54),('feet',54,122),('two',122,232),('take',232,396),('count',396,530),('back',530,712),('both',712,900)]
CAPS=[(['The string','*went.*'],28,53,{'y':1555}),(['The *time*','didn\'t.'],62,119,{'y':1555}),(['He already had','the next *note.*'],130,228,{'y':1555}),(['Learn each other\'s','*parts.*'],622,708,{'y':1555})]
SHUT={'snap':.5,'feet':.5}; BLEND=0
# beat, length, midi, player. E minor, original. Hers until the string goes; his; then both, hers on the strings she still has.
M_=[(-1,1,79,'A'),(0,1,81,'A'),(1,(SNAP-18)/18.,83,'A'),
 (2,1.5,71,'B'),(3.5,.5,69,'B'),(4,1,67,'B'),(5,1,66,'B'),(6,2,64,'B'),(8,1,67,'B'),(9,1,71,'B'),(10,1.5,74,'B'),(11.5,.5,72,'B'),(12,2,71,'B'),(14,1,69,'B'),(15,1,67,'B'),(16,1.5,66,'B'),(17.5,.5,67,'B'),(18,2,69,'B'),(20,2,71,'B'),(22,1.5,72,'B'),(23.5,.5,71,'B'),(24,1,69,'B'),(25,1,67,'B'),(26,2,66,'B'),(28,2,64,'B'),(30,1,62,'B'),(31,1,64,'B'),(32,1,66,'B'),(33,1,67,'B'),
 (34,1.5,71,'B'),(35.5,.5,69,'B'),(36,1,67,'B'),(37,1,66,'B'),(38,2,64,'B'),(40,1,67,'B'),(41,1,69,'B'),(42,1.5,71,'B'),(43.5,.5,72,'B'),(44,2,71,'B'),(46,1.5,66,'B'),(47.5,.5,67,'B'),(48,2,64,'B'),
 (34,2,74,'A'),(36,1,71,'A'),(37,1,69,'A'),(38,2,67,'A'),(40,1,71,'A'),(41,1,72,'A'),(42,1.5,74,'A'),(43.5,.5,76,'A'),(44,2,74,'A'),(46,1.5,69,'A'),(47.5,.5,71,'A'),(48,1,76,'A')]
OPEN={'A':(55,62,69,76),'B':(48,55,62,69)}   # G D A E ; C G D A
NOTES={p:sorted([m for m in M_ if m[3]==p]) for p in 'AB'}
def place(p,m,brk=False):
    """string (0 low .. 3 high) and semitones above it, in the first positions"""
    O=OPEN[p]; k=max([i for i in range(4 if not brk else 3) if O[i]<=m] or [0]); return k,m-O[k]
def note(p,f):
    """what this player is doing at frame f: (index, start, length in frames, midi, string, stop)"""
    b=f/BT; L=NOTES[p]; c=[(i,n) for i,n in enumerate(L) if n[0]<=b+1e-9]
    if not c: return None
    i,n=c[-1]; k,s=place(p,n[2],p=='A' and n[0]>=2); return i,n[0]*BT,n[1]*BT,n[2],k,s
def bowu(p,f):
    """how far along the hair the string is, 0 at the frog 1 at the tip. Every note turns the bow; it never stops for the break."""
    L=NOTES[p]; b=f/BT
    if p=='A' and SNAP/BT<=b<2.4: b=min(b,2.4); u0=.12+.0; return cl(.30+.33*(f-0)/ (2.4*BT))    # the arm finishes the stroke it was in
    q=[(n[0],n[1],i) for i,n in enumerate(L)]; cur=[x for x in q if x[0]<=b]
    if not cur: return .3
    s,d,i=cur[-1]; n=i; len_=min(.62,.20+.20*d); dn=(n%2==0); lo,hi=.5-len_/2,.5+len_/2; a,b_=(lo,hi) if dn else (hi,lo)
    if p=='A' and s<2: a,b_={-1:(.62,.18),0:(.18,.33),1:(.33,.40)}[int(s)]; return a+(b_-a)*cl((b-s)/d)
    if i+1<len(q): d=q[i+1][0]-s; m=i+1; l2=min(.62,.20+.20*q[m][1]); nx=(.5-l2/2) if m%2==0 else (.5+l2/2)
    else: nx=b_
    v=cl((b-s)/d); e=.5-.5*cos(pi*(.06+.88*v)); e=(e-(.5-.5*cos(pi*.06)))/(cos(pi*.06)); return a+(nx-a)*cl(e)
def playing(p,f):
    if p=='B': return sm(26,34,f) if f<60 else 1.
    return 1.-sm(128,168,f) if f<586 else sm(586,610,f)
def beat(f,j=0): 
    """his foot: up between beats, down on them"""
    x=(f/BT)%1.; return sm(.42,.86,x)*(1-sm(.90,1.,x)) if x>.42 else 0.
def beatA(f): return beat(f)*sm(440,470,f) if f>440 else 0.
# ---- the instrument, in its own frame: x from the bridge to the scroll, y across toward the low string, z off the belly
NUT,BB=.325,(-.163,.194)
def strz(x,k): return .0345+(.0125-.0345)*x/NUT+(.0032 if k in(1,2) else 0.)*(1-.5*x/NUT)
def stry(x,k): return (1.5-k)*(.0113*(1-x/NUT)+.0056*x/NUT)
def stopx(s): return NUT*2**(-s/12.)   # where the finger goes, measured from the bridge
class Fiddle:
    def __init__(s,org,dx,up,sc): s.o=np.array(org,float); s.sc=sc; x=np.array(dx,float); x/=np.linalg.norm(x); z=np.array(up,float); z=z-x*(z@x); z/=np.linalg.norm(z); s.R=np.c_[x,np.cross(z,x),z]
    def p(s,x,y,z): return s.o+s.R@(np.array([x,y,z])*s.sc)
    def v(s,x,y,z): return s.R@np.array([x,y,z],float)
CP={}
def start(): return None
def camera(f):
    fids()
    s,a,b=shot(SHOTS,f); t=(f-a)/(b-a); w=wob(f)*.003
    if s=='snap': F=FA; k=kicks(f,[(SNAP,.0035)],4.); return C(F.p(.235-.02*t,-.205,.150)+w*.4+k,F.p(.098+.020*t,-.004,.036)+k*.6,41,.10,None if 0 else float(np.linalg.norm(F.p(.235,-.205,.150)-F.p(.05,0,.03))),4.5)
    if s=='feet': return C((-1.52+.06*t+w[0],-1.02+.05*t,.30+w[2]),(-.56,-.10,.17),38,0,1.36,4.)
    if s=='take': e=sm(0,1,t); return C(FB.p(.44-.10*e,-.42,.22-.03*e)+w*.6,FB.p(.030,.0,.055),35-2*e,.05,float(np.linalg.norm(FB.p(.44-.10*e,-.42,.22)-FB.p(.07,0,.03))),4.)
    if s=='hand': return C(FB.p(.395-.03*t,-.150+.03*t,.300)+w*.4,FB.p(.232-.012*t,.0,.022),40,.05,float(np.linalg.norm(FB.p(.385,-.140,.300)-FB.p(.235,0,.02))),4.)
    if s=='two': return C((.16-.22*t+w[0],-2.12+.16*t,1.36+w[2]),(.02,.05,1.08),36,0,2.25,4.)
    if s=='count': return C((.36-.10*t+w[0],-2.05,.62+w[2]),(.14,.05,.74),34,0,2.2,4.)
    if s=='back': e=sm(0,1,t); return C((.98-.20*e+w[0],-1.10-.10*e,1.36+w[2]),(.40-.12*e,.06,1.13),38,0,1.25,4.)
    return C((-.03+w[0],-2.52-.30*sm(0,1,t),1.02+.05*t+w[2]),(.0,.05,.80),35,0,2.65,4.)
def look(f,x): return dict(ex={'feet':1.25,'two':1.05,'both':1.10,'count':1.10,'back':1.02}.get(x.s,.92),bloom=.36,thr=1.1,tint=(1.,.90,.72),ca=.0006,streak=.04,grade=(1.02,1.,.96),sharp=.22)
def fids():
    global FA,FB
    if FA is None: q=np.load('take_fid.npy'); FA,FB=(Fiddle(a[:3],a[3:6],a[6:9],a[9]) for a in q)   # the drawing step has no Blender: it reads where the instruments ended up
def air(f,x):
    s=x.s; x.fog(.014,.10,0,12,.7,.8,(.03,.01),(.010,.018,.020),(.16,.12,.07),(.3,.8,.4),5)
    if s in('two','feet','both','back','count'): x.shaft((.25,-.55,2.35),(-.03,.32,-1.),2.6,.10,.75,(.070,.054,.032),.3)
    r=np.random.default_rng(6); n=380; p=r.uniform([-1.3,-1.6,.05],[1.3,1.0,2.0],(n,3)); v=r.normal(0,.0005,(n,3)); q=p+v*f; x.dust(q,q-v,np.tile([1.,.88,.66],(n,1))*r.uniform(.02,.14,(n,1)),np.full(n,.0007),x.c['foc'],.006,.02,.12)
    t=f-SNAP
    if 0<t<34 and s=='snap':   # rosin off a string that is no longer there
        m=420; u=r.uniform(-.01,.30,m); P0=np.array([FA.p(q,stry(q,3),strz(q,3)) for q in u]); V=r.normal(size=(m,3))*.0016+FA.R[:,2]*.0012; k=6*(1-np.exp(-t/6.)); P=P0+V*k; P[:,2]-=.00006*t*t; x.dust(P,P-V*.3,np.tile([1.,.93,.78],(m,1))*.55*exp(-t/14.),r.uniform(.00012,.00045,m),x.c['foc'],.0012,.0004,.01)
A0=dict(x=.49,y=.30); B0=dict(x=-.49,y=.30); HZ=.485
FA=FB=None
def seatpose(b,x,face,lean=6,foot=0.,out=.0):
    from figure import eul,rot
    import dress as D
    from figure import BI
    R=rot((0,0,1),radians(face)); b.reset((0,0,0),R); b.fk(); hip=(b.j('upperleg01.L')+b.j('upperleg01.R'))/2; b.loc=np.array([x,.30,HZ+.09])-hip; b.set(spine05=(lean*.4,0,0),spine03=(lean*.3,0,0),spine02=(lean*.3,0,0)); b.fk(); fw=R@np.array([0,-1.,0]); sd=R@np.array([1.,0,0]); an=b.h[BI['foot.L']][2]+D.SOLE*b.H/1.7; o=np.array([x,.30,0.])
    for k,s in(('L',1),('R',-1)): 
        up=foot if k=='R' else 0.; b.leg(k,o+fw*(.44-(.10 if k=='L' else 0))+sd*s*.13+[0,0,an+.030*up]-fw*.014*up,pole=fw+sd*s*.15+np.array([0,0,.5]),foot=R@eul(0,0,s*8)@eul(-29*up,0,0))
    b.fk(); return b
def fid(b,k_,sc):
    """where the instrument sits: chin end on the left collar bone, scroll out over the left foot, belly tipped toward the bow"""
    c=b.j('clavicle.L')*.45+b.j('upperarm01.L')*.55; R=b.Rw; fw=R@np.array([0,-1.,0]); lf=R@np.array([1.,0,0]); dx=lf*.80+fw*.62+np.array([0,0,-.06]); up=np.array([0,0,1.])+fw*.34-lf*.12; end=c+fw*.055-lf*.035+np.array([0,0,.080]); F=Fiddle((0,0,0),dx,up,sc); return Fiddle(end+F.v(1,0,0)*.150*sc,dx,up,sc)
ANG=(-27,-9,9,28)   # tilt of the bow for each string, low to high
def bowline(F,p,f,lift=0.):
    """frog, direction to the tip. The hair touches the string it is playing at the bow's contact point"""
    n=note(p,f); k=n[4] if n else 2
    L=NOTES[p]; i=n[0] if n else 0; t0=n[1] if n else 0; kp=place(p,L[i-1][2],p=='A' and L[i-1][0]>=2)[0] if i>0 else k; e=sm(0,3.5,f-t0); th=radians(lerp([ANG[kp]],[ANG[k]],e)[0]); y,z=lerp([stry(.030,kp)],[stry(.030,k)],e)[0],lerp([strz(.030,kp)],[strz(.030,k)],e)[0]
    d=F.v(.0,cos(th),sin(th)); c=F.p(.030,y,z)+F.v(0,-sin(th),cos(th))*(.0012+lift); u=bowu(p,f); return c-d*(.075+.575*u),d,c
BOWL=.735
def build(K):
    global FA,FB,A1,A2,BOW,ESTR,STR,PG,QA,QB
    import bpy
    from cast import Actor,stand,clothmat
    import dress as D
    from figure import eul,nrm,rot,BI
    r=np.random.default_rng(17)
    varn=K.mat('varn',lambda t:(lambda p:(lambda n,g:dict(col=t.mix(n,(.24,.065,.018),(.46,.17,.045)),ro=.20,coat=.8,cr=.07,nor=t.bump(g,.10,.0004)))(t.noise(t.a('Mapping',{'Vector':p,'Scale':(2.,34.,34.)}).outputs[0],2.,6,.6,1.2),t.noise(p,160.,3)))(t.pos())); varb=K.mat('varb',lambda t:(lambda p:(lambda n:dict(col=t.mix(n,(.12,.040,.014),(.27,.10,.034)),ro=.24,coat=.7,cr=.09))(t.noise(t.a('Mapping',{'Vector':p,'Scale':(2.,34.,34.)}).outputs[0],2.,6,.6,1.2)))(t.pos()))
    ebo=K.mat('ebo',lambda t:dict(col=(.012,.011,.011),ro=t.add(.24,t.mul(t.noise(t.pos(),90.,4),.18)),coat=.2,cr=.2)); mapl=K.mat('mapl',lambda t:dict(col=t.mix(t.noise(t.pos(),60.,5),(.50,.33,.17),(.66,.47,.27)),ro=.5)); strm=K.mat('strm',lambda t:dict(col=(.72,.70,.66),met=1.,ro=.24)); hairm=K.mat('hairm',lambda t:dict(col=t.mix(t.noise(t.a('Mapping',{'Vector':t.pos(),'Scale':(900.,1.,900.)}).outputs[0],1.,2),(.62,.56,.44),(.86,.82,.72)),ro=.5,sh=.4)); pern=K.mat('pern',lambda t:dict(col=t.mix(t.noise(t.pos(),30.,5),(.16,.050,.020),(.28,.095,.036)),ro=.28,coat=.5,cr=.1)); silv=K.mat('silv',lambda t:dict(col=(.66,.65,.63),met=1.,ro=.25)); hole=K.mat('hole',col=(.004,.003,.003),ro=1.); purf=K.mat('purf',col=(.018,.012,.010),ro=.4)
    X=np.array([BB[0],-.156,-.140,-.110,-.080,-.050,-.028,-.012,.010,.034,.058,.074,.092,.115,.142,.166,.182,.190,BB[1]]); W=np.array([.010,.050,.081,.100,.1045,.098,.083,.071,.0575,.0545,.060,.071,.079,.0838,.0815,.066,.044,.026,.012])
    from scipy.interpolate import PchipInterpolator
    wd=PchipInterpolator(X,W); xs=np.r_[np.linspace(BB[0],-.13,14),np.linspace(-.12,.165,40),np.linspace(.170,BB[1],12)]
    def fiddle(nm,F,vm):
        E=bpy.data.objects.new('fid'+nm,None); K.COL.objects.link(E); from mathutils import Matrix; E.matrix_world=Matrix.LocRotScale(tuple(F.o),Matrix(F.R.tolist()).to_quaternion(),(F.sc,)*3); P=lambda o:(setattr(o,'parent',E),o)[1]
        m=33; q=np.linspace(-1,1,m); arch=lambda x,v,h:h*(1-np.abs(v)**2.6)*(1-np.clip(abs(x-.015)/.185,0,1)**3)-.0018*np.exp(-((np.abs(v)-.93)/.035)**2)
        for sg,h,z0,mt in((1,.0145,0.,vm),(-1,.0125,-.034,vm)):
            V=[(x,v*(float(wd(x))+.0022),z0+sg*arch(x,v,h)) for x in xs for v in q]; n=len(xs); o=K.mesh('plate',V,[(i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1) if sg>0 else (i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n-1) for j in range(m-1)],mt,180); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.0038; so.offset=-1; P(o)
        L=[(x,float(wd(x))) for x in xs]; ring=L+[(x,-w) for x,w in L[::-1]]; V=[(x,y,z) for z in(-.001,-.0335) for x,y in ring]; k=len(ring); P(K.mesh('ribs',V,[(i,k+i,k+(i+1)%k,(i+1)%k) for i in range(k)],vm,40))
        for sg in(-1,1):
            P(K.tube('purf',[(x,sg*(float(wd(x))-.0042),arch(x,(float(wd(x))-.0042)/(float(wd(x))+.0022),.0145)+.0002) for x in xs[4:-4]],.00055,purf))
            fh=[(.030-.074*u+.0,sg*(.0225+.021*u+.0060*sin(2*pi*(u-.02))),0) for u in np.linspace(0,1,26)]; P(K.tube('fh',[(x,y,arch(x,y/float(wd(x)),.0145)-.0010) for x,y,_ in fh],.0021,hole,rad=[.55+1.0*sin(pi*u)**.8 for u in np.linspace(0,1,26)]))
            for e_ in(0,-1): x,y,_=fh[e_]; P(K.lathe('fe',[(0,.0004),(.0036,.0004),(.0036,-.003)],hole,20,0)).location=(x+(-.001 if e_ else .001),y-sg*(.0028 if e_==0 else -.0028),arch(x,y/float(wd(x)),.0145))
        # neck, board, scroll, tail
        nk=[(.180,.0165,-.028),(.200,.0165,-.018),(.235,.0155,-.0135),(.29,.0140,-.0125),(.318,.0130,-.0125),(.328,.0125,-.012)]; V=[];rr=14
        for x,w,z in nk: V+=[(x,w*cos(a),.0015+(z)*sin(a) if sin(a)>0 else .0015) for a in np.linspace(0,pi,rr)]
        P(K.mesh('neck',V,[(i*rr+j,i*rr+j+1,(i+1)*rr+j+1,(i+1)*rr+j) for i in range(len(nk)-1) for j in range(rr-1)]+[(i*rr,(i+1)*rr,(i+1)*rr+rr-1,i*rr+rr-1) for i in range(len(nk)-1)],varb,60))
        V=[];rr=12
        for x in(.058,.20,.326): w=.0205+(.0122-.0205)*(x-.058)/.268; zt=lambda y:strz(x,0)-.0052*(1-x/NUT*.75)-.0036*(y/w)**2+.0018; V+=[(x,y,zt(y)) for y in np.linspace(-w,w,rr)]+[(x,w,zt(w)-.0045),(x,-w,zt(-w)-.0045)]
        k=rr+2; P(K.mesh('board',V,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(2) for j in range(k)]+[tuple(range(k))[::-1],tuple(2*k+j for j in range(k))],ebo,40)); P(K.box('nut',(.005,.026,.006),mapl,.001,2)).location=(NUT+.001,0,.0095)
        P(K.box('peg',(.075,.021,.020),varb,.004,3)).location=(.366,0,-.004); S_=[(.402+.0*u,0,0) for u in(0,)]; th=np.linspace(-.6,2*pi*1.55,60); P(K.tube('scroll',[(.418+(.0165-.0021*a)*cos(a+2.4),0,-.006+(.0165-.0021*a)*sin(a+2.4)) for a in th],.0085,varb,rad=[1.15-.05*a for a in th]))
        for j in range(4): sg=1 if j%2 else -1; x=.342+.014*j; g=K.lathe('pg',[(0,-.020),(.0036,-.020),(.0030,.022),(.0040,.024),(.0088,.030),(.0095,.036),(.0070,.043),(0,.044)],ebo,20,.001); g.rotation_euler=(-sg*pi/2,0,0); g.location=(x,0,-.004); P(g)
        V=[(-.150,-.012,.016),(-.150,.012,.016),(-.052,.0215,.026),(-.052,-.0215,.026)]; o=K.mesh('tail',V+[(x,y,z-.006) for x,y,z in V],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],ebo,30); o.modifiers.new('b','BEVEL').width=.002; P(o); [P(K.lathe('tune',[(0,0),(.0022,0),(.0022,.009),(0,.009)],silv,12,0)).__setattr__('location',(-.058,(1.5-j)*.0092,.0275)) for j in range(4)]
        ch=K.lathe('chin',[(0,.004),(.020,.005),(.034,.010),(.037,.013),(.036,.007),(.020,-.001),(0,-.001)],ebo,48,.002); ch.scale=(1.,1.25,1.); ch.location=(-.128,.046,.018); P(ch)
        B=[(y,z) for y,z in ((-.0205,.0100),(-.0215,.0145),(-.0165,.0205),(-.0205,.0290),(-.0190,.0325))]+[(y,strz(0,1)-.0005-(y/.0185)**2*.0036) for y in np.linspace(-.017,.017,9)]+[(.0190,.0325),(.0205,.0290),(.0165,.0205),(.0215,.0145),(.0205,.0100),(.0105,.0135),(.0050,.0190),(0,.0205),(-.0050,.0190),(-.0105,.0135)]; c=bpy.data.curves.new('bridge','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=.0013; c.bevel_depth=.0004; q=c.splines.new('POLY'); q.points.add(len(B)-1); [setattr(q.points[i],'co',(y,z,0,1)) for i,(y,z) in enumerate(B)]; q.use_cyclic_u=True; c.materials.append(mapl); o=bpy.data.objects.new('bridge',c); K.COL.objects.link(o); o.rotation_euler=(pi/2,0,pi/2); P(o)
        S=[]
        for k in range(4):
            pts=[(-.056,(1.5-k)*.0092,.0285)]+[(x,stry(x,k),strz(x,k)) for x in np.linspace(0,NUT,46)]+[(.345+.012*k,(1.5-k)*.003,-.002)]; o=K.tube('str%d'%k,pts,(.00055,.00050,.00045,.00042)[k],strm); P(o); S.append(o)
        return E,S
    def bow():
        E=bpy.data.objects.new('bow',None); K.COL.objects.link(E); E.rotation_mode='QUATERNION'; P=lambda o:(setattr(o,'parent',E),o)[1]; n=40; u=np.linspace(-.022,BOWL,n)   # frame: x to the tip, z up off the hair; hair at z=0
        P(K.tube('stick',[(x,0,.0195-.0125*sin(pi*cl(x/BOWL))**1.2+(.0015 if x>.70 else 0)) for x in u],.0041,pern,rad=[1.-.32*cl(x/BOWL) for x in u])); P(K.box('frog',(.046,.0105,.0165),ebo,.0025,3)).location=(.022,0,.0088); P(K.lathe('scrw',[(0,0),(.0044,0),(.0046,.012),(0,.013)],silv,16,.0008)).__setattr__('rotation_euler',(0,-pi/2,0)); [setattr(o,'location',(-.020,0,.0195)) for o in E.children if o.name.startswith('scrw')]; P(K.tube('wrap',[(.052,0,.0168),(.100,0,.0148)],.0050,silv)); P(K.box('tip',(.026,.0095,.027),pern,.003,3)).location=(BOWL-.004,0,.0110); h=K.box('hr',(BOWL-.060,.0092,.0010),hairm,0); h.location=(.040+(BOWL-.060)/2,0,-.0004); P(h); P(K.box('fer',(.012,.0112,.0040),silv,.001,2)).location=(.043,0,.0004); return E
    BOW={'A':bow(),'B':bow()}
    # ---- the two of them
    ink=clothmat(K,'ink',(.030,.045,.050),(.062,.085,.092),.95,.3); plum=clothmat(K,'plum',(.20,.040,.055),(.31,.075,.090),.95,.25); shw=clothmat(K,'shw',(.50,.48,.44),(.66,.63,.58)); chr_=clothmat(K,'chr',(.028,.028,.032),(.060,.060,.066)); lea=K.mat('lea',lambda t:dict(col=t.mix(t.noise(t.pos(),18.,4),(.018,.013,.011),(.050,.034,.024)),ro=.32,coat=.3,cr=.2)); lea2=K.mat('lea2',lambda t:dict(col=t.mix(t.noise(t.pos(),18.,4),(.13,.055,.022),(.24,.11,.05)),ro=.38,coat=.25,cr=.2)); hb=K.mat('hb',lambda t:dict(col=(.010,.008,.007),ro=.6,nor=t.bump(t.noise(t.pos(),240.,3),.8,.003))); hg=K.mat('hg',lambda t:dict(col=t.mix(t.noise(t.pos(),60.,4),(.07,.066,.062),(.22,.21,.20)),ro=.6,nor=t.bump(t.noise(t.pos(),240.,3),.8,.003)))
    ch1=K.mat('ch1',col=(.011,.008,.007),ro=.45); ch2=K.mat('ch2',col=(.17,.16,.155),ro=.5)
    A1=Actor(K,'player',1.68,'brown',lambda b:stand(b,0,0,0,0,w=.12)); A1.garment('shirt',plum,ease=.024,smooth=30,hem=.03,sleeve=.93,stiff=3.); A1.collar(plum,h=.028,flare=.10,fall=.3); A1.garment('pants',chr_,ease=.026,leg=.95,top=.10); A1.belt(lea); A1.boots(lea2,shaft=.85); A1.b.browlen=.7; A1.b.browfine=1; A1.body(); A1.coils(ch1,N=26000,L=.046,r=.0026,line=-.022,wire=.00016,seed=2)
    A2=Actor(K,'player2',1.80,'deep',lambda b:stand(b,0,0,0,0,w=.12)); A2.garment('shirt',ink,ease=.026,smooth=30,hem=.03,sleeve=.95,stiff=3.); A2.collar(shw,h=.032,flare=.10,fall=.4); A2.garment('pants',chr_,ease=.028,leg=.95,top=.10); A2.belt(lea); A2.boots(lea,shaft=.85); A2.b.browlen=.7; A2.b.browfine=1; A2.body(); A2.coils(ch2,N=26000,L=.011,r=.0013,line=-.012,wire=.00016,seed=3)
    seatpose(A1.b,A0['x'],-14); FA=fid(A1.b,'A',1.); seatpose(A2.b,B0['x'],10); FB=fid(A2.b,'B',1.13); np.save('take_fid.npy',[np.r_[F.o,F.R[:,0],F.R[:,2],F.sc] for F in (FA,FB)]); EA,SA=fiddle('A',FA,varn); EB,SB=fiddle('B',FB,varb if 0 else varn); STR={'A':SA,'B':SB}; ESTR=SA[3]; ESTR.data=ESTR.data; ESTR.data.materials[0]=K.mat('strE',lambda t:dict(col=(.85,.83,.78),met=.6,ro=.3,em=(1.,.93,.80),es=.16)); ESTR.data.bevel_depth=.00034; ESTR.data.splines[0].type='NURBS'; ESTR.data.splines[0].order_u=4; ESTR.data.splines[0].use_endpoint_u=True; ESTR.data.splines[0].resolution_u=5
    QA=solve(A1.b,FA,'A'); QB=solve(A2.b,FB,'B')
    # ---- chairs, the stand they share, a hall after everyone has gone
    wood=K.mat('wood',lambda t:dict(col=t.mix(t.noise(t.a('Mapping',{'Vector':t.pos(True),'Scale':(9.,1.2,9.)}).outputs[0],2.2,6,.65,.8),(.085,.042,.020),(.22,.115,.055)),ro=t.add(.28,t.mul(t.noise(t.pos(True),6.,5),.25)),coat=.2,cr=.2,nor=t.bump(t.noise(t.pos(True),14.,6),.25,.002))); iron=K.mat('iron',lambda t:dict(col=(.045,.043,.042),met=.8,ro=.36,nor=t.bump(t.noise(t.pos(),60.,4),.25,.002)))
    for x,fc in((A0['x'],-14),(B0['x'],10)):
        G_=bpy.data.objects.new('ch',None); K.COL.objects.link(G_); G_.location=(x,.34,0); G_.rotation_euler=(0,0,radians(fc))
        def P(o): o.parent=G_; return o
        P(K.box('seat',(.43,.42,.026),wood,.010,3)).location=(0,0,HZ-.030)
        for sx in(-1,1):
            P(K.tube('lf',[(sx*.185,-.175,HZ-.04),(sx*.195,-.19,0)],.0135,wood)); P(K.tube('lb',[(sx*.18,.185,.92),(sx*.182,.18,HZ),(sx*.195,.215,0)],.0135,wood)); P(K.tube('rs',[(sx*.19,-.185,.20),(sx*.19,.198,.20)],.0085,wood))
        P(K.tube('rf',[(-.19,-.185,.24),(.19,-.185,.24)],.0085,wood)); P(K.box('bk',(.36,.018,.10),wood,.006,3)).location=(0,.186,.86); P(K.box('bk2',(.36,.016,.06),wood,.005,3)).location=(0,.184,.70)
    n9=set(bpy.data.objects); gm=K.gold('mark',tone=(.86,.55,.21),dark=(.36,.19,.07),ro=.26,scale=9.,brush=.5,age=.12); SY=-.50; s8=.205/8; bz=.46   # the bracket: stem in the post, arch under the desk
    e=K.emblem('mark',8*s8,gm,.014,ridge=False); e.location=(0,SY,bz+4*s8); K.tube('post',[(0,SY,.09),(0,SY,.42)],.0125,iron); K.tube('post2',[(0,SY,.38),(0,SY,bz+.030)],.0085,K.S and iron); K.lathe('clmp',[(0,0),(.018,0),(.018,.035),(0,.035)],gm,24,.004).location=(0,SY,.41); K.lathe('sock',[(0,0),(.015,0),(.015,.040),(0,.040)],iron,24,.003).location=(0,SY,bz-.006)
    for k in range(3): a=k*2*pi/3+pi/2+pi/3*0; K.tube('leg',[(0,SY,.17),(.13*cos(a),SY+.13*sin(a),.105),(.27*cos(a),SY+.27*sin(a),.008)],.0085,iron)
    ti=radians(19); dk=bpy.data.objects.new('desk',None); K.COL.objects.link(dk); dk.location=(0,SY+.012,bz+8*s8*.995-.004); dk.rotation_euler=(-ti,0,0)
    def Q(o): o.parent=dk; return o
    black=K.mat('desk',lambda t:dict(col=(.030,.029,.029),met=.3,ro=.5,nor=t.bump(t.noise(t.pos(),200.,3),.15,.0006))); Q(K.box('dp',(.52,.004,.30),black,.0015,2)).location=(0,0,.140); Q(K.box('dl',(.52,.055,.004),black,.0015,2)).location=(0,.028,-.010); PG=[]
    def score_(t,p): x=t.xyz(p); l=t.m('FRACT',t.mul(x[2],1/.0064)); sy=t.m('FRACT',t.mul(x[2],1/.048)); st=t.mul(t.ramp(l,.10,.04),t.ramp(sy,.70,.66)); nn=t.mul(t.ramp(t.noise(t.a('Mapping',{'Vector':p,'Scale':(110.,1.,150.)}).outputs[0],1.,2,.4),.60,.64),t.ramp(sy,.70,.66)); return t.mix(t.m('MAXIMUM',st,nn),(.70,.66,.56),(.03,.025,.02))
    pap=K.mat('pap',lambda t:dict(col=score_(t,t.pos()),ro=.9)); 
    for sx in(-1,1): o=Q(K.box('pg',(.215,.0015,.295),pap,0)); o.location=(sx*.110,.004,.142); PG.append(o)
    global STD; STD=[o for o in bpy.data.objects if o not in n9 and o.type!='EMPTY']
    K.box('floor',(9,8,.1),wood,0,org=(0,0,-.05)).location=(0,1.2,0); back=K.mat('pan',lambda t:dict(col=t.mix(t.noise(t.pos(True),1.4,7),(.020,.055,.058),(.045,.098,.100)),ro=.75,nor=t.bump(t.noise(t.pos(True),12.,6),.35,.006)))
    K.box('wall',(9,.1,4.4),back,0).location=(0,2.6,2.2); [K.box('pl',(.07,.05,4.4),back,.008,2).__setattr__('location',(x,2.53,2.2)) for x in np.arange(-3.6,3.7,.60)]; K.box('dado',(9,.07,.10),wood,.012,2).location=(0,2.52,1.02); K.box('skir',(9,.06,.20),wood,.01,2).location=(0,2.53,.10)
    for i in range(3):   # stacked chairs against the wall
        for j in range(4): K.box('st',(.42,.40,.022),wood,.008,2).location=(-1.9+.62*i*1.0+(2.6 if i==2 else 0),2.12,.45+.075*j)
        for sx in(-1,1): K.tube('sb',[(-1.9+.62*i+(2.6 if i==2 else 0)+sx*.18,2.32,0),(-1.9+.62*i+(2.6 if i==2 else 0)+sx*.18,2.32,1.15)],.013,wood)
    shade=K.mat('shade',col=(.05,.05,.05),em=(1.,.62,.28),es=1.1,ro=.9)
    K.spot('key',(.30,-.70,2.55),(0,.25,.85),150,(1.,.78,.50),62,.10,.8); K.area('key2',(1.25,-1.5,1.9),(.10,.15,1.05),.55,26,(1.,.80,.56)); K.area('rim',(-1.5,1.5,2.0),(-.25,.2,1.0),.6,42,(.55,.80,.95)); K.area('rim2',(1.6,1.4,1.9),(.35,.2,1.0),.6,30,(.55,.80,.95)); K.area('low',(.0,-1.5,.65),(0,.1,.15),.6,7,(1.,.80,.58)); K.area('wl',(0,1.3,3.4),(0,2.6,1.6),1.8,26,(.65,.90,1.)); K.world(lambda t,x,y,z:((.016,.021,.024,1),(.016,.021,.024,1)))
def frogm(d,F,th_up): return None
def solve(b,F,p):
    """both hands once, then carried: the left at the neck with each finger's reach measured on every string, the right on the bow at the frog"""
    from figure import nrm,BI
    Q={}; sc=F.sc; x0=.285   # where the first finger's knuckle sits along the neck
    n,fg=nrm(F.v(0,.80,-.20)),nrm(F.v(-.10,.20,1.)); b.curl('L',(30,30,30,30)); hand=b.handrot('L',n,fg); w=F.p(x0+.030,-.040,-.082); pole=(b.Rw@np.array([.30,.10,-1.])); b.arm('L',w,pole,hand); knuck=b.j('finger2-1.L'); tg=F.p(x0,-.026,.042); w=w+(tg-knuck); b.arm('L',w,pole,hand); Q.update(w=w,hand=hand,pole=pole)
    # the thumb comes up the other side of the neck
    best=(9,None); T=F.p(x0-.004,.0215,-.004)
    for x in range(0,70,6):
        for y in range(-60,61,10):
            for z in(0,14,28,42): 
                b.curl_thumb('L',x,y,z); b.fk(); e=np.linalg.norm(b.tip('L',1)-T); best=min(best,(e,(x,y,z)))
    Q['thumb']=best[1]; b.curl_thumb('L',*best[1]); b.fk(); Q['g']={}
    from scipy.optimize import minimize
    for i,xs in ((2,stopx(2)),(3,stopx(4)),(4,stopx(5)),(5,stopx(7))):
        for k in range(4):
            tgt=F.p(xs,stry(xs,k),strz(xs,k)-.001)
            def cost(a,full=False):
                setf(b,i,a); b.fk(); c=b.tip('L',i); e=np.linalg.norm(c-tgt-F.v(0,0,.0055)); return e if full else e*100+sum(max(0,l-x)+max(0,x-h) for x,l,h in zip(a,(-15,0,0,-20),(92,102,72,20)))*.2
            m=min((minimize(cost,s0,method='Nelder-Mead',options=dict(maxiter=240)) for s0 in ((30,60,35,0),(60,40,20,0),(45,80,45,0),(15,35,20,0),(75,60,30,-8))),key=lambda q:q.fun); a=np.clip(m.x,[-15,0,0,-22],[95,105,75,22]); Q['g'][(i,k)]=(a,cost(a,True)); setf(b,i,(28,42,24,0))
    print(p,'left hand: thumb %.1f mm; finger miss mm'%(best[0]*1000),{q:round(v[1]*1000,1) for q,v in Q['g'].items()})
    # the bow hand, solved at one place and carried with the frog
    f0=0 if p=='A' else 36+9; c,d,_=bowline(F,p,f0); up=nrm(np.cross(np.cross(d,F.v(0,-sin(0),1)),d)); grip=c+d*.030+up*.014; sg=nrm(np.cross(d,up)); b.pinch('R',grip,nrm(-up*.92-sg*.10*0+d*.10),nrm(-sg*.80-up*.55+d*.10) if (-sg)@(b.Rw@np.array([0,-1.,0]))>0 else nrm(sg*.80-up*.55+d*.10),pole=(b.Rw@np.array([-1.,.25,-.55])),curl=((36,42,16),(40,44,18),(42,44,18),(40,40,16)),gap=.0165); print(p,'bow grip miss mm %.2f'%(b.miss*1000)); Q['rw']=np.array([(b.j('wrist.R')-grip)@d,(b.j('wrist.R')-grip)@sg,(b.j('wrist.R')-grip)@up]); Q['rh']=np.c_[d,sg,up].T@b.G[BI['wrist.R']]; Q['R']=b.R.copy(); Q['rp']=(b.Rw@np.array([-1.,.25,-.55])); return Q
def setf(b,i,a):
    from figure import rot,BI
    n,f=b.palm('L')
    for jn in range(3):
        o=min(3,jn+2); d=b.h[BI[f'finger{i}-{o}.L']]-b.h[BI[f'finger{i}-{o-1}.L']]; A=rot(np.cross(d,n),radians(float(a[jn])))
        if jn==0: A=A@rot(n,radians(float(a[3])))
        b.R[BI[f'finger{i}-{jn+1}.L']]=A
FING={0:0,1:2,2:2,3:3,4:3,5:4,6:4,7:5}
def restbow(b,Q):
    """the bow at rest: frog over the right knee, tip up. The roll and lean are searched for, so that the hand carries straight on from the forearm"""
    from figure import nrm,BI
    if 'rest' not in Q:
        keep=b.snap(); best=(1e9,None); hip=np.array([b.j('upperleg01.R')[0],b.j('upperleg01.R')[1],0]); inv=b.Rw.T
        for z in(.80,.86,.92):
            for sx in(-.10,-.02,.06):
                fr1=hip+b.Rw@np.array([sx,-.30,0])+np.array([0,0,z])
                for lx in(-.45,-.25,-.05,.15,.35):
                    for ly in(-.55,-.30,-.05):
                        d1=nrm(b.Rw@np.array([lx,ly,0])+np.array([0,0,.95])); a0=nrm(np.cross(d1,b.Rw@np.array([1.,0,0]))); b0=np.cross(d1,a0)
                        for ph in np.arange(0,2*pi,pi/12):
                            u1=a0*cos(ph)+b0*sin(ph); sg=nrm(np.cross(d1,u1)); B=np.c_[d1,sg,u1]; w=fr1+d1*.030+u1*.014+B@Q['rw']; b.arm('R',w,Q['rp'],B@Q['rh']); b.fk(); fa=nrm(b.j('wrist.R')-b.j('lowerarm01.R')); hd=nrm(b.j('finger3-1.R')-b.j('wrist.R')); c=degrees(acos(cl(fa@hd,-1,1)))+300*float(np.linalg.norm(b.j('wrist.R')-w))+18*abs(lx-.05)+10*abs(ly+.2)+ (60 if b.j('wrist.R')[2]<.74 else 0)
                            # the back of the hand faces out and up, never under
                            n,_=b.palm('R') if hasattr(b,'palm') else (None,None); 
                            if n is not None: nn=b.G[BI['wrist.R']]@n; c+=25*max(0,nn[2]-.2)
                            if c<best[0]: best=(c,(inv@(fr1-hip),inv@d1,inv@u1))
        b.load(keep); print('bow at rest, wrist bend and penalties %.1f'%best[0],[np.round(q,2).tolist() for q in best[1]]); Q['rest']=best[1]
    hip=np.array([b.j('upperleg01.R')[0],b.j('upperleg01.R')[1],0]); f_,d_,u_=Q['rest']; return hip+b.Rw@f_,b.Rw@d_,b.Rw@u_
def play(b,F,Q,p,f,head=None):
    """one player, one frame"""
    from figure import nrm,BI
    P=playing(p,f); n=note(p,f); vb=.0; 
    for q in b.R[0:0]: pass
    fi=[i for i in range(len(b.R)) if 'finger' in __import__('figure').BN[i]]; b.R[fi]=Q['R'][fi]
    k,s=(n[4],n[5]) if n else (3,0); fin=FING.get(int(s),0); e=sm(-.5,3.,f-n[1]) if n else 1.; i0=n[0]-1 if n else -1
    if n and i0>=0: k0,s0=place(p,NOTES[p][i0][2],p=='A' and NOTES[p][i0][0]>=2); f0=FING.get(int(s0),0)
    else: k0,s0,f0=k,s,fin
    vib=.0016*sin(f*2*pi*5.6/30)*(1 if fin and n and n[2]>=BT and P>.9 and f>n[1]+5 else 0); b.arm('L',Q['w']+F.v(1,0,0)*vib,Q['pole'],Q['hand'])
    for i in range(2,6):
        up=lambda k:Q['g'][(i,k)][0]+np.array([-17,-6,-4,0]); tgt=Q['g'][(i,k)][0] if i<=fin and fin else up(k); was=Q['g'][(i,k0)][0] if i<=f0 and f0 else up(k0); setf(b,i,(was*(1-e)+tgt*e)*P+(1-P)*up(2))
    b.curl_thumb('L',*Q['thumb']); b.fk()
    fr,d,c=bowline(F,p,f); rest=1-P; up=nrm(F.v(0,0,1)-d*(F.v(0,0,1)@d))
    if rest>0:   # bow off the string: the arm comes down in front, tip up
        fr1,d1,u1=restbow(b,Q); fr=fr*(1-rest)+fr1*rest+np.array([0,0,.04*sin(pi*rest)]); d=nrm(d*(1-rest)+d1*rest); up=up*(1-rest)+u1*rest; up=nrm(up-d*(up@d))
    sg=nrm(np.cross(d,up)); B=np.c_[d,sg,up]; grip=fr+d*.030+up*.014; b.arm('R',grip+B@Q['rw'],Q['rp'],B@Q['rh']); from mathutils import Matrix; q=Matrix(np.c_[d,np.cross(up,d),up].tolist()).to_quaternion(); return tuple(fr),q
def headto(b,F,tuck,yaw=0.,nod=0.):
    b.set(neck01=(5*tuck+nod*.3,0,11*tuck+yaw*.3),neck02=(6*tuck+nod*.3,3*tuck,12*tuck+yaw*.3),head=(9*tuck+nod*.4,7*tuck,14*tuck+yaw*.4))
def pose(K,f):
    from mathutils import Vector
    s,a,b=shot(SHOTS,f); sw=.8*sin(f*2*pi/72); [setattr(o,'hide_render',s in('take','hand')) for o in STD]
    b1=A1.b; PA=playing('A',f); seatpose(b1,A0['x'],-14,lean=6+sw*PA,foot=beatA(f)); lk=sm(126,146,f)*(1-sm(566,600,f)); headto(b1,FA,PA if f>400 else 1.-.95*sm(124,146,f),yaw=-34*lk,nod=2+3*lk*sin(f*2*pi/36)*.4)
    b2=A2.b; seatpose(b2,B0['x'],10,lean=6+.9*sin(f*2*pi/72+1),foot=beat(f)); headto(b2,FB,1.,yaw=16*sm(650,676,f)*(1-sm(716,742,f)))
    for b_,F,Q,p in((b1,FA,QA,'A'),(b2,FB,QB,'B')):
        loc,q=play(b_,F,Q,p,f); BOW[p].location=loc; BOW[p].rotation_quaternion=q; [setattr(o,'hide_render',p=='A' and s in('take','hand')) for o in BOW[p].children]
    b1.fw=dict(browInnerUp=.7*exp(-max(0,f-SNAP)/18.)*(f>=SNAP),eyeWide=.6*exp(-max(0,f-SNAP)/12.)*(f>=SNAP),mouthSmile=.30*sm(180,240,f)); b2.fw=dict(mouthSmile=.32*sm(652,676,f)*(1-sm(724,748,f)),eyeSquint=.2)
    A1.pose(); A2.pose()
    # the string: under the bow it swells into a spindle; then it is two loose ends
    o=ESTR.data.splines[0]; n=len(o.points); t=f-SNAP; P=np.zeros((n,4)); P[:,3]=1; xs=np.linspace(0,NUT,46); xb=.030
    base=np.array([(-.056,(1.5-3)*.0092,.0285)]+[(x,stry(x,3),strz(x,3)) for x in xs]+[(.345+.036,-.0045,-.002)])
    if t<0:
        st=stopx(7 if f>=18 else 5); w=np.where(xs<st,np.sin(np.pi*np.clip(xs/st,0,1)),0); base[1:47,1]+=.0009*w*cos(f*2.6)
        press=np.exp(-((xs-st)/.02)**2)*.0014; base[1:47,2]-=press
    else:
        br=.034; e=1-exp(-t/1.6); L=np.cumsum(np.r_[0,np.linalg.norm(np.diff(base,axis=0),axis=1)])
        for i in range(n):
            x=base[i,0]
            if x>br: # the long end springs back along the board and stands up off it in a loose coil, still shaking
                u=(NUT-x)/(NUT-br); v=max(0,(u-.35)/.65); wh=1.6*exp(-t/8.)*sin(t*1.15); a=v*(7.6*e+wh); r_=.017*v**.5; xn=NUT-u*(NUT-br)*(1-.30*e); base[i]=[xn+r_*sin(a)*e*1.1-.0,base[i,1]*(1-v*e)-.020*v*e+.012*v*e*sin(a*.6+.5+wh*.3),strz(max(xn,0),3)*(1-.0)+.003*e*v+r_*(1-cos(a))*e*1.25+.010*v*v*e*(1+.5*wh)]
            else: u=np.clip((x+.056)/(br+.056),0,1); base[i]=base[i]+np.array([-.022*u*u*e,-.012*u*u*e*(1+.4*exp(-t/8.)*cos(t*1.5)),.020*u*u*e*(1+.5*exp(-t/8.)*sin(t*1.3))])
    P[:,:3]=base; o.points.foreach_set('co',P.astype('f4').ravel()); ESTR.data.update_tag()
    for p in 'AB':   # any other string that is sounding swells the same way
        nt=note(p,f)
        for k in range(4 if p=='B' else 3):
            c=STR[p][k].data.splines[0]; on=nt and nt[4]==k and playing(p,f)>.9; B_=np.array([(-.056,(1.5-k)*.0092,.0285)]+[(x,stry(x,k),strz(x,k)) for x in xs]+[(.345+.012*k,(1.5-k)*.003,-.002)])
            if on: L_=stopx(nt[5]); B_[1:47,1]+=.0011*np.where(xs<L_,np.sin(np.pi*np.clip(xs/L_,0,1)),0)*cos(f*2.7+k); B_[1:47,2]-=np.exp(-((xs-L_)/.018)**2)*.0012*(nt[5]>0)
            c.points.foreach_set('co',np.c_[B_,np.ones(n)].astype('f4').ravel()); STR[p][k].data.update_tag()
def wood(seed,dark):
    """what the box does to every partial: a few broad hills and some eighty narrow ones. Vibrato rides a note up and down these slopes, and that is most of what we hear as a violin"""
    q=np.random.default_rng(seed); F=np.exp(np.linspace(np.log(60),np.log(14000),6000)); g=np.full(6000,.10)
    for h,w,a in (((282,40,.9),(460,42,1.25),(545,48,1.1),(950,220,.55),(1250,260,.50),(2600,800,.80),(4200,1100,.28)) if not dark else ((222,34,1.0),(345,40,1.3),(440,45,1.0),(760,190,.60),(1100,260,.42),(2000,650,.50),(3300,900,.16))): g+=a*np.exp(-((F-h)/w)**2)
    r=np.zeros(6000)
    for c in np.exp(q.uniform(np.log(300),np.log(9000),85)): r+=q.uniform(.4,1.)*1/(1+((F-c)/(c/46.))**2)
    g*=.38+.80*r; g*=1/(1+(F/5200.)**4); return F,g
def phrase(M,N,seed,dark=False,cut=None):
    """one player, one breath: the pitch slides, the bow turns without letting the string go quite silent, the long notes swell and warm. N: (start beat, beats, midi, loudness)"""
    SR=M.SR; q=np.random.default_rng(seed); sb=BT/30.; b0=N[0][0]; dur=(N[-1][0]+N[-1][1]-b0)*sb; n=int((dur+.35)*SR); u=np.arange(n)/SR; sm3=lambda x:(lambda y:y*y*(3-2*y))(np.clip(x,0,1))
    mid=np.full(n,float(N[0][2])); amp=np.zeros(n); vib=np.zeros(n); att=np.zeros(n); late=0.
    T0=[(m[0]-b0)*sb+(q.normal()*.007 if i else 0) for i,m in enumerate(N)]+[dur]
    for i,(b,d,m,g) in enumerate(N):
        a=T0[i]; e=T0[i+1]; L=e-a; 
        if i: s_=min(.055,.018+.007*abs(m-N[i-1][2])); mid+=(m-N[i-1][2])*sm3((u-a+s_*.6)/s_)
        x=np.clip((u-a)/L,0,1); on=(u>=a)&(u<e); peak=.42 if L>.9 else .30; sh=.74+.26*np.sin(np.pi*np.minimum(x/peak*.5,.5+(x-peak)/(1-peak)*.42).clip(0,1))
        env=np.interp(u,[a,a+.045,e-.055,e],[.34 if i else 0,1,1,.34]); amp+=np.where(on,sh*env*g,0); att+=np.where(on,np.exp(-np.maximum(u-a,0)/.030),0)*g
        vib+=np.where(on,sm3((u-a-.10)/.32)*np.interp(L,[.25,.6,1.2],[.15,.62,1.])*(1-.35*sm3((u-e+.12)/.12)),0)
    amp=np.where(u>=dur,.30*np.exp(-(u-dur)/.085)*N[-1][3],amp); amp=np.convolve(amp,np.hanning(960)/480,'same')
    slow=lambda st,sc:np.interp(u,np.arange(0,dur+1,st),np.cumsum(q.normal(size=len(np.arange(0,dur+1,st))))*0+q.normal(size=len(np.arange(0,dur+1,st)))*sc)
    rate=5.55+slow(.35,.28); vph=2*np.pi*np.cumsum(rate)/SR; cents=vib*(19+slow(.4,3.))*np.sin(vph)-vib*5+slow(.045,2.2)+slow(.012,1.4)-22*np.exp(-(u)/.03); f0=440*2**((mid-69+cents/100)/12); ph=2*np.pi*np.cumsum(f0)/SR
    F,H=wood(seed+5,dark); x=np.zeros(n); force=np.clip(amp,0,1.2)*(1+slow(.06,.05)); tilt=1.10 if not dark else 1.22; k=1
    while f0.min()*k<10500: fk_=f0*k; x+=np.interp(fk_,F,H)*np.sin(k*ph+.31*k*k)*k**-tilt*np.exp(-(1.12-np.clip(force,0,1.05))*k*.085); k+=1
    # rosin: hiss that comes in puffs, one to each slip of the string, and a bite where the bow turns
    slip=.35+.65*np.clip(np.cos(ph),0,1)**3; ns=M.bp(q.normal(size=n),1800,7800)*slip*.060+M.bp(q.normal(size=n),300,2600)*.018; bite=M.bp(q.normal(size=n),700,4200)*att*.085
    y=x*force*.62+(ns*force**.7+bite)*.8*(1. if not dark else .8)
    if cut is not None: c=int((cut-b0)*sb*SR); y[c:]=0; y[c-40:c]*=np.linspace(1,0,40); y=y[:c+10]
    else: y[-2400:]*=np.linspace(1,0,2400)
    return y
def shape(p):
    """how loud each note is meant: up toward the top of the line, away at its end; her return starts small"""
    L=sorted([m for m in M_ if m[3]==p]); out=[]
    for b,d,m,_ in L:
        bb=b if (p=='B' or b>=30) else b+50; g=.80+.012*(m-(66 if p=='B' else 72))+.10*sin(pi*((bb-2)%16)/16.)
        if p=='B': g*=1.06 if bb<30 else (.86 if bb<34 else .92)
        else: g*=np.interp(bb,[34,38,42],[.62,.88,1.])
        out.append((bb,d,m,float(g)))
    return sorted(out)
def score(M):
    q=np.random.default_rng(5); fr=M.F_
    A,B=shape('A'),shape('B'); A[-1]=(A[-1][0],1.2,A[-1][2],A[-1][3]*1.12)
    ya,yb=phrase(M,A,41,False,cut=50+SNAP/BT),phrase(M,B,143,True); nr=lambda y:y/np.sqrt((y**2).mean())*.105
    M.put(nr(ya),A[0][0]*BT,.95,.32,.62); M.put(nr(yb),B[0][0]*BT,1.0,-.28,.62)
    print('phrases',round(len(ya)/M.SR,2),round(len(yb)/M.SR,2))
    # the break: a crack, the whip of the loose end, the bow left talking on the next string for a moment
    M.put(M.crack(.012,1400,12000),SNAP,1.1,.25,.45); M.put(M.pluck(1960,.10,.8),SNAP,.55,.25,.5); u=M.tt(.45); M.put(M.edge(np.sin(2*pi*np.cumsum(2600*np.exp(-u/.09)+180)/M.SR)*np.exp(-u/.10)),SNAP,.20,.3,.5); M.put(M.edge(M.bp(q.normal(size=len(u)),900,5200)*np.exp(-u/.13)),SNAP,.28,.25,.4)
    for b in range(50):   # his foot, under everything, from the first bar to the last
        near=1. if 58<=b*BT<150 else .42; M.put(M.knock(118,.060),b*BT,.50*near,-.25,.40); M.put(M.knock(640,.016),b*BT,.16*near,-.25,.35)
        if b*BT>=576: M.put(M.knock(150,.050),b*BT+.4,.34,.3,.35)
    M.put(M.knock(300,.03),590,.10,.3,.4); M.chord([NT(s) for s in(12,19)],110,620,.10,60,60); M.chord([NT(s) for s in(12,15,19,24)],606,880,.22,30,30)
    M.extra=M.nz(200,1400)*.010+M.drone(M.D1,[(0,.12),(400,.2),(620,.35),(900,.15)],[(0,.1),(620,.3),(900,.1)])*.35
NT=lambda s:41.2*2**(s/12)
ROOM=(2.6,.62); ROOMHI=4800
