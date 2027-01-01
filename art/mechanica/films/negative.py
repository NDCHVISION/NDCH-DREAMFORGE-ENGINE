"""THE NEGATIVE. A family painted on a gable wall, five metres across; behind it, still hanging, the photograph it was painted from.
Metres. The whole second half is one camera that never moves, only its lens closes: the child's painted eyes in frame 0 and her photographed eyes at the end sit on the same line of sight and the same pixels.
The mark is the picture hook: the wire lies over its wide arch, two shoulders apart, which is what keeps the photograph level when the house shakes."""
import numpy as np,os
from math import *
from clock import *
EYE=dict(L=(.5253,.3958),R=(.4753,.3958))   # the child's eyes in the portrait, fractions of width and height; checked by family.py
EX=(EYE['L'][0]+EYE['R'][0])/2; EY=EYE['L'][1]; EZ=3.25
MW,MH=5.2,6.5; PW,PH=.44,.55; WT=.34; ROOM_=2.15; YB=WT+.05+ROOM_   # mural, print, wall thickness, back wall
CP=np.array([0,-6.2,EZ]); L0=62.; L1=L0*(MW/PW)*((YB-.035+6.2)/6.2)   # the lens that puts one pair of eyes on the other
HR=.69; HIT=6
SHOTS=[('hit',0,128),('wide',128,232),('through',232,480),('hang',480,636),('eyes',636,752),('take',752,900)]
LOOPX=14
CAPS=[(['The whole street','knew her *face.*'],20,122),(['Nobody asked','who *she was.*'],140,226,{'y':1555}),(['Somebody hung it','*level.*'],492,596,{'y':1400}),(['Go get it','off the *wall.*'],690,786,{'y':1555})]
SHUT={'hit':.55,'hang':.4}; BLEND=0
CYC=dict(bounces=5,diffuse=3)
SD=np.array([-.055,1.,-.012]); SD/=np.linalg.norm(SD)   # low sun, nearly square to the wall
def hole(x,z):
    """>0 inside the hole; a torn round, not a circle"""
    a=np.arctan2(z-EZ,x); r=HR*(1+.10*np.sin(3*a+.6)+.07*np.sin(5*a+2.)+.05*np.sin(9*a)); return r-np.hypot(x,z-EZ)
def ball(f):
    """centre of the ball. In on a long cable, through the wall, dragged back out; the second time it is hauled up behind the camera and let go."""
    u=np.array([.46,-.888]); lz=lambda d:14.-sqrt(max(1.,14.**2-d*d))
    if f<604:
        if f<HIT: d=.40+.285*(HIT-f)
        elif f<HIT+7: t=f-HIT; d=.40-.285*t*(1-.5*t/7.)
        else: t=f-HIT-7; d=-.60+5.9*(1-cos(min(t,112)*pi/112.))*.5*1.25
        if f>=128: d=8.2-2.6*(1-cos((f-128)*2*pi/230.))*.5
        return np.array([u[0]*d,u[1]*d,EZ+lz(d)])
    # hauled back along the line of the sun: its shadow crosses the photograph long before it arrives
    P=np.array([-.0,YB,EZ+.02]); D=11.6; q=P-SD*D; o=np.interp(f,[600,680,740,800,850,890,900],[1.5,.62,.47,.35,.22,.02,.0])+.030*sin(2*pi*(f-690)/118.)*sm(690,730,f)*(1-sm(850,890,f)); return q+np.array([o,0,.12*o])
def camera(f):
    s,a,b=shot(SHOTS,f); t=(f-a)/(b-a); w=wob(f)*.004
    if s in('hit','through','eyes'):
        l=L0
        if s=='through': l=L0*(L1/L0)**ss(262,472,f)
        if s=='eyes': l=L1*(.90+.10*sm(640,880,f))
        k=kicks(f,[(HIT,.030)],4.5) if s=='hit' else np.zeros(3); return C(CP,(k[0],0,EZ+k[2]-.0),l,k[1]*.25,None,8.)
    if s=='take': return C(CP+[w[0],0,w[2]],(HX0-.012+w[0],0,EZ+.058+.014*t),266*(1-.04*sm(.0,1,t)),0,None,8.)
    if s=='wide': e=sm(0,1,t); return C((.75-.25*e+w[0],-12.6+.7*e,2.3+w[2]),(.22,0,4.72),32+1.5*e,0,None,8.)   # square to the hole: the photograph has to be seen from the street
    e=t; return C((-.24+.10*e+w[0]*.5,YB-.60-.03*e,EZ+.33-.03*e+w[2]*.5),(-.005,YB-.03,EZ+.425-.04*e),42,0,.80,5.6)
def sway0(f):
    """the photograph hears about it late"""
    o=0.
    for t0,a in ((HIT+9,.030),(500,.026),(712,.0045),(806,.007)):
        t=f-t0
        if t>0: o+=a*(1-exp(-t/5.))*exp(-t/34.)*sin(t*2*pi/25.)
    return o
def sway(f):
    """plus the blow itself: it kicks the picture off level and it takes ten seconds to hang straight again"""
    t=f-3; return sway0(f)+(radians(13.)*exp(-t/95.)*sin(2*pi*t/46.)*sm(440,300,f) if t>0 and f<440 else 0.)
TK=(804,822,862)   # lifted off the hook, drawn away from the wall, gone from the frame
def taken(f):
    """how far the photograph has been carried from where it hung"""
    if f<752: return np.zeros(3)
    a=sm(TK[0]-8,TK[1],f); b=ss(TK[1]-6,TK[2]+4,f)**1.5; j=.0025*sin((f-790)*1.1)*sm(786,792,f)*sm(806,800,f); return np.array([-.62*b+j,-.055*a-.42*b,.040*a-.24*b])
