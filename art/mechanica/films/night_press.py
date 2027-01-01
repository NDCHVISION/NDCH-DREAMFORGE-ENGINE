"""THE NIGHT PRESS. A roller comes down the sky and lifts a strip of night off it. One man hauls the print. One star did not take, so he puts his thumb there.
Metres. The sky is a hanging sheet of wet ink at y=SK. Three sets, far apart: the roofs (MAIN), a hand's width of wet page (MAC), a window across the street (WIN).
What makes the star: the thumb lifts wet ink AWAY and the pale cloth shows through, so the ridges are light, never a smudge.
The loop: the last shot is the first one with the frame number run on from -78, so the star he made is already hanging beside the next strip."""
import numpy as np,os
from math import *
from clock import *
SK,RC,RR=8.0,1.25,1.25; RY=SK-RC-.02; HW=1.80; PW=2.02
SHOTS=[('drop',0,120),('haul',120,240),('boot',240,300),('haul',300,372),('page',372,462),('press',462,676),('star',676,744),('window',744,832),('again',832,900)]
LOOPX=0
CAPS=[(['Somebody has to','pull the *night.*'],26,112),(['One star','didn\'t *print.*'],384,458,{'y':1555}),(['That one','is *his.*'],690,742,{'y':1555})]
SHUT={'drop':.5,'again':.5,'boot':.5}; BLEND=0
CYC=dict(bounces=5,diffuse=2,trans=4,clamp=8.)
SEED=2029
MO=np.array([120.,0.,0.]); WO=np.array([0.,-160.,0.])      # where the two small sets stand
TOUCH,LIFT,SNAP=548,596,628                                  # the thumb lands, starts to leave, the last thread of ink parts
ZT=17.4                                                      # top edge of the strip
SX,SZ,SR=-4.35,15.8,1.25                                      # the star he made, once it is back in the sky: place and half height
def tl(f): return f-900. if f>=676 else f
def zc(f):
    """height of the roller's axle"""
    t=tl(f)
    if t<=120: return 10.3-.0262*t+.05*max(0.,-82.-t)*sm(-82,-120,t)
    return 7.75-1.15*sm(120,372,t)
def hang(f):
    """how much sheet hangs off the front in the first shot"""
    return max(.05,ZT-zc(f)-pi*RR)
# ---- the haul: where the bar is, where the feet are
def pull(f): return .82-.22*sm(142,170,f)-.22*sm(172,192,f)-.21*sm(196,216,f)-.21*sm(220,240,f)-.19*sm(312,338,f)-.20*sm(338,362,f)
def slip(f): return .20*ss(252,268,f)*(1-ss(284,304,f))
STEPS=dict(L=[(0,.02),(150,.02),(168,-.42),(196,-.42),(214,-.84),(318,-.84),(337,-1.24)],R=[(0,.24),(173,.24),(190,-.20),(221,-.20),(238,-.62),(341,-.62),(360,-1.03)])
def foot(k,f):
    P=STEPS[k]; y=P[-1][1]; z=0.
    for (a,A),(b,B) in zip(P,P[1:]):
        if a<=f<b: t=(f-a)/(b-a); e=t*t*(3-2*t); y=A+(B-A)*e; z=.085*sin(pi*t)*(A!=B); break
    if k=='R': y+=slip(f)
    return y,z
def bar(f):
    y=pull(f); st=.035*sin(f*.9)*exp(-((f-200)/60.)**2)*.25; return np.array([0,y-.52,1.24-.07*sm(120,170,f)-.10*slip(f)/.20+st])
def camera(f):
    s,a,b=shot(SHOTS,f); t=(f-a)/(b-a); w=wob(f)
    if s in('drop','again','star'):
        T=tl(f); e=ss(4,112,T) if T>=0 else 1-ss(-68,0,T); z_=zc(f); near_=np.array([-2.55,2.55,z_-1.05]); nt=np.array([-.55,6.6,z_+.30]); e1=sm(-160,128,T); p=np.array([-.55+.35*e1,-1.6-3.4*e1,1.05]); g=np.array([-.55+.45*e1,5.6,10.4-4.2*e1]); l=24.
        if s!='star': return C(near_*(1-e)+p*e+w*.012,nt*(1-e)+g*e+w*.02,27*(1-e)+l*e)
        q=1-ss(676+8,744+30,f); pc=np.array([SX,SK-4.5,SZ-.62]); tc=np.array([SX,SK,SZ])   # off his print, back over the sky it belongs to
        far=np.array([SX+1.2,-5.4,5.2]); fg=np.array([SX+.35,SK,SZ-1.1]); return C(far*(1-q)+pc*q+w*.012,fg*(1-q)+tc*q,34*(1-q)+50*q)
    if s=='haul' and f>=300: e=sm(300,372,f); k=kicks(f,[(322,.02),(352,.02)],7); return C(np.array([2.75-.20*e,-1.02-.42*e,1.22])+w*.012+k,np.array([.0,-.82-.40*e,1.36])+w*.010,46)
    if s=='haul': e=sm(120,372,f); k=kicks(f,[(262,.03)],8); return C(np.array([-1.75+.35*e,-3.75-.35*e,.72+.08*e])+w*.018+k,np.array([.06,.4,2.10-.14*e])+w*.016,26)
    if s=='boot': k=kicks(f,[(267,.010)],6); return C(np.array([1.02-.10*t,-1.22,.125])+w*.004+k,(.12,-.46+.06*t,.10),42,0,1.18,3.2)
    if s=='page': 
        P=[(-.128,-.022),(-.088,.034),(-.040,.008),(-.004,.001),(0,0),(0,0)]; q=cr(P,ss(-.10,1.05,t)); q=np.array([q[0],q[1],0]); d=.150-.012*sm(.6,1,t); return C(MO+q+np.array([.030,-d*.82,d*.52])+w*.0004,MO+q+[0,.004,0],62,.05*(1-t),float(hypot(d*.98,.03)),7.)
    if s=='press':
        e=sm(462,552,f); u=ss(612,672,f); a0=np.array([-.104+.012*e,.030-.010*e,.036]); a1=np.array([.0,-.0135,.1115]); tg=np.array([.002,-.004,.009+.010*sm(LIFT,SNAP,f)]); tg=tg*(1-u)+np.array([0,0,0])*u; p=a0*(1-u)+a1*u; p[2]+=.030*sin(pi*u); return C(MO+p+w*.0003*(1-u),MO+tg,58-8*u,0,float(np.linalg.norm(p-tg)),8.-2*u)
    e=sm(.15,.9,t); return C(WO+np.array([.13-.10*e,-1.02+.20*e,.03+.04*e])+w*.003,WO+np.array([-.035-.015*e,.15,.115]),50+3*e,0,1.18-.18*e,5.6)
def look(f,x):
    s=x.s; return dict(ex={'page':1.12,'press':1.12,'window':1.05,'boot':1.45}.get(s,1.32),thr=1.15,bloom=.34,tint=(1.,.84,.62),ca=.0006,streak=.05,sharp=.2,lift=(.004,.005,.009))
def glow(f):
    """his star: nothing until the ink leaves, then it comes up through the ridges"""
    return sm(LIFT+4,LIFT+58,f) if f<676 else 1.
def air(f,x):
    s=x.s; r=np.random.default_rng(12)
    if s in('drop','again','haul','star'): x.fog(.0035,.06,-2,60,.8,.5,(.05,.02),(.016,.022,.040),(.10,.075,.05),(-.5,.7,.4),3)
    if s=='boot' and f>262:   # grit and wet thrown by the heel
        m=260; t=f-262; v=np.c_[r.normal(0,.010,m),r.uniform(.0,.030,m),r.uniform(.004,.030,m)]; o=np.c_[r.normal(.16,.03,m),r.normal(-.36,.03,m),np.full(m,.01)]; p=o+v*t+np.c_[0*v[:,0],0*v[:,0],-.5*.0109*np.full(m,t*t)]; k=p[:,2]>0; x.dust(p,p-v,np.tile([.75,.80,1.],(m,1))*k[:,None]*.7,r.uniform(.0006,.0018,m),x.c['foc'],3.)
# ---- the page, as arrays
def path(f):
    """the paper's line in the (y,z) plane and its arclength; s=0 where it leaves the sky"""
    z=zc(f); s=shot(SHOTS,f)[0]
    if s not in('haul','boot'):
        q=np.linspace(-.30,pi,90); h=hang(f); a=np.c_[RY+(RR+.012)*np.cos(q),z+(RR+.012)*np.sin(q)]; u=np.linspace(0,1,120)[1:]; T=tl(f); sw=.10*np.sin(T*.05-u*2.2)*u*min(1,h/3); b=np.c_[a[-1,0]-sw-.16*u*u*min(1,h/4),z-u*h]; n0=90
    else:
        am=radians(140); q=np.linspace(-.30,am,90); a=np.c_[RY+(RR+.012)*np.cos(q),z+(RR+.012)*np.sin(q)]; p0=a[-1]; d0=np.array([-sin(am),cos(am)]); H=bar(f); p1=np.array([H[1],H[2]]); L=np.linalg.norm(p1-p0); t=np.linspace(0,1,120)[1:,None]
        tn=nrm_(p1-p0); sg=.75-.25*sm(306,340,f); d1=nrm_(tn+np.array([-.55,.42])*sg*.6); b=p0*(2*t**3-3*t**2+1)+d0*L*.9*(t**3-2*t**2+t)+p1*(-2*t**3+3*t**2)+d1*L*.8*(t**3-t**2)
    P=np.vstack([a,b]); S=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; return P,S-np.interp(0.,np.linspace(-.30,1e-9,int(90*.30/(.30+(pi if s not in('haul','boot') else radians(140))))+1),S[:int(90*.30/(.30+(pi if s not in('haul','boot') else radians(140))))+1])
