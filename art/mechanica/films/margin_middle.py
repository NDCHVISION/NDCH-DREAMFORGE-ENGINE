"""THE MARGIN. A knife trims a gold spider off the edge of a page. He gets up off the strip, takes it by the loose end and sews the trimmings into the spine of the book. An original vignette, not a traditional tale.
One unit is ten centimetres. The mark is the sewing frame: the strips hang from under its arch and stay taut while the folded sheets are sewn to them; bookbinders really did line and sew books on their own waste.
Every strip carries the print it was cut from: one page image is laid over page and strip alike, so each half vine on the spine has its other half on a page."""
import numpy as np,os
from math import *
from clock import *
import ll
SC=.34; PW,PH,CUT=1.86,2.10,.36; ZT=.50           # spider, whole sheet, width of the trimming, height of the pile
FX=6.2; S8=.34; BED=.25; SPY=-.20; NS=9; TH=.078    # frame centre, mark scale, bed, plane of the spines, signatures, thickness of each
AZ=BED+3.67*S8; RI=3.53*S8; YM=-.66; TX=(-.80,.80); BX=11.
SHOTS=[('cut',0,92),('stand',92,170),('walk',170,318),('sew',318,410),('near',410,520),('tight',520,640),('open',640,812),('again',812,900)]
LOOPX=12
CAPS=[(['They cut him','off the *edge.*'],10,86,{'y':1555}),(['He kept','the *pieces.*'],204,306,{'y':520}),(['Look what holds it','*together.*'],532,632,{'y':1555})]
BLEND=0; CYC=dict(bounces=2,diffuse=2)
ST=dict(dark=False,ground=(.930,.875,.760),ink=(.085,.060,.055),S=8.2,ex=1.05,knee=.10,gam=.80,c1=.62,x0=.46,c2=.62,wash=1.,bloom=.10,bt=.9,wav=.003,vig=.34,grain=.012,ol=.9)
def camera(f):
    s,a,b=shot(SHOTS,f); t=(f-a)/(b-a); w=wob(f)*.006
    if s=='cut': e=sm(40,70,f); return C((.55+.35*e+w[0],-1.15-.35*e,ZT+1.55+w[2]),(.10+.55*e,.08,ZT-.30*e),36)
    if s=='stand': return C((3.50+.12*t+w[0],-1.55+.10*t,.72-.16*t+w[2]*.6),(3.68,-.33,.10),56)
    if s=='walk': return C((3.72+.66*sm(.05,.95,t)+w[0],-2.15,.72+w[2]),(3.98+.66*sm(.05,.95,t),-.33,.17+.13*t),50)
    if s=='near': return C((FX+1.30-.35*t+w[0],-1.95+.10*t,1.22-.10*t+w[2]),(FX+.34,SPY,.80),30)
    if s=='sew': e=sm(.05,.95,t); return C((FX+.95-.45*t+w[0],-4.45+.35*e,1.45-.25*e+w[2]),(FX+.02,-.2,1.50-.50*e),26.5+7*e)
    if s=='tight': return C((FX+1.45-.45*t+w[0],-1.75+.05*t,.98-.06*t+w[2]),(FX+.68,SPY,.60),42)
    if s=='open': return C((BX+.10*sin(t*2)+w[0],-2.7+.35*t,3.05-.20*t+w[2]),(BX,.0,.20),30+4*t)
    e=sm(0,1,t); return C((BX+.10+1.69*e,-2.35+1.20*e,2.85-1.0*e),(BX+1.34*e,.08*e,.20+.09*e),34+2*e)
def blade(f):
    """y of the edge along the cut"""
    return -.33+f*.0405 if f<450 else -1.50+1.13*ss(838,900,f)
def g_walk(d):
    """along the strip that lies from the table up onto the bed of the frame"""
    x=3.05+d; zz=lambda x:.012+(BED+.004)*sm(3.70,4.34,x); return np.array([x,-.35,zz(x)]),np.array([.02,0,zz(x+.01)-zz(x-.01)]),np.array([0,0,1.])
def dwalk(f): return .62+.98*ss(176,296,f)
ROWS=[318+36*k for k in range(6)]   # five passes, one per signature, the lower four are done
def rowz(k,f=0): return BED+(k+.5)*TH
def serp(f):
    """where he is on the spine: back and forth, one signature up each time"""
    t=(f-318)/36.; k=int(cl(floor(t),0,4)); u=cl(t-k); sg=1 if k%2==0 else -1; e=sm(.0,.80,u); x=sg*(-.98+1.96*e); z=rowz(k+4)+TH*sm(.80,1,u); th=(0 if sg>0 else pi)+(-1 if sg<0 else 1)*0; tu=sm(.72,1.,u); th=(0+pi*tu) if sg>0 else (pi-pi*tu); return FX+x,z,th