def tilt(f): return 0. if f<752 else radians(3.)*sm(TK[0]-6,TK[1],f)+radians(15.)*ss(TK[1],TK[2],f)
def look(f,x): return dict(ex={'hit':.66,'wide':.72,'through':lerp([.66],[.86],sm(262,420,f))[0],'eyes':.86,'take':.86,'hang':.90}[x.s],bloom=.40,thr=1.2,tint=(1.,.88,.70),ca=.0006,streak=.04,grade=(1.03,1.,.93),sharp=.22)
_pf=None
def puffs(x,P,R,A,col):
    """billows: soft lumps of cloud laid into the picture at their own depth, far ones first"""
    global _pf
    import cv2
    H,W=x.img.shape[:2]; zs=1/cv2.GaussianBlur(1/np.clip(cv2.medianBlur(np.clip(x.Z,.05,300),5),.05,300),(0,0),3*H/1920)
    if _pf is None:
        r=np.random.default_rng(4); _pf=[]
        for i in range(6):
            n=256; q=np.fft.fftfreq(n)*n; k=np.hypot(*np.meshgrid(q,q)); k[0,0]=1; z=np.fft.ifft2(np.fft.fft2(r.normal(size=(n,n)))*k**-2.1*(k>1.5)).real; z=z/z.std(); yy,xx=np.mgrid[-1:1:n*1j,-1:1:n*1j]; e=np.clip(1-np.hypot(xx,yy),0,1); a=np.clip(e*1.7-.42+.24*z,0,1); a=a*a*(3-2*a)*np.clip(e*5,0,1); gy,gx=np.gradient(cv2.GaussianBlur((e*1.6+.24*z).astype('f4'),(0,0),7)); s=np.clip(.62+16*(gx*.55+gy*.75),.25,1.35); _pf.append(np.dstack([a,s]).astype('f4'))
    q=[(x.proj(p),R[i],A[i],i) for i,p in enumerate(P) if A[i]>.004]; q=[z for z in q if z[0][2]>.15]; q.sort(key=lambda z:-z[0][2]); f=x.k.f
    for (u,v,d),r,a,i in q:
        s=f*r/d
        if s<2 or s>6000: continue
        x0,x1,y0,y1=int(max(0,u-s)),int(min(W,u+s)),int(max(0,v-s)),int(min(H,v+s))
        if x1-x0<2 or y1-y0<2: continue
        M=np.array([[128/s,0,128+(x0-u)*128/s],[0,128/s,128+(y0-v)*128/s]],'f4'); an=i*77.; M=(np.vstack([cv2.getRotationMatrix2D((128,128),0,1),[0,0,1]])@np.vstack([M,[0,0,1]]))[:2]; t=cv2.warpAffine(_pf[i%6],M.astype('f4'),(x1-x0,y1-y0),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP); z=zs[y0:y1,x0:x1]; al=t[...,0]*a*np.clip((z-d)/(r*.8)+.5,0,1); im=x.img[y0:y1,x0:x1]; im*=(1-al)[...,None]; im+=(al*t[...,1])[...,None]*col[i]
def air(f,x):
    s=x.s; r=np.random.default_rng(9); t=f-HIT
    if s in('hit','wide','through') and t>0:
        n=88; a=r.uniform(0,2*pi,n); q=HR*np.sqrt(r.uniform(.0,1.1,n)); v=np.c_[np.cos(a)*r.uniform(.01,.05,n),-r.uniform(.02,.115,n),np.sin(a)*r.uniform(.0,.035,n)+.006]; k=(1-np.exp(-t/16.))*16; P=np.c_[q*np.cos(a),np.full(n,-.05),EZ+q*np.sin(a)]+v*k+np.c_[np.full(n,.0045*t)*r.uniform(.3,1.6,n),np.full(n,-.0012*t),-.0024*t*r.uniform(.2,1.8,n)+0*a]; R=(.10+.030*r.uniform(.6,1.6,n)*k+.0022*t)*1.; A=.62*r.uniform(.5,1,n)*(1-np.exp(-t/3.))*np.exp(-np.maximum(t-12,0)/r.uniform(18,62,n)); c=np.array([1.0,.75,.51])*.86; sh=np.clip(.75+.5*(P[:,2]-EZ),.45,1.1)
        puffs(x,P,R,A,(c*sh[:,None]).astype('f4'))
        m=2600; p=np.c_[r.uniform(-HR,HR,m),r.uniform(-.3,.1,m),EZ+r.uniform(-HR,HR,m)]; v=r.normal(size=(m,3))*[.040,.040,.034]+[0,-.050,.012]; u=np.full(m,float(t)); D=lambda u:p+v*8*(1-np.exp(-u/8.))[:,None]+np.c_[0*u,0*u,-.5*.0109*u*u*r2]; r2=np.random.default_rng(8).uniform(.25,1.,m); x.dust(D(u),D(np.maximum(u-1,0)),np.tile([.80,.60,.42],(m,1))*.30*(D(u)[:,2]>0)[:,None],np.random.default_rng(7).uniform(.0010,.0032,m),None,0,.01,.1)
    if s=='wide': x.fog(.006,.10,0,60,.8,.5,(.05,.02),(.09,.075,.060),(.30,.22,.14),tuple(-SD),3)
    if s in('hang','through','eyes','take'):   # the beam in the room, and what floats through it
        g=1. if s!='through' else sm(250,330,f); dk=1-shade(f)
        if s=='hang': x.shaft((-SD[0]*-3.0,YB-3.0*SD[1],EZ+.18),tuple(SD),3.6,.62,.60,(.060,.047,.032),.35)
        m=900; p=r.uniform([-.8,WT+.1,EZ-.7],[.8,YB-.02,EZ+.75],(m,3)); v=np.c_[r.normal(.0002,.0005,m),r.normal(0,.0004,m),r.normal(-.0007,.0004,m)]; q=p+v*f; q[:,2]=EZ-.7+(q[:,2]-EZ+.7)%1.45; k=.30 if s!='hang' else 1.; x.dust(q,q-v,np.tile([1.,.84,.62],(m,1))*r.uniform(.05,.5,(m,1))*k*dk*g,np.full(m,.0007 if s=='hang' else .0005),x.c['foc'],.006,.02,.12)
    if s=='hang':   # grit walking off the top rail when it moves
        m=260; d=r.uniform(502,560,m); u=np.clip(f-d,0,None); X=np.c_[r.uniform(-PW/2-.03,PW/2+.03,m),np.full(m,YB-.052)-.0004*u*r.uniform(0,2,m),TOP+.002-.5*.0109*u*u*.7]; x.dust(X,X+np.c_[0*u,0*u,np.minimum(.0076*u,.05)],np.tile([.95,.85,.70],(m,1))*(u>0)[:,None]*.6,r.uniform(.0003,.0010,m),x.c['foc'],.004,.001,.02)