def nrm_(v): v=np.asarray(v,float); return v/np.linalg.norm(v)
def page(P,S,u,s,h=0.,f=0.):
    """points on the paper: u across, s along, h above the inked face"""
    y,z=np.interp(s,S,P[:,0]),np.interp(s,S,P[:,1]); e=.03; ty=np.interp(s+e,S,P[:,0])-np.interp(s-e,S,P[:,0]); tz=np.interp(s+e,S,P[:,1])-np.interp(s-e,S,P[:,1]); n=np.hypot(ty,tz)+1e-9; ny,nz=tz/n,-ty/n
    k=np.clip((s-S[89])/(S[-1]-S[89]),0,1); k=k*k*(3-2*k); g=k*(1-k)*4; rip=.055*g*np.sin(2.1*u+1.7*s-f*.16)+.030*g*np.sin(3.9*u-2.6*s+f*.11)+.06*g*(u/PW)**2; return np.stack([u+0*s,y+ny*(h+rip),z+nz*(h+rip)],-1),np.stack([0*s+0*u,ny+0*u,nz+0*u],-1)
CON=[(-4.6,3.3),(-3.0,5.6),(-1.30,3.9),(-.42,5.75),(.62,4.35),(1.30,6.3),(3.1,5.3),(4.5,7.6)]; MISS=4   # across, metres up from the bar; number 4 is the one that did not print
def prints(n=1024):
    """a loop, leaning, with a delta, scars and pores: ridge spacing about .5 mm on a print 17 by 24 mm. 1 = ridge = where the skin carried the ink off"""
    r=np.random.default_rng(5); y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j]; X,Y=x*15.,y*15.
    from scipy.ndimage import gaussian_filter as G
    N=lambda sg:(lambda w:w/w.std())(G(r.normal(size=(n,n)),sg)); w,w2,w3=N(80),N(30),N(9); a=.32; cx=(X+.9)*cos(a)+(Y-1.6)*sin(a); cy=-(X+.9)*sin(a)+(Y-1.6)*cos(a)
    lp=np.hypot(cx*1.22,np.where(cy>0,cy*.95,cy*.20)); ar=6.2+.80*(cy+5.2)+.055*cx*cx   # loop ridges running down and out, arches under them
    low=1/(1+np.exp(-(-(cy+6.2)+.10*np.abs(cx))*1.3)); fld=lp*(1-low)+(-ar+2.*lp*0+9.)*low
    ph=fld*2*pi/.54+w*1.9+w2*.95+w3*.28; v=np.sin(ph); wd=.25+.30*N(60)+.18*w3; pore=G((r.random((n,n))>.9988).astype(float),2.8)*48; rid=np.clip(v*1.35+wd,0,1)*(1-.85*np.clip(pore,0,1))
    sc=np.exp(-((X*.86+Y*.51-2.6+.4*np.sin(Y*.9))/.16)**2)*(np.abs(X-1.5)<4.2)+np.exp(-((X*.2-Y*.98-5.4)/.12)**2)*(np.abs(X+1)<3); rid=rid*(1-np.clip(sc,0,1)*.9)
    e=1-np.hypot(X/8.1,(Y+.2)/11.4)+.045*w+.030*w2; m=np.clip(e*4.5,0,1); pr=N(16); lift=np.clip(.86+.20*pr+.10*w,0.12,1); return np.clip(rid*m*lift,0,1).astype('f4')

