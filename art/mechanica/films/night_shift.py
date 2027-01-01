"""NIGHT SHIFT. The streetlamp goes out as she reaches it, at the end of her shift. She goes up. From above, every lamp she has already mended makes one lit way through a dark city, and the first bus takes it, with her asleep in the back.
Metres. The streets, blocks, lamps, bus and their light are one real model; the pools of light are where the lamps stand.
The mark is the lamp bracket: its foot sits on the post, the globe hangs in the space between the V and the arch. Take it away and there is nothing to hold the light."""
import numpy as np,os
from math import *
from clock import *
import ll
BSX,BSY,RD=46.,38.,9.        # street grid pitch, road width
LP=np.array([RD/2+.55,0.,0.]); LZ=4.10; S8=.155; GZ=LZ+3.42*S8      # her lamp, top of the post, mark scale, centre of the globe
OUT_=13; FIX=296
SHOTS=[('out',0,104),('climb',104,206),('fix',206,324),('over',324,508),('bus',508,612),('seat',612,768),('coat',768,900),('pre',900,916)]   # pre: the street just before frame 0, for the wipe that closes the loop
CAPS=[(['Her shift','was *over.*'],22,98,{'y':1555}),(['She went','*up* anyway.'],118,202,{'y':1555}),(['This is how you','get *home.*'],372,500,{'y':1555})]
BLEND=0; CYC=dict(bounces=2,diffuse=1)
# the way home, corner by corner, from the lamp back to the window
NODE=[(0,0),(0,-2*BSY),(-2*BSX,-2*BSY),(-2*BSX,-3*BSY),(-BSX,-3*BSY),(-BSX,-5*BSY),(-3*BSX,-5*BSY),(-3*BSX,-6*BSY)]
ROUTE=np.array([(x,y+0.) for x,y in NODE],float); SEGL=np.linalg.norm(np.diff(ROUTE,axis=0),axis=1); CUM=np.r_[0,np.cumsum(SEGL)]
def along(d):
    d=cl(d,0,CUM[-1]-1e-6); i=int(np.searchsorted(CUM,d,side='right')-1); u=(ROUTE[i+1]-ROUTE[i])/SEGL[i]; return ROUTE[i]+u*(d-CUM[i]),u
def smoothway(d,r=7.):
    P=np.mean([along(d+q)[0] for q in np.linspace(-r,r,9)],0); a,b=np.mean([along(d+q-1.5)[0] for q in np.linspace(-r,r,9)],0),np.mean([along(d+q+1.5)[0] for q in np.linspace(-r,r,9)],0); u=b-a; return P,u/np.linalg.norm(u)
def lampsites():
    L=[(LP.copy(),0.)]; d=19.; k=1
    while d<CUM[-1]:
        p,u=along(d); n=np.array([u[1],-u[0]])*(1 if k%2 else -1)
        if min(np.linalg.norm(p-q) for q in ROUTE)>5.5: q=p+n*(RD/2+.55); L.append((np.array([q[0],q[1],0.]),atan2(-n[1],-n[0])))
        d+=19.; k+=1
    return L
def busd(f): return 30+(f-508)*.60
def hf(f):
    """how high her feet are on the ladder"""
    if f>=700: return 0
    q=9.379*cl((f-104)/112.); n=floor(q); return min(2.72,.29*(n+sm(.18,.92,q-n)))-.58*sm(330,394,f)   # rung by rung: push, arrive, hold
def camera(f):
    s,a,b=shot(SHOTS,f); t=(f-a)/(b-a); w=wob(f)*.006
    if s=='pre': s='out'; t=(f-900)/104.; w=wob(f-900)*.006
    if s=='out': return C((LP[0]+3.75-.15*t+w[0],-5.5+.35*t,.95+w[2]),(LP[0]+.42-.10*t,1.5,2.25),25)
    if s=='climb': return C((LP[0]+2.45-.25*t+w[0],-2.45,.75+1.95*t+w[2]),(LP[0]+.02,-.42,1.95+1.65*t),23)
    if s=='fix': return C((LP[0]-1.34+.12*t+w[0]*.5,-.80+.06*t,4.70-.08*t+w[2]*.5),(LP[0]+.02,-.13,4.44),29)
    if s=='over':
        e=ss(324,470,f); h=7.5*(300/7.5)**e; tx,ty=lerp([LP[0]-.1,-.2],[-72,-116],e**1.6); return C((tx+1.5*(1-e),ty-.55*h*(1-e)**2-.06*h,h),(tx,ty,4.2*(1-e)),lerp([26],[30],e)[0])
    if s=='bus':
        p,u=smoothway(busd(f)); q,_=smoothway(busd(f)+6); g=(p*.7+q*.3)+np.array([2.2,0])*sm(560,600,f); return C((g[0]+11-9*t,g[1]-15+5*t,23+5*t),(g[0],g[1],.6),30)
    if s=='seat': return C((IX-.62+.05*t+w[0]*.8,1.95-.10*t,1.50+w[2]*.8+.008*sin(f*.9)*moving(f)),(IX+.62,.02,1.10),31)
    return C((IX-.30+.05*t+w[0]*.4,1.52-.08*t,1.36+w[2]*.4+.006*sin(f*.9)*moving(f)),(IX+.46,.0,1.10),32+3*t)
IX=600.; STOPF=846
def moving(f): return 1-sm(790,STOPF,f)
def ext(f):
    """how far the street outside the bus still has to go before it stands still"""
    v=.36; f=min(f,STOPF); return sum(v*(1-sm(790,STOPF,g)) for g in range(int(f),STOPF))