HX0=-(EX-.5)*PW
PC=np.array([-(EX-.5)*PW,YB-.035,EZ-(EY-.5)*PH]); FB=.052; TOP=PC[2]+PH/2+FB; SAD=TOP+.150   # print centre, frame moulding, top of frame, centre of the hook's arch
def shade(f):
    # how much of the sun the hanging ball takes from her face
    if f<604: return 0.
    b=ball(f); q=np.array([0,YB,EZ]); d=np.linalg.norm(np.cross(q-b,SD)); return 1-sm(.36,.48,d)
def start(): return None
def start_checks():
    e=[(EYE[k][0]-.5) for k in 'LR']; a=[(L0/36*1920)*(q*MW-(EX-.5)*MW)/6.2 for q in e]; b=[(L1/36*1920)*(q*PW-(EX-.5)*PW)/(YB-.035+6.2) for q in e]; return a,b
def build(K):
    global BALL,CAB,FR,DEB,MURB,PLUG,HOOKO
    import bpy
    r=np.random.default_rng(21); H_=os.path.dirname(os.path.abspath(__file__)); im=lambda n:bpy.data.images.load(os.path.join(H_,n)); mi,pi_=im('family_mural.jpg'),im('family_photo.jpg')
    def brick(t):
        p=t.pos(True); x,y,z=t.xyz(p); at=t.a('Attribute',attribute_name='home').outputs['Vector']; hx,hy,hz=t.xyz(at); u=t.add(t.mul(hx,1/MW),EX); v=t.add(t.mul(t.add(hz,-EZ),1/MH),EY); c=t.a('TexImage',{'Vector':t.a('CombineXYZ',{'X':u,'Y':v,'Z':0.}).outputs[0]},image=mi,extension='EXTEND').outputs[0]
        inn=t.mul(t.mul(t.ramp(u,.0,.006),t.ramp(u,1.,.994)),t.mul(t.ramp(v,.0,.005),t.ramp(v,1.,.995))); fr=t.ramp(hy,.040,.012); n=t.noise(at,1.6,8,.68); m=t.noise(at,9.,6,.66); g=t.noise(at,60.,4); wear=t.ramp(t.add(t.mul(n,.6),t.mul(m,.55)),.76,.68)   # paint gone where the wall sweats
        id_=t.a('Attribute',attribute_name='bid').outputs['Fac']; raw=t.mix(id_,(.15,.052,.030),(.33,.135,.080)); raw=t.mix(t.mul(m,.55),raw,(.34,.26,.20)); sky=t.mix(t.noise(at,.7,4),(.30,.36,.33),(.40,.44,.38)); q=t.mul(t.mul(inn,fr),wear); col=t.mix(q,raw,t.mix(t.mul(m,.16),c,(.42,.35,.28))); return dict(col=t.mix(t.mul(t.ramp(n,.52,.78),.45),col,(.11,.085,.065)),ro=.90,nor=t.bump(t.add(t.mul(m,.7),t.mul(g,.5)),.55,.006))
    bm=K.mat('brick',brick); mor=K.mat('mortar',lambda t:dict(col=t.mix(t.noise(t.pos(True),7.,6),(.16,.135,.11),(.33,.29,.24)),ro=.97,nor=t.bump(t.noise(t.pos(True),45.,5),.8,.008))); bl,bh=.216,.0725; g=.009
    # the gable: one brick, one box, every one a little out of true. Those inside the hole are kept apart so they can leave.
    X0,X1,Z1=-5.2,5.2,11.2; cou=int(Z1/bh); V=[];Fc=[];HM=[];ID=[]; deb=[]; win=[(-3.95,6.9),(3.95,6.9),(-3.95,3.1),(3.95,3.1)]
    q=np.array([(a,b,c) for a in(-.5,.5) for b in(0,1) for c in(-.5,.5)],float); FQ=[(0,1,5,4),(4,5,7,6),(6,7,3,2),(2,3,1,0),(1,3,7,5),(0,4,6,2)]
    MZ=EZ-EY*MH
    for j in range(cou):
        z=(j+.5)*bh; head=(j%6==5); L=bl if not head else bl/2; x=X0+(0 if j%2 else L/2)
        while x<X1:
            c=np.array([x,0,z])
            if not any(abs(x-wx)<.56 and abs(z-wz)<.95 for wx,wz in win):
                for w_ in range(3) if abs(x)<1.5 and abs(z-EZ)<1.6 else (0,):   # three leaves deep where it will be opened
                    y=w_*.113; B=q*[L-g,.104,bh-g]; B[:,0]+=x+r.normal()*.0012; B[:,1]+=y+r.normal()*.0022*(w_==0); B[:,2]+=z+r.normal()*.0010; B+=r.normal(size=B.shape)*.0011; h=float(hole(x+r.normal()*.02,z+r.normal()*.02))-.035*w_*-1
                    if h>0: deb.append((B,np.array([x,y+.05,z]),r.uniform())); continue
                    if abs(x)<1.3 and h>-.13 and r.uniform()<.85:   # sheared across
                        sg_=-np.sign(x) if abs(x)>.12 else r.choice([-1,1]); cut_=r.uniform(.02,.135); m_=np.sign(B[:,0]-x)==sg_; B[m_,0]-=sg_*np.clip(cut_+r.uniform(-.022,.022,m_.sum()),0,.15)
                    k=len(V); V+=list(B); Fc+=[tuple(k+i for i in F) for F in FQ]; HM+=list(B); ID+=[r.uniform()]*8
            x+=L
    def bk(name,V,F_,HM,ID): o=K.mesh(name,V,F_,bm); a=o.data.attributes.new('home','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.array(HM,'f4').ravel()); a=o.data.attributes.new('bid','FLOAT','POINT'); a.data.foreach_set('value',np.array(ID,'f4')); return o
    bk('gable',V,Fc,HM,ID)
    n=120; ax_=np.linspace(-1.5,1.5,n); gx,gz=np.meshgrid(ax_,EZ+ax_*1.05); kp=hole(gx,gz)<-.03; me=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(n-1) for j in range(n-1) if kp[i,j] and kp[i+1,j] and kp[i,j+1] and kp[i+1,j+1]]; o=K.mesh('mort',np.c_[gx.ravel(),np.full(n*n,.0085),gz.ravel()],me,mor); sd=o.modifiers.new('s','SOLIDIFY'); sd.thickness=.31
    for x0,x1,z0,z1 in ((X0,-1.49,0,Z1),(1.49,X1,0,Z1),(-1.5,1.5,0,EZ-1.57),(-1.5,1.5,EZ+1.57,Z1)): 
        cut=[(wx,wz) for wx,wz in win if x0<wx<x1]
        if not cut: K.box('mw',(x1-x0,.30,z1-z0),mor,0).location=((x0+x1)/2,.0085+.15,(z0+z1)/2)
        else:
            wx=cut[0][0]; K.box('mw',(wx-.55-x0,.30,z1),mor,0).location=((x0+wx-.55)/2,.1585,z1/2); K.box('mw',(x1-wx-.55,.30,z1),mor,0).location=((x1+wx+.55)/2,.1585,z1/2); zs=[0]+[q for wz in sorted(w[1] for w in cut) for q in(wz-.95,wz+.95)]+[z1]
            for a,b in zip(zs[::2],zs[1::2]): K.box('mw',(1.1,.30,b-a),mor,0).location=(wx,.1585,(a+b)/2)
    wood=lambda nm,a,b,sc=(1.,1.,1.),ro=.7:K.mat(nm,lambda t:(lambda n:dict(col=t.mix(n,a,b),ro=ro,nor=t.bump(n,.5,.003)))(t.noise(t.a('Mapping',{'Vector':t.pos(),'Scale':sc}).outputs[0],3.,6,.65,1.)))
    ply=wood('ply',(.20,.13,.075),(.36,.25,.15),(1.,1.,9.)); sil=K.mat('sill',lambda t:dict(col=t.mix(t.noise(t.pos(),6.,5),(.20,.18,.155),(.36,.33,.28)),ro=.9,nor=t.bump(t.noise(t.pos(),30.,5),.5,.006)))
    for wx,wz in win: 
        K.box('sill',(1.3,.16,.12),sil,.01,2).location=(wx,-.02,wz-.99); K.box('lint',(1.36,.12,.20),sil,.01,2).location=(wx,.03,wz+1.03)
        for i in range(3): K.box('ply',(.355,.02,1.88),ply,.002,1).location=(wx-.37+.37*i,.09+.006*(i%2),wz)
    K.box('cop',(10.8,.5,.16),sil,.012,2).location=(0,.12,Z1+.08)
    for x in(-3.2,3.0): K.box('chim',(1.1,.6,1.5),mor,.01,2).location=(x,.5,Z1+.85)
    # bricks that leave
    DEB=[]; u=np.array([-.46,.888])
    for k,(B,c,i) in enumerate(deb):
        o=bk('deb',B-c,FQ,B,[i]*8); rad=(c-[0,0,EZ]); inw=r.uniform()<.80; sp=r.uniform(.45,1.)*(1.15-.6*np.hypot(rad[0],rad[2])/HR); v=np.array([u[0]*sp*.22+rad[0]*.05,(u[1]*sp*.22 if inw else -r.uniform(.03,.13)),rad[2]*.05+r.uniform(-.01,.045)]); axx=r.normal(size=3); w=r.uniform(.1,.55); d=r.uniform(0,1.6)+ (0 if r.uniform()<.86 else r.uniform(8,46)); fl=1.62 if inw else .04; DEB.append(o)
        def mv(f,c=c,v=v,axx=axx,w=w,d=d,fl=fl,inw=inw):
            t=max(0,f-HIT-d*(1+.6*np.hypot(c[0],c[2]-EZ)))
            if t<=0: return K.M(c)
            if f>=128 and not inw and f<604: pass
            p=c+v*t+[0,0,-.5*.0109*t*t]; A=w*t
            if p[2]<fl:   # one tired bounce, then it lies where it stops
                T=(v[2]+sqrt(max(0,v[2]**2+2*.0109*(c[2]-fl))))/.0109; q=t-T; e=1-exp(-q/9.); p=c+v*[1,1,0]*(T+5*e); p[2]=fl+.03+.10*abs(sin(min(q,14)*pi/14))*(q<14); A=w*T+1.2*e
            p[1]=min(p[1],YB-.35) if inw else p[1]; return K.M(p,K.ax(axx,A))
        K.mover(o,mv)
    PLUG=K.box('plug',(2.0,.02,2.0),mor,0); PLUG.location=(0,.0196,EZ)
    # lath and plaster, broken wider than the brick
    lathm=wood('lath',(.16,.10,.055),(.42,.29,.17),(1.6,14.,14.),.85); pls=K.mat('plaster',lambda t:(lambda n,m:dict(col=t.mix(t.mul(n,.8),(.60,.55,.46),(.38,.33,.26)),ro=.96,nor=t.bump(t.add(n,t.mul(m,.6)),.7,.008)))(t.noise(t.pos(True),5.,6),t.noise(t.pos(True),50.,4)))
    for k in range(66):
        z=EZ-1.5+k*.046+.01; hw=max([abs(x) for x in np.linspace(-1,1,161) if hole(x,z)>-.05]+[0]); 
        for sg in(-1,1):
            e=(hw+.02-r.uniform(0,.26)*(r.uniform()<.6)) if hw else 0; m_=10; X=np.linspace(1.5,e,m_); sag=-.10*r.uniform(.0,1.)*np.clip((hw+.30-X)/.5,0,1)**2*(hw>0); yb=r.uniform(-.02,.10)*np.clip((hw+.25-X)/.4,0,1)**2*(hw>0); V=[]
            for i in range(m_): h=.0175*(1 if i<m_-1 else r.uniform(.15,.5)); V+=[(sg*X[i],WT+yb[i]+a,z+sag[i]+b+(.012*r.normal() if i==m_-1 else 0)) for a,b in((0,-h),(0,h),(.007,h),(.007,-h))]
            K.mesh('lath',V,[(i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j) for i in range(m_-1) for j in range(4)]+[tuple((m_-1)*4+j for j in range(4))],lathm)
    rx=lambda x,z:hole(x*.88,EZ+(z-EZ)*.88)+.05*np.sin(17*x+3)*np.sin(13*z)+.03*np.sin(31*x+z*23); n=170; ax2=np.linspace(-1.5,1.5,n); gx,gz=np.meshgrid(ax2,EZ+ax2); kp=rx(gx,gz)<0; me=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(n-1) for j in range(n-1) if kp[i,j] and kp[i+1,j] and kp[i,j+1] and kp[i+1,j+1]]; o=K.mesh('plas',np.c_[gx.ravel(),np.full(n*n,WT+.012),gz.ravel()],me,pls); sd=o.modifiers.new('s','SOLIDIFY'); sd.thickness=.022
    # ---- the room behind: paper, dado rail, boards, a bed-shaped clean patch where furniture stood
    def paper(t):
        p=t.pos(True); x,y,z=t.xyz(p); n=t.noise(p,1.7,7,.64); m=t.noise(p,11.,5); st=t.ramp(t.m('SINE',t.mul(x,2*pi/.115)),.80,.93); cx=t.m('SUBTRACT',t.m('FRACT',t.mul(x,1/.115)),.75); cz=t.m('SUBTRACT',t.m('FRACT',t.mul(z,1/.16)),.5); rr=t.m('SQRT',t.add(t.mul(cx,cx),t.mul(t.mul(cz,cz),1.9))); an=t.m('ARCTAN2',cz,cx); fl=t.ramp(rr,t.add(.17,t.mul(t.m('SINE',t.mul(an,5.)),.05)) if 0 else .205,.185); pet=t.mul(fl,t.ramp(t.m('SINE',t.add(t.mul(an,5.),t.mul(rr,9.))),-.7,.1)); c=t.mix(n,(.255,.235,.165),(.175,.165,.120)); c=t.mix(t.mul(st,.5),c,(.31,.235,.15)); c=t.mix(t.mul(pet,.75),c,(.36,.150,.095)); c=t.mix(t.mul(t.ramp(n,.52,.80),.6),c,(.115,.082,.050)); soot=t.ramp(z,EZ+.45,EZ+1.25); px=t.m('ABSOLUTE',t.add(x,-PC[0])); pz=t.m('ABSOLUTE',t.add(z,-PC[2])); pat=t.mul(t.ramp(px,PW/2+FB-.004,PW/2+FB-.012),t.ramp(pz,PH/2+FB-.004,PH/2+FB-.012)); fresh=t.mix(t.mul(pet,.85),t.mix(t.mul(st,.6),(.42,.39,.27),(.52,.37,.21)),(.56,.17,.10)); c=t.mix(t.mul(pat,.88),c,fresh); return dict(col=t.mix(t.mul(soot,.6),c,(.06,.050,.040)),ro=.88,nor=t.bump(t.add(t.mul(m,.6),t.mul(pet,.25)),.35,.003))
    wl=K.box('back',(7,.1,2.9),K.mat('paper',paper),0); wl.location=(0,YB+.05,3.05); K.box('flo',(7,ROOM_+.1,.1),wood('flo',(.10,.060,.034),(.24,.15,.085),(8.,1.,1.)),0).location=(0,WT+.05+ROOM_/2,1.55); K.box('cei',(7,ROOM_+.1,.1),pls,0).location=(0,WT+.05+ROOM_/2,4.55)
    for sg in(-1,1): K.box('sw',(.1,ROOM_,2.9),pls,0).location=(sg*2.4,WT+.05+ROOM_/2,3.05)
    rail=wood('rail',(.075,.044,.026),(.17,.105,.062),(1.,9.,9.),.45); K.box('dado',(4.8,.045,.07),rail,.012,3).location=(0,YB-.02,EZ-.78); K.box('skirt',(4.8,.03,.18),rail,.008,2).location=(0,YB-.015,1.69)
    # ---- the photograph, its frame, its wire, and the hook that carries them
    FR=bpy.data.objects.new('fr',None); K.COL.objects.link(FR); ph=K.mat('photo',lambda t:(lambda o:(lambda c,n:dict(col=t.mix(t.mul(t.ramp(t.noise(o,9.,6,.7),.56,.74),.42),t.mix(t.mul(t.ramp(t.noise(o,900.,2),.35,.75),.30),t.mix(.24,c,(.30,.21,.12)),(.055,.040,.026)),(.30,.175,.085)),ro=.62,spec=.25,nor=t.bump(n,.10,.0006)))(t.a('TexImage',{'Vector':t.a('Mapping',{'Vector':o,'Location':(.5,.5,0.),'Scale':(1/PW,1/PH,1.)}).outputs[0]},image=pi_,extension='EXTEND').outputs[0],t.noise(o,60.,4)))(t.pos()))
    o=K.mesh('print',[(-PW/2,-PH/2,0),(PW/2,-PH/2,0),(PW/2,PH/2,0),(-PW/2,PH/2,0)],[(0,1,2,3)],ph); o.rotation_euler=(pi/2,0,0); o.location=PC-[0,0,SAD]; o.parent=FR; K.setv
    def glass(t):
        o=t.pos(); x,y,z=t.xyz(o); d=t.ramp(t.noise(o,14.,7,.72),.46,.80); g=t.add(t.add(x,t.mul(y,.55)),t.mul(K.val(t,'gl',9.),-1.)); st=t.add(t.m('EXPONENT',t.mul(t.mul(g,g),-1/(.020**2))),t.mul(t.m('EXPONENT',t.mul(t.mul(t.add(g,.062),t.add(g,.062)),-1/(.007**2))),.6)); return dict(col=(.62,.55,.44),ro=.9,em=(1.,.86,.64),es=t.mul(st,.62),al=t.add(t.mul(d,.12),t.mul(st,.26)))
    o=K.mesh('glass',[(-PW/2,-PH/2,0),(PW/2,-PH/2,0),(PW/2,PH/2,0),(-PW/2,PH/2,0)],[(0,1,2,3)],K.mat('glass',glass)); o.rotation_euler=(pi/2,0,0); o.location=PC-[0,.006,SAD]; o.parent=FR; o.visible_shadow=False
    gilt=K.mat('gilt',lambda t:(lambda n,g:dict(col=t.mix(t.ramp(n,.50,.70),(.46,.27,.10),(.10,.050,.026)),met=t.m('SUBTRACT',.85,t.mul(t.ramp(n,.50,.70),.8)),ro=t.add(.34,t.mul(g,.25)),nor=t.bump(g,.35,.002)))(t.noise(t.pos(),9.,6),t.noise(t.pos(),50.,4)))
    w_,h_=PW/2,PH/2; prof=[(0,0),(0,.014),(.008,.020),(.016,.019),(.024,.028),(.038,.034),(FB-.004,.026),(FB,.018),(FB,-.012),(0,-.012)]; V=[];m_=len(prof)
    for sx,sz in((-1,-1),(1,-1),(1,1),(-1,1)): V+=[(sx*(w_+a),-b,sz*(h_+a)) for a,b in prof]
    o=K.mesh('frame',V,[(i*m_+j,((i+1)%4)*m_+j,((i+1)%4)*m_+(j+1)%m_,i*m_+(j+1)%m_) for i in range(4) for j in range(m_)],gilt,40); o.location=PC-[0,0,SAD]; o.parent=FR
    brass=K.gold('hook',tone=(.80,.50,.18),dark=(.34,.18,.06),ro=.26,scale=22.,brush=.4,age=.25); hh=.150; s8=hh/8; HX=PC[0]; e=K.emblem('mark',hh,brass,.020,ridge=False); e.location=(HX,YB-.018,SAD-(3.67-4)*s8); HOOKO=e
    # the arch is a grooved saddle: wire round it from tangent to tangent, down to the eyes on the frame
    R=4.33*s8+.0014; ex_=w_+.012; ez_=TOP-SAD-.004; dd=hypot(ex_,ez_); a0=atan2(ez_,ex_)+acos(R/dd); a1=pi-a0; P=[(ex_,-.026,ez_)]+[(R*cos(a),-.018,R*sin(a)) for a in np.linspace(a0,a1,40)]+[(-ex_,-.026,ez_)]; wr=K.mat('wire',lambda t:dict(col=(.34,.27,.18),met=1.,ro=.35,nor=t.bump(t.m('SINE',t.mul(t.add(t.xyz(t.pos())[0],t.mul(t.xyz(t.pos())[2],1.)),2600.)),.10,.0004))); o=K.tube('wire',P,.0011,wr); o.location=(0,YB,0); o.parent=FR
    for sg in(-1,1): o=K.ring('eye',.0060,[(.0014*cos(a),.0014*sin(a)) for a in np.linspace(0,2*pi,8,endpoint=False)],brass,20); o.rotation_euler=(0,pi/2,0); o.location=(sg*ex_,YB-.026,ez_-.004); o.parent=FR
    for z in(-3.3*s8,): b=K.lathe('scr',[(0,.0035),(.0040,.0030),(.0052,.0010),(.0052,0)],brass,24,0); b.rotation_euler=(pi/2,0,0); b.location=(HX,YB-.030,SAD-(3.67-4)*s8+z)
    K.mover(FR,lambda f:K.M(tuple(np.array([HX,0,SAD])+taken(f)),K.ax((0,1,0),sway(f)*(1-sm(780,800,f))+tilt(f))))
    for o in FR.children: o.location[0]-=HX if o.name.startswith(('print','frame','glass')) else 0
    # ---- whoever came back for it
    global AH
    from cast import Actor,clothmat; from figure import nrm,rot
    wool=clothmat(K,'wool',(.055,.075,.120),(.095,.125,.190),weave=2600.)
    G1=PC+np.array([-PW/2-FB+.008,-.022,-.040]); G2=PC+np.array([-.030,-.022,-PH/2-FB+.008])
    def su(b):
        b.slimhands(.86); b.reset((0,0,0),rot((0,0,1),pi-radians(30))); b.fk(); b.loc=b.loc+np.array([-.50,YB-.47,EZ-.06])-(b.j('upperarm01.L')+b.j('upperarm01.R'))/2; b.fk()
        b.pinch('L',G1,nrm((.95,.10,.05)),nrm((.16,.80,.56)),pole=(-.7,-.4,-.9),curl=((26,30,12),(30,34,14),(34,38,18),(40,42,22)),gap=.030); b.arms_L=b.j('wrist.L')-G1
        b.pinch('R',G2,nrm((-.05,.12,.95)),nrm((.62,.74,.10)),pole=(.2,-.5,-1.),curl=((24,28,12),(28,32,14),(32,36,18),(38,40,22)),gap=.030); b.arms_R=b.j('wrist.R')-G2
    from figure import BI
    AH=Actor(K,'elder',1.70,'deep',su,close=True); b=AH.b; AH.h={k:b.G[BI['wrist.'+k]].copy() for k in 'LR'}; AH.g=dict(L=G1,R=G2); AH.b0=(b.R.copy(),b.loc.copy(),b.Rw.copy()); print('grip miss mm',round(b.miss*1000,1)); AH.garment('coat',wool,ease=.018,sleeve=.95,smooth=20,stiff=5.,frames=26,arms=True); AH.body(hide=('spine','pelvis','upperleg','lowerleg','foot','toe','clavicle','shoulder01','breast','head','neck','upperarm'),eyes=False,sub=2)
    # ---- the ball
    st=K.mat('ball',lambda t:(lambda p,n:dict(col=t.mix(t.ramp(n,.44,.66),(.085,.080,.078),(.19,.080,.036)),met=t.m('SUBTRACT',.85,t.mul(t.ramp(n,.44,.66),.7)),ro=t.add(.42,t.mul(n,.3)),nor=t.bump(t.add(t.noise(p,3.,6),t.mul(t.noise(p,16.,5),.5)),.8,.03)))(t.pos(),t.noise(t.pos(),4.,7,.65))); BALL=bpy.data.objects.new('ballr',None); K.COL.objects.link(BALL)
    n=48; V=[];rr=.42
    for i in range(n+1):
        for j in range(2*n): a,b=pi*i/n,pi*j/n; V.append((rr*sin(a)*cos(b),rr*sin(a)*sin(b),rr*cos(a)*1.08))
    o=K.mesh('ball',V,[(i*2*n+j,(i+1)*2*n+j,(i+1)*2*n+(j+1)%(2*n),i*2*n+(j+1)%(2*n)) for i in range(n) for j in range(2*n)],st,180); o.parent=BALL; o=K.ring('shk',.055,[(.017*cos(a),.017*sin(a)) for a in np.linspace(0,2*pi,10,endpoint=False)],st,28); o.rotation_euler=(pi/2,0,0); o.location=(0,0,.50); o.parent=BALL
    for k in range(120): o=K.ring('lk',.040,[(.0105*cos(a),.0105*sin(a)) for a in np.linspace(0,2*pi,8,endpoint=False)],st,18) if k==0 else bpy.data.objects.new('lk',LK.data); (K.COL.objects.link(o) if k else None); LK=o if k==0 else LK; o.scale=(1,1.45,1); o.rotation_euler=(pi/2,0,pi/2*(k%2)); o.location=(0,0,.61+.092*k); o.parent=BALL
    def bmv(f): c=ball(f); return K.M(c,Kq(K,c,f))
    K.mover(BALL,bmv)
    # ---- street, sky, sun
    dirt=K.mat('lot',lambda t:(lambda p:dict(col=t.mix(t.noise(p,1.6,7),(.12,.098,.075),(.30,.25,.19)),ro=.97,nor=t.bump(t.add(t.noise(p,3.,7),t.mul(t.noise(p,22.,5),.4)),.8,.04)))(t.pos(True))); n=90; gx,gy=np.meshgrid(np.linspace(-30,30,n),np.linspace(-34,8,n)); K.mesh('lot',np.c_[gx.ravel(),gy.ravel(),(.06*np.sin(gx*.9+gy)*np.sin(gy*.7)-.05).ravel()],[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(n-1) for j in range(n-1)],dirt,180)
    K.box('nb1',(9,8,8.6),mor,0).location=(-13.6,5.5,4.3); K.box('nb2',(7,8,14.),mor,0).location=(12.,8.5,7.)
    K.area('room',(-1.7,YB-1.5,4.2),(0,YB,EZ),1.2,9,(.80,.86,1.),glossy=False); K.sun('sun',tuple(SD),5.6,(1.,.74,.47),.8)
    K.bakeworld(lambda az,el:np.stack([(np.clip(np.sin(np.clip(el,0,2)),0,1)[...]*b+(1-np.clip(np.sin(np.clip(el,0,2)),0,1))**5*a)*np.where(el>-.02,1,.12)*(.86+.30*fb) for a,b in((.62,.10),(.47,.135),(.33,.20))],-1)*1.15) if 0 else K.bakeworld(sky)