def tightk(k,f): return 1. if k<4 else sm(318+36*(k-4)+18,318+36*(k-4)+36,f)
PULL=(556,592)
def squeeze(f): return sm(*PULL,f) if f<640 else 1.
def start(): return None
def air(f,x): pass
def engrave(f,path,W,H,cap,ca):
    import cv2
    o=ll.load(path); 
    if o['Z'].shape[0]!=H: o={k:cv2.resize(v,(W,H),interpolation=cv2.INTER_NEAREST if k in('ph','Z') else cv2.INTER_LINEAR) for k,v in o.items()}
    rgb,v,_=ll.draw(o,W,H,dict(ST)); return ll.finish(rgb,W,H,f,cap,ca,ST)
TEXT="They trimmed the page because the edge was ragged, and he was on the edge. He did not argue with the knife. He lay with the other strips and listened to the book come loose. A book is not held by its words. Somebody has to go behind them, in the dark, with whatever was thrown away, and pull. So he took the first strip by its loose end. It still had half a vine on it. He knew the page it came from. He knew them all. "
def pageimg(sc=900,v=0):
    """one printed sheet, margins and all: text, a running vine that the knife will split, a folio number"""
    from PIL import Image,ImageDraw,ImageFont
    W,H=int(PW*sc),int(PH*sc); im=Image.new('RGB',(W,H),(255,252,244)); d=ImageDraw.Draw(im); fn=ImageFont.truetype('CG7.ttf',int(.078*sc)); ink=(34,26,24); x0,x1=int(.20*sc),int((PW-CUT-.17)*sc); y=int(.20*sc); S_=TEXT.split('. '); o_=(0,3,7,1,8,5,2,4,6)[v]; wd=(TEXT*6).split() if v==0 else ('. '.join(S_[o_:-1]+['']) +TEXT*6).split(); i=0; lh=int(.099*sc)
    cap=ImageFont.truetype('CG7.ttf',int(.33*sc)); ind=0; ln=0
    if v==0: d.text((x0,y+int(.235*sc)),wd[0][0],(166,60,34),cap,anchor='ls'); ind=int(.24*sc); wd[0]=wd[0][1:]      # only the first page opens the chapter
    while y+lh<int((PH-.22)*sc):
        lx=x0+(ind if ln<3 else 0); L=[]; 
        while fn.getlength(' '.join(L+[wd[i]]))<x1-lx: L.append(wd[i]); i+=1
        gap=(x1-lx-sum(fn.getlength(q) for q in L))/max(1,len(L)-1); x=lx
        for q in L: d.text((x,y+int(.075*sc)),q,ink,fn,anchor='ls'); x+=fn.getlength(q)+gap
        y+=lh; ln+=1
    xc=(PW-CUT)*sc; Y=np.linspace(.12,PH-.12,400)*sc; X=xc+.050*sc*np.sin(Y/sc*2*pi/.42); d.line([(float(a),float(b)) for a,b in zip(X,Y)],fill=(40,66,46),width=int(.012*sc),joint='curve')
    for k,yy in enumerate(np.arange(.17,PH-.14,.105)):
        a=xc+.050*sc*sin(yy*2*pi/.42); sg=1 if k%2 else -1; r=.052*sc; th=np.linspace(0,pi,14); L=[(a+sg*(q/pi)*r*2.1,yy*sc-.35*r*(q/pi)*2-sin(q)*r*.52) for q in th]+[(a+sg*(q/pi)*r*2.1,yy*sc-.35*r*(q/pi)*2+sin(q)*r*.40) for q in th[::-1]]; d.polygon(L,fill=(40,66,46) if k%3 else (166,60,34))
    d.text((int((PW-.10)*sc),int((PH-.07)*sc)),('XII','XIII','XIV','XV','XVI','XVII','XVIII','XIX','XX')[v],(34,26,24),ImageFont.truetype('CG7.ttf',int(.085*sc)),anchor='rs'); return np.asarray(im)
class Strip:
    """a trimming: a ribbon laid along any curve, printed with its own piece of the page"""
    def __init__(s,K,m,n=90,w=CUT,x0=PW-CUT,x1=PW,rows=6):
        s.n,s.m_,s.w=n,rows,w; F=[(i*(rows+1)+j,i*(rows+1)+j+1,(i+1)*(rows+1)+j+1,(i+1)*(rows+1)+j) for i in range(n) for j in range(rows)]; s.o=K.mesh('strip',np.zeros(((n+1)*(rows+1),3)),F,m,180); a=s.o.data.attributes.new('uvp','FLOAT_VECTOR','POINT'); U=np.array([(x0+(x1-x0)*j/rows,PH*i/n,0) for i in range(n+1) for j in range(rows+1)],'f4'); a.data.foreach_set('vector',U.ravel()); q=s.o.modifiers.new('s','SOLIDIFY'); q.thickness=.0045; q.offset=0
    def set(s,P,W,cup=None):
        """P centre points, W unit width directions, cup: lift of the two long edges"""
        n,m=s.n,s.m_; j=(np.arange(m+1)/m-.5)[None,:,None]; V=P[:,None]+W[:,None]*j*s.w
        if cup is not None: T=np.gradient(P,axis=0); N=np.cross(W,T); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; V=V+N[:,None]*cup[:,None,None]*(4*j*j)
        s.o.data.vertices.foreach_set('co',V.astype('f4').ravel()); s.o.data.update()
