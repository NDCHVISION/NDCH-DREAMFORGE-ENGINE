"""THE LAST ROW. A small girl in the back row stands on her chair to see, and everyone ahead stands too. She lies back over the seat, and there in the polished floor, under all of them, is the whole show. The child beside her can't see either. There is room for two.
Metres. The floor is not drawn as a reflection: the hall is hung a second time below it, exactly mirrored, so whatever can be seen in the floor is what a mirror there would really show from her eye.
The mark is the brace under the folding seat: its foot stands on the cross bar and its arch carries the seat."""
import numpy as np,os
from math import *
from clock import *
import ll
RP=.82; SX=.58; STG=.40; DY_=9.6; DX=0.; SEAT=.45; DH=.80   # rows, places, stage, drum, seat, drum skin above the boards
SHOTS=[('rise',0,100),('side',100,196),('hang',196,268),('pov',268,440),('her',440,530),('tap',530,640),('two',640,800),('last',800,900)]
X2_=.52      # the seat next to hers
LOOPX=6
CAPS=[(['She stood up','to *see.*'],6,48,{'y':470}),(['So did','*everybody.*'],54,98,{'y':470}),(['There was room','for *two.*'],712,794,{'y':1430})]
BLEND=0; CYC=dict(bounces=2,diffuse=1)
HITS=[14+60*i+g for i in range(15) for g in(0,20,30,40)]      # it never stops, so the end runs straight into the beginning
LAST=900
UP=(20,64)      # the wave of standing: front rows first by a breath, the row ahead of her last
def camera(f):
    s,a,b=shot(SHOTS,f); t=(f-a)/(b-a); w=wob(f)*.004
    if s=='rise': e=sm(0,24,f); q=sm(24,98,f); return C((.52-.10*e+w[0],-2.15-.25*q,1.42+.24*e-.10*q+w[2]),(.03,6.0,1.42+.12*e-.10*q),33)
    if s=='side': return C((-2.75+.35*t,-1.55+.1*t,1.22-.22*t+w[2]),(.18,1.10-.25*t,1.02-.14*t),31)
    if s=='side2': return C((-2.35+.28*t,-1.62+.06*t,1.16-.06*t+w[2]),(.16,.70,.90-.03*t),33)
    if s=='pov':
        r=pi*ss(338,392,f); p=ss(268,306,f); zoom=lerp([34],[92],sm(300,436,f))[0]   # her eyes drop to the boards at her feet, then run up them to the light
        return C((.02+w[0]*.6,.46+.04*p,.405+w[2]*.5),(.03,lerp([1.6],[DY_*.55],p)[0],lerp([-.10],[-.44],p)[0]),zoom,r)
    if s=='hang': return C((-2.15+.20*t+w[0],-1.10+.08*t,.92-.06*t+w[2]),(.10,.12,.62),34)
    if s=='her': return C((.12-.08*t+w[0]*.4,.90-.06*t,.235+w[2]*.3),(.0,.22,.315),34)
    if s=='tap': e=sm(0,1,t); return C((.40-.05*e+w[0],1.34-.05*e,.50+w[2]),(.25,.12,.47),25)
    if s=='two': e=sm(0,1,t); return C((.26+w[0],1.24-.09*e,.285+w[2]),(.26,.18,.225),25)
    e=sm(0,1,t); return C((.30+.16*e+w[0],-2.05-.10*e,1.12+.30*e+w[2]),(.18-.10*e,3.0+2.*e,.98+.30*e),31+2*e)
ST=dict(ground=(.008,.012,.021),S=8.6,ex=1.9,gam=.72,c1=.74,x0=.50,fill=.06,bloom=.5,bt=.45,wav=.004)
def start(): return None
def air(f,x): pass
_e={}
def engrave(f,path,W,H,cap,ca):
    import cv2
    o=ll.load(path); c=camera(f); st=dict(ST); s=shot(SHOTS,f)[0]
    if o['Z'].shape[0]!=H: o={k:cv2.resize(v,(W,H),interpolation=cv2.INTER_NEAREST if k in('ph','Z') else cv2.INTER_LINEAR) for k,v in o.items()}
    d=c['t']-c['p']; d=d/np.linalg.norm(d); r=np.cross(d,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,d); ca_,sa=cos(c['roll']),sin(c['roll']); r,u=r*ca_+u*sa,-r*sa+u*ca_; k=c['lens']/36*H; X,Y=np.meshgrid((np.arange(W)+.5-W/2)/k,(H/2-np.arange(H)-.5)/k)
    D=(d[None,None]+X[...,None]*r+Y[...,None]*u).astype('f4'); Z=np.minimum(o['Z'],60.); wz=c['p'][2]+D[...,2]*Z; tf=np.where(D[...,2]<-1e-4,-c['p'][2]/np.minimum(D[...,2],-1e-4),1e4); R=(wz<-1e-3); fx,fy=c['p'][0]+D[...,0]*tf,c['p'][1]+D[...,1]*tf
    ph=o['ph']; ph[...,2]+=1000*R   # the edge between a thing and its reflection is an edge
    cs=np.abs(D[...,2])/np.linalg.norm(D,axis=2); fr=.42+.58*np.clip(1-cs,0,1)**2.2; lit=np.where(R,fr*(.62 if s in('rise','side','last','hang') else .95),1.); lit=lit*(np.where(o['Z']<.62,.20,1.) if s=='pov' else 1.); o['img']=o['img']*lit[...,None]; rgb,v,_=ll.draw(o,W,H,st)
    # the boards themselves: long cuts that run to the stage, a joint here and there, parted wherever the reflection is bright
    n=ll._lk(ll.N1,fx*.21,fy*.05); same=R&(tf<60); bd=np.where(same,fx,0).astype('f4'); L=ll.lines(bd*1.0+.0015*n,np.clip((.17+.05*n)*(1-1.5*v),0,.3)*same*np.exp(-tf*.035),15*H/1920,same); g=np.array([.17,.27,.42],'f4'); rgb=rgb*(1-.55*L[...,None])+g*(L*.50*np.clip(1.15-tf*.05,.2,1))[...,None]
    q=np.abs((fx/.115)-np.round(fx/.115))*.115*k/np.maximum(tf,.05); sm_=np.clip(1.1-q,0,1)*same*np.clip(1.3-tf*.10,0,1); rgb=rgb*(1-.75*sm_[...,None])
    return ll.finish(rgb,W,H,f,cap,ca,st)