ST=dict(ground=(.017,.032,.080),S=8.4,ex=1.55,gam=.60,c1=.76,x0=.52,fill=.11,bloom=.75,bt=.42,wav=.004,vig=.30)
def start(): return None
def air(f,x): pass
def lit(f):
    """her lamp: it gutters, goes, and comes back"""
    if f>=900: return 1.
    if f<OUT_: return {4:.45,5:.15,6:.6,9:.3,10:.1,11:.75}.get(f,1.)
    if f<FIX: return .5 if f in(OUT_+2,) else 0.
    return {0:.7,1:.2,2:.05,3:.9,4:.6}.get(f-FIX,1.)
AMB=(1.,.50,.13)   # mended light: the only warm colour in the film
def warm(o):
    """the drawing takes its colour from the light that falls on it: cold everywhere, amber where a lamp reaches"""
    c=o['img']; k=np.clip((c[...,0]-c[...,2])/(c.sum(-1)+1e-4)*2.1,0,1)**.8; L=o['ik']@np.array([.35,.45,.20],'f4'); hot=np.stack([np.clip(L*1.42,0,1),L*.90,L*.42],-1); o['ik']=(o['ik']*(1-k[...,None])+hot*k[...,None]).astype('f4'); return o
def engrave(f,path,W,H,cap,ca):
    import cv2
    o=ll.load(path); st=dict(ST); s=shot(SHOTS,f)[0]; s='out' if s=='pre' else s
    if o['Z'].shape[0]!=H: o={k:cv2.resize(v,(W,H),interpolation=cv2.INTER_NEAREST if k in('ph','Z') else cv2.INTER_LINEAR) for k,v in o.items()}
    warm(o); st.update(ex=dict(out=2.5,climb=2.8,fix=2.5,over=3.6,bus=3.4,seat=3.0,coat=1.9)[s],olg=1.9 if s in('over','bus') else 2.4)   # bright enough for a phone in daylight
    if s=='over': e=ss(324,470,f); st.update(S=lerp([8.4],[6.2],e)[0],bloom=.75+.35*e)
    st['sky']=(.022,.042,.100); rgb,v,_=ll.draw(o,W,H,st)
    if s in('out','climb','fix'):   # a few stars, pinned to the sky
        c=camera(f); r=np.random.default_rng(2); d=c['t']-c['p']; d/=np.linalg.norm(d); R=np.cross(d,[0,0,1.]); R/=np.linalg.norm(R); U=np.cross(R,d); k=c['lens']/36*H
        for q in r.normal(size=(420,3)):
            q=q/np.linalg.norm(q); z=q@d
            if z>.2 and q[2]>.10: x,y=int(W/2+k*(q@R)/z),int(H/2-k*(q@U)/z)
            else: continue
            if 1<x<W-2 and 1<y<H-2 and o['Z'][y,x]>9e3: cv2.circle(rgb,(x,y),max(1,int(H/1500)),(.45*r.uniform(.3,1.),.62*r.uniform(.3,1.),1.*r.uniform(.4,1.)),-1,cv2.LINE_AA)
    return ll.finish(rgb,W,H,f,cap,ca,st)