def build(K):
    global G_,PAGE,PST,CST,GH,LN,ROT,CAR,AM,AW,AH,BAR,FIL,PAD,CUR,SLATE,HB
    import bpy
    from cast import Actor,clothmat,stand; from figure import BI,rot,eul,nrm; import figure as F
    rng=np.random.default_rng(SEED); G_={}; seen=set()
    def tag(k): new=[o for o in bpy.data.objects if o.name not in seen]; seen.update(o.name for o in new); G_.setdefault(k,[]).extend(new)
    def ink(t,world=True):
        p=t.pos(True) if world else t.a('UVMap').outputs[0]; sc=t.a('Mapping',{'Vector':p,'Scale':(1.,1.,.16)}).outputs[0]; dr=t.noise(sc,2.6,6,.6,.6); st=t.noise(p,38.,3); st2=t.noise(p,9.,4); return dict(col=t.mix(t.ramp(dr,.35,.7),(.0035,.0065,.021),(.009,.017,.052)),ro=t.add(.13,t.mul(st2,.16)),coat=1.,cr=.07,spec=.6,nor=t.bump(t.add(t.mul(dr,1.3),t.add(t.mul(st,.32),t.mul(st2,.35))),.55,.035))
    night=K.mat('night',ink)
    bare=K.mat('bare',lambda t:(lambda p:(lambda w1,w2,n,g:dict(col=t.mix(t.mul(t.ramp(n,.50,.72),.35),t.mix(g,(.47,.46,.43),(.58,.565,.52)),(.17,.20,.29)),ro=.92,nor=t.bump(t.add(t.mul(w1,.5),t.add(t.mul(w2,.5),t.mul(g,.6))),.35,.012)))(t.m('SINE',t.mul(t.xyz(p)[0],210.)),t.m('SINE',t.mul(t.xyz(p)[2],210.)),t.noise(t.a('Mapping',{'Vector':p,'Scale':(3.,1.,.35)}).outputs[0],1.8,6),t.noise(p,3.,5)))(t.pos(True)))
    iron=K.mat('iron',lambda t:(lambda p,n:dict(col=t.mix(t.ramp(n,.5,.72),(.030,.032,.036),(.085,.050,.032)),met=.75,ro=t.add(.30,t.mul(n,.3)),nor=t.bump(t.add(t.noise(p,16.,5),t.mul(n,.4)),.30,.012)))(t.pos(),t.noise(t.pos(),2.1,6))); steel=K.mat('steel',lambda t:dict(col=(.52,.53,.55),met=1.,ro=t.add(.16,t.mul(t.noise(t.a('Mapping',{'Vector':t.pos(),'Scale':(1.,1.,30.)}).outputs[0],2.,5),.22))))
    grease=K.mat('grease',lambda t:dict(col=(.030,.014,.005),ro=.10,coat=1.,cr=.04,nor=t.bump(t.noise(t.pos(),15.,5),.9,.03))); brass=K.gold('brass',tone=(.93,.63,.27),dark=(.50,.30,.11),ro=.34,scale=.35,brush=.15,age=.10); rub=K.mat('rubber',lambda t:dict(col=t.mix(t.noise(t.pos(),5.,5),(.11,.035,.022),(.17,.060,.036)),ro=.55,nor=t.bump(t.noise(t.pos(),40.,4),.3,.006)))
    def disc(lst,m,name):
        V=[];Fc=[]
        for c,n,r in lst:
            n=nrm(n); a=nrm(np.cross(n,[.2,.3,.93])); b=np.cross(n,a); k=len(V); V.append(c+n*r*.42); 
            for rr,h in((.62,.30),(1.,.0)):
                for q in range(12): V.append(c+(a*cos(q*pi/6)+b*sin(q*pi/6))*r*rr+n*r*h)
            Fc+=[(k,k+1+q,k+1+(q+1)%12) for q in range(12)]+[(k+1+q,k+13+q,k+13+(q+1)%12,k+1+(q+1)%12) for q in range(12)]
        K.mesh(name,V,Fc,m,180)

    # ================= MAIN
    zt=lambda t:t.xyz(t.pos(True))[2]
    def strip(t):
        a=ink(t); p=t.pos(True); b=t.mix(t.ramp(t.noise(t.a('Mapping',{'Vector':p,'Scale':(3.,1.,.35)}).outputs[0],1.8,6),.45,.75),(.50,.50,.49),(.20,.23,.31)); n=t.mul(t.m('SUBTRACT',t.noise(p,14.,4),.5),.05); z=t.add(zt(t),n); m=t.mul(t.m('GREATER_THAN',z,K.val(t,'zc',9.)),0.); a.update(col=t.mix(m,a['col'],b),ro=t.a('Mix',{0:m,2:a['ro'],3:.92}).outputs[0],coat=t.m('SUBTRACT',1.,m)); return a
    stripm=K.mat('strip',strip); cy=lambda y:0
    def sheet(x0,x1,z0,z1,m,y=SK,st=.25,wv=1.):
        nx,nz=max(2,int((x1-x0)/st)),max(2,int((z1-z0)/st)); X,Z=np.meshgrid(np.linspace(x0,x1,nx+1),np.linspace(z0,z1,nz+1)); Y=y+wv*.05*np.sin(X*.55)*np.sin(Z*.4+X*.2); return K.mesh('sky',np.c_[X.ravel(),Y.ravel(),Z.ravel()],[(i*(nx+1)+j,i*(nx+1)+j+1,(i+1)*(nx+1)+j+1,(i+1)*(nx+1)+j) for i in range(nz) for j in range(nx)],m,180)
    sheet(-34,-HW,-6,42,night); sheet(HW,34,-6,42,night); sheet(-HW-.02,HW+.02,-6,42,stripm,y=SK+.03,wv=0)
    star=K.mat('star',col=(.80,.88,1.),em=(.72,.83,1.),es=3.6,ro=.2); wet=K.mat('wetstar',col=(.80,.86,1.),em=(.70,.82,1.),es=1.7,ro=.12,coat=1.,cr=.03); line=K.mat('line',col=(.6,.7,.9),em=(.62,.75,1.),es=.55,ro=.4); wline=K.mat('wline',col=(.6,.7,.9),em=(.60,.74,1.),es=.40,ro=.2,coat=.6)
    U=[]
    CH_=[(SX-3.6,SZ+.4),(SX-1.75,SZ+2.5),(SX,SZ),(SX+1.75,SZ+3.1),(SX+1.2,SZ-4.4)]
    for i in range(1100):
        u,z=rng.uniform(-24,-HW-.12),rng.uniform(-4,34); r=.012+.045*rng.random()**7
        if min(hypot(u-a,z-b) for a,b in CH_)<.45 or hypot((u-SX)/1.1,(z-SZ)/1.4)<1: continue
        U.append((np.array([u,SK-.05,z]),(0,-1,0),r))
    U+=[(np.array([a,SK-.05,b]),(0,-1,0),.13) for i,(a,b) in enumerate(CH_) if i!=2]; disc(U,star,'stars')
    for (a,b),(c,d),g0,g1 in ((CH_[0],CH_[1],.3,.3),(CH_[1],CH_[2],.3,1.55),(CH_[2],CH_[3],1.55,.3)): v=nrm(np.array([c-a,0,d-b])); K.tube('chart',[np.array([a,SK-.05,b])+v*g0,np.array([c,SK-.05,d])-v*g1],.014,line,res=2)
    hem=K.mat('hem',col=(.34,.34,.33),ro=.9); hr_=np.random.default_rng(4)
    for x in(-HW-.02,-HW-4.0,-HW-7.98):   # the deckle where one strip was hung beside the next
        z_=np.linspace(-6,42,170); w1=.034+.012*hr_.normal(size=170); w2=.034+.012*hr_.normal(size=170); V=np.r_[np.c_[x-w1,np.full(170,SK-.030),z_],np.c_[x+w2,np.full(170,SK-.030),z_]]; K.mesh('hem',V,[(i,i+1,171+i,170+i) for i in range(169)],hem,180)
    CS=np.c_[rng.uniform(-HW+.06,HW-.06,230),rng.uniform(-4,ZT-.1,230),np.zeros(230)]; PS_=np.c_[rng.uniform(-HW+.06,HW-.06,300),rng.uniform(.5,20,300),.012+.045*rng.random(300)**6]
    ok=[min(hypot(u-a,v-b) for a,b in CON)>.4 for u,v,_ in PS_]; PS_=np.vstack([PS_[ok],[(u,v,.105 if i!=1 else .12) for i,(u,v) in enumerate(CON) if abs(u)<HW and i!=MISS]])
    A8=np.linspace(0,2*pi,10,endpoint=False)
    def dots(name,n,m): return K.mesh(name,np.zeros((n*11,3)),[(k*11,k*11+1+q,k*11+1+(q+1)%10) for k in range(n) for q in range(10)],m)
    CST=(dots('cst',len(CS),star),CS); PST=(dots('pst',len(PS_),wet),PS_)
    # chart lines on the page, and the printed ring where the star should be
    L_=[]; 
    for i,((u0,v0),(u1,v1)) in enumerate(zip(CON,CON[1:])):
        L=hypot(u1-u0,v1-v0); T=np.array([t for t in np.linspace(0,1,70) if t*L>.2 and (1-t)*L>(.2)]); q=np.c_[u0+(u1-u0)*T,v0+(v1-v0)*T]; q=q[np.abs(q[:,0])<HW-.02]
        if len(q)>2: L_.append(q)
    a=np.linspace(0,2*pi,41); L_.append(np.c_[CON[MISS][0]+.13*np.cos(a),CON[MISS][1]+.13*np.sin(a)]); LN=[]
    for q in L_: d=np.gradient(q,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; w_=np.c_[-d[:,1],d[:,0]]*.011; n=len(q); LN.append((K.mesh('ln',np.zeros((2*n,3)),[(j,j+1,n+j+1,n+j) for j in range(n-1)],wline),np.vstack([q-w_,q+w_])))
    # the page itself. Its pattern is measured from the bar, so it travels when he pulls
    nu,ns=64,300; W_=np.linspace(-1,1,nu); ed=np.cumsum(rng.normal(size=(2,ns)),1); ed=ed-np.linspace(0,1,ns)*ed[:,-1:]; ed=.018*ed/ed.std(); 
    def pap(t):
        uv=t.a('UVMap').outputs[0]; x,v,_=t.xyz(uv); n=t.noise(uv,3.,5); f=t.noise(uv,46.,5,.7); dr=t.noise(t.a('Mapping',{'Vector':uv,'Scale':(1.,.16,1.)}).outputs[0],2.6,6,.6,.6); m=t.mul(t.m('LESS_THAN',t.m('ABSOLUTE',x),t.add(HW,t.mul(t.m('SUBTRACT',t.noise(uv,24.,3),.5),.03))),t.m('GREATER_THAN',v,t.add(.34,t.mul(t.m('SUBTRACT',t.noise(uv,20.,3),.5),.05)))); return dict(col=t.mix(m,t.mix(f,(.40,.39,.37),(.54,.53,.50)),t.mix(t.ramp(dr,.35,.7),(.0045,.0085,.028),(.012,.022,.064))),ro=t.a('Mix',{0:m,2:.93,3:.30}).outputs[0],coat=t.mul(m,.35),cr=.10,nor=t.bump(t.add(t.mul(f,.8),t.mul(n,.5)),.35,.006))
    PAGE=K.mesh('page',np.zeros((nu*ns,3)),[(i*nu+j,i*nu+j+1,(i+1)*nu+j+1,(i+1)*nu+j) for i in range(ns-1) for j in range(nu-1)],K.mat('paper',pap),180); PAGE.data.uv_layers.new(name='UVMap'); vi=np.empty(len(PAGE.data.loops),int); PAGE.data.loops.foreach_get('vertex_index',vi); PAGE['q']=0; G_['vi']=vi; G_['ed']=ed; G_['nu']=(nu,ns,W_); md=PAGE.modifiers.new('s','SOLIDIFY'); md.thickness=.016; md.offset=0.
    wood=K.mat('bar',lambda t:(lambda n:dict(col=t.mix(n,(.16,.085,.040),(.34,.20,.10)),ro=.5,nor=t.bump(n,.4,.003)))(t.noise(t.a('Mapping',{'Vector':t.pos(),'Scale':(1.,14.,14.)}).outputs[0],4.,6))); brass=K.gold('brass',tone=(.93,.63,.27),dark=(.50,.30,.11),ro=.34,scale=.35,brush=.15,age=.10)
    BAR=bpy.data.objects.new('BAR',None); K.COL.objects.link(BAR); o=K.lathe('bar',[(0,-2.16),(.021,-2.15),(.023,-2.12),(.023,2.12),(.021,2.15),(0,2.16)],wood,32,.0); o.rotation_euler=(0,pi/2,0); o.parent=BAR
    for sg in(-1,1): o=K.lathe('ferr',[(.024,-.05),(.028,-.045),(.028,.045),(.024,.05)],brass,32,.0); o.rotation_euler=(0,pi/2,0); o.location=(sg*2.06,0,0); o.parent=BAR
    def bmv(f):
        s=shot(SHOTS,f)[0]
        if s in('haul','boot'): return K.M(bar(f))
        P,S=path(f); return K.M((0,P[-1,0],P[-1,1]))
    K.mover(BAR,bmv)
    # ---- the roller, let down on two chains
    steel=K.mat('steel',lambda t:dict(col=(.52,.53,.55),met=1.,ro=t.add(.16,t.mul(t.noise(t.a('Mapping',{'Vector':t.pos(),'Scale':(1.,1.,30.)}).outputs[0],2.,5),.22)))); rub=K.mat('rubber',lambda t:dict(col=t.mix(t.noise(t.pos(),5.,5),(.035,.018,.016),(.075,.034,.026)),ro=.5,nor=t.bump(t.noise(t.pos(),40.,4),.3,.006)))
    ROT=bpy.data.objects.new('ROT',None); CAR=bpy.data.objects.new('CAR',None); K.COL.objects.link(ROT); K.COL.objects.link(CAR)
    def cyl(nm,r,x0,x1,m,n=128,ch=.02,y=0.,z=0.,P=None): o=K.lathe(nm,[(0,x0),(r-ch,x0),(r,x0+ch),(r,x1-ch),(r-ch,x1),(0,x1)],m,n,.0); o.rotation_euler=(0,pi/2,0); o.location=(0,y,z); o.parent=P or ROT; return o
    cyl('drum',RR,-2.12,2.12,rub)
    for k in(-1,1):
        cyl('cap',RR+.05,k*2.15-.07,k*2.15+.07,steel,ch=.03); cyl('hub',.62,k*2.30-.10,k*2.30+.10,iron,ch=.04); cyl('axle',.24,2.0 if k>0 else -3.2,3.2 if k>0 else -2.0,steel)
        for q in range(12): a=q*pi/6; cyl('bolt',.055,k*2.23-.05,k*2.23+.05,steel,12,.01,1.02*cos(a),1.02*sin(a))
        for q in range(8): a=q*pi/4+.2; o=K.tube('spoke',[(k*2.25,.55*cos(a),.55*sin(a)),(k*2.25,1.12*cos(a),1.12*sin(a))],.075,iron); o.parent=ROT
        e=K.emblem('mark',2.5,brass,.22); e.location=(k*2.92,-.06,.50); e.parent=CAR      # the axle lies in the fork, under the arch
        o=K.lathe('bush',[(.25,-.2),(.42,-.2),(.45,-.17),(.45,.17),(.42,.2),(.25,.2)],steel,64,.0); o.rotation_euler=(0,pi/2,0); o.location=(k*2.92,0,0); o.parent=CAR
        lk=None
        for i in range(74):
            if lk is None: lk=o=K.ring('lk',.105,[(.030*cos(a),.030*sin(a)) for a in np.linspace(0,2*pi,10,endpoint=False)],iron,24)
            else: o=bpy.data.objects.new('lk',lk.data); K.COL.objects.link(o)
            o.scale=(1.,1.55,1.); o.rotation_euler=(pi/2,0,pi/2*(i%2)); o.location=(k*2.92,-.06,1.86+i*.262); o.parent=CAR
    K.mover(CAR,lambda f:K.M((0,RY,zc(f)))); K.mover(ROT,lambda f:K.M((0,RY,zc(f)),K.ax((1,0,0),(10.3-zc(f))/RR)))
    slate=K.mat('slate',lambda t:(lambda p,b:dict(col=t.mix(t.noise(p,1.7,5),(.020,.023,.032),(.055,.060,.075)),ro=t.add(.28,t.mul(t.noise(p,6.,4),.4)),nor=t.bump(t.add(b,t.mul(t.noise(p,9.,5),.3)),.6,.03)))(t.pos(),t.a('TexBrick',{'Vector':t.a('Mapping',{'Vector':t.a('UVMap').outputs[0],'Scale':(1.,1.,1.)}).outputs[0],'Scale':3.2,'Mortar Size':.03}).outputs[1])); lead=K.mat('lead',lambda t:dict(col=t.mix(t.noise(t.pos(),1.1,6),(.035,.038,.045),(.095,.10,.11)),ro=t.add(.24,t.mul(t.noise(t.pos(),3.,5),.45)),met=.3,nor=t.bump(t.noise(t.pos(),7.,5),.3,.02))); brick=K.mat('brick',lambda t:(lambda b:dict(col=t.mix(t.noise(t.pos(),4.,5),(.045,.022,.018),(.11,.050,.036)),ro=.9,nor=t.bump(b,.6,.02)))(t.a('TexBrick',{'Vector':t.a('Mapping',{'Vector':t.pos(),'Rotation':(pi/2,0,0)}).outputs[0],'Scale':4.}).outputs[1])); wall=K.mat('walls',lambda t:dict(col=t.mix(t.noise(t.pos(),1.3,5),(.050,.046,.050),(.11,.10,.10)),ro=.95,nor=t.bump(t.noise(t.pos(),12.,5),.3,.02))); win=K.emit('win',(1.,.52,.16),3.4); dark=K.mat('dwin',col=(.008,.010,.016),ro=.06); pot=K.mat('pot',col=(.16,.065,.035),ro=.85)
    K.box('roof',(7.2,9.6,.5),lead,.03,3,org=(0,0,-.25)).location=(0,-.9,0)
    for i in range(9): K.tube('seam',[(-3.6+.9*i,-5.7,.02),(-3.6+.9*i,3.9,.02)],.022,lead)
    for x in(-3.6,3.6): K.box('par',(.22,9.6,.42),wall,.03,3,org=(0,0,.21)).location=(x,-.9,0)
    def house(x,y,w,d,z,h,yaw=0,lit=.12):
        e=bpy.data.objects.new('h',None); K.COL.objects.link(e); e.location=(x,y,0); e.rotation_euler=(0,0,yaw); b=K.box('hb',(w,d,z+12),wall,.02,2,org=(0,0,(z-12)/2)); b.parent=e
        V=[(-w/2-.12,-d/2-.12,z),(w/2+.12,-d/2-.12,z),(w/2+.12,d/2+.12,z),(-w/2-.12,d/2+.12,z),(-w/2-.12,0,z+h),(w/2+.12,0,z+h)]; o=K.mesh('hr',V,[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5)],slate,1); l=o.data.uv_layers.new(name='UVMap'); uv=[]
        for p in o.data.polygons:
            for q in p.vertices: v=V[q]; uv+=[v[0]*.5,(v[2]*1.3+abs(v[1])*.2)*.5]
        l.data.foreach_set('uv',uv); o.parent=e; md=o.modifiers.new('s','SOLIDIFY'); md.thickness=.1
        nx=max(1,int(w/1.15))
        for i in range(nx):
            for zz in (z-1.35,z-3.1):
                m=win if rng.random()<lit*1.6 else dark; o=K.box('w',(.52,.05,.82),m,.0); o.location=(-w/2+(i+.5)*w/nx,-d/2-.01,zz); o.parent=e; f=K.box('wf',(.64,.07,.94),wall,.01,2); f.location=(-w/2+(i+.5)*w/nx,-d/2+.012,zz); f.parent=e
        for q in range(int(rng.integers(1,3))):
            cx=rng.uniform(-w*.38,w*.38); c=K.box('ch',(.62,.44,1.5),brick,.015,2,org=(0,0,.4)); c.location=(cx,d*.12,z+h*.75); c.parent=e; cp=K.box('cc',(.74,.56,.10),wall,.02,2); cp.location=(cx,d*.12,z+h*.75+1.17); cp.parent=e
            for j in(-1,1): p=K.lathe('pt',[(.085,0),(.10,.02),(.075,.30),(.09,.33),(.07,.34),(.055,.05)],pot,20,0); p.location=(cx+j*.15,d*.12,z+h*.75+1.2); p.parent=e
    for x in np.arange(-24,24,3.9):
        for y in (6.0,2.4,-1.4,-5.0):
            if abs(x+rng.uniform(-.3,.3))<5.6 and y<4.8: continue
            if abs(x)<4.0: house(x*.98,6.4,3.4,2.3,-.4+rng.uniform(-.5,.2),1.1,0,.2); break
            house(x+rng.uniform(-.4,.4),y+rng.uniform(-.3,.2),rng.uniform(3.2,3.9),rng.uniform(2.6,3.2),rng.uniform(-1.4,1.3)+.10*(y+5)+.03*abs(x),rng.uniform(1.2,2.2),radians(rng.uniform(-7,7)),.16)
    SLATE=K.box('loose',(.30,.21,.014),slate,.002,2); 
    def sl(f):
        t=max(0.,f-263.); d=.155*t*exp(-t/60.) if t else 0; d=2.9*(1-exp(-t/16.)); z=.010+.055*abs(sin(t*.42))*exp(-t/9.); return K.M((-.05-.62*d,-.17+.36*d,z),K.ax((.10*sin(t*.8)*exp(-t/12.),.12*sin(t*.42)*exp(-t/9.),1.),.35+1.9*(1-exp(-t/13.))+1e-4))
    K.mover(SLATE,sl)
    # ---- his star, back up in the sky
    I=prints(); im=bpy.data.images.new('thumb',1024,1024,float_buffer=False,is_data=True); q=np.ones((1024*1024,4),'f4'); q[:,:3]=I.reshape(-1,1); im.pixels.foreach_set(q.ravel()); im.pack()
    def hist(t): v=t.a('TexImage',{'Vector':t.a('UVMap').outputs[0]},image=im,extension='CLIP').outputs[0]; v=t.xyz(v)[0]; a=ink(t); a.update(col=t.mix(v,a['col'],(1.,.72,.36)),em=t.mix(v,(0,0,0),(1.,.52,.14)),es=1.5,coat=t.m('SUBTRACT',1.,v)); return a
    h=SR*15/11.8; m_=40; gx_,gz_=np.meshgrid(np.linspace(-h,h,m_)+SX,np.linspace(-h,h,m_)+SZ); o=K.mesh('his',np.c_[gx_.ravel(),(SK+.05*np.sin(gx_*.55)*np.sin(gz_*.4+gx_*.2)-.012).ravel(),gz_.ravel()],[(i*m_+j,i*m_+j+1,(i+1)*m_+j+1,(i+1)*m_+j) for i in range(m_-1) for j in range(m_-1)],K.mat('his',hist),180); o.visible_shadow=False; l=o.data.uv_layers.new(name='UVMap'); vi_=np.empty(len(o.data.loops),int); o.data.loops.foreach_get('vertex_index',vi_); l.data.foreach_set('uv',np.c_[(gx_.ravel()-SX+h)/(2*h),(gz_.ravel()-SZ+h)/(2*h)].astype('f4')[vi_].ravel()); G_['his']=[o]; K.point('hisl',(SX,SK-1.0,SZ),70,(1.,.62,.24),.5)
    # ---- the man
    shirt=clothmat(K,'shirt',(.40,.37,.31),(.56,.52,.44)); trous=clothmat(K,'trous',(.035,.033,.034),(.075,.070,.068)); brace=clothmat(K,'brace',(.06,.035,.02),(.10,.06,.035)); lea=K.mat('lea',lambda t:dict(col=t.mix(t.noise(t.pos(),18.,5),(.016,.010,.007),(.045,.027,.017)),ro=t.add(.52,t.mul(t.noise(t.pos(),40.,4),.30)),coat=.04,cr=.5,nor=t.bump(t.noise(t.pos(),60.,5),.35,.002)))
    AM=Actor(K,'printer',1.80,'brown',lambda b:stand(b,0,0,0,180,w=.13)); b=AM.b
    AM.garment('shirt',shirt,ease=.020,smooth=34,hem=.075,sleeve=.90,stiff=2.5,mass=.25,cuffs=False); AM.collar(shirt,h=.024,flare=.05,fall=.35); AM.garment('pants',trous,ease=.036,leg=.95,top=.165); AM.belt(lea,h=.050); AM.boots(lea,shaft=.6); hr=K.mat('hair',col=(.010,.008,.007),ro=.6,sh=.1); AM.b.browlen=.7; AM.b.browfine=1; AM.body(sub=1); AM.coils(hr,N=26000,L=.008,r=.0012,line=-.016,wire=.0001,seed=7)
    HB=dict(an=b.h[BI['foot.L']][2]+.0+D_SOLE()*b.H/1.7,Rf=rot((0,0,1),pi)); haulpose(b,150,first=True); print('bar grip',round(b.miss*1000,1))
    # ---- light on the roofs: one work lamp, the lamps under the press, very little sky
    LK=[K.spot('work',(-5.6,-3.4,3.2),(.3,3.4,5.0),1700,(1.,.72,.45),70,.12,.8),K.area('pagel',(-5.5,-6.5,9.5),(0,1.5,4.2),2.6,210,(.70,.82,1.),glossy=False),K.area('moon',(9,-9,17),(0,5,8),4,1900,(.50,.64,1.),glossy=False),K.area('skyl',(-16,-3,18),(-3,8,9),6,1500,(.46,.62,1.),glossy=False),K.spot('man',(-5.2,-3.9,3.0),(0,-.9,1.1),420,(1.,.76,.50),70,.12,.6),K.spot('bootl',(-1.9,.9,.75),(.12,-.3,.05),150,(1.,.80,.60),46,.10,.6),K.area('bootf',(1.3,-1.7,.7),(.05,-.3,.05),.5,16,(.60,.76,1.),glossy=False),K.spot('facel',(2.3,1.3,1.9),(0,-1.0,1.50),230,(1.,.74,.46),36,.12,.7),K.area('rim',(3.6,3.2,2.6),(0,-.6,1.1),.8,110,(.55,.70,1.),glossy=False)]
    UL=K.area('up',(0,.35,-2.6),(0,0,0),2.2,190,(1.,.66,.36),glossy=False); UL.parent=CAR
    tag('main')
    # ================= MAC: a hand's width of wet page
    def wetpage(t):
        p=t.a('Mapping',{'Vector':t.pos(True),'Location':tuple(-MO)}).outputs[0]; x,y,z=t.xyz(p); M=t.mul; A=t.add; E=lambda d,w:t.ramp(d,w,0.)
        rr=t.m('SQRT',A(M(x,x),M(y,y))); n1=t.noise(p,60.,5,.6); n2=t.noise(p,420.,4,.6); fib=t.noise(t.a('Mapping',{'Vector':p,'Scale':(1.,.12,1.)}).outputs[0],900.,4,.6); weave=A(t.m('SINE',M(x,2*pi/.00062)),t.m('SINE',M(y,2*pi/.00062)))
        dry=t.ramp(A(rr,M(t.m('SUBTRACT',n1,.5),K.val(t,'dn',.03))),K.val(t,'dr0',.30),A(K.val(t,'dr1',.31),.0)); 
        J=t.a('Mapping',{'Vector':p,'Location':(.5,.5,0),'Scale':(1/.030,1/.030,1.)}).outputs[0]; v=t.xyz(t.a('TexImage',{'Vector':J},image=im,extension='CLIP').outputs[0])[0]; v=M(v,K.val(t,'pr',0.))
        cloth=t.mix(M(A(weave,2.),.25),(.46,.45,.43),(.74,.73,.69)); mk=t.a('Attribute',attribute_name='mk').outputs['Fac']; mk=t.ramp(A(mk,M(t.m('SUBTRACT',n2,.5),.35)),.42,.58)
        inkc=t.mix(t.ramp(n1,.35,.7),(.0040,.0080,.030),(.011,.022,.070)); inkd=t.mix(n2,(.018,.024,.045),(.040,.050,.078)); c=t.mix(dry,inkc,inkd); c=t.mix(mk,c,cloth); c=t.mix(v,c,cloth); em=t.mix(mk,(0,0,0),(.050,.070,.105)); em=t.mix(v,em,t.mix(K.val(t,'gl',0.),(.0,.0,.0),(1.6,.86,.26)))
        ro=t.a('Mix',{0:dry,2:A(.045,M(n1,.07)),3:.78}).outputs[0]; ro=t.a('Mix',{0:t.m('MAXIMUM',mk,v),2:ro,3:.85}).outputs[0]; h=A(A(M(n1,.45),M(fib,.05)),A(M(M(n2,dry),.30),M(M(weave,.03),t.m('MAXIMUM',mk,v)))); h=A(h,M(t.m('MAXIMUM',mk,v),-.55)); return dict(col=c,ro=ro,coat=M(t.m('SUBTRACT',1.,dry),t.m('SUBTRACT',1.,t.m('MAXIMUM',mk,v))),cr=.03,em=em,es=1.,nor=t.bump(h,.55,.0007))
    n=700; ax_=np.linspace(-.24,.24,n); X,Y=np.meshgrid(ax_,ax_*1.0+.03); Z=.0010*np.sin(X*31+1)*np.sin(Y*23)*np.clip((np.hypot(X,Y)-.03)/.08,0,1); o=K.mesh('wetp',np.c_[X.ravel(),Y.ravel(),Z.ravel()],[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(n-1) for j in range(n-1)],K.mat('wetpage',wetpage),180); o.location=MO
    mk=np.zeros((n,n)); Q=[(-.205,-.050),(-.128,-.022),(-.088,.034),(-.0,.0),(.070,.052),(.135,.020),(.21,.075)]; px=.48/(n-1); so=lambda d:np.clip(.5-d/(2*px),0,1)
    for i,(a,c) in enumerate(Q):
        d=np.hypot(X-a,Y-c)
        if i!=3: mk=np.maximum(mk,so(d-(.0078 if i!=2 else .0092)))
        else:
            mk=np.maximum(mk,so(np.abs(d-.0175)-.00065))
            for u_ in range(4): an=u_*pi/2; al=X*cos(an)+Y*sin(an); mk=np.maximum(mk,so(np.maximum(np.abs(-X*sin(an)+Y*cos(an))-.00055,np.abs(al-.0215)-.0028)))
        if i+1<len(Q):
            p0,p1=np.array((a,c)),np.array(Q[i+1]); L=np.linalg.norm(p1-p0); dr=(p1-p0)/L; al=(X-a)*dr[0]+(Y-c)*dr[1]; ac=np.abs(-(X-a)*dr[1]+(Y-c)*dr[0]); g0,g1=(.0135 if i!=3 else .0265),(.0135 if i+1!=3 else .0265); mk=np.maximum(mk,so(np.maximum(ac-.0008,np.maximum(g0-al,al-(L-g1)))))
    for _ in range(120): a,c=rng.uniform(-.23,.23),rng.uniform(-.2,.25); r_=.0006+.0022*rng.random()**4; mk=np.maximum(mk,so(np.hypot(X-a,Y-c)-r_)) if hypot(a,c)>.034 else mk
    at=o.data.attributes.new('mk','FLOAT','POINT'); at.data.foreach_set('value',mk.astype('f4').ravel())
    AH=Actor(K,'mason',1.80,'brown',thumbset,close=True); b=AH.b; AH.garment('coat',shirt,ease=.020,sleeve=.86,smooth=20,stiff=4.,frames=24,arms=True); AH.body(hide=('spine','pelvis','upperleg','lowerleg','foot','toe','clavicle','shoulder01','breast','head','neck'),sub=1,eyes=False,more=lambda b:b.v0[:,0]*AHS()<.02); print('thumb miss mm',round(TM['miss']*1000,2))
    # what he carries away with him: ink on the pad
    from cast import handmaps
    nl=handmaps(b)[0]; keep=(nl[:,2]<.55)&(nl[:,0]>-.25)&(nl[:,0]<1.15)&(np.abs(nl[:,2])<4)&((b.v0[:,0]*AHS())>0)&(np.linalg.norm(b.v0-b.h[BI['finger1-3.'+KH]],axis=1)<.045); jh=b.h[BI['finger1-3.'+KH]]; jd=jh-b.h[BI['finger1-2.'+KH]]; keep&=((b.v0-jh)@(jd/np.linalg.norm(jd)))>.004; mp=np.cumsum(keep)-1; fc=[tuple(int(mp[i]) for i in q) for q in F.FACES if all(keep[i] for i in q)]; V=b.verts()
    import bmesh
    PAD=K.mesh('pad',V[keep],fc,K.mat('padink',lambda t:dict(col=t.mix(t.noise(t.pos(),900.,3),(.004,.007,.024),(.014,.022,.060)),ro=.10,coat=1.,cr=.04)),180); AH._add(PAD,V[keep],b.bi[keep],b.bw[keep]); m_=PAD.modifiers.new('d','SUBSURF'); m_.levels=m_.render_levels=4
    # the edge of the ink: the shell dives under the skin where the page never touched it
    q=np.clip(.5+1.5*np.minimum(-.52-nl[keep,2],np.minimum(nl[keep,0]-.12,.95-nl[keep,0])*1.4),0,1); vg=PAD.vertex_groups.new(name='w'); [vg.add([i],float(x),'REPLACE') for i,x in enumerate(q)]
    m_=PAD.modifiers.new('o','DISPLACE'); m_.strength=-.0006; m_.mid_level=0.; m_=PAD.modifiers.new('p','DISPLACE'); m_.strength=.00092; m_.mid_level=0.; m_.vertex_group='w'
    tx=bpy.data.textures.new('ragged','CLOUDS'); tx.noise_scale=.0022; m_=PAD.modifiers.new('r','DISPLACE'); m_.texture=tx; m_.strength=.00025; m_.mid_level=.5
    FIL=[]; fm=K.mat('fil',col=(.006,.010,.034),ro=.06,coat=1.,cr=.02)
    for i in range(5): nn=26; FIL.append(K.mesh('fil',np.zeros((nn*8,3)),[(a*8+q,a*8+(q+1)%8,a*8+8+(q+1)%8,a*8+8+q) for a in range(nn-1) for q in range(8)],fm,180))
    K.area('mk',tuple(MO+[-.12,.50,.16]),tuple(MO),.34,.085,(.42,.60,1.)); K.area('mw',tuple(MO+[-.34,-.02,.12]),tuple(MO+[0,0,.012]),.08,.42,(1.,.74,.46)); K.area('mf',tuple(MO+[.25,-.40,.35]),tuple(MO),.30,.40,(.55,.70,1.),glossy=False)
    tag('mac')
    # ================= WIN: somebody about to shut the curtains
    G_['x']=1
    pl=K.mat('render',lambda t:dict(col=t.mix(t.noise(t.pos(True),6.,6),(.045,.048,.060),(.10,.10,.115)),ro=.95,nor=t.bump(t.add(t.noise(t.pos(True),30.,5),t.mul(t.noise(t.pos(True),5.,4),1.2)),.6,.006))); wd=K.mat('sash',lambda t:dict(col=t.mix(t.noise(t.pos(),20.,5),(.13,.13,.14),(.22,.215,.21)),ro=.55,nor=t.bump(t.noise(t.pos(),40.,4),.3,.002)))
    put=lambda o,p:setattr(o,'location',tuple(WO+np.array(p,float)))
    for sx in(-1,1): put(K.box('wl',(1.6,.24,4.),pl,.0),(sx*(.62+.8),.12,0)); put(K.box('jm',(.07,.12,1.53),wd,.008,2),(sx*.60,.02,0))
    for sz in(-1,1): put(K.box('wl',(1.24,.24,1.4),pl,.0),(0,.12,sz*(.82+.7))); put(K.box('jm',(1.27,.12,.07),wd,.008,2),(0,.02,sz*.80))
    put(K.box('mid',(1.2,.05,.045),wd,.006,2),(0,.05,.28)); put(K.box('cill',(1.44,.22,.07),pl,.01,2),(0,-.06,-.87))
    wp=K.mat('rwall',lambda t:dict(col=t.mix(t.noise(t.pos(True),3.,5),(.30,.20,.11),(.42,.29,.17)),ro=.95)); put(K.box('bk',(3.,.05,3.),wp,0),(0,2.1,0))
    cm=K.mat('curtain',lambda t:dict(col=t.mix(t.noise(t.pos(),7.,5),(.055,.060,.075),(.10,.105,.125)),ro=.9,sh=.4,ss=.12,nor=t.bump(t.noise(t.pos(),320.,3),.3,.002))); CUR=[]
    for sg in(-1,1):
        nn,nz=90,26; j_=np.linspace(0,1,nn); V=[]
        for zz in np.linspace(.86,-.90,nz): V+=list(np.c_[sg*(.40+.03*sin(zz*4)+.34*j_),.22+.030*np.sin(j_*2*pi*6.+.5*sin(zz*4)),np.full(nn,zz)]+WO)
        o=K.mesh('cur',V,[(i*nn+j,i*nn+j+1,(i+1)*nn+j+1,(i+1)*nn+j) for i in range(nz-1) for j in range(nn-1)],cm,180); o.modifiers.new('s','SOLIDIFY').thickness=.003
    nightie=clothmat(K,'nightie',(.36,.38,.42),(.50,.52,.56),weave=900.,bump=.3); global GP
    AW=Actor(K,'girl',1.14,'brown',lambda b:stand(b,WO[0]+.03,WO[1]+.40,WO[2]-.98,0,w=.09),iris=(.05,.026,.012)); b=AW.b; b.slimhands(.9); b.fk(); AW.garment('shirt',nightie,ease=.032,smooth=28,hem=-.10,sleeve=.90,stiff=3.,mass=.25,cuffs=False); AW.collar(nightie,h=.018,flare=.10,fall=.3); AW.garment('pants',nightie,ease=.02,leg=.9,top=.12); AW.b.browfine=1; AW.body(sub=1); AW.hair(K.mat('hairw',lambda t:dict(col=(.014,.010,.008),ro=.6,sh=.15,nor=t.bump(t.noise(t.pos(),150.,4),.9,.006))),vol=.030,noise=.006,scale=46,line=-.052); AW.home=b.snap()
    k='R'; b.curl(k,((62,78,40),(70,84,44),(76,88,46),(80,90,46))); b.curl_thumb(k,-8,4,4); b.fk(); i3,i2=BI['finger1-3.'+k],BI['finger1-2.'+k]; dr=b.h[i3]-b.h[i2]; n,f_=b.palm(k); sd_=nrm(np.cross(f_,n)); d=nrm(dr); a2=nrm(np.cross(d,-sd_+n*.4)); up=nrm(np.cross(d,a2)); GP=dict(d=d,up=up,L=np.linalg.norm(dr)*.95,i3=i3,Rl=b.G[BI['wrist.'+k]].T@b.G[i3],R=[(q,b.R[q].copy()) for q,nm in enumerate(F.BN) if nm.startswith('finger') and nm.endswith('.R')],tg=WO+np.array([-.130,.030,.120]))
    pane=K.mat('pane',col=(.9,.95,1.),ro=.03,trans=1.) if 0 else None
    def mark(t): v=t.xyz(t.a('TexImage',{'Vector':t.a('UVMap').outputs[0]},image=im,extension='CLIP').outputs[0])[0]; return dict(col=(1.,.75,.45),em=(1.,.62,.26),es=2.2,ro=.5,al=t.mul(v,K.val(t,'mk',0.)))
    h=.0135*15/11.8; o=K.mesh('mark_',[(-h,0,-h),(h,0,-h),(h,0,h),(-h,0,h)],[(0,1,2,3)],K.mat('mark_',mark)); o.location=tuple(GP['tg']+[0,-.004,0]); l=o.data.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',np.array([(0,0),(1,0),(1,1),(0,1)],'f4').ravel()); o.visible_shadow=False
    K.area('lampw',tuple(WO+[-.9,1.7,.7]),tuple(WO+[0,.5,0]),.5,5,(.52,.66,1.),glossy=False); G_['wl']=K.area('starl',tuple(WO+[-.75,-1.7,.95]),tuple(WO+[0,.30,.10]),.40,1.,(1.,.60,.24)); K.area('wmoon',tuple(WO+[2.6,-3.,2.4]),tuple(WO),1.2,34,(.45,.62,1.),glossy=False)
    tag('win')
    K.world(lambda t,x,y,z:((.010,.013,.022,1),(.004,.005,.010,1)))