def sky(az,el):
    from kit import fbm2
    c=fbm2(az.shape,5,1.9,3,2.5); h=np.clip(np.sin(np.clip(el,0,2)),0,1); k=(1-h)**4; return np.stack([(b+(a-b)*k)*np.where(el>-.02,1,.12)*(.80+.45*c) for a,b in((.60,.15),(.46,.19),(.34,.25))],-1)*.95
def Kq(K,c,f): 
    d=np.array([0,0,EZ+14.2])-c if f<604 else np.array([c[0],-9.,EZ+16.])-c; from mathutils import Vector; return Vector(tuple(d)).to_track_quat('Z','Y')
def pose(K,f):
    s,a,b=shot(SHOTS,f); g=f>=HIT
    PLUG.hide_render=g
    K.setv('gl',{'through':-.55+.75*(f-330)/150.,'eyes':-.42+.62*(f-636)/116.,'take':-.5+.9*(f-752)/60.}.get(s,9.))
    AH.show(s=='take' and f>764)
    if s=='take' and f>764:
        b_=AH.b; b_.R[:]=AH.b0[0]; b_.Rw=AH.b0[2]; T=taken(f); hk=np.array([PC[0],0,SAD]); q=tilt(f); c_,s_=cos(q),sin(q); b_.loc=AH.b0[1]+T*.72
        for k_,t0,off in(('L',768,np.array([-.20,-.20,-.14])),('R',774,np.array([-.16,-.20,-.24]))):
            g_=AH.g[k_]-hk; g_=np.array([g_[0]*c_+g_[2]*s_,g_[1],-g_[0]*s_+g_[2]*c_])+hk+T; ap=1-sm(t0,t0+24,f); w_=getattr(b_,'arms_'+k_); b_.arm(k_,g_+w_+off*ap,pole=(-.7,-.4,-.9) if k_=='L' else (.2,-.5,-1.),hand=AH.h[k_])
        AH.pose()
    for o in DEB: o.hide_render=False
    for o in BALL.children: o.hide_render=False; o.visible_camera=not(s in('eyes','through','hang','take'))