def build(K):
    global SKY,PL,WO,GLB,LIT,BAG,BUS,EXT,SWP,GOB,LAD,BULB,HOMEL,CITY,INT,OLDG,BUN,BUNV
    import bpy
    from cast import Actor,stand
    PL=[]
    ll.setup(K); r=np.random.default_rng(9); m=lambda n,**k:ll.mat(K,n,**k); B=(.30,.50,1.)
    c=lambda k,g=0.:tuple(min(1.,x*k+g) for x in B)
    road=m('road',col=c(.62),a=(.10,1.,.2),b=(1.,.12,.2),scale=.42,tone=.42); pav=m('pav',col=c(.80),a=(.9,.35,.3),b=(-.3,1.,.2),scale=.6,tone=.55); roof=m('roof',col=c(.70),a=(.75,.62,.5),b=(.6,-.8,.4),scale=.45,tone=.60); post=m('post',col=c(.95,.05),a=(.5,.5,.9),b=(.8,-.5,.5),scale=2.,tone=.6); mk=m('mk',col=(.62,.78,1.),a=(.5,.3,.9),b=(.9,-.3,-.5),scale=3.2,tone=.9); lad=m('lad',col=c(.9,.12),a=(.4,.6,.9),b=(.9,.1,.3),scale=3.,tone=.7); kerb=m('kerb',col=c(1.),a=(1.,1.,.5),b=(1.,-1.,.2),scale=.9,tone=.7)
    def fac(t,p):
        x,y,z=t.xyz(t.pos(True)); u=t.add(x,y); fx=t.m('FRACT',t.mul(u,1/2.6)); fz=t.m('FRACT',t.mul(t.add(z,-.6),1/3.1)); w=t.mul(t.mul(t.ramp(fx,.24,.27),t.ramp(fx,.72,.69)),t.mul(t.ramp(fz,.26,.28),t.ramp(fz,.80,.78))); return dict(a=t.add(t.mul(z,.50),t.mul(u,.10)),b=t.add(t.mul(u,.55),t.mul(z,.1)),tone=t.mix(w,(.55,.55,.55),(.03,.03,.03)))
    wall=m('wall',col=c(.72),extra=fac,tone=.55)
    # ---- the city: every block a kerbed slab with houses round its edge
    K.box('road',(900,900,.1),road,0,org=(0,0,-.05)); V=[];F=[];V2=[];F2=[];mi=[]
    def bx(V,F,x0,x1,y0,y1,z0,z1): i=len(V); V+=[(x,y,z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]; F+=[(i+4,i+5,i+6,i+7)]+[(i+k,i+(k+1)%4,i+4+(k+1)%4,i+4+k) for k in range(4)]
    hx,hy=ROUTE[-1]
    for i in range(-8,5):
        for j in range(-11,5):
            x0,x1=i*BSX+RD/2,(i+1)*BSX-RD/2; y0,y1=j*BSY+RD/2,(j+1)*BSY-RD/2; bx(V2,F2,x0,x1,y0,y1,0,.15)
            for side in range(2):
                x=x0+2.6
                while x<x1-5: w=min(r.uniform(5.5,10.5),x1-2.6-x); dp=r.uniform(8.,11.); h=3.1*r.integers(2,5)+.9; (bx(V,F,x,x+w-.05,(y0+2.6) if side==0 else (y1-2.6-dp),(y0+2.6+dp) if side==0 else (y1-2.6),.15,h) if w>3 else None); x+=w
    o=K.mesh('houses',V,F,wall); o.data.materials.append(roof); o.data.polygons.foreach_set('material_index',[1 if k%5==0 else 0 for k in range(len(F))]); CITY=[o,K.mesh('slabs',V2,F2,pav)]
    # ---- lamps
    C0=bpy.data.collections.new('lamp'); K.COL=C0
    def lampgeo(globe,mk=mk):
        K.lathe('post',[(0,0),(.17,0),(.17,.10),(.115,.20),(.085,.75),(.060,.85),(.050,3.9),(.075,3.95),(.075,LZ-.02),(0,LZ-.02)],post,28,.01); e=K.emblem('mark',8*S8,mk,.05,ridge=False); e.location=(0,0,LZ+4*S8); K.lathe('cap',[(0,.215),(.055,.205),(.085,.175),(.085,.150),(0,.150)],post,24,.005).location=(0,0,GZ)
        if globe: g=K.lathe('globe',[(.15*sin(q),-.15*cos(q)) for q in np.linspace(.02,pi*.93,18)],globe,28,0); g.location=(0,0,GZ); g.visible_shadow=False; return g
    lamp_on=ll.mat(K,'globe',emc=(1.,.62,.26),col=(.80,.91,1.),em=2.6,scale=2.,tone=1.); lampgeo(lamp_on); K.COL=K.S.collection; LS=lampsites(); print('lamps on the way home',len(LS))
    for i,(p,a) in enumerate(LS):
        if i: e=bpy.data.objects.new('lp',None); e.instance_type='COLLECTION'; e.instance_collection=C0; e.location=p; e.rotation_euler=(0,0,a+pi/2); K.COL.objects.link(e); PL.append(K.point('pl',(p[0],p[1],GZ),3000,AMB,.15))
    # hers, built in place so its globe can go dark
    n0=set(bpy.data.objects); gl=ll.mat(K,'globe2',emc=(1.,.62,.26),col=(.80,.91,1.),scale=2.,tone=.55,extra=lambda t,p:dict(es=K.val(t,'glow',0.))); mk2=ll.mat(K,'mk2',col=(.62,.78,1.),a=(.5,.3,.9),b=(.9,-.3,-.5),scale=3.2,extra=lambda t,p:dict(tone=t.a('CombineXYZ',{'X':K.val(t,'mkt',.9),'Y':K.val(t,'mkt',.9),'Z':K.val(t,'mkt',.9)}).outputs[0])); GLB=lampgeo(gl,mk2); mine=[o for o in bpy.data.objects if o not in n0]; [setattr(o,'location',tuple(np.array(o.location)+LP)) for o in mine if o.parent is None]; LIT=K.point('her',(LP[0],LP[1],GZ),520,AMB,.15)
    K.box('band',(.24,.03,.24),post,.004,1).location=tuple(LP+[0,0,2.2])
    # ladder leaning on the post, and a flap of its feet
    a,b=np.array([0,-1.20,.15]),np.array([0,-.115,4.02]); LAD=(a,b)
    for sg in(-1,1): K.tube('rail',[tuple(LP+a+[sg*.21,0,0]),tuple(LP+b+(b-a)/np.linalg.norm(b-a)*.10+[sg*.19,0,0])],.022,lad)
    L=np.linalg.norm(b-a)
    for k in range(1,int(L/.29)+1): q=a+(b-a)*(k*.29/L); K.tube('rung',[tuple(LP+q-[.21,0,0]),tuple(LP+q+[.21,0,0])],.015,lad)
    # ---- the woman
    kn=lambda n,cc,s=1.25,t=.7:m(n,col=cc,a=(.05,.20,.98),b=(.92,-.35,.25),scale=s,rest=True,tone=t); coat=kn('coat',(.58,.76,1.),1.5,.95); tr=kn('tr',c(.75),1.3,.5); hr=m('hair',col=c(.6),a=(.9,.35,.45),b=(.2,.9,.4),scale=3.2,tone=.12); lea=m('lea',col=c(.75),a=(.25,.92,.42),b=(.9,.1,.5),scale=2.4,tone=.4); sk=m('sk',col=(.55,.74,1.),a=(.30,.35,.88),b=(.80,-.45,.35),scale=2.8,rest=True,tone=.55)
    WO=Actor(K,'woman',1.68,'deep',lambda b:stand(b,0,0,0,0,w=.12)); WO.skin=sk; WO.garment('coat',coat,ease=.030,skirt=.05,flare=.10,level=True,smooth=30,stiff=6.); WO.collar(coat,h=.022,flare=.04,fall=.3); WO.garment('pants',tr,ease=.024,leg=.95,top=-.02); WO.boots(lea,shaft=.6); WO.hair(hr,vol=.022,noise=.005,scale=50,line=-.030); WO.body()
    b=WO.b; u=b.H/1.7; hh=b.h[__import__('figure').BI['head']]; tp=b.v0[:,2].max(); V=[(.050*u*(1+.05*sin(5*a+4*p_))*sin(p_)*cos(a),hh[1]+.130*u+.050*u*sin(p_)*sin(a),tp-.055*u+.050*u*cos(p_)) for p_ in np.linspace(0,pi,15) for a in np.arange(24)*2*pi/24]; BUN=K.mesh('bun',b.verts() [:len(V)]*0+np.array(V),[(i*24+j,(i+1)*24+j,(i+1)*24+(j+1)%24,i*24+(j+1)%24) for i in range(14) for j in range(24)],hr,180); BUNV=np.array(V)
    for sl in WO.bo.material_slots:
        if sl.material.name.startswith('eye_'):
            def ex(t,p): x=t.xyz(t.a('Attribute',attribute_name='eyep').outputs['Vector']); rr=t.m('SQRT',t.add(t.mul(x[0],x[0]),t.mul(x[2],x[2]))); w=t.ramp(rr,.0066,.0072); return dict(tone=t.mix(w,(.01,.01,.01),(1.,1.,1.)),a=t.mul(rr,9.),b=t.mul(rr,3.))
            sl.material=ll.mat(K,'eyei',col=(.85,.93,1.),extra=ex)
    WO.brows.data.materials.clear(); WO.brows.data.materials.append(m('browi',col=(.02,.03,.06),tone=.01))
    BAG=bpy.data.objects.new('bag',None); K.COL.objects.link(BAG); q=K.box('b',(.34,.40,.34),lea,.05,3); q.parent=BAG; q=K.tube('strap',[(.10,-.16,.15),(.16,-.12,.32),(.22,-.02,.52),(.16,.10,.32),(.10,.16,.15)],.012,lea); q.parent=BAG
    global XST; XST=K.tube('xstrap',[(0,0,i) for i in range(48)],.017,lea)
    BULB=K.lathe('newb',[(.055*sin(q),-.055*cos(q)) for q in np.linspace(.02,pi*.85,14)]+[(.022,.060),(.022,.095),(0,.095)],ll.mat(K,'bulb',col=(.85,.94,1.),em=.25,scale=3.,tone=1.),20,0)
    # ---- the bus, from outside
    BUS=bpy.data.objects.new('bus',None); K.COL.objects.link(BUS); bb=m('busb',col=(.62,.78,1.),a=(.3,.12,.95),b=(.2,1.,.3),scale=1.2,tone=.85); bw=m('busw',col=(.75,.88,1.),em=.8,scale=1.,tone=.6)
    for sz,lc,mm,bv in(((2.45,9.6,1.05),(0,0,.90),bb,.12),((2.40,9.4,.95),(0,0,1.85),bw,.05),((2.45,9.6,.55),(0,0,2.60),bb,.14)): q=K.box('bs',sz,mm,bv,3); q.location=lc; q.parent=BUS
    for yy in np.linspace(-4.7,4.7,8): 
        for sg in(-1,1): q=K.box('pil',(.06,.10,1.),bb,.01,1); q.location=(sg*1.205,yy,1.85); q.parent=BUS
    for yy in(-3.1,2.9):
        for sg in(-1,1): q=K.lathe('wh',[(0,-.13),(.46,-.13),(.48,.0),(.46,.13),(0,.13)],lea,28,.03); q.rotation_euler=(0,pi/2,0); q.location=(sg*1.08,yy,.48); q.parent=BUS
    rf=m('rf',col=c(.55),a=(.9,.2,.3),b=(.2,.9,.3),scale=1.6,tone=.35); q=K.box('roofp',(2.1,8.8,.06),rf,.02,2); q.location=(0,0,2.90); q.parent=BUS
    for yy,ln in((-2.6,1.5),(2.0,1.0)): q=K.box('hatch',(1.1,ln,.16),bb,.05,2); q.location=(0,yy,2.98); q.parent=BUS
    for sg in(-1,1): q=K.spot('hl',(sg*.8,4.9,.9),(sg*1.1,19,.0),9000,(1,1,1),58,.1); q.parent=BUS; q=K.box('hd',(.36,.06,.20),bw,.02,2); q.location=(sg*.8,4.83,.80); q.parent=BUS
    K.point('bin',(0,0,2.0),60,(1,1,1),.8).parent=BUS
    # ---- home: one warm window over a door, at the far end of the way
    warm=ll.mat(K,'warm',emc=(1.,.62,.26),col=(1.,.60,.20),em=3.2,scale=2.,tone=1.); hp=np.array([hx-RD/2-2.55,hy+BSY*.0+RD/2+6.,0]); HOMEL=[K.box('win',(.08,1.5,1.7),warm,0)]; HOMEL[0].location=(hx-RD/2-2.50,hy+RD/2+7.,5.2); K.point('wl',(hx-RD/2-.9,hy+RD/2+7.,5.0),420,AMB,.4)
    q=K.box('winr',(3.4,3.0,.10),warm,0); q.location=(hx-RD/2-5.2,hy+RD/2+7.,16.); HOMEL.append(q)   # the same light, seen from above, coming up through its skylight
    # ---- inside the bus, on its own ground
    n1=set(bpy.data.objects); I=lambda nm,sz,lc,mm,bv=.02,rx=(0,0,0):(lambda q:(setattr(q,'location',(IX+lc[0],lc[1],lc[2])),setattr(q,'rotation_euler',rx),q)[2])(K.box(nm,sz,mm,bv,3)); seat=m('seatm',col=c(.85),a=(.3,.25,.95),b=(1.,.2,.2),scale=1.5,tone=.55); trim=m('trim',col=c(.8),a=(.4,.5,.8),b=(.8,-.4,.5),scale=1.3,tone=.5)
    I('fl',(2.6,7,.06),(0,1.8,-.03),trim,0); I('back',(2.5,.10,2.3),(0,-.62,1.15),trim,.01); I('ceil',(2.6,7,.06),(0,1.8,2.28),trim,0)
    for x in(-.82,-.28,.28,.82): I('sq',(.50,.50,.13),(x,-.14,.42),seat,.05); I('sb',(.50,.13,.66),(x,-.43,.80),seat,.05,(-.14,0,0))
    I('low',(.06,7,.92),(1.26,1.8,.46),trim,.01); I('hi',(.06,7,.40),(1.26,1.8,2.10),trim,.01); [I('pl',(.07,.09,1.1),(1.26,yy,1.40),trim,.01) for yy in(-.56,2.05)]; I('low2',(.06,7,2.3),(-1.28,1.8,1.15),trim,.01); K.tube('pole',[(IX-.35,.55,0),(IX-.35,.55,2.26)],.018,lad)
    INT=[o for o in bpy.data.objects if o not in n1]
    EXT=bpy.data.objects.new('ext',None); K.COL.objects.link(EXT); wallx=m('wallx',col=c(.66),tone=.5,extra=fac)
    for k in range(9): q=K.box('fx',(6,8.6,11+2.*(k%3)),wallx,0); q.location=(IX+11.5,-8+9.*k-34,5.5); q.parent=EXT
    q=K.box('warm2',(.10,1.35,1.60),warm,0); q.location=(IX+8.46,-6.7,2.95); q.parent=EXT; 
    for dx,sz in((0,(.13,.06,1.70)),(0,(.13,1.42,.06))): q=K.box('mun',sz,wallx,0); q.location=(IX+8.42,-6.7,2.95); q.parent=EXT
    K.box('rd2',(16,90,.1),road,0).location=(IX+9,0,-.55)
    # lamps sliding by; the last one is hers, and its bracket stands between its light and the glass
    SWP=K.point('sw',(IX+6.5,0,4.6),520,AMB,.10); SWP.data.shadow_soft_size=.025
    GOB=K.emblem('gob',.25,mk,.012,ridge=False)
    K.area('cab',(IX-.4,1.3,2.2),(IX+.3,.0,.9),.7,5.5,(1,1,1)); SKY=K.area('sky',(LP[0]-6,-9,9),(LP[0],0,1.5),5.,620,(1,1,1)); K.world(lambda t,x,y,z:((.075,.075,.075,1),(0,0,0,1)))
def ladpt(h):
    a,b=LAD; return LP+a+(b-a)*((h-.15)/(b[2]-a[2]))
GR=.15
def twist(f):
    """wrist angle -1..1 and how far the globe has turned: it only turns while the hand is turning it"""
    w=0.;g=0.;pw=0.
    for a,b,sg in((216,232,-1),(269,291,1)):
        per=(b-a)/2.
        for q in range(a,min(int(f),b)+1):
            u=((q-a)%per)/per; w=sg*(sm(0,.62,u)*2-1 if u<.62 else 1-2*sm(.62,1,u)); w*=sm(a,a+3,q)*(1-sm(b-3,b,q)); g+=max(0.,sg*(w-pw))*sg*radians(34); pw=w
        if f>b: w=0.;pw=0.
    return w,g
def carry(f):
    """where the globe is while she changes it: out from between the arms, down into the bag, and a new one back up the same way"""
    G=np.array([LP[0],LP[1],GZ]); u=ss(232,248,f) if f<251 else 1-ss(251,268,f); q=BAGP+np.array([-.02,.05,.17]); P=[G,G+[-.05,-.36,-.02],q+[0,.03,.55],q]
    return (1-u)**3*P[0]+3*u*(1-u)**2*P[1]+3*u*u*(1-u)*P[2]+u**3*P[3],u
BAGP=np.array([0,0,0.])
def climb(b,h,reach=0.,f=0):
    """two feet and two hands on real rungs; each lets go only to take the next"""
    from figure import eul,rot,nrm
    qs=h/.29; side=sin(pi*qs)*(1-reach); lag=sin(2*pi*qs)*(1-reach)   # weight goes over the foot that pushes; the shoulders arrive after the hips
    R=rot((0,0,1),pi); b.reset((0,0,0),R); b.fk(); hip=(b.j('upperleg01.L')+b.j('upperleg01.R'))/2; dr=.29; lean=9
    fp=ladpt(.15+h); hz=.80+.15+h; up_=reach*(1-carry(f)[1]) if reach>0 else 0.; lean+=9*up_; b.loc=fp+np.array([-.09*up_,-.20+.06*reach+.11*up_,hz-fp[2]+.15*up_])*1.-hip+np.array([.040*side,-.012*lag,.014*lag]); b.set(spine05=(lean*.4+2.5*lag,0,5*side),spine03=(lean*.3+2*lag,0,-3*side),spine02=(2+3*up_+1.5*lag,-5*up_+4*side,-3*side),neck01=(-7-6*reach,0,0),neck02=(-6-5*reach,0,0),head=(-12-9*reach,0,0)); b.fk(); L=(LAD[1]-LAD[0]); L/=np.linalg.norm(L)
    for i,(k,sg) in enumerate((('L',-1),('R',1))):
        q=h/dr/2+(.5 if k=='R' else 0); n=floor(q); fr=q-n; e=sm(.55,1.,fr); rz=((n+e)*2-(1 if k=='R' else 0))*dr+.15+.29*L[2]; rz=max(rz,.15+(.0 if h<.05 else 0)); p=ladpt(rz)+np.array([sg*.09,-.10*sin(pi*e)-.035,.105+.05*sin(pi*e)]); b.leg(k,p,pole=(sg*.25,1,.25),foot=R@eul(-4,0,0))
        q=h/dr/2+(0. if k=='R' else .5); n=floor(q); fr=q-n; e=sm(.5,.95,fr); rz=((n+e)*2-(1 if k=='L' else 0))*dr+.15+.29*L[2]*1+1.17; rz=min(rz,3.95); p=ladpt(rz)
        if reach>0 and k=='L':   # the near hand does it, where we can see it
            c,u=carry(f); n=nrm(np.array([.80,.58,-.12])); fg=nrm(np.array([-.05,.50,.80])*(1-u)+np.array([.15,.25,-.95])*u); fg=nrm(fg-n*(fg@n)); tw=radians(34)*twist(f)[0]; fg=fg*cos(tw)+np.cross(n,fg)*sin(tw); off=.05*sm(290,298,f); tgt=c-n*(GR+.018+off)-fg*.085; w0=p+np.array([sg*.13,-.080,-.005]); w=w0*(1-reach)+tgt*reach; b.arm(k,w,pole=(sg*.9,-.35,-.6),hand=(nrm(n*reach+np.array([0,.55,-.75])*(1-reach)),nrm(fg*reach+np.array([0,.85,.50])*(1-reach)))); b.curl(k,(30,32,34,38),spread=9,thumb=(14,-14,20)); continue
        b.arm(k,p+np.array([sg*.13,-.080,-.005]),pole=(sg*.75,-.45,-.7),hand=((0,.55,-.75),(0,.85,.50))); b.curl(k,(58,62,66,70),thumb=(24,-6,26))
    b.fk(); return b
REACH=(LP[0]+.10,-.10,GZ-.02)
def bagat(b,h,f):
    """the tool bag hangs at her near hip, held still against her by its strap"""
    global BAGP
    climb(b,h,0.,f); BAGP=b.j('spine03')+np.array([-.345,-.05,-.46+.008*sin(h*2*pi/.29)])
def xstrap(b):
    """over the far shoulder, across the chest, down to the bag and back up behind her: it is what the weight hangs from"""
    import kit; j=b.j; S=j('neck01')*.52+j('upperarm01.R')*.48+np.array([0,0,.085]); m=j('spine03'); l=j('spine05'); u=j('spine01'); B=BAGP
    P=np.array([B+[.02,.15,.10],B+[.07,.16,.21],l+[-.175,.15,.07],m+[-.07,.205,.03],u*.6+m*.4+[.03,.185,.02],S+[0,.085,-.015],S+[.005,.0,.012],S+[0,-.085,-.02],u*.5+m*.5+[.02,-.165,.0],m+[-.08,-.185,-.03],l+[-.175,-.165,.05],B+[.07,-.16,.21],B+[.02,-.15,.10]])
    Q=np.array([kit.cr(P,t) for t in np.linspace(0,1,48)]); XST.data.splines[0].points.foreach_set('co',np.c_[Q,np.ones(48)].astype('f4').ravel()); XST.data.update_tag()
def walkin(b,x,look):
    from cast import stand
    ph=x*2*pi/1.30; sw=min(1,abs(x)*1.6); y=-1.55-x; st=.34*sin(ph)*sw; stand(b,LP[0]+1.12,y,.0 if 0 else .15*0,176,w=.09,step=st,lean=3,toe=5,look=look); return b
def asleep(b,f,mv):
    from figure import eul,rot
    b.reset((0,0,0),rot((0,0,1),pi)); b.fk(); hip=(b.j('upperleg01.L')+b.j('upperleg01.R'))/2; br=.8*sin(f*2*pi/104)*(1-sm(796,806,f))+5.2*(sm(800,824,f)-1.25*sm(828,872,f));  jg=.5*sin(f*.9)*mv; b.loc=np.array([IX+.78,-.16,.575+.002*jg])-hip; b.set(spine05=(-7,0,0),spine04=(3,5,0),spine03=(5+br,6,0),spine02=(5,5,0),neck01=(3,6,4),neck02=(2,8,4),head=(2+jg*.6-4*sm(800,824,f)+7*sm(828,872,f),13,10)); b.fk()
    for k,sg in(('L',-1),('R',1)): b.leg(k,np.array([IX+.78+sg*.13,.36+.05*(sg>0),.115]),pole=(sg*.08,1,.6),foot=rot((0,0,1),pi)@eul(0,0,-sg*7)); sh=b.j('upperarm01.'+k); b.arm(k,np.array([IX+.78+sg*.085,.17,.735+.02*(sg>0)]),pole=(sg*.9,-.5,-.3),hand=((-sg*.15,.1,-1.),(-sg*.80,.62,-.10))); b.curl(k,(24,28,32,36),thumb=(10,0,14))
    b.fk(); b.fw=dict(eyeBlink=1.,browInnerUp=.75*sm(806,822,f)*(1-.6*sm(840,876,f)),mouthSmile=.38*sm(836,872,f)); return b
def pose(K,f):
    from mathutils import Vector
    s,a,b=shot(SHOTS,f); hide=lambda o,h:setattr(o,'hide_render',bool(h)); g=lit(f); K.setv('glow',2.6*g); K.setv('mkt',.9 if s not in('out','pre','climb','fix') else (.9 if s=='fix' else .16+.74*g)); LIT.data.energy=(2300 if s!='fix' else 235)*g; SKY.data.energy=620*{'fix':.20,'over':.10}.get(s,1.); [setattr(l.data,'energy',4600*(.0 if s in('out','pre','climb','fix') else 1.)*(1+2.2*exp(-((f-(352+4.4*i))/7.)**2)*(s=='over'))) for i,l in enumerate(PL)]; b_=WO.b; inn=s in('seat','coat')
    for o in INT: hide(o,not inn)
    for o in EXT.children: hide(o,not inn)
    for o in GOB.children: hide(o,s!='coat')
    s_=s; hide(BULB,True); [hide(c,s=='over' and f<330) for c in BUS.children]
    WO.show(s!='bus'); [hide(c,inn or s=='bus' or s=='over') for c in BAG.children]; hide(HOMEL[1],s not in('over','bus')); hide(XST,s not in('climb','fix')); [hide(c,True) for c in BAG.children if c.name.startswith('strap') and s not in('out','pre')]
    if s in('out','pre'):
        f=f-900 if s=='pre' else f; x=1.60*(1-cl((f+18)/40.)) if f<22 else 0; x=x if x<.25 else x; sl=sm(16,30,f)*(1-sm(44,62,f)); lk=(-8*sm(44,64,f),15*sl-26*sm(44,64,f)); walkin(b_,x,lk); b_.set(spine03=(4+7*sl,0,0),spine02=(3+6*sl,0,0)); [b_.set(**{'clavicle.'+k_:(0,0,0)}) for k_ in ()]; b_.fk(); b_.fw=dict(browInnerUp=.3*sm(20,40,f)); BAG.location=tuple(b_.j('wrist.L')+np.array([0,.02,-.52])); BAG.rotation_euler=(0,0,.1)
    elif s in('climb','fix','over'):
        h=hf(f); rc=sm(210,226,f)*(1-sm(318,330,f)) if s!='climb' else 0.; bagat(b_,h,f); climb(b_,h,rc,f); b_.fw=dict(eyeSquint=.35*(sm(FIX-3,FIX+2,f)),browInnerUp=.2,mouthSmile=.25*sm(FIX+4,FIX+18,f)); BAG.location=tuple(BAGP); BAG.rotation_euler=(.03*sin(h*2*pi/.58),0,.05); xstrap(b_); c,_=carry(f) if s!='climb' else (np.array([LP[0],LP[1],GZ]),0); GLB.location=tuple(c); GLB.rotation_euler=(-twist(f)[1],0,0)
    if s=='bus': d=busd(f); p,u=smoothway(d); n=np.array([u[1],-u[0]]); BUS.location=(p[0]+n[0]*2.1,p[1]+n[1]*2.1,0); _,ua=smoothway(d+3); tr=u[0]*ua[1]-u[1]*ua[0]; BUS.rotation_euler=(.006*sin(f*.31),.32*tr+.012*sin(f*.23),atan2(u[1],u[0])-pi/2)
    else: BUS.location=(0,400,0)
    SWP.data.energy=0
    if inn:
        asleep(b_,f,moving(f)); e=ext(f); EXT.location=(0,e,0) if 1 else 0
        if s=='seat': y=((e*1.0)%9.0)-4.5; SWP.location=(IX+6.5,y*1.7+.6,4.3); SWP.data.energy=4000*max(0,1-abs(y)/4.6)
        else:
            L=np.array([IX+7.0,10.5+e*1.0,3.9]); T=(b_.j('spine02')+b_.j('spine03'))/2+np.array([-.055,.13,.150]); q=.72; G0=np.array([IX+7.0,10.5,3.9]); gp=G0+(T-G0)*q+[0,e,0]; SWP.location=tuple(L); SWP.data.energy=14500*(1-.6*cl(e/9.)); d=Vector(tuple(T-G0)); GOB.location=tuple(gp); GOB.rotation_euler=(0,0,atan2(d.y,d.x)-pi/2)
    WO.pose(); import dress as D; from figure import BI; BUN.hide_render=s=='bus'; BUN.data.vertices.foreach_set('co',D.s_carry(b_,BI['head'],BUNV).astype('f4').ravel()); BUN.data.update()
def score(M):
    """The lamp is the lowest reed of a harmonica: it dies in the first half second and comes back when she has fixed it, and that is all the harmonica ever plays. Every lamp she has mended is one string plucked on a dan tranh, unevenly, the way lights come into view. The bus is a player's breath in a didgeridoo, idling. Her ladder is boots and iron, no two steps the same. Nobody is told to feel anything."""
    import real as R
    q=np.random.default_rng(12); P=lambda x,f,g,pan=0,w=.3:M.put(x,f,g,pan,w); HM='Harmonica-Hohner-Special20-F'; CO='Conga'
    hm=lambda f,n_,d,g,kind='_Normal_',pan=0.,w=.35,hi=None:P((lambda x:M.bp(x,90,hi or 4200))(R.play(HM,n_,'_Normal_' if d>.9 else '_Soft_|_Vib_|_Normal_',d=d*1.10,att=.07,rel=.24,scoop=18,drift=4,swell=.25,breath=.02,seed=int(f))),f+q.uniform(-1.6,1.6),g,pan,w)
    hm(0,'F3',.45,.60,pan=.2,hi=1500); P(R.hit('Hi-Hat Cymbal','HitC_v3',-2,0,.10,900,8000,.06),4,.35,.2,.4); P(R.hit('Hi-Hat Cymbal','HitC_v2',2,1,.08,900,8000,.05),9,.28,.2,.4); P(R.hit('Cowbells','Cowbell2_Muted_v2',-3,0,.25),OUT_,.50,.2,.45)
    for k in range(3): P(R.hit(CO,'Tumba_HitFM_v3',-6,k%2,.3,None,900),max(0,-4+10*k),.50*(1-.15*k),-.15,.3)      # her boots
    last=-1
    for f in range(104,220):
        n=int(hf(f)/.29)
        if n!=last:
            last=n; w=q.uniform(.75,1.25); P(R.hit('Brake Drum','Drum1_YarnM',-9+q.uniform(-2.5,2.5),n,.42,120,1500,.3),f+q.uniform(-.8,.8),.34*w,.1*(-1)**n,.35); P(R.hit('Cajon','hit1_mp|hit2_mp',-9+q.uniform(-2,2),n,.22,None,850,.15),f+q.uniform(-.3,.6),.52*w,.05*(-1)**n,.25); P(R.hit('Cabasa','Hit',-7+4*q.random(),n,.10,700,4200,.07),f+2+3*q.random(),.13*w,-.1,.2)
            if n%3==1: P(R.hit('Guiro','Slow',-15+q.uniform(-2,2),n%2,.35,160,1300,.2),f+1,.16,.15,.3)
    for f in(111,137,149,176,191,214,238,262): P(R.hit('Cabasa','Hit',-8+4*q.random(),int(f)%3,.22,500,3400,.15),f,.12,q.uniform(-.3,.2),.25)      # her coat
    for f in(227,230,233,271,275,279,283,287): P(R.hit('Hi-Hat Cymbal','HitC_v1',7,int(f)%2,.04,2500,None,.03),f,.24,.1,.35)      # threads of the bulb
    P(R.hit(CO,'Conga_HitFM_v1',-5,0,.2,None,1100),248,.45,-.1,.3); P(R.hit('Cowbells','Cowbell2_Muted_v2',4,0,.12),268,.26,.2,.35)
    M.hush(288,FIX-.5,.25)
    # on
    P(R.hit('Hi-Hat Cymbal','HitC_v2',0,0,.08,900,None,.05),FIX,.45,.1,.4); P(R.play(HM,'F3','_Normal_',d=2.8,att=.55,rel=1.0,scoop=10,drift=4,swell=.5,breath=.0,seed=5)*1.,FIX+1,.34,.05,.5); P(M.bp(R.note(HM,'F3','_Normal_',d=1.0,att=.02,rel=.6),60,420),FIX+1,.40,.1,.3)
    # one string for every lamp behind her, as it comes into view
    DT='Dan Tranh'; pl=lambda f,n_,g,pan=0,w=.6,lv='vib_mf':P(R.note(DT,n_,lv,d=4.,rel=1.8),f,g,pan,w)
    for f,n_,g in((318,'F2',.40),(338,'C3',.34),(352,'F3',.40),(361,'A3',.34),(373,'C4',.40),(379,'G3',.28),(392,'A3',.36),(401,'F4',.40),(408,'C4',.28),(419,'D4',.36),(431,'C4',.32),(436,'A3',.26),(447,'G3',.34),(460,'A3',.38),(466,'C4',.26),(479,'F3',.40),(480.5,'F2',.34),(494,'C3',.26)): pl(f+q.uniform(-.8,.8),n_,g,q.uniform(-.6,.6))
    # the bus
    sr=M.SR; ff=M.t*30; x=R.load([p for p in R.files('Didgeridoo') if 'Sus' in p][1]); x=x[int(.6*sr):]; L=len(x); fa=int(.5*sr); x=x.copy(); x[:fa]=x[:fa]*np.linspace(0,1,fa)+x[-fa:]*np.linspace(1,0,fa); x=x[:-fa]
    sp=np.interp(ff,[0,498,540,612,790,STOPF,900],[-9,-9,-4.5,-4,-4.5,-10,-10.3])+.35*np.sin(ff*.11)+.2*np.sin(ff*.37+1); y=np.interp(np.cumsum(2**(sp/12))%(len(x)-2),np.arange(len(x)),x); g=np.interp(ff,[0,496,535,612,622,790,STOPF,900],[0,0,.32,.38,.42,.40,.24,.20]); M.extra0=(M.bp(y,45,900)*g)[:,None]
    
    for f in(552,690,741): P(R.hit(CO,'Tumba_HitN_v3',-12,int(f)%2,.35,None,500),f,.45,0,.3); P(R.hit('Shaker, Large','',-8,0,.15,300,3000,.1),f+2,.20,.3,.3)      # the road
    for f,n_,g in((640,'F2',.34),(652,'C3',.28),(668,'A3',.30),(704,'G3',.28),(719,'F3',.30),(752,'C3',.26)): pl(f+q.uniform(-1,1),n_,g,q.uniform(-.3,.3),.45)
    u=M.tt(1.5); P(M.bp(q.normal(size=len(u)),350,1500)*np.sin(np.pi*np.clip(u/1.5,0,1))**1.5,827,.16,.05,.2)      # she breathes out
    P(R.hit('Cajon','hit1_mp',-12,1,.3,None,600),STOPF-1,.30,.2,.3)      # the brake, and that is all
    hm(STOPF+6,'F3',1.5,.34,hi=1300)      # the lamp finds her: the same reed
    for f,n_,g in((792,'A3',.28),(806,'C4',.30),(STOPF+8,'F3',.36),(STOPF+9.5,'F2',.34),(STOPF+20,'A3',.30),(STOPF+33,'C4',.30)): pl(f,n_,g,q.uniform(-.3,.3),.55)
    M.extra=M.extra0+M.nz(170,620)*(.010*np.interp(M.F_,[0,300,420,508,620,900],[1,1,1.6,1.1,.3,.3]))[:,None]
NT=lambda s:41.2*2**(s/12)
ROOM=(3.0,.70)