def D_SOLE():
    import dress; return dress.SOLE
KH='R'
def AHS(): return -1 if KH=='R' else 1
TM={}
def thumbset(b):
    """right hand, thumb out, the rest folded away; solve the wrist so the pad comes down flat on the origin"""
    from figure import BI,nrm,rot,frm
    b.slimhands(.90); b.reset((0,0,0),rot((0,0,1),pi)); b.fk(); b.loc=b.loc+MO+np.array([.10,-.44,.30])-b.j('upperarm01.'+KH); b.fk(); k=KH
    b.curl(k,((62,78,40),(70,84,44),(76,88,46),(80,90,46))); b.curl_thumb(k,-8,4,4); b.fk(); i3,i2=BI['finger1-3.'+k],BI['finger1-2.'+k]; h3=b.h[i3]; dr=b.h[i3]-b.h[i2]; n,f=b.palm(k); side=nrm(np.cross(f,n))*(1 if k=='R' else -1); d=nrm(dr); a2=nrm(np.cross(d,-side*1.+n*.4)); up=nrm(np.cross(d,a2)); L=np.linalg.norm(dr)*.95
    TM.update(d=d,up=up,h3=h3,L=L,i3=i3,Rl=b.G[BI['wrist.'+k]].T@b.G[i3]); TM['w']=MO+np.array([.02,-.10,.05]); thumbat(b,0.,0.,it=14); TM['miss']=np.linalg.norm(padpt(b)-MO)