def sight(rgb,f,c,k,r,u,d,W,H):
    """where her eye can actually get to"""
    import cv2
    def pj(p): q=np.array(p,float)-c['p']; z=q@d; return W/2+k*(q@r)/z,H/2-k*(q@u)/z
    e=EYES(f); a=sm(120,134,f)*(1-sm(168,182,f))
    if a>0:
        x0,y0=pj(e); x1,y1=pj((e[0],RP+.13,e[2]-.03)); n=16; L=np.zeros(rgb.shape[:2],'f4'); [cv2.line(L,(int((x0+(x1-x0)*i/n)*8),int((y0+(y1-y0)*i/n)*8)),(int((x0+(x1-x0)*(i+.55)/n)*8),int((y0+(y1-y0)*(i+.55)/n)*8)),1.,max(1,int(6*H/1920)),cv2.LINE_AA,3) for i in range(int(n*sm(120,134,f)))] ; rgb+=L[...,None]*np.array([1.,.86,.52],'f4')*a
def EYES(f): 
    try: return (G.b.j('eye.L')+G.b.j('eye.R'))/2
    except NameError: return np.array([0,.10,SEAT+1.06])
# ---------------------------------------------------------------- the girl
def g_up(b,q,look=(0,0),reach=0.):
    from cast import stand
    stand(b,0,-.035,SEAT+.012,180,w=.10,crouch=.26*(1-q),lean=16*(1-q)+3,toe=8,look=look)
    from figure import nrm
    for k,sg in(('L',-1),('R',1)): b.arm(k,b.j('upperarm01.'+k)+np.array([sg*.10,.16+.05*q,-.24-.02*q])*(1-reach)+np.array([sg*.13,.02,-.29])*reach,pole=(sg*.6,-.6,-.6),hand=((-sg*(.4+.5*reach),.2*(1-reach),-.8*(1-reach)-.1),(-sg*.3*(1-reach),.95*(1-reach)+.15,-.1-.9*reach)))
    b.fk(); return b
HZ,HT,HC=.050,.05,4
def g_sit(b,bow=0.,sw=0.):
    from cast import stand
    from figure import eul,rot
    b.reset((0,0,0),rot((0,0,1),pi)); b.fk(); hip=(b.j('upperleg01.L')+b.j('upperleg01.R'))/2; b.loc=np.array([0,-.06,SEAT+.090])-hip
    b.set(spine05=(6+16*bow,0,0),spine04=(4+14*bow,0,0),spine03=(4+14*bow,0,0),spine02=(3+10*bow,0,0),neck01=(4+8*bow,0,0),neck02=(4+6*bow,0,0),head=(6+12*bow,0,0)); b.fk()
    for k,sg in(('L',-1),('R',1)): b.leg(k,np.array([sg*.075,.27+.05*sin(sw+(k=='L')*2.4),.17]),pole=(sg*.05,1,.5),foot=rot((0,0,1),pi)@eul(-8,0,0)); b.arm(k,np.array([sg*.165,-.03,SEAT+HZ]),pole=(sg*.8,-.5,.1),hand=((0,0,-1),(sg*.1,1,HT))); b.curl(k,(HC,HC,HC,HC),thumb=(-6,10,0))
    b.fk(); return b
def g_down(b,t):
    """0 standing on the seat, 1 sitting on it: hips go back and down, the feet step off the front edge"""
    from cast import mixpose
    from figure import eul,rot
    if t<=0: return g_up(b,.02,look=(0,6),reach=1.)
    g_up(b,.02,look=(0,6),reach=1.); A=b.snap(); g_sit(b,.10); B=b.snap()
    if t>=1: return b
    # the hips land on the seat while both boots are still on it; only then do the feet go off the front edge, one after the other
    d=sm(0,.50,t); g=sm(.42,1,t); b.load(mixpose(A,B,d)); b.loc=np.array(A[1])*(1-d)+np.array(B[1])*d+np.array([0,-.035*sin(pi*d),0]); b.set(spine05=b.R[BI_('spine05')]@eul(20*sin(pi*d)+10*sin(pi*g),0,0)); b.fk(); an=b.h[BI_('foot.L')][2]+.02
    for k,sg,dl in(('L',-1,.42),('R',1,.56)):
        v=cl((t-dl)/.44); y0=lerp([-.035],[.075],sm(.05,.42,t))[0]; yy=lerp([y0],[.29],sm(0,.55,v))[0]; zz=lerp([SEAT+.012+an+.035*sin(pi*min(1,v/.55))],[.17],sm(.45,1,v))[0]; b.leg(k,np.array([sg*.085,yy,zz]),pole=(sg*.22,.55,1.),foot=rot((0,0,1),pi)@eul(-8*v,0,0))
        q=sm(.12,.50,t); b.arm(k,b.j('wrist.'+k)*(1-q)+np.array([sg*.185,-.03,SEAT+.088])*q,pole=(sg*.8,-.5,.1))
    b.fk(); return b
def BI_(n):
    from figure import BI
    return BI[n]
HIPY,HIPZ=-.090,.113
def g_hang(b,kick=0.,look=0.,arr=0.,inn=''):
    """on her back across the seat, knees over the back rest, head off the front edge: the room is the right way up again"""
    from figure import eul,rot
    b.reset((0,0,0),rot((1,0,0),-pi/2)); b.fk(); hip=(b.j('upperleg01.L')+b.j('upperleg01.R'))/2; b.loc=np.array([0,HIPY+.03*arr,SEAT+HIPZ+.012*arr])-hip   # arr=1: legs still in the air, chin still tucked
    b.set(spine05=(-2+10*arr,0,0),spine03=(-6+18*arr,0,0),spine02=(-10+18*arr,0,0),spine01=(-12+16*arr,0,0),neck01=(-26+34*arr,0,0),neck02=(-20+26*arr,0,2),head=(-30+34*arr,0,3+look)); b.fk()
    for k,sg in(('L',1),('R',-1)):
        t=kick if k=='L' else 0; ak=cl(arr*1.25-(.0 if k=='L' else .25)); b.leg(k,np.array([sg*.088,-.352-.050*t,.545+.014*t]),pole=(sg*.06,-.25,1.),foot=eul(34+10*t,0,-sg*7)); sh=b.j('upperarm01.'+k); b.arm(k,np.array([sg*(.175 if k==inn else .27),.375+.010*(kick-.5),.170]),pole=(sg*1.,-.3,.2),hand=((-sg*.55,-.75,0),(sg*.10,.12,-1.))); b.curl(k,(24,30,36,42),spread=4,thumb=(10,-8,14))
    b.fk(); return b