def build(K):
    global SP,ST0,STW,STS,SIG,STI,LIVE,KN,LV,BOOK,OSH
    import bpy
    from anansi import Spider
    ll.setup(K); r=np.random.default_rng(66); m=lambda n,**k:ll.mat(K,n,**k); IMS=[]
    for v in range(9): im=pageimg(v=v); IM=bpy.data.images.new('page%d'%v,im.shape[1],im.shape[0]); IM.pixels.foreach_set(np.dstack([im[::-1].astype('f4')/255,np.ones(im.shape[:2],'f4')]).ravel()); IM.pack(); IMS.append(IM)
    IM=IMS[0]
    PAP=(1.,.985,.94)
    def printed(t,U,V,face=None,IM=IM): return t.a('TexImage',{'Vector':t.a('CombineXYZ',{'X':U,'Y':V,'Z':0.}).outputs[0]},image=IM,extension='EXTEND').outputs[0]
    def pex(t,p): x,y,z=t.xyz(p); c=printed(t,t.mul(t.add(x,PW-CUT),1/PW),t.mul(t.add(y,PH/2),1/PH)); return dict(col=c)
    def sex(t,p): q=t.a('Attribute',attribute_name='uvp').outputs['Vector']; x,y,z=t.xyz(q); return dict(col=printed(t,t.mul(x,1/PW),t.mul(y,1/PH)),a=t.add(t.mul(x,1.3),t.mul(y,.9)),b=t.add(t.mul(x,1.1),t.mul(y,-1.2)))
    pm=m('page',extra=pex,a=(.72,.62,.3),b=(.7,-.72,.2),scale=2.2,tone=.93); sm_=m('strip',extra=sex,scale=2.2,tone=.95); edge=m('edge',col=PAP,a=(.02,.03,8.),b=(.7,.7,.1),scale=1.,tone=.85); wood=m('wood',col=(.86,.70,.50),a=(.10,1.,.45),b=(1.,.14,.2),scale=1.5,tone=.52); bedm=m('bed',col=(.80,.60,.40),a=(.12,.9,.55),b=(1.,.2,.4),scale=1.8,tone=.55); steel=m('steel',col=(.86,.90,.93),a=(.3,.9,.75),b=(.9,.2,-.6),scale=3.,tone=.62); hnd=m('hnd',col=(.52,.26,.16),a=(.3,.4,1.),b=(1.,.4,.1),scale=3.,tone=.38)
    gold=m('gold',col=(.985,.70,.20),a=(1.,.35,.45),b=(.2,.9,-.6),scale=.9,tone=.86); gdk=m('gdk',col=(.62,.36,.08),a=(1.,.3,.4),b=(.2,1.,.5),scale=1.2,tone=.40); eyem=m('eye',col=(.08,.05,.04),tone=.02); mk=m('mk',col=(.95,.74,.36),a=(.45,.35,.95),b=(.95,-.2,-.45),scale=1.5,tone=.60); thr=m('thr',col=(.70,.18,.10),a=(6.,6.,6.),b=(5.,-5.,3.),tone=.35)
    K.box('table',(26,9,.2),wood,0,org=(0,0,-.1)).location=(5,1.5,0)
    # ---- the sheet, the pile under it, the knife
    o=K.mesh('sheet',[(-PW+CUT,-PH/2,0),(0,-PH/2,0),(0,PH/2,0),(-PW+CUT,PH/2,0)],[(0,1,2,3)],pm); o.location=(0,0,ZT+.004); OSH=o; K.box('pile',(PW-CUT,PH,ZT),edge,.003,1).location=((-PW+CUT)/2,0,ZT/2); K.box('pil2',(CUT,PH,ZT-.012),edge,.003,1).location=(CUT/2,0,(ZT-.012)/2)
    KN=bpy.data.objects.new('kn',None); K.COL.objects.link(KN)
    B=[(0,0),(.05,.10),(.26,.62),(.26,1.25),(-.02,1.25),(-.02,.30)]; q=K.mesh('blade',[(sg*.012*(0 if i in(0,5) else 1),y,z) for sg in(-1,1) for i,(y,z) in enumerate(B)],[tuple(range(5,-1,-1)),tuple(range(6,12))]+[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)],steel,20); q.parent=KN; q=K.lathe('hd',[(0,0),(.10,.0),(.115,.10),(.095,.5),(.12,1.1),(0,1.16)],hnd,24,.03); q.location=(0,.12,1.18); q.parent=KN; q=K.lathe('fer',[(0,0),(.108,0),(.112,.10),(0,.10)],steel,24,.01); q.location=(0,.12,1.12); q.parent=KN; KN.rotation_euler=(-.34,0,0)
    ST0=Strip(K,sm_); STW=Strip(K,sm_); STS=[Strip(K,sm_,w=.20,x0=PW-CUT,x1=PW-CUT+.20,n=60) for _ in TX]
    # trimmings that fell before his
    for k in range(9):
        q=Strip(K,sm_,n=40); a=r.uniform(-.9,.9)+ (0 if k%2 else pi/2); L=np.linspace(-.5,.5,41)[:,None]*PH; c=np.array([r.uniform(.75,1.9),r.uniform(-1.2,1.3),.012+.010*k]) if k<6 else np.array([r.uniform(2.6,3.6),r.uniform(.70,1.35),.012+.008*k]); dr=np.array([cos(a),sin(a),0]); P=c+L*dr+np.c_[np.zeros((41,2)),(.05+.10*r.random())*(np.abs(L[:,0])*1.0)**2.2]; q.set(P,np.tile([-sin(a),cos(a),0],(41,1)),np.full(41,.012))
    # ---- the frame: bed, mark, folded signatures
    K.box('bed',(3.5,2.7,BED),bedm,.02,2).location=(FX,.45,BED/2); e=K.emblem('mark',8*S8,mk,.10,ridge=True); e.location=(FX,YM,BED+4*S8); K.box('sh',(.62,.20,.07),bedm,.01,2).location=(FX,YM,BED+.035)
    SIG=[]
    for k in range(NS):   # four sheets nested in each fold, thickness and gutter as they really fall
        V=[];F=[]; n0=0
        for q in range(4):
            h=TH*.44*(1-q*.23); prof=[(1.46-.006*q,h),(.6,h*1.02),(.08,h*.98)]+[(h*(1-sin(t))*1.0+.004*q,h*cos(t)) for t in np.linspace(0.1,pi-.1,9)]+[(.08,-h*.98),(.6,-h*1.02),(1.46-.006*q,-h)]; m_=len(prof); V+=[(x,y,z) for x in(-1.03,1.03) for y,z in prof]; F+=[(n0+i,n0+i+1,n0+m_+i+1,n0+m_+i) for i in range(m_-1)]; n0+=2*m_
        o=K.mesh('sig',V,F,m('sig%d'%k,col=PAP,a=(1.,.5,.7),b=(-.5,1.,.6),scale=2.,tone=.9),50); o.modifiers.new('s','SOLIDIFY').thickness=.005; SIG.append((o,r.normal(size=3)))
    # sewing: at each strip the thread comes out of the fold, goes round and back in; at the ends it drops a link to the one below
    STI=[]
    for k in range(NS):
        for x in TX: a=np.linspace(0,pi,14); o=K.tube('st',[(x-.118*cos(t),-.030*sin(t)-.004,0) for t in a],.0085,thr); STI.append((o,k,x))
        for sg in(-1,1): a=np.linspace(0,pi,10); o=K.tube('kt',[(sg*.97+.003*sin(3*t),-.016*sin(t)-.002,-TH*(1-t/pi)) for t in a],.0080,thr); STI.append((o,k,sg*.97))
    LIVE=K.tube('live',[(0,0,i) for i in range(24)],.0072,thr)
    SP=Spider(K,gold,gdk,eyem,SC)
    # ---- the finished book, open: two swells of leaves, a few still turning
    def lp(sg,h,n=40): x=np.linspace(0,1.46,n); z=h*(1-np.exp(-x*11))*(1-.10*(x/1.46)**2)+.035*np.sin(np.minimum(x*3.1,pi))*1.; return np.c_[sg*x,z]
    BOOK=lp
    for sg in(-1,1):
        n=40; top=lp(sg,.26); V=[(BX+x,y,.03+z) for y in(-PH/2,PH/2) for x,z in top]+[(BX+x+sg*0,y,.03) for y in(-PH/2,PH/2) for x,z in top]; F=[(i,i+1,n+i+1,n+i) for i in range(n-1)]; F2=[(i,2*n+i,2*n+i+1,i+1) for i in range(n-1)]+[(n+i,n+i+1,3*n+i+1,3*n+i) for i in range(n-1)]+[(n-1,3*n-1,4*n-1,2*n-1)]
        def bex(t,p,sg=sg): x,y,z=t.xyz(p); u=t.mul(t.add(t.mul(t.add(x,-BX),1.) ,1.50 if sg<0 else -0.0),1/PW); return dict(col=printed(t,u if sg<0 else t.add(u,.0),t.mul(t.add(y,PH/2),1/PH),IM=IMS[0 if sg>0 else 8]))
        bm=m('bk%d'%sg,extra=bex,a=(.72,.62,.3),b=(.7,-.72,.2),scale=2.2,tone=.93); o=K.mesh('bk',V,F+F2,bm,60); o.data.materials.append(edge); o.data.polygons.foreach_set('material_index',[0]*len(F)+[1]*len(F2)); K.box('bd',(1.56,PH+.10,.03),hnd,.008,2).location=(BX+sg*.79,0,.015)
    LV=[]
    for k in range(7): q=Strip(K,pm2(K,ll,IMS[1+(2*k)%8],IMS[1+(2*k+1)%8],k,PW,PH,CUT),n=2,w=1.,rows=28); q.o.modifiers.clear(); LV.append(q)
    K.area('key',(-2.4,-2.2,4.6),(.2,0,.4),1.0,250,(1,1,1)); K.area('k2',(2.2,-2.6,3.6),(4.2,-.3,.1),.9,170,(1,1,1)); K.area('k3',(FX-2.9,-3.8,4.4),(FX,-.1,1.0),1.0,330,(1,1,1)); K.area('k4',(BX-2.8,1.2,4.2),(BX,0,.2),1.1,250,(1,1,1)); K.world(lambda t,x,y,z:((.32,.32,.32,1),(1,1,1,1)))