def padpt(b): return b.P[TM['i3']]+b.G[TM['i3']]@(TM['d']*TM['L']*.52-TM['up']*.0088)
def thumbat(b,h,roll,off=(0,0),it=5,tilt=0.):
    from figure import nrm,rot,frm,BI
    k=KH; W=BI['wrist.'+k]; dw=nrm(np.array([-.10,1.,-.30-tilt])); uw=np.array([.0,.30+tilt,1.]); uw=nrm(uw-dw*(uw@dw)); uw=rot(dw,roll)@uw; tgt=MO+np.array([off[0],off[1],h])
    TM['w']=MO+np.array([.008,-.132,.032])+[off[0],off[1],h]
    for _ in range(it):
        Rl=TM['Rl']; Gt=frm(dw,uw)@frm(TM['d'],TM['up']).T; hand=Gt@Rl.T; b.arm(k,TM['w'],pole=(.8,-.5,-.35),hand=hand); b.fk(); TM['w']=TM['w']+(tgt-padpt(b))
    b.fk()
_hp={}
def haulpose(b,f,first=False):
    """he faces the roller and goes backwards: weight behind his heels, arms long, both hands shut round the bar"""
    from figure import BI,rot,eul,nrm
    y=pull(f); H=bar(f); u=b.H/1.7; hv=.35+.65*sm(134,150,f)*(1-.5*sm(160,170,f))+.4*sm(180,196,f)*(1-sm(206,216,f))+.5*sm(306,322,f); hv=min(1.,hv); sl=slip(f)/.20
    fng=_hp.get('fg'); b.reset((0,0,0),HB['Rf'])
    if fng is not None:
        for i,R in fng: b.R[i]=R
    yw=11*(sm(150,166,f)-sm(172,190,f)*2+sm(196,214,f)*2-sm(221,238,f)*2+sm(318,336,f)*2-sm(341,358,f)*2); hv=hv*(1+.10*sin(f*1.9)*(hv>.9)); ln=-10-15*hv-6*sl; b.set(root=(ln,0,1.5*sin(f*.05)-yw*.35),spine05=(-5-3*hv,0,yw*.45),spine04=(-1,0,yw*.35),spine03=(5+3*hv,0,yw*.4),spine02=(8+5*hv,0,yw*.25),neck01=(6+3*hv,0,-yw*.4),neck02=(4,0,-yw*.3),head=(4-9*hv+4*sl,0,-yw*.4+3*sin(f*.21))); b.fk(); hip=(b.j('upperleg01.L')+b.j('upperleg01.R'))/2
    fy={k:foot(k,f) for k in 'LR'}; my=(fy['L'][0]+fy['R'][0])/2; hz=.845*u/1.059-.085*hv-.075*sl; hy=H[1]-.43-.055*hv+.05*sl; Lr=np.linalg.norm(b.h[BI['lowerleg01.L']]-b.h[BI['upperleg01.L']])+np.linalg.norm(b.h[BI['foot.L']]-b.h[BI['lowerleg01.L']])
    for k in 'LR': hz=min(hz,HB['an']+fy[k][1]+sqrt(max(.05,(.975*Lr)**2-(fy[k][0]-hy)**2-.004)))
    b.loc=np.array([.01*sin(f*.07),hy,hz])-hip; b.fk()
    for k,x in(('L',-.15),('R',.15)):
        yy,z=fy[k]; mv=z>.002; sld=sl if k=='R' else 0; b.leg(k,[x,yy,HB['an']+z+.001*sld],pole=(x*.5,1,.35),foot=HB['Rf']@eul((-9*sin(min(1,z/.085)*pi/2) if mv else 0)-2.5*sld,0,8 if k=='L' else -10))
    for k,x in(('L',-.30),('R',.30)):
        hd=(nrm((0,.42,-.90)),nrm((-.06*np.sign(x),.80,.45))); tg=H+np.array([x,0,0]); Hn=b.handrot(k,*hd)
        if first:
            n,fd=b.palm(k); b.curl(k,0.); w=tg+np.array([0,-.085,.030]); b.arm(k,w,pole=(np.sign(x)*.7,-.5,-.9),hand=Hn); sdf=lambda p:hypot(p[1]-H[1],p[2]-H[2])-.026
            m=(b.j('finger3-1.'+k)+b.j('finger2-1.'+k))/2; w=w+tg-m+np.array([0,.012,.030]); b.arm(k,w,pole=(np.sign(x)*.7,-.5,-.9),hand=Hn); b.fk(); b.grasp(k,sdf); b.curl(k,((62,78,46),)*4,thumb=(26,-14,30)); b.fk(); _hp[k]=w-tg; b.miss=abs(sdf(b.tip(k,3))-b._fr())
        else: b.arm(k,tg+_hp[k],pole=(np.sign(x)*.7,-.5,-.9),hand=Hn)
    if first: _hp['fg']=[(i,b.R[i].copy()) for i,nm in enumerate(__import__('figure').BN) if nm.startswith('finger')]
    b.fw=dict(eyeSquint=.25+.55*hv,mouthPress=.25+.25*hv,browDown=.25+.55*hv,jawOpen=.10*hv*(sin(f*.31)>0)); b.fk()