def g_turn(b,bow,t):
    """sat down, then the idea: she looks round behind her and a hand goes to the back rest"""
    from figure import eul
    g_sit(b,bow); T=t
    for n,a in(('spine05',7),('spine04',7),('spine03',8),('spine02',9),('neck01',12),('neck02',14),('head',18)): b.set(**{n:b.R[BI_(n)]@eul(0,0,a*T)})
    b.fk(); w=b.j('wrist.L').copy(); q=sm(.25,1,t); tg=np.array([-.135,-.205,.800]); b.arm('L',w*(1-q)+tg*q+np.array([-.07,0,.03])*sin(pi*q),pole=(-.9,-.2,-.3),hand=(np.array([0,-.25*q,-1.]),np.array([-.1+.3*q,1.-1.9*q,0.]))); b.curl('L',(4+30*q,)*4,thumb=(-6,10,0)); b.fk(); return b
def g_lower(b,t,inn='',kick=.5,look=0.):
    """t 0: the wrong way round on the seat, knees hooked over the back rest, both hands on the edge of it. t 1: hanging. The hands hold her until her back is down, then let go one at a time."""
    from figure import eul,rot
    if t>=1: return g_hang(b,kick=kick,look=look,inn=inn)
    g_hang(b,kick=kick,look=look,inn=inn); E={k:b.j('wrist.'+k).copy() for k in 'LR'}
    d=cl(t/.56); e=d*d*(3-2*d); th=14+76*e; st=sin(pi*cl((t-.50)/.16)); n_=sm(.40,.74,t); ov=sin(pi*cl((t-.70)/.22))
    b.reset((0,0,0),rot((1,0,0),-radians(th))); b.fk(); hip=(b.j('upperleg01.L')+b.j('upperleg01.R'))/2; b.loc=np.array([0,HIPY,SEAT+.096*(1-e)+HIPZ*e-.006*st])-hip
    L=lambda a,c,q:a+(c-a)*q
    b.set(spine05=(L(10,-2,e),0,0),spine04=(L(8,0,e),0,0),spine03=(L(8,-6,e)-2*st,0,0),spine02=(L(6,-10,e)-3*st,0,0),spine01=(L(4,-12,n_),0,0),neck01=(L(12,-26,n_)-5*ov,0,0),neck02=(L(10,-20,n_)-5*ov,0,2*n_),head=(L(8,-30,n_)-7*ov,0,(3+look)*n_)); b.fk()
    for k,sg,dl in(('L',1,.66),('R',-1,.74)):
        kk=kick if k=='L' else 0; lift=.075*sin(pi*cl(t/.62)); b.leg(k,np.array([sg*.088,-.352-.050*kk-1.1*lift,.545+.014*kk+1.25*lift]),pole=(sg*.06,-.25,1.),foot=eul(34+10*kk-420*lift,0,-sg*7))
        q=ss(dl,dl+.26,t); gr=np.array([sg*.192,-.035+.05*e,SEAT+HZ]); w=gr*(1-q)+E[k]*q+np.array([sg*.09,.05,.0])*sin(pi*q); f0=np.array([sg*.25,-1.,-.05]); f1=np.array([sg*.10,.12,-1.]); m=np.array([sg*.9,.1,-.4])*sin(pi*q)
        b.arm(k,w,pole=(sg*1.,-.1,.25),hand=(np.array([0,0,-1.])*(1-q)+np.array([-sg*.55,-.75,0])*q,f0*(1-q)+f1*q+m)); b.curl(k,(L(14,16,q),L(16,20,q),L(18,26,q),L(20,32,q)),spread=5*q,thumb=(6,-6*q,10))
    b.fk(); return b
def shift(b,x): b.loc=b.loc+np.array([x,0,0]); b.fk(); return b
def tapping(b,f):
    """upside down, one arm out to the next chair: two taps on the knee, and it stays there a moment"""
    from figure import nrm
    g_hang(b,kick=.5,inn='L'); q=ss(536,556,f)*(1-ss(604,628,f)); up=.05*max(0,sin(pi*cl((f-560)/9.)))+.05*max(0,sin(pi*cl((f-572)/9.))); w0=b.j('wrist.L').copy(); t=np.array([X2_-.130,.235,SEAT+.096+up])
    w=w0*(1-q)+t*q+np.array([0,.06,0])*sin(pi*q); b.arm('L',w,pole=(.6,.5,-.6),hand=(np.array([-.55*(1-q)+.12*q,-.75*(1-q),-1.*q]),np.array([.10*(1-q)+1.*q,.12+.05*q,-1.*(1-q)]))); b.curl('L',tuple(c*(1-q)+h*q for c,h in zip((12,14,18,22),(20,22,24,26))),spread=4+6*q,thumb=(6+10*q,-6,8)); b.fk(); return b
def g2_sit(b,f,slump=0.,turn=0.,down=0.):
    """chin low behind all those backs; then a tap on the knee, and he looks round and down"""
    from figure import eul
    g_sit(b,.10+.55*slump,sw=0.); b.set(neck01=b.R[BI_('neck01')]@eul(4*down,0,16*turn),neck02=b.R[BI_('neck02')]@eul(6*down,0,16*turn),head=b.R[BI_('head')]@eul(16*down,0,22*turn),spine02=b.R[BI_('spine02')]@eul(8*down,0,8*turn)); b.fk(); return b