def pm2(K,ll,IMa,IMb,k,PW,PH,CUT):
    def ex(t,p): q=t.a('Attribute',attribute_name='uvp').outputs['Vector']; x,y,z=t.xyz(q); bf=t.a('NewGeometry').outputs['Backfacing']; x=t.add(t.mul(x,t.m('SUBTRACT',1.,t.mul(bf,2.))),t.mul(bf,1.50)); uv=t.a('CombineXYZ',{'X':t.mul(x,1/PW),'Y':t.mul(y,1/PH),'Z':0.}).outputs[0]; c=t.mix(bf,*[t.a('TexImage',{'Vector':uv},image=I,extension='EXTEND').outputs[0] for I in(IMa,IMb)]); return dict(col=c,a=t.add(t.mul(x,1.6),t.mul(y,1.3)),b=t.add(t.mul(x,1.5),t.mul(y,-1.5)))
    return ll.mat(K,'leaf%d'%k,extra=ex,tone=.93)
def setcurve(o,P):
    s=o.data.splines[0]; n=len(s.points); P=np.array(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; u=np.linspace(0,d[-1],n); Q=np.stack([np.interp(u,d,P[:,i]) for i in range(3)],-1); s.points.foreach_set('co',np.c_[Q,np.ones(n)].astype('f4').ravel()); o.data.update_tag()
def pose(K,f):
    from anansi import gait,REST
    s,a,b=shot(SHOTS,f); n=90; u=np.linspace(0,1,n+1); r=np.random.default_rng(5)
    hide=lambda o,h:setattr(o,'hide_render',bool(h))
    hide(ST0.o,s!='cut'); hide(STW.o,s not in('stand','walk')); [hide(q.o,s not in('sew','near','tight')) for q in STS]; hide(LIVE,s not in('sew','near','tight'))
    # knife
    yb=blade(f); KN.location=(0,yb,ZT-.02) if s in('cut',) else (BX+1.24,yb,.27) if s=='again' else (0,0,-60); 
    tips=None; fl=1.; SP.show(True)
    if s=='cut':
        y=-PH/2+PH*u; cutd=np.clip((yb-y)/.55,0,1); fall=max(0,f-46); q=np.array([0.,0.,0.]); gx=.05*cutd**1.5+.10*cutd**3*min(1,f/40.); lift=.10*np.clip((yb-y-.15)/.9,0,1)**2*(1-np.clip(fall/10,0,1)*.6)
        th=min(1.45,(fall/30.)**1.6*1.6); dx=.018*fall+.0010*fall**1.6; dz=-.5*.0109*3.2*fall**2*.42; P=np.c_[CUT/2+gx+dx+.05*np.sin(u*3+f*.12)*min(1,fall/14),y,np.maximum(ZT+.006+lift+dz+.05*np.sin(u*5+f*.2)*min(1,fall/12),.02+.03*u)]; tl=-.25*cutd-th*(1-np.clip((.10-(ZT+dz))/.3,0,1)); W=np.c_[np.cos(tl),0*u,np.sin(tl)]; ST0.set(P,W,.010+.02*cutd)
        c=(0.05+PH/2)/PH; i=int(c*n); pc=P[i]; t=P[i+2]-P[i-2]; t/=np.linalg.norm(t); wd=W[i]; up=np.cross(wd,t); up=up if up[2]>0 or fall>20 else -up; T=[]
        for k in(1,-1):
            for o in REST: j=i+o[0]*SC*.98/PH*n; j0=int(cl(j,0,n-1)); T.append(P[j0]+(P[j0+1]-P[j0])*(j-j0)-W[j0]*k*o[1]*SC*.93+np.cross(W[j0],t)*.007)
        SP.pose(pc+up*.010,t,up,T,flat=0.)
    elif s in('stand','walk'):
        d=dwalk(f); fl=sm(112,152,f); xs=3.05+d; x=3.05+2.10*u; G=np.array([g_walk(q)[0] for q in x-3.05]); sag=-.022*np.exp(-((x-xs)/.26)**2)*sm(3.95,4.10,xs)*(1-sm(4.42,4.60,xs))*(x>3.95); hook=sm(286,316,f); L=np.clip((x-4.72)/.43,0,1); curl=.34*L**1.7; G[:,2]=np.maximum(G[:,2]+sag,.010)+curl*(1+.25*hook)+.004; G[:,0]-=(.16+.20*hook)*L**2.2; W=np.tile([0,1.,0],(n+1,1)); STW.set(G,W,np.full(n+1,.006))
        def fr(q): p,fw,up=g_walk(q); p=p+np.array([0,0,.012+float(np.interp(p[0],x,sag))]); return p,fw,up
        p,fw,up=fr(d); bob=.010*sin(d/.30*2*pi*2)*(s=='walk'); T=gait(d,fr,.30,SC,lift=.16)
        if fl<1:   # the drawing gathers itself: legs draw in, the back comes up off the paper
            T0=[p+np.array([o[0]*SC,(k)*o[1]*SC*.93,0]) for k in(1,-1) for o in REST]; e=[sm(96+3*i,122+3*i,f) for i in range(8)]; T=[a0*(1-q)+t*q+np.array([0,0,.05*sin(pi*q)]) for a0,t,q in zip(T0,T,e)]
        h=.030+(.105+.02*sin((f-150)*.25)*exp(-max(0,f-150)/14.))*fl; pit=.10*(1-fl)
        if hook>0: tip=G[-1]; T[0]=T[0]*(1-hook)+(tip+np.array([-.01,.05,-.02]))*hook; T[4]=T[4]*(1-hook)+(tip+np.array([-.01,-.05,-.02]))*hook
        SP.pose(p+np.array([0,0,h+bob-.02]),fw+np.array([0,0,.10*hook]),up,T,flat=max(fl,.0),lift=.46)
    elif s in('sew','near','tight'):
        sq=squeeze(f); th=TH*(1-.17*sq); Z=[]; z=BED
        for k,(o,j) in enumerate(SIG):
            tk=tightk(k,f); gap=.030*(1-tk)*(1 if k>3 else 0)+.006*(1-sq); zc=z+th*.5+gap; z=zc+th*.5; Z.append(zc); o.location=(FX+.030*j[0]*(1-tk)+.006*j[0]*(1-sq),SPY+.020*(1-tk)*abs(j[1])+.10*(1-tk)*(k>3)+.008*(1-sq)*j[1]**2,zc); o.scale=(1,1,1-.17*sq); o.rotation_euler=(0,0,.030*j[2]*(1-tk))
        for q,x in zip(STS,TX):
            m_=61; uu=np.linspace(0,1,m_); top=AZ+sqrt(RI*RI-x*x)-.0; zz=BED+(top-BED)*uu; sw=.018*sin(f*.21+x*3)*(1-sq)*np.sin(pi*uu)*(uu>.32); y=np.where(zz<Z[-1]+th,SPY-.012,SPY-.012-(abs(YM)-.20)*np.clip((zz-Z[-1]-th)/(top-Z[-1]-th),0,1)); P=np.c_[np.full(m_,FX+x),y+sw,zz]; q.set(P,np.tile([1.,0,0],(m_,1)),np.full(m_,.004))
        sx,sz,ang=serp(f) if s in('sew','near') else (FX+.10,Z[-1],0.); k_=(f-318)/36.
        for o,k,x in STI:
            if k<4: on=True
            else: t0=318+36*(k-4); sg=1 if (k-4)%2==0 else -1; xn=-.98+1.96*sm(0,.80,cl((f-t0)/36.)); on=f>=t0 and xn>sg*x+.10
            hide(o,not on or s not in('sew','near','tight')); o.location=(FX+(x if abs(x)<.9 else 0)*0,SPY-.016,Z[k])
        if s in('sew','near'):
            U=np.array([0,-1.,0]); F_=np.array([cos(ang),0,sin(ang)*1.]); z0=np.interp(sz,[rowz(k) for k in range(NS)],Z) if sz<rowz(NS-1) else Z[-1]; p=np.array([sx,SPY-.135,z0]); dist=(f-318)*1.0; R_=lambda g:(lambda q:(np.array([q[0],SPY-.016-(.016 if min(abs(q[0]-FX-x) for x in TX)<.12 else 0),np.interp(q[1],[rowz(k) for k in range(NS)],Z)]),np.array([cos(q[2]),0,sin(q[2])]),U))(serp(cl(g,318,498)))
            # feet: stepped in time rather than distance, because the turns are made on the spot
            T=gait((f-318)/9.,lambda d:R_(318+d*9.),1.,SC,lift=.16); T=[np.array([q[0],min(q[1],SPY-.016),max(q[2],BED+.012)]) for q in T]; SP.pose(p,F_,U,T,lift=.44); tail=p-F_*.50*SC-U*(-.045)*SC
            k=int(cl(floor(k_),0,4)); sg=1 if k%2==0 else -1; done=[x for o,kk,x in STI if kk==k+4 and not o.hide_render]; x0=(max(done,key=lambda x:sg*x)+sg*.118) if done else -sg*.97; A=np.array([FX+x0,SPY-.012,Z[min(k+4,NS-1)]]); w=np.linspace(0,1,24)[:,None]; setcurve(LIVE,np.r_[[A+[0,.09,0]],[A+[0,.02,0]],A*(1-w)+tail*w+np.array([0,-.05,-.05])*np.sin(pi*w)*np.linalg.norm(tail-A)*.8])
        else:   # he sets his feet on the bed of the spine and leans back until everything closes up
            pull=sm(536,PULL[1],f); A=np.array([FX+.97,SPY-.012,Z[-1]]); p=np.array([FX+.46-.05*pull,SPY-.16-.10*pull,Z[-2]+.02]); U=np.array([0,-1.,.12*pull]); F_=np.array([-1.,-.16*pull,.05]); trm=.006*sin(f*1.9)*sm(545,560,f)*(1-sm(588,598,f)); p=p+[trm,0,0]
            sd=np.cross(U/np.linalg.norm(U),F_/np.linalg.norm(F_)); T=[np.array([FX+.46-(o[0]*1.05)*SC,SPY-.016,Z[-2]+.02])+np.array([0,0,1.])*k*np.sign(sd[2])*o[1]*SC*1.05 for k in(1,-1) for o in REST]; T=[np.array([q[0],q[1],min(max(q[2],BED+.02),9)]) for q in T]; T=[q if q[2]<Z[-1]+th*.5 else np.array([q[0],SPY+.05,Z[-1]+th*.55]) for q in T]; SP.pose(p,F_,U,T,lift=.42+.10*pull); tail=p-F_/np.linalg.norm(F_)*.50*SC; w=np.linspace(0,1,24)[:,None]; setcurve(LIVE,np.r_[[A+[0,.09,0]],[A+[0,.02,0]],A*(1-w)+tail*w+np.array([0,-.06,-.10])*np.sin(pi*w)*(1-pull)])
    else:
        d=sm(728,792,f); y=1.18-1.18*d-.0; fl=1-sm(872,896,f); zt=lambda x,yy:.03+float(np.interp(abs(x),BOOK(1,.26)[:,0],BOOK(1,.26)[:,1]))+.006
        def fr(q): return np.array([BX,1.18-q,.10]),np.array([0,-1.,0]),np.array([0,0,1.])
        D=1.18*d; T=gait(D,fr,.30,SC*1.35,lift=.16) if f<793 else gait(1.18,fr,.30,SC*1.35,lift=.0); T=[np.array([q[0],q[1],max(q[2]-.10,0)+zt(q[0]-BX,q[1])]) for q in T]; SP.sc=SC*1.35*(1-.24*sm(812,890,f)); hz=zt(.10,0)+.015+.12*fl; P_=(BX,1.18-D,hz); Fw=(0,-1,0)
        if s=='again':   # out of the gutter to the edge, where he was; and he lies down in it
            u_=ss(834,872,f); tn=sm(812,834,f); an=(-pi/2+pi/2*tn)+(pi/2)*sm(866,882,f); T0=T; Fw=(cos(an),sin(an),0); T=gait(1.42*u_,lambda D_:(np.array([BX+D_,.05*D_/1.42,.10]),np.array(Fw),np.array([0,0,1.])),.30,SP.sc,lift=.16); T=[np.array([q[0],q[1],max(q[2]-.10,0)+zt(min(q[0]-BX,1.44),q[1])]) for q in T]
            if f<834:   # he turns on the spot: four feet step round while four hold, then the other four
                fe=lambda F__:gait(0,lambda D_:(np.array([BX+D_,0,.10]),np.array(F__),np.array([0,0,1.])),.30,SP.sc,lift=.0); N=[np.array([q[0],q[1],zt(q[0]-BX,q[1])]) for q in fe((1.,0,0))]
                T=[T0[i]*(1-w)+N[i]*w+np.array([0,0,.13*SP.sc*sin(pi*w)]) for i in range(8) for w in [sm(812,823,f) if ((i%4)+(i>=4))%2==0 else sm(822,833,f)]]
            P_=(BX+1.42*u_,.05*u_,max(zt(.10,0),zt(1.42*u_,0))+.015+.11*fl)
        SP.pose(P_,Fw,(0,0,1),T,flat=fl,lift=.44); SP.show(f>=728)
    if s not in('open','again'): SP.sc=SC
    for k,q in enumerate(LV):
        t=sm(642+7*k,676+8*k,f) if s=='open' else 1.; hide(q.o,s not in('open',) or t>=1); 
        if t>=1: continue
        A=BOOK(1,.26); an=pi*t; x=np.linspace(0,1.46,29); lag=.9*sin(pi*t)*(x/1.46); ph=np.clip(an-lag*.7,0.02,pi-.02); dx=np.cos(ph); dz=np.sin(ph); X=np.r_[0,np.cumsum((dx[1:]+dx[:-1])/2*np.diff(x))]; Zz=np.r_[0,np.cumsum((dz[1:]+dz[:-1])/2*np.diff(x))]; base=np.interp(np.abs(X),A[:,0],A[:,1]); Zz=np.maximum(Zz+.02,base+.008+.002*k)+.03; V=np.array([(BX+X[j],yy,Zz[j]) for yy in(-PH/2,0,PH/2) for j in range(29)]); q.o.data.vertices.foreach_set('co',V.astype('f4').ravel()); q.o.data.update(); q.o.data.attributes['uvp'].data.foreach_set('vector',np.array([(xx,yy+PH/2,0) for yy in(-PH/2,0,PH/2) for xx in x],'f4').ravel())
def score(M):
    q=np.random.default_rng(6); fr=M.F_
    def rasp(f,d,lo,hi,g,p=0): u=M.tt(d); M.put(M.edge(M.bp(q.normal(size=len(u)),lo,hi)*(1+.5*M.bp(q.normal(size=len(u)),8,40)*6)*np.sin(pi*u/d)**.5,1500),f,g,p,.3)
    rasp(-16,1.7,1900,6500,.42,-.1); rasp(0,1.2,700,2600,.30,.1); M.put(M.knock(520,.03),0,.35,0,.3)
    M.whoosh(60,.9,300,2400,.14,.3,.5); M.put(M.knock(240,.05),70,.25,.3,.35); rasp(66,.4,900,5000,.16,.3)
    for i in range(8): M.put(M.knock(1500+140*i,.012),112+3*i,.22,q.uniform(-.4,.4),.45)
    pl=lambda s,f,g:M.put(M.fork(NT(s),5,1.5),f,g,q.uniform(-.35,.35),.5)
    for k,s in enumerate((12,19,24,22,27,24,19,31)): pl(s,150+20*k,.20)
    for k in range(30): f=200+3.3*k; M.put(M.knock(1300+500*q.random(),.007),f,.10,q.uniform(-.3,.3),.35)
    mel=(24,27,31,34,36,34,31,27,29,31,36,39)
    for k in range(5):
        t0=318+36*k
        for j in range(4): M.put(M.knock(1200+300*q.random(),.007),t0+9*j,.10,0,.3); pl(mel[(2*k+j)%12]-(12 if j%2 else 0),t0+9*j,.22)
        rasp(t0+8,.45,1800,7000,.20,-.3); rasp(t0+20,.45,1800,7000,.20,.3); M.put(M.knock(330,.03),t0+30,.30,0,.3)
    u=M.tt(1.9); M.put(M.edge(M.bp(q.normal(size=len(u)),120,700)*(1+.9*np.sin(2*pi*np.cumsum(10+16*u/1.9)/M.SR))*(u/1.9)**1.2,1200),540,.75,0,.4); M.put(M.boom(110,48,1.6,.35,.5),594,.8,0,.4); M.put(M.knock(260,.06),594,.7,0,.4); [pl(s,594+2*i,.36) for i,s in enumerate((12,19,24,31,36))]
    for k in range(7): M.whoosh(652+7.5*k,.32,500,3600,.13,.3-.1*k,.5); M.put(M.knock(300,.03),672+7.5*k,.13,-.3,.3)
    for k in range(20): M.put(M.knock(1300+500*q.random(),.007),692+4*k,.09,q.uniform(-.3,.3),.35)
    for k,s in enumerate((24,31,36,34,31,27,24)): pl(s,700+12*k,.24)
    M.chord([NT(s) for s in(12,19,24,27,31)],594,800,.55,8,40); M.chord([NT(s) for s in(12,15,22)],100,318,.30,20,30); M.chord([NT(s) for s in(8,15,20,24)],318,460,.30,20,20); M.chord([NT(s) for s in(10,17,22,26)],460,594,.36,20,6); M.chord([NT(s) for s in(12,13,19)],812,899,.42,30,3)
    rasp(856,1.45,1900,6500,.42,-.1); M.put(M.knock(520,.03),856,.35,0,.3)
    M.extra=M.drone(M.D1,[(0,.5),(100,.25),(520,.3),(594,.5),(800,.35),(900,.6)],[(0,.3),(520,.2),(594,.5),(800,.2),(900,.5)])*.55+M.nz(300,1600)*.010
NT=lambda s:49.0*2**(s/12)
ROOM=(1.5,.32)