def setco(o,V): o.data.vertices.foreach_set('co',np.asarray(V,'f4').ravel()); o.data.update()
def curt(f): return .40-.255*sm(740,781,f)+.29*ss(792,820,f)
def pose(K,f):
    s,a,b_=shot(SHOTS,f); m=s in('drop','haul','boot','again','star'); T=tl(f)
    for k,on in(('main',m),('mac',s in('page','press')),('win',s=='window')):
        for o in G_[k]: o.hide_render=not on
    if m:
        for o in G_['his']+[o for o in G_['main'] if o.name.startswith('hisl')]: o.hide_render=s in('haul','boot')
        z=zc(f); K.setv('zc',z); P,S=path(f); nu,ns,W_=G_['nu']; s_=np.linspace(S[0],S[-1]-.002,ns)[:,None]; u=W_[None]*PW+np.where(W_[None]>0,G_['ed'][1][:,None],G_['ed'][0][:,None])*np.abs(W_[None])**16
        V,_=page(P,S,u,s_,0.,f); setco(PAGE,V); UV=np.stack([np.broadcast_to(u,V.shape[:2]),np.broadcast_to(S[-1]-s_,V.shape[:2])],-1).reshape(-1,2).astype('f4'); PAGE.data.uv_layers['UVMap'].data.foreach_set('uv',UV[G_['vi']].ravel())
        A_=np.linspace(0,2*pi,10,endpoint=False)
        o,q=CST; r=q[:,2]*(q[:,1]<z-.02); c=np.c_[q[:,0],np.full(len(q),SK-.02),q[:,1]]; V=np.repeat(c[:,None],11,1); V[:,1:,0]+=r[:,None]*np.cos(A_); V[:,1:,2]+=r[:,None]*np.sin(A_); V[:,0,1]-=r*.4; setco(o,V)
        o,q=PST; sv=S[-1]-q[:,1]; r=q[:,2]*(sv>.05); V=[]; c,n=page(P,S,q[:,0],np.maximum(sv,0),.016,f); V=np.zeros((len(q),11,3)); V[:,0]=c+n*(r*.35)[:,None]
        for j,an in enumerate(A_): V[:,j+1]=page(P,S,q[:,0]+r*cos(an),np.maximum(sv+r*sin(an),0),.013,f)[0]
        setco(o,V)
        for o,q in LN: sv=S[-1]-q[:,1]; V,_=page(P,S,q[:,0],np.maximum(sv,.0),.0135,f); V[sv<.05]=V[np.argmax(sv)] if (sv>.05).any() else [0,40,0]; setco(o,V)
        on=s in('haul','boot'); AM.show(on); SLATE.hide_render=not on
        if on: haulpose(AM.b,f); AM.pose()
    if s in('page','press'):
        u=sm(384,496,f); R=.30*(1-u)**1.15+.026; 
        if f>TOUCH: R=.026-.004*sm(TOUCH,LIFT,f)
        K.setv('dr0',R); K.setv('dr1',R+.010+.03*(1-u)); K.setv('dn',.030*(1-u)+.007); K.setv('pr',1. if f>=LIFT else 0.); K.setv('gl',glow(f)*1.0)
        on=s=='press'; AH.show(on and f<668)
        if on:
            t=f; hz=.052*(1-ss(466,506,t))+.0105+.0016*sin(t*.55)*sm(500,510,t); hz=hz*(1-ss(536,TOUCH,t)) if t<TOUCH else 0.; dp=-.0022*sm(TOUCH,TOUCH+14,t)*(1-sm(LIFT-8,LIFT+4,t)); up=.034*ss(LIFT,SNAP+4,t)+.10*sm(SNAP-2,660,t); hz=hz+dp+up; rl=radians(5)*sin((t-560)*.16)*sm(TOUCH,TOUCH+8,t)*(1-sm(LIFT-12,LIFT,t))
            back=sm(SNAP,664,t); thumbat(AH.b,hz,rl,off=(.035*back,-.10*back),it=5,tilt=.0+.35*sm(LIFT,SNAP,t)); AH.pose()
            for o in(AH.bo,PAD):
                n=len(o.data.vertices); v=np.empty(n*3,'f4'); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); lo=v[:,2]<MO[2]+.0002; sq=np.exp(-np.clip(v[:,2]-MO[2],0,1)/.0045)*sm(TOUCH,TOUCH+14,t)*(1-sm(LIFT-6,LIFT+4,t))*(np.hypot(v[:,0]-MO[0],v[:,1]-MO[1])<.022); v[:,0]+=(v[:,0]-MO[0])*.16*sq; v[:,1]+=(v[:,1]-MO[1])*.07*sq; v[lo,2]=MO[2]+.0002; setco(o,v)
            PAD.hide_render=False;   # he has been hauling wet sheets all night: the thumb comes in black (Gemini, Jan 1)
            pp=padpt(AH.b); r=np.random.default_rng(3)
            for i,o in enumerate(FIL):
                br=(SNAP if i==0 else LIFT+[0,9,13,16,20][i]); a0=np.array([0,0,0.]) if i==0 else np.r_[r.uniform(-.005,.005,2),0]; A0=MO+a0; B0=pp+a0*.8; h=B0[2]-A0[2]; nn=26; w=np.linspace(0,1,nn); live=LIFT+1<t; 
                if not live: setco(o,np.tile(MO-[0,0,.05],(nn*8,1))); continue
                if t<br: c=A0+(B0-A0)*w[:,None]; rad=(.00042 if i==0 else .00026)*(.0045/max(.0045,h))**.42*(1+2.4*(np.exp(-w/.06)+np.exp(-(1-w)/.06))); c[:,0]+=.0009*np.sin(w*pi)*sin(t*.5+i)
                else: k=exp(-(t-br)/2.6); c=B0+(A0-B0)*(1-w)[:,None]*(.02+.55*k); rad=np.full(nn,.00030)*(1+1.5*np.exp(-(1-w)/.2)); c[:,0]+=.004*np.sin(w*5+t)*k*(1-w)
                an=np.linspace(0,2*pi,8,endpoint=False); setco(o,(c[:,None]+np.stack([rad[:,None]*np.cos(an),rad[:,None]*np.sin(an),0*rad[:,None]*an],-1)))
    if s=='window':
        from figure import nrm,frm,BI
        import figure as Fg
        t=(f-744)/88.; g=ss(748,766,f); G_['wl'].data.energy=3+30*g; b=AW.b; b.load(AW.home); r_=ss(762,783,f); off=ss(796,812,f); prs=sm(781,786,f)*(1-sm(794,800,f)); K.setv('mk',sm(794,802,f))
        b.set(spine03=(4*r_,0,0),neck01=(-5*g,0,2),neck02=(-4*g,0,2),head=(-15*g+7*sm(776,786,f)*(1-sm(800,812,f)),0,4*g-7*r_*(1-off))); 
        soft=1-prs; b.curl('R',((4+5*soft,6+6*soft,4),(6+7*soft,8+8*soft,5),(8+9*soft,10+10*soft,6),(11+11*soft,13+11*soft,8)),spread=8,thumb=(4,-22,8)); hand=b.handrot('R',nrm((.04,-1.,-.10+.34*(1-r_)+.20*off)),nrm((.10,-.10-.25*off,1.))); tgt=GP['tg']+np.array([.045,.19,-.17])*(1-r_)+np.array([.02,.075,-.045])*off+np.array([0,.0015*prs+.010,0]); wt=tgt+np.array([-.01,.03,-.13])
        for _ in range(8): b.arm('R',wt,pole=(-.8,.3,-1.),hand=hand); b.fk(); wt=wt+tgt-b.tip('R',2)
        b.arm('L',WO+np.array([.19,.30,-.52]),pole=(.8,.3,-.4),hand=b.handrot('L',np.array([0,0,-1.]),np.array([-.2,-1.,0]))); b.curl('L',(10,12,16,20),thumb=(4,-14,6))
        b.fw=dict(eyeWide=.30*g,browInnerUp=.40*g,mouthSmile=.55*sm(798,820,f),jawOpen=.08*g*(1-r_),eyeBlink=max(0,1-abs(f-757)/3.)); b.fk(); AW.pose()