# ---------------------------------------------------------------- everyone else: one set of poses each, shared by all who wear that coat
def rise(b,p,clap=None,tap=None,seed=0):
    from cast import stand
    from figure import eul,rot
    u=b.H/1.7; R=rot((0,0,1),pi); e=p*p*(3-2*p); stand(b,0,0,0,180,w=.070,toe=5); hs=b.j('upperleg01.L')[2]; hipz=lerp([SEAT+.085*u],[hs],e)[0]; hy=lerp([-.40*u],[0.],p**.8)[0]; an=[b.j('foot.L').copy(),b.j('foot.R').copy()]; ln=34*sin(pi*min(1,p*1.05))**1.2*(p<1)+5*(1-p)
    b.reset((0,0,0),R); b.fk(); hip=(b.j('upperleg01.L')+b.j('upperleg01.R'))/2; b.loc=np.array([0,hy-.02,hipz])-hip; b.set(spine05=(ln*.45,0,0),spine04=(ln*.25,0,0),spine03=(ln*.2,0,0),spine02=(ln*.1,0,0),neck01=(-ln*.2,0,0),head=(-ln*.35-4,0,(seed%3-1)*5)); b.fk()
    for i,(k,sg) in enumerate((('L',-1),('R',1))):
        ft=R@eul(0,0,(1 if k=='L' else -1)*5); t=an[i]
        if tap and k=='R': ft=ft@eul(-20*tap,0,0); t=t+[0,-.012*tap,.018*tap]
        b.leg(k,t,pole=(sg*.12,1,.05),foot=ft); kn=b.j('lowerleg01.'+k)
        if clap is None: q0=kn+np.array([-sg*.02,-.06,.085*u]); q1=b.j('upperarm01.'+k)+np.array([sg*.05,.04,-.50*u]); tgt=q0*(1-e)+q1*e; b.arm(k,tgt,pole=(sg*.7,-.7,-.2),hand=(np.array([-sg*.9*e,0,-1.*(1-e)-.05]),np.array([0,1.*(1-e)+.1,-1.*e-.12])))
        else: c=b.j('spine01')+np.array([0,.34*u,.02+.02*(seed%4)]); b.arm(k,c+np.array([sg*(.045+.13*clap),-.09,-.05]),pole=(sg*.9,-.3,-.7),hand=((-sg,.05,0),(0,.75,.65)))
        b.curl(k,(14,18,22,26),thumb=(8,0,12))
    b.fk(); return b
def drummer(b,u1,u2):
    """behind the drum, facing the house, weight low, two sticks"""
    from figure import eul,rot,nrm
    y0=DY_+.78; b.reset((0,0,0)); b.fk(); hip=(b.j('upperleg01.L')+b.j('upperleg01.R'))/2; dip=.015*(u1+u2); b.loc=np.array([DX,y0,STG+.86+dip])-hip; lift=max(u1,u2); b.set(spine05=(9-4*lift,0,0),spine03=(5-3*lift,0,6*(u2-u1)),spine02=(4,0,6*(u2-u1)),neck01=(3,0,0),head=(4-6*lift,0,-5*(u2-u1))); b.fk(); out=[]
    for k,sg in(('L',1),('R',-1)): b.leg(k,np.array([DX+sg*.27,y0-.02,STG+.10]),pole=(sg*.5,-1,.1),foot=eul(0,0,sg*22))
    for k,sg,u in(('L',1,u1),('R',-1,u2)):
        sh=b.j('upperarm01.'+k); hit=np.array([DX+sg*.09,DY_+.02,STG+DH+.018]); d0=nrm(np.array([-sg*.30,-1.,-.16])); d1=nrm(np.array([-sg*.18,.30,1.])); d=nrm(d0*(1-u)+d1*u); g0=hit-d0*.36; g1=sh+np.array([sg*.17,-.14,.34]); g=g0*(1-u)+g1*u+np.array([sg*.05*sin(pi*u),-.08*sin(pi*u),0]); pn=nrm(np.array([-sg*1.,0,-.20])); c=np.cross(pn,d); fg=nrm(c if c@np.array([0,-1.,-.4])>0 else -c); b.arm(k,g-pn*.030-fg*.075,pole=(sg*1.,.5,-.4),hand=(pn,fg)); b.curl(k,(66,70,74,76),thumb=(30,-8,30)); out.append((g-d*.06,g+d*.36))
    b.fk(); return out