def score(M):
    """A wall comes down in concert drums and rubble. The cable is a gourd scraped slowly. The photograph is somebody's hand: a nail going in, not evenly, a wire taking the weight, and low single strings on a small harp with long gaps between them, in the dust. The iron comes back slowly, a chain and a drum far off, and it stops for as long as it takes to lift her down."""
    import real as R
    q=np.random.default_rng(10); P=lambda x,f,g,pan=0,w=.35:M.put(x,f,g,pan,w); OC='Ocarina, Small'
    P(R.hit('Bass Drum 1','_v7_rr1',-9,0,2.0),HIT,1.35,0,.45); P(R.hit('Cajon','hit1_fff',-12,0,.9),HIT,1.1,.1,.35); P(R.hit('Cajon','hit1_fff',-19,1,.9,None,600),HIT+1.3,1.0,-.2,.35); P(R.hit('Cajon','hit2_f',-9,1,.6),HIT+4.5,.6,.25,.4)
    for f,s_,g in((HIT+.4,-20,1.25),(HIT+9,-17,.85),(HIT+21,-22,.80),(HIT+40,-19,.55)): P(M.bp(R.hit('Bass Drum 1','_v7_rr1',s_,int(f)%2,2.2),22,170),f,g,q.uniform(-.2,.2),.35)      # the weight of it, before the bricks
    u=M.tt(3.4); P(M.bp(q.normal(size=len(u)),38,210)*np.interp(u,[0,.06,.5,1.6,3.4],[0,1,.62,.25,0])*(1+.5*np.interp(u,np.linspace(0,3.4,50),q.normal(size=50))),HIT+.6,.95,0,.3)
    for k in range(26): f=HIT+2+80*q.random()**1.7; P(R.hit('Cajon',('hit1_fff','hit2_f')[k%2],-15+6*q.random(),k,.28,55,900,.18),f,.85*(.4+.6*q.random())*exp(-(f-HIT)/60.),q.uniform(-.7,.7),.4)
    for k in range(64): f=HIT+3+100*q.random()**1.8; P(R.hit(('Cajon','Bass Drum 2','Cajon')[k%3],('hit','hit_','hit2')[k%3],-12+9*q.random(),k,.06+.12*q.random(),90,1500,.05),f,1.15*q.random()**1.2*exp(-(f-HIT)/70.),q.uniform(-.8,.8),.5)      # bricks
    for k in range(46): f=HIT+12+170*q.random()**1.2; P(R.hit('Shaker, Small','',-4+10*q.random(),k,.05,1500,9000,.03),f,.26*q.random(),q.uniform(-.9,.9),.4)      # plaster
    def cable(f,d,s_,g,pan=0.): x=R.hit('Guiro','Slow',s_,int(f)%2,d,110,1500,d*.45); a=int(.25*len(x)); x[:a]*=np.linspace(0,1,a); P(x,f,g,pan,.5)
    cable(34,1.7,-20,1.20,.25); cable(140,2.0,-22,1.05,-.3); cable(604,1.6,-21,.80,.2); cable(716,1.9,-22,.95,-.2);
    for f,s_,g in((196,-15,.62),(232,-17,.70),(279,-13,.55),(331,-16,.66),(392,-18,.72),(421,-14,.50),(462,-17,.66)):      # the rest of the house, settling, further off each time the lens closes
        P(R.hit('Bass Drum 2','hit_',s_+2,int(f)%2,.9,None,300),f,g*1.1,q.uniform(-.5,.5),.65)
        for k in range(7): P(R.hit('Cajon',('hit1','hit2')[k%2],-9+8*q.random(),k,.07,120,1600,.05),f+3+16*q.random(),.30*g*q.random(),q.uniform(-.7,.7),.6)
    cable(258,1.9,-23,.85,.3); cable(366,1.9,-24,.80,-.3)
    def pl(f,n_,g,pan=-.05,d=3.2): P(M.bp(R.note('Folk Harp',n_,'Normal.*v2',d=d,rel=1.4),60,1900),f+q.uniform(-1.5,1.5),g*.62,pan,.42)
    bow=lambda f,n_,d,g:P(M.bp(R.play('Vibraphone',n_,'bowed',d=d,att=.9,rel=1.5,scoop=5,drift=3,swell=.5,breath=0,seed=int(f)),60,700),f,g,.1,.5)      # under the strings only, never on top
    for f,n_,g in((250,'D2',.60),(322,'A1',.56),(402,'F2',.56),(470,'D2',.50)): pl(f,n_,g)      # in through the hole, one string at a time
    # somebody hung it level: two blows, a look, one more, and the wire takes the weight
    for f,g,t in((496,.90,0),(506,1.05,-1),(526,.72,1),(533,.50,2)): P(R.hit('Cajon','hit1_fff',-3+t,int(f)%2,.16,110,2600,.11),f,g,.12,.42); P(R.hit('Bass Drum 2','hit_',-4,int(f)%2,.20,None,420,.12),f,.5*g,.1,.35)
    P(R.hit('Guiro','Slow',-9,1,.40,240,1500,.2),535,.22,.15,.4)
    for f,n_,g in((548,'D2',.70),(556,'A2',.40),(600,'C3',.44)): pl(f,n_,g)
    for f,n_,d,g in((120,'A2',6.5,.50),(290,'E3',6.2,.34),(300,'A2',6.3,.50)): P(M.bp(R.shift(R.play('Vibraphone',n_,'bowed',d=d/2,att=1.0,rel=1.2,scoop=4,drift=3,swell=.5,seed=int(f)),-12),38,420),f,g,0,.5)
    bow(548,'A2',4.2,.22)
    for f,n_,g in((648,'A#1',.74),(657,'F2',.44),(690,'D3',.48),(716,'C3',.40)): pl(f,n_,g)      # her eyes
    bow(648,'A2',3.6,.26)
    # the iron, coming back: a chain over a sheave and a slow drum, each a little nearer
    for f,g in((690,.20),(714,.30),(736,.42),(757,.56),(775,.72),(791,.88)): P(R.hit('Bass Drum 1','_v7_rr1',-17,int(f)%2,1.4,None,150,.8),f,g,0,.45); P(R.hit('Ratchet','',-19,int(f)%2,.45,90,1300,.25),f+4,.55*g,.25,.45)
    M.hush(636,647,.12); M.hush(797,803,.06)
    for f,g in((790,.60),(797,.48)): P(R.hit('Cajon','hit2_mp',-6,int(f)%2,.25,None,1500),f,g,.2,.25)      # boots
    P(R.hit('Shaker, Small','',-10,0,.12,500,3000,.08),802,.28,.1,.25); P(R.hit('Cajon','hit2_mp',2,1,.07,200,2600,.05),815,.45,0,.3); P(R.hit('Triangles','Triangle6_HitM_v1',-2,0,.3,None,6000,.25),816,.22,0,.5)      # wire off the hook
    pl(822,'D2',.66); pl(830,'A2',.36)
    for f,g in((864,.42),(879,.66),(892,.86)): P(R.hit('Bass Drum 1','_v7_rr1',-18,int(f)%2,1.2,None,140,.7),f,g,0,.45)
    cable(866,1.1,-23,.95,.15)      # nothing resolves: it is already on its way down
    M.hush(HIT-5,HIT-.4,.45); M.extra=M.nz(260,1400)*((.010)+.030*np.interp(M.F_,[0,20,110,232,700,900],[.3,1,.3,.10,.15,.8]))[:,None]
NT=lambda s:36.7*2**(s/12)
ROOM=(2.2,.55)
if __name__=='__main__': print('eye x offsets from centre, pixels at 1920 tall: painted %s, photographed %s'%tuple([[round(q,2) for q in z] for z in start_checks()]),'lens %.0f to %.0f mm'%(L0,L1))