def score(M):
    """A press the size of a street. Its roller is a concert bass drum turned under the hands, uneven, and it never stops while he is pulling. The chain is sticks on the shell of a rope drum. The sheet is a drum of fine shot, tipped. Under it all one bowed string, slowed until it is timber. The print makes one sound: a single plucked string, low, left to ring. The child's finger makes the same one."""
    import real as R
    q=np.random.default_rng(11); SR=M.SR; P=lambda x,f,g,pan=0,w=.3:M.put(x,f,g,pan,w); RS='Snare Drum, Rope Tension'; PS='Psaltery, Bowed and Plucked'; OC='Ocean Drum'
    # the roller: it turns with a flat place in it
    def roll(a,b,g0,g1,gap=10.5):
        f=a; k=0
        while f<b:
            u=(f-a)/(b-a); g=g0+(g1-g0)*u; n=k%5
            P(R.hit('Bass Drum 2','hit_',-17+(n==0)*-2,k%2,.9,None,170,.5),f,g*(1.25 if n==0 else .55+.25*q.random()),.12*np.sin(k),.35)
            if n in(0,3): P(R.hit(RS,'low_ns',-21,k%3,.5,60,900,.3),f+1.,g*.55,-.2+.1*n,.4)
            f+=gap*(1.18 if n==4 else .96)+q.normal()*.5; k+=1
    roll(1,121,.95,.75); roll(122,374,.80,1.0,8.6); roll(376,466,.30,.16,15); roll(678,744,.50,.42,13); roll(746,832,.16,.14,17); roll(832,899,.70,.95)
    # the press keeps time while he pulls: a pawl, its answer, and a small iron tongue that rings on the turn
    f=124; k=0
    while f<370:
        if not 236<f<300:
            n=k%4; P(R.hit('Claves','',(-14,-9,-12,-9)[n],k%2,.09,None,2400,.06),f,(.62,.26,.44,.24)[n],(-.35,.3,-.1,.4)[n],.35)
            if n==0: P(R.hit('Triangles','Triangle6_HitM_v1',-17,(k//4)%2,.5,300,2600,.4),f+.6,.34,.25,.5)
        f+=7.6*(1.10 if k%4==3 else .97)+q.normal()*.25; k+=1
    for a,b,g in((0,120,1.),(832,898,1.)):
        k=a+2; i=0
        while k<b: P(R.hit(RS,'sidestick|_stick_',-11+(i%3),i,.28,None,3600),k,(.62,.38,.50)[i%3]*g,(-.5,.45,-.1)[i%3],.5); k+=9.5+q.uniform(-2.2,2.2); i+=1
    def sheet(f,d,g,s_=-8,n=0,hi=4200): x=R.hit(OC,'Sus_',s_,n,None,90,hi); a=int(q.integers(0,max(1,len(x)-int(d*SR)-10))); y=x[a:a+int(d*SR)].copy(); u=np.linspace(0,1,len(y)); P(y*np.sin(pi*u)**.9,f,g,0,.4)
    sheet(0,4.,1.0,-11); sheet(828,2.8,1.0,-12,1)
    # timber: one bowed string two octaves down, only when something takes weight
    def groan(f,n_,d,g,sc_=45): x=R.play(PS,R.midi(n_)-0,'LongBow',d=d,att=.30,rel=.6,scoop=sc_,drift=22,swell=.7,seed=int(f)); x=R.shift(x,-22); P(M.bp(x,34,330),f,g*.50,q.uniform(-.25,.25),.4)
    for f,n_,d,g in((2,'D4',.9,.75),(62,'C4',.8,.60),(134,'D4',.55,1.0),(178,'C4',.55,1.0),(300,'D4',.60,1.15),(834,'D4',.55,.8)): groan(f,n_,d,g)
    for f,g in((136,.95),(182,.95),(302,1.15)): sheet(f,1.5,g*.55,-13,int(f)%3,1700); P(R.hit('Bass Drum 1','_v7',-9,0,1.6,None,200,.9),f+12,1.0*g,0,.35)
    for f,g in((168,.62),(190,.66),(214,.62),(238,.66),(337,.74),(360,.70)): P(R.hit('Cajon','hit2_mp',-10,int(f)%2,.3,None,1000),f,g,q.uniform(-.2,.2),.3)
    P(R.hit('Guiro','Fast',-12,0,.5,140,1700),252,.85,-.1,.25); P(R.hit('Cajon','hit1_fff',-12,0,.6,None,800),267,1.1,0,.3)
    for i,(f,g) in enumerate(((264,.50),(270,.38),(275,.27),(281,.20),(287,.12))): P(R.hit(RS,'sidestick',-1+2*i,i,.10,300),f,g,-.2-.1*i,.5)
    for k in range(22): P(R.hit('Cabasa','Hit',-2+4*q.random(),q.integers(2),.04,1200,6000),384+120*q.random()**.8,.13*q.random(),q.uniform(-.7,.7),.3)
    # his thumb
    M.hush(520,TOUCH-1,.4); P(R.hit('Bass Drum 1','_v7',-12,0,2.2,None,150,1.4),TOUCH,1.25,0,.35); P(R.hit(RS,'low_ns.*vl1',-17,0,.9,None,420),TOUCH+.5,.8,0,.3)
    sheet(LIFT,1.1,.40,0,2,3600); P(R.hit('Claves','',-15,1,.10,None,2200,.07),SNAP,.55,0,.5)
    ring=lambda f,n_,g,pan=0,dn=-12:P(M.bp(R.shift(R.note(PS,n_,"Pluck",d=3.4,rel=1.6),dn),50,2600),f,g,pan,.7)
    for f,n_,d,g in((SNAP+4,'D3',3.2,.32),(SNAP+16,'A3',3.0,.26),(SNAP+34,'F#4',2.6,.18),(678,'D3',2.2,.30),(786,'A3',1.8,.30),(788,'D3',2.0,.30)): P(M.bp(R.play(PS,n_,'LongBow',d=d,att=.7,rel=1.3,scoop=12,drift=8,swell=.7,seed=int(f)),80,1050),f,g*1.1,q.uniform(-.3,.3),.6)      # the same strings, bowed this time, because it worked
    ring(SNAP+6,'D4',.95); ring(678,'D4',.80,-.1); ring(678.6,'A4',.34,.1)
    u=M.tt(.8); P(M.bp(q.normal(size=len(u)),420,2000)*np.sin(pi*u/.8)**2,752,.07,.1,.1)
    ring(785,'D4',.85,.1); P(R.hit('Claves','',-9,0,.05,None,2600,.03),784.6,.24,.1,.25); ring(812,'A4',.40,.15)
    M.extra=M.nz(120,700)*(.008+.020*np.interp(M.F_,[0,120,372,540,676,900],[.8,1.,.10,.05,.6,.8]))[:,None]
NT=lambda s:36.7*2**(s/12)
ROOM=(2.4,.55)