def build(K):
    global G,DR,STK,PPL,POS,HEAD
    import bpy
    from cast import Actor,stand,mixpose
    from figure import BI
    import dress as D
    W=bpy.data.collections.new('hall'); K.S.collection.children.link(W); K.COL=W; ll.setup(K); r=np.random.default_rng(14); m=lambda n,**k:ll.mat(K,n,**k)
    gold=(.98,.70,.30); bone=(.60,.50,.38); wood=(.72,.42,.20); red=(.62,.13,.075)
    iron=m('iron',col=(.36,.46,.60),scale=2.,tone=.7); mk=m('mk',col=(1.,.76,.36),a=(.6,.3,.75),b=(.75,-.3,-.6),scale=3.,tone=.95); pan=m('pan',col=(.30,.40,.54),a=(.12,1.,.35),b=(1.,.1,.3),scale=1.6,tone=.75)
    # one folding chair, facing the stage
    def chair():
        o=[]
        def pn(sz,loc,rx=0): q=K.box('p',sz,pan,.012,3); q.location=loc; q.rotation_euler=(rx,0,0); o.append(q)
        pn((.41,.325,.022),(0,-.0375,SEAT)); pn((.40,.020,.125),(0,-.240,.650),-.12)      # a shallow seat: whoever lies back over it has both shoulders past the front edge
        for sg in(-1,1):
            x=sg*.215; o.append(K.tube('l1',[(x,-.250,.755),(x,-.222,.62),(x,-.02,.44),(x,.235,.012)],.0105,iron)); o.append(K.tube('l2',[(x*.93,.085,.432),(x*.93,-.06,.27),(x*.93,-.255,.012)],.0105,iron)); [o.append(K.lathe('ft',[(0,0),(.016,0),(.016,.03),(0,.03)],iron,12,0)) or setattr(o[-1],'location',(xx,yy,0)) for xx,yy in((x,.238),(x*.93,-.258))]
        o.append(K.tube('c1',[(-.20,-.105,.150),(.20,-.105,.150)],.0095,iron)); o.append(K.tube('c2',[(-.215,.175,.09),(.215,.175,.09)],.0085,iron))
        s=(SEAT-.011-.158)/8; e=K.emblem('mark',8*s,mk,.022,ridge=False); e.location=(0,-.07,.158+4*s); e.rotation_euler=(.0,0,pi); o+=[e]+list(e.children); return o
    C0=bpy.data.collections.new('chair'); K.COL=C0; chair(); K.COL=W
    def put(x,y,rz=0.): e=bpy.data.objects.new('ch',None); e.instance_type='COLLECTION'; e.instance_collection=C0; e.location=(x,y,0); e.rotation_euler=(0,0,rz); W.objects.link(e); return e
    put(0,0); put(X2_,0)
    POS=[]
    # ahead of her: long benches, open underneath. Only her own seat is a folding one, put out at the back for one more.
    ben=m('ben',col=(.20,.29,.42),a=(.12,1.,.35),b=(1.,.1,.3),scale=1.3,tone=.75)
    for k in range(1,5):
        y=k*RP; n0=set(bpy.data.objects); K.box('seat',(7.4,.34,.040),ben,.010,3).location=(0,y,SEAT); K.box('bk',(7.4,.022,.13),ben,.008,3).location=(0,y-.20,.80)
        for x in(-3.5,-1.75,1.75,3.5): K.box('bl',(.045,.30,SEAT-.02),ben,.006,2).location=(x,y,(SEAT-.02)/2); K.box('bu',(.045,.030,.42),ben,.006,2).location=(x,y-.18,.64)
        if k==1: global ROW1; ROW1=[o for o in bpy.data.objects if o not in n0]
        for i in range(-6,6): POS.append((k,i,(i+.5)*SX+r.normal()*.010))
    # ---- wardrobe
    kn=lambda n,c,a=(.05,.20,.98),b=(.92,-.35,.25),s=1.25,t=.62:m(n,col=c,a=a,b=b,scale=s,rest=True,tone=t)
    skin=lambda n,c,t:m(n,col=c,a=(.30,.35,.88),b=(.80,-.45,.35),scale=2.6,rest=True,tone=t); hr=m('hair',col=(.34,.38,.46),a=(.9,.35,.45),b=(.2,.9,.4),scale=3.2,tone=.30); lea=m('lea',col=(.34,.40,.50),a=(.25,.92,.42),b=(.9,.1,.5),scale=2.4,tone=.42)
    cfg=[('keeper',1.80,'coat',(.26,.36,.50),(.17,.40)),('woman',1.66,'coat',(.34,.42,.60),(.52,.95)),('elder',1.68,'coat',(.36,.42,.50),(.30,.40)),('novice',1.73,'shirt',(.24,.38,.48),(0,0)),('mason',1.84,'shirt',(.28,.33,.46),(0,0))]
    PPL=[]; dg=lambda:bpy.context.evaluated_depsgraph_get()
    for n,(nm,h,kind,c,(sk,sl)) in enumerate(cfg):
        A=Actor(K,nm,h,'brown',lambda b:stand(b,0,0,0,0,w=.12)); A.skin=skin('sk%d'%n,(.36,.40,.48),.38); cl=kn('cl%d'%n,c); tr=kn('tr%d'%n,(.24,.30,.40),s=1.2,t=.40)
        if kind=='coat': A.garment('coat',cl,ease=.030,skirt=sk+.05,flare=.22,smooth=30,stiff=6.)
        else: A.garment('shirt',cl,ease=.026,smooth=30,hem=-.05,stiff=3.)
        A.collar(cl,h=.034,flare=.15,fall=.3); A.garment('pants',tr,ease=.022,leg=.96,top=-.02); A.boots(lea,shaft=.35); A.hair(hr,vol=.012+.012*(nm=='woman'),noise=.003); A.body(sub=0,eyes=False); objs=[A.bo]+[p[0] for p in A.P]; rest0=None; M={}
        keys=[('r%d'%i,dict(p=i/9)) for i in range(10)]+[('c0',dict(p=1,clap=0.)),('c1',dict(p=1,clap=1.)),('c2',dict(p=1,clap=.45)),('t1',dict(p=1,tap=1.)),('t2',dict(p=1,tap=.5))]
        for key,kw in keys:
            rise(A.b,seed=n,**kw); A.pose(); g=dg(); V=[];F_=[];MI=[];RS=[];mats=[];off=0
            for o in objs:
                me=o.evaluated_get(g).to_mesh(); k_=len(me.vertices); v=np.empty(k_*3,'f4'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); a=me.attributes.get('rest')
                if a and a.domain=='POINT': q=np.empty(k_*3,'f4'); a.data.foreach_get('vector',q); RS.append(q.reshape(-1,3))
                else: RS.append(None)
                lt=len(me.loops); ls=np.empty(lt,'i4'); me.loops.foreach_get('vertex_index',ls); pt=np.empty(len(me.polygons),'i4'); me.polygons.foreach_get('loop_total',pt); mi=np.empty(len(me.polygons),'i4'); me.polygons.foreach_get('material_index',mi); b0=len(mats); mats+=[s.material for s in o.material_slots] or [cl]; V.append(v); F_.append((ls+off,pt)); MI.append(mi+b0); off+=k_; o.evaluated_get(g).to_mesh_clear()
            if rest0 is None: rest0=[v if q is None else None for v,q in zip(V,RS)]
            RS=[q if q is not None else z for q,z in zip(RS,rest0)]; V=np.concatenate(V); ls=np.concatenate([a for a,_ in F_]); pt=np.concatenate([a for _,a in F_]); me=bpy.data.meshes.new(nm+key); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(len(ls)); me.loops.foreach_set('vertex_index',ls); me.polygons.add(len(pt)); me.polygons.foreach_set('loop_start',np.r_[0,np.cumsum(pt)[:-1]].astype('i4')); [me.materials.append(x) for x in mats]; me.polygons.foreach_set('material_index',np.concatenate(MI)); me.polygons.foreach_set('use_smooth',np.ones(len(pt),bool)); at=me.attributes.new('rest','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',np.concatenate(RS).ravel()); me.update(calc_edges=True); M[key]=me
        for o in objs: bpy.data.objects.remove(o,do_unlink=True)
        PPL.append(M)
    global CRW; CRW=[]
    for j,(k,i,x) in enumerate(POS):
        n=(i*2+k*3+(j%7==3))%5; o=bpy.data.objects.new('p',PPL[n]['r0']); W.objects.link(o); o.location=(x,k*RP+.26+r.normal()*.012,0); o.rotation_euler=(0,0,r.normal()*.05); CRW.append((o,n,k,r.uniform(),r.uniform(0,6)))
    # ---- her
    yel=kn('yel',(.98,.74,.20),s=1.9,t=.95); wh=kn('wh',(.62,.72,.88),s=2.2,t=.9); G=Actor(K,'girl',1.14,'brown',lambda b:stand(b,0,0,0,0,w=.12)); G.skin=skin('gsk',(.98,.68,.40),.62); G.garment('coat',yel,ease=.022,skirt=.20,flare=.35,sleeve=.80,smooth=26,stiff=3.); n0_=set(bpy.data.objects); G.collar(wh,h=.026,flare=.35,fall=.5); G.col=[o for o in bpy.data.objects if o not in n0_]; G.garment('pants',wh,ease=.012,leg=.90,top=-.075); G.boots(lea,shaft=.35); G.hair(hr,vol=.030,noise=.006,scale=46,line=-.052); G.body(sub=1,hide=('spine','pelvis','upperleg','lowerleg','foot','toe','clavicle','shoulder01','breast','upperarm'))
    b=G.b; u=b.H/1.7; hc=b.h[BI['head']]; top=b.v0[:,2].max(); PF=[]
    for sg in(-1,1):
        n=22; V=[]; c=np.array([sg*.098,hc[1]+.055,top-.050*u])
        for i in range(n//2+1):
            for j in range(n): p,a=pi*i/(n//2),2*pi*j/n; q=.052*u*1.25*(1+.07*sin(5*a+4*p)); V.append(c+q*np.array([sin(p)*cos(a),sin(p)*sin(a),cos(p)]))
        o=K.mesh('puff',V,[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(n//2) for j in range(n)],hr,180); PF.append((o,np.array(V)))
    G.puffs=PF
    for q in list(G.b.__dict__): pass
    global G2; cb=kn('cb',(.30,.52,.86),s=1.9,t=.92); pb=kn('pb',(.30,.36,.46),s=2.2,t=.8); G2=Actor(K,'girl',1.14,'olive',lambda b:stand(b,0,0,0,0,w=.12)); G2.skin=skin('gsk2',(.98,.76,.52),.66); G2.garment('coat',cb,ease=.022,skirt=.20,flare=.35,sleeve=.80,smooth=26,stiff=3.); n0_=set(bpy.data.objects); G2.collar(pb,h=.026,flare=.35,fall=.5); G2.col=[o for o in bpy.data.objects if o not in n0_]; G2.garment('pants',pb,ease=.018,leg=.90,top=-.02); G2.boots(lea,shaft=.35); G2.hair(hr,vol=.016,noise=.005,scale=46,line=-.052); G2.body(sub=1,hide=('spine','pelvis','upperleg','lowerleg','foot','toe','clavicle','shoulder01','breast','upperarm')); G2.puffs=[]
    # ink for her eyes and brows: the graver leaves the whites bright
    for sl in list(G.bo.material_slots)+list(G2.bo.material_slots):
        if sl.material.name.startswith('eye_'):
            def ex(t,p): 
                e=t.a('Attribute',attribute_name='eyep').outputs['Vector']; x=t.xyz(e); rr=t.m('SQRT',t.add(t.mul(x[0],x[0]),t.mul(x[2],x[2]))); w=t.ramp(rr,.0066,.0072); return dict(tone=t.mix(w,(.01,.01,.01),(1.,1.,1.)),es=t.mul(w,1.1),a=t.mul(rr,9.),b=t.mul(rr,3.))
            sl.material=ll.mat(K,'eyei',col=(1.,.90,.70),extra=ex)
    bi_=m('browi',col=(.05,.03,.02),tone=.01)
    for A_ in(G,G2): A_.brows.data.materials.clear(); A_.brows.data.materials.append(bi_)
    # ---- the stage
    cur=m('cur',col=(.74,.27,.07),a=(1.,.15,.05),b=(.2,.1,1.),scale=1.4,tone=.8); X=np.linspace(-6,6,420); Y=DY_+2.4+.16*np.sin(X*7.5+.6*np.sin(X*2.1))+.05*np.sin(X*17); K.mesh('cur',[(x,y,z) for z in(STG,6.2) for x,y in zip(X,Y)],[(i,i+1,421+i,420+i) for i in range(419)],cur,180)
    K.box('stg',(9.,4.2,STG),m('stg',col=wood,a=(1.,.12,.55),b=(.15,1.,.3),tone=.7),.02,2).location=(0,DY_+.9,STG/2)
    for sg in(-1,1): K.box('wing',(1.7,.5,6),m('wing%d'%sg,col=(.16,.17,.24),a=(1.,.2,.06),b=(.2,.1,1.),tone=.5),.05,2).location=(sg*4.2,DY_-1.0,3.)
    shell=m('shell',col=(.92,.46,.18),a=(.25,.35,.95),b=(1.,.1,.1),scale=1.1,tone=.8); skn=m('skn',col=(1.,.88,.62),ang=False,scale=1.5,tone=1.,extra=lambda t,p:(lambda x:dict(a=t.m('SQRT',t.add(t.mul(x[0],x[0]),t.mul(x[1],x[1]))),b=t.mul(t.m('ARCTAN2',x[1],x[0]),.09)))(t.xyz(p)))
    q=K.lathe('barrel',[(.36,-.62),(.44,-.42),(.470,-.24),(.455,-.06),(.43,.0)],shell,64,0); q.location=(DX,DY_,STG+DH); q=K.lathe('skin',[(0,.004),(.25,.004),(.436,.0),(.446,-.045)],skn,64,0); q.location=(DX,DY_,STG+DH)
    for j in range(26): a=2*pi*j/26; q=K.lathe('tack',[(0,.012),(.012,.008),(.016,0)],iron,8,0); q.rotation_euler=(0,pi/2,a); q.location=(DX+.452*cos(a),DY_+.452*sin(a),STG+DH-.07)
    for j in range(4): a=pi/4+j*pi/2; K.tube('stand',[(DX+.40*cos(a),DY_+.40*sin(a),STG+DH-.40),(DX+.52*cos(a),DY_+.52*sin(a),STG+.01)],.030,pan)
    DR=Actor(K,'worker',1.76,'deep',lambda b:stand(b,0,0,0,0,w=.13)); DR.skin=skin('dsk',(1.,.62,.32),.7); vt=kn('vt',(1.,.80,.44),s=1.6,t=.95); DR.garment('shirt',vt,ease=.024,smooth=30,hem=.05,sleeve=.30,stiff=3.,cuffs=False); DR.garment('pants',kn('dp',(.88,.46,.18),s=1.4,t=.7),ease=.05,leg=.95,top=.12); DR.belt(lea); DR.hair(hr,vol=.02,noise=.004); DR.body(eyes=False)
    STK=[K.tube('stick',[(0,0,-.06),(0,0,.36)],.013,m('stick%d'%i,col=(1.,.85,.55),scale=3.,tone=1.)) for i in(0,1)]
    # ---- light. The floor is there for light, not for the camera; below it hangs the same hall again.
    fl=K.box('floor',(24,30,.02),K.mat('fl',col=(.10,.07,.05),ro=.5),0,org=(0,0,-.012)); fl.location=(0,5,0); W.objects.unlink(fl); K.S.collection.objects.link(fl); fl.visible_camera=False
    wall=m('wall',col=(.42,.30,.20),a=(.35,1.,.62),b=(.1,.8,-.7),scale=.8,tone=.5); [setattr(K.box('w',(.2,22,6),wall,0),'location',(sg*4.9,4,3)) for sg in(-1,1)] if 0 else None
    K.spot('s1',(DX-2.2,DY_-3.6,4.6),(DX,DY_+.3,STG+1.0),1150,(1,1,1),34,.15); K.spot('s2',(DX+2.4,DY_+2.0,4.6),(DX,DY_+.4,STG+1.1),700,(1,1,1),40,.2); K.area('wash',(0,DY_-1.5,5.6),(0,DY_+1.8,1.6),3.,120,(1,1,1)); K.area('back',(0,DY_-.6,3.6),(0,2.,.7),3.4,330,(1,1,1)); K.area('house',(-2.6,-2.4,3.6),(0,1.,.8),1.6,120,(1,1,1)); K.area('low',(.55,.86,.60),(0,.30,.36),.22,5.5,(1,1,1)); K.area('low2',(.20,1.30,.75),(.42,.25,.36),.35,2.6,(1,1,1)); K.area('heel',(0,-1.9,.75),(0,2.6,.15),1.2,60,(1,1,1)); K.world(lambda t,x,y,z:((.006,)*3+(1,),(0,0,0,1)))
    e=bpy.data.objects.new('mirror',None); e.instance_type='COLLECTION'; e.instance_collection=W; e.scale=(1,1,-1); K.S.collection.objects.link(e); K.COL=K.S.collection
def beat(f,ph):
    """0 on the skin, 1 at the top, for the stick whose hits are every other one"""
    u=.18; H=[h for i,h in enumerate(HITS) if i%2==ph]
    for i,h in enumerate(H):
        t=f-h
        if -6<t<=0: u=1-((t+6)/6.)**2.
        elif 0<t<5: u=.16*sin(pi*t/5)+.05*t/5*3.6
    nx=[h for h in H if h-6>=f]
    if u==.18 and nx: u=max(.18,sm(nx[0]-17,nx[0]-7,f)*1.0)
    return float(cl(u)) if f<=LAST+8 else .10
def pose(K,f):
    from mathutils import Vector
    import dress as D
    from figure import BI
    s,a,b=shot(SHOTS,f); b_=G.b
    # the hall gets to its feet, applauds, taps, and sits back down
    for o,n,k,q,ph in CRW:
        up=24+3.*(4-k)+14*q; p=cl((f-up)/20.); 
        key='r%d'%round(9*p)
        if s=='last' and q<.62: c=((f-14)%30+(ph%1.)*2-1)%30.; key='c0' if c<2.5 or c>28.5 else 'c2' if c<7 or c>23 else 'c1'      # on the beat
        o.data=PPL[n][key]; o.hide_render=k==1 and s in('tap','two')
    for o in ROW1: o.hide_render=s in('tap','two')
    # her
    if s=='rise':
        q=sm(-8,16,f); g_up(b_,q*.9,look=(0,-6+18*sm(66,100,f)))
        if f>76: g_up(b_,.9-.35*sm(76,108,f),look=(0,14*sm(70,100,f)))
        b_.fw=dict(eyeWide=.3,browInnerUp=.3)
    elif s=='side':
        if f<122: g_up(b_,.55-.53*sm(102,122,f),look=(0,8),reach=sm(98,116,f))
        elif f<160: g_down(b_,ss(122,160,f))
        else: g_turn(b_,.10+.50*sm(160,172,f)-.45*sm(178,190,f),sm(177,196,f))
    elif s=='tap': tapping(b_,f); b_.fw=dict(mouthSmile=.7,browInnerUp=.3,eyeWide=.1)
    elif s=='two': g_hang(b_,inn='L',kick=.5+.5*sin((f-640)*2*pi/30),look=24*(1-sm(676,704,f))+20*sm(744,764,f)); b_.fw=dict(mouthSmile=.75+.2*sm(744,764,f),eyeSquint=.18,browInnerUp=.12,eyeBlink=max(max(0,1-abs(f-690)/3.),max(0,1-abs(f-754)/3.)))
    elif s=='last': g_hang(b_,inn='L',kick=.5+.5*sin((f-800)*2*pi/30))
    elif s=='pov': g_hang(b_)
    elif s=='hang': g_lower(b_,cl((f-200)/58.),kick=.5+.5*sin((f-560)*2*pi/20)*sm(236,262,f)); b_.fw=dict(browInnerUp=.3,eyeWide=.1,mouthSmile=.1)
    elif s=='her': g_hang(b_,kick=.5+.5*sin((f-560)*2*pi/20),look=5*sin((f-440)*.045)+20*sm(508,526,f)); bl=max(0,1-abs(f-476)/3.); b_.fw=dict(mouthSmile=.80*sm(478,508,f)+.10,eyeWide=.40*(1-sm(476,502,f))+.05,browInnerUp=.45*(1-sm(480,508,f))+.1,eyeSquint=.18*sm(486,514,f),jawOpen=.10*sm(452,462,f)*(1-sm(476,488,f)),eyeBlink=bl)
    c_=G2.b
    if s=='rise': g2_sit(c_,f,slump=.25*sm(56,92,f),turn=-.35+.7*sm(-10,40,f)); c_.fw=dict(browInnerUp=.4)
    elif s in('side','hang','pov','her'): g2_sit(c_,f,slump=.75); c_.fw=dict(browInnerUp=.5,mouthFrown=.4)
    elif s=='tap': lk=ss(576,596,f); g2_sit(c_,f,slump=.75-.45*lk,turn=lk,down=.9*lk); c_.fw=dict(browInnerUp=.6-.3*lk,eyeWide=.35*lk,mouthSmile=.35*sm(604,630,f),mouthFrown=.4*(1-lk))
    elif s=='two':
        g_lower(c_,cl((f-642)/56.),inn='R',kick=.5+.5*sin((f-655)*2*pi/30)*sm(684,706,f),look=6*(1-sm(694,706,f))-20*sm(738,756,f)); c_.fw=dict(eyeWide=.45*sm(668,686,f)*(1-sm(708,730,f)),browInnerUp=.6*(1-sm(704,730,f))+.1,jawOpen=.13*sm(678,690,f)*(1-sm(704,724,f)),mouthSmile=.9*sm(702,732,f),eyeSquint=.2*sm(712,736,f),eyeBlink=max(max(0,1-abs(f-670)/3.),max(0,1-abs(f-734)/3.)))
    else: g_hang(c_,inn='R',kick=.5+.5*sin((f-815)*2*pi/30))
    shift(c_,X2_); G2.show(s!='pov'); [setattr(o,'hide_render',s in('pov','her','two')) for o in G2.col]; G2.pose()
    vis=s!='pov'; G.show(vis); [setattr(o,'hide_render',not vis or s in('her','two')) for o in G.col]; [setattr(o,'hide_render',not vis) for o,_ in G.puffs]; G.pose()
    for o,V in G.puffs: o.data.vertices.foreach_set('co',D.s_carry(b_,BI['head'],V).astype('f4').ravel()); o.data.update()
    st=drummer(DR.b,beat(f,0),beat(f,1)); DR.pose()
    for o,(p,q) in zip(STK,st): v=Vector(tuple(q-p)).normalized(); o.rotation_mode='QUATERNION'; o.rotation_quaternion=v.to_track_quat('Z','X'); o.location=tuple(np.array(p)+np.array(v)*.06)
def score(M):
    """One real concert drum, and where you hear it from. Clear while she stands, a thump in the chest once everybody is up, clear again the moment she finds the floor. A small kalimba is hers; when he joins her there are two. Claps are people. No pad, no drone, no chime."""
    import real as R
    q=np.random.default_rng(3); SR=M.SR; P=lambda x,f,g,pan=0,w=.3:M.put(x,f,g,pan,w); op=lambda f:float(np.interp(f,[0,26,60,268,320,400,530,640,690,800,900],[1.,.9,.16,.12,.45,1.,.80,.75,1.,.9,1.])); K='Kalimba, Kenya'
    for i,h in enumerate(HITS):
        g=op(h); a=i%4==0; cut=170*(6500/170.)**g; P(R.hit('Bass Drum 1','_v7' if a else '_v5',(-2,3)[i%2] if not a else -2,i%2,1.1,None,cut),h,(1.15 if a else .72)*(.62+.38*g),(-.12,.12)[i%2],.25+.35*g)
        if g>.5: P(R.hit('Cajon','hit3_f',(0,2)[i%2],i%2,.10,300,7500),h,.30*g*(1.2 if a else .8),(-.12,.12)[i%2],.4)      # the stick
    # a hall getting up: benches, heels
    for k in range(46): f=22+40*q.random(); P(R.hit('Cajon','hit[12]_(pp|mp)',-9+9*q.random(),q.integers(4),.22,None,1500),f,.22*q.random()+.05,q.uniform(-.8,.8),.3)
    creak=lambda f,s_,g,d=.9:P(R.hit('Guiro','Slow',s_,0,d,120,1100,.3),f,g,.1,.25); thud=lambda f,g,s_=-4,pan=.1:P(R.hit('Cajon','hit2_(mp|pp)',s_,int(f)%2,.3,None,1200),f,g,pan,.25)
    creak(124,-9,.26); thud(139,.40); thud(147,.34); thud(152,.26); thud(186,.22,0); creak(203,-12,.34,1.1); thud(232,.48,-7); thud(241,.2); 
    thud(560.5,.34,6); thud(572.5,.38,6); thud(642,.30); creak(645,-11,.34,1.1); thud(674,.50,-7); thud(684,.2)
    # hers: it starts when the picture comes the right way up
    A=[(384,'B3',.40),(399,'D#4',.34),(414,'F#4',.38),(444,'C#4',.30),(459,'B3',.34),(474,'F#4',.34),(489,'B4',.44)]+[(504,'G#3',.26),(534,'D#4',.28),(549,'C#4',.24),(594,'F#3',.28)]
    for f,n_,g in A: P(R.note(K,n_,d=2.2),f+q.normal()*.5,g,.22,.45)
    # his: three notes behind her, then together
    for f,n_,g in((654,'B3',.30),(669,'D#4',.32),(684,'F#4',.34),(714,'B3',.34),(729,'C#4',.28),(744,'D#4',.36),(759,'F#4',.34),(774,'B4',.42),(804,'F#4',.30),(834,'D#4',.28),(864,'B3',.30)): P(R.note(K,n_,d=2.2),f+q.normal()*.5,g,-.25,.45)
    for f,n_,g in((714,'D#3',.30),(744,'F#3',.32),(774,'D#4',.34),(804,'B3',.28),(834,'F#3',.28),(864,'F#3',.28)): P(R.note(K,n_,d=2.2),f+1+q.normal()*.6,g,.28,.45)
    for h_ in range(700,796,15): P(R.hit('Cajon','hit3_p',-5+2*((h_//15)%2),0,.10,None,1800),h_,.15,.2*(-1)**(h_//15),.3)      # four heels on the back rests
    # the hall claps along, and not all of it on time
    for i,h in enumerate(HITS):
        if (h>796 or 0<=h<20) and i%4 in(0,2):
            for z in range(7): P(R.hit('Claps','SoloClap|Clap_rr',-3+6*q.random(),q.integers(10),.35),h+q.normal()*.9,(.07+.10*q.random())*(1 if h>796 else .5),q.uniform(-.95,.95),.5)
    M.extra=M.nz(200,1300)*(.004+.012*np.interp(M.F_,[0,22,66,90,800,900],[.3,1,1,.25,.3,.3]))[:,None]
NT=lambda s:43.65*2**(s/12)
ROOM=(2.4,.55)
