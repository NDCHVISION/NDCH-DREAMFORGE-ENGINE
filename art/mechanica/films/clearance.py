"""CLEARANCE. A bell passes a hand's width from a still man's face. Metres. The swing plane is y=0, the pivot hangs at PZ; the bell is a true pendulum, 75 frames a swing, 12 swings, so the loop is exact.
Swept volume: the lip never comes nearer the wall than y=RL. The hollows put the nose at y=RL+GAP. That gap is measured in gap(), not claimed."""
import numpy as np,os
from math import *
from clock import *
T=75; A=radians(58); PZ=3.36; LIP=1.86; RL=.74; GAP=.115; FY=RL+GAP   # FY: where the nose is
SHOTS=[('front',0,112),('side',112,218),('floor',218,292),('swap',292,505),('yoke',505,590),('teach',590,712),('side2',712,790),('close',790,900)]
CAPS=[(['It has *never*','touched him.'],0,84),(['Nobody is born','that *calm.*'],120,212),(['Someone stood here','*before* him.'],352,452),(['Show someone','where to *stand.*'],718,872)]
SHUT={'front':.5,'close':.5}; BLEND=0; ZSOFT={}
def th(f): 
    """large-angle pendulum, close enough to the elliptic solution"""
    p=2*pi*(f)/T; return A*(sin(p)+.018*sin(3*p))
def nose(who): return FY
HD=.026   # how deep the hollows are worn
HOL=[(.118,FY+.108),(-.118,FY+.108)]   # centres of the two hollows, x and y (toes point at the bell)
def camera(f):
    s,a,b=shot(SHOTS,f); t=(f-a)/(b-a); w=wob(f)*.006
    if s=='front': return C((.03+w[0],-3.05+.75*sm(0,1,t),1.62+w[2]),(0,.6,1.56+.04*t),44,0,3.7,4.5)
    if s=='side': return C((3.15+w[0],FY-.13-.03*t+w[1],1.63+w[2]),(0,FY-.10-.02*t,1.645),62,0,3.15,2.6)
    if s=='floor': return C((.46-.16*t+w[0]*.5,-.55+.10*t,.62-.06*t),(-.04,FY+.045,.0),38,0,1.52,3.2)
    if s=='swap': return C((-.62+.22*t+w[0],-.42-.05*t,.86-.06*t),(.02,FY+.05,.03),34,0,1.55,4.)
    if s=='yoke': return C((-.34+.12*t+w[0],-1.12,2.86+w[2]),(0,0,PZ-.13),23,0,1.2,5.6)
    if s=='teach': return C((-1.05+.30*t+w[0],-2.35+.35*t,1.60+w[2]),(.20,FY+.05,1.50),74,0,3.2,3.6)
    if s=='side2': return C((3.15+w[0],FY-.13,1.55),(0,FY-.09,1.565),62,0,3.15,2.6)
    # the last pass: the camera falls back to where the film began, and the bell itself changes one of them for the other
    e=sm(863,900,f); w0=wob(900)*.006; t=min(t,.68); m=lambda p,q:tuple(np.array(p,float)*(1-e)+np.array(q,float)*e); g=lambda p,q:p*(1-e)+q*e
    return C(m((0+w[0]*.4,-1.95+.45*t,1.575),(.03+w0[0],-3.05,1.62+w0[2])),m((0,FY,1.565),(0,.6,1.56)),g(62+4*t,44),0,g(2.75-.45*t,3.7),g(3.6,4.5))
def look(f,x):
    s=x.s; return dict(ex={'side':1.7,'side2':2.5,'floor':1.55,'swap':1.55,'yoke':2.0,'close':1.2+.25*sm(863,900,f)}.get(s,1.45),bloom=.45,thr=1.1,tint=(1.,.84,.66),ca=.0008,streak=.10,grade=(1.02,1.,.97),sharp=.16)
def start(): return None
def air(f,x):
    x.fog(.012,.10,0,16,.8,1.1,(.05,.02),(.006,.007,.010),(.12,.075,.035),(-.8,.5,.35),5)
    x.shaft((-3.6,2.0,3.1),(3.2,-1.2,-2.6),6.,.20,.62,(.12,.075,.036),.4)
    r=np.random.default_rng(5); n=900; p=r.uniform([-2,-2.2,0],[2,1.4,3],(n,3)); v=r.normal(0,.0016,(n,3)); q=p+v*f+np.c_[.05*np.sin(f*.02+p[:,2]*3),0*p[:,0],-.0012*f+0*p[:,0]]; q[:,2]%=3.; d=np.cos(2*pi*f/T)*np.exp(-((q[:,1])/.8)**2)*np.exp(-((q[:,2]-1.6)/.9)**2); q[:,0]+=.14*np.sin(2*pi*f/T-.6)*np.exp(-((q[:,1])/.8)**2); x.dust(q,q-v,np.tile([.9,.6,.36],(n,1))*r.uniform(.03,.20,(n,1)),np.full(n,.0016),x.c['foc'],.010)
def build(K):
    global KP,NV,CK,CN,BELL,STEP
    import bpy
    from cast import Actor,Clip,stand,clothmat
    import dress as D
    from figure import eul,nrm,rot,BI
    S=K
    bronze=K.mat('bronze',lambda t:(lambda p:(lambda n,q,dr:dict(col=t.mix(t.ramp(n,.45,.72),t.mix(q[1],(.42,.235,.085),(.66,.40,.16)),(.075,.115,.090)),met=t.m('SUBTRACT',1.,t.mul(t.ramp(n,.5,.75),.7)),ro=t.add(.24,t.mul(n,.28)),nor=t.bump(t.add(t.mul(dr,.4),t.mul(t.noise(p,26.,5),.5)),.32,.006)))(t.noise(t.a('Mapping',{'Vector':p,'Scale':(1.,1.,.5)}).outputs[0],3.2,6),t.tex(p,1.1),t.noise(p,9.,5)))(t.pos()))
    st_=K.stone('stone',(.028,.027,.028),(.105,.098,.092),.84,1.1,.6,world=True,dist=.03); wood=K.mat('oak',lambda t:(lambda n:dict(col=t.mix(n,(.030,.019,.012),(.115,.072,.044)),ro=.78,nor=t.bump(n,.6,.012)))(t.noise(t.a('Mapping',{'Vector':t.pos(),'Scale':(1.6,14.,14.)}).outputs[0],2.2,7,.65,1.))); iron=K.mat('iron',lambda t:dict(col=(.045,.043,.042),met=.8,ro=t.add(.34,t.mul(t.noise(t.pos(),14.,4),.3)),nor=t.bump(t.noise(t.pos(),30.,4),.4,.004)))
    # ---- floor: a height field with two boot-shaped hollows worn into it, polished at the bottom
    n=420; X=np.linspace(-3,3,n); Y=np.linspace(-3.2,2.2,n)
    X=np.sort(np.r_[np.linspace(-3,3,140),np.linspace(-.42,.42,260)]); Y=np.sort(np.r_[np.linspace(-3.2,2.2,130),np.linspace(FY-.25,FY+.45,240)]); gx,gy=np.meshgrid(X,Y); r=np.random.default_rng(3)
    from scipy.ndimage import gaussian_filter as gf
    def boot(cx,cy,k):
        u=gx-cx; v=gy-cy; a=radians(7*k); uu=u*cos(a)+v*sin(a); vv=-u*sin(a)+v*cos(a); 
        q=np.interp(vv,[-.172,-.160,-.135,-.075,-.02,.035,.075,.110,.137,.150],[0,.030,.049,.060,.055,.045,.046,.047,.034,0]); w_=.003+.0009*(np.sin(gx*90+gy*37)+np.sin(gy*120-gx*61)); e=np.clip((q+w_-abs(uu))/.017+.35,0,1)*(q>0); e=e*e*(3-2*e); return -HD*e*(1+.10*np.exp(-((vv+.08)/.05)**2)-.16*np.exp(-((vv-.02)/.03)**2))-.0035*np.exp(-np.hypot(uu/.085,vv/.17)**4)
    z=np.zeros_like(gx); 
    for i,(cx,cy) in enumerate(HOL): z=np.minimum(z,boot(cx,cy,1 if i==0 else -1))
    jy=[-2.4,-1.5,-.62,.30,1.35]; joint=np.zeros_like(gx)
    for q in jy: joint=np.maximum(joint,np.exp(-((gy-q)/.010)**2))
    for i,q in enumerate(jy): m=(gy>q)&(gy<(jy+[9])[i+1]); 
    for x0,y0,y1 in ((-.95,.30,1.35),(1.05,.30,1.35),(.2,-.62,.30),(-1.6,-.62,.30),(1.9,-.62,.30),(-.7,-1.5,-.62),(1.2,-1.5,-.62)): joint=np.maximum(joint,np.exp(-((gx-x0)/.010)**2)*((gy>y0)&(gy<y1)))
    z-=.012*joint; z+=.0035*np.sin(gx*2.1+gy)*np.sin(gy*1.7)
    V=np.c_[gx.ravel(),gy.ravel(),z.ravel()]; nx,ny=len(X),len(Y); worn=K.mat('worn',lambda t:(lambda p,w:dict(col=t.mix(w,t.mix(t.noise(p,3.4,6),(.060,.054,.049),(.17,.15,.13)),(.150,.128,.104)),ro=t.m('SUBTRACT',.80,t.mul(w,.34)),nor=t.bump(t.mul(t.add(t.noise(p,22.,6),t.mul(t.noise(p,90.,4),.4)),t.inv(t.mul(w,.55))),.55,.010)))(t.pos(True),t.a('Attribute',attribute_name='wear').outputs['Fac']))
    fl=K.mesh('floor',V,[(i*nx+j,i*nx+j+1,(i+1)*nx+j+1,(i+1)*nx+j) for i in range(ny-1) for j in range(nx-1)],worn,180); a=fl.data.attributes.new('wear','FLOAT','POINT'); a.data.foreach_set('value',np.clip(-(z+.012*joint)/HD,0,1).astype('f4').ravel())
    # ---- back wall with the niche his back is against, side slit for the light, timber frame
    rr=np.random.default_rng(8); y0=FY+.52
    for i in range(13):
        zz=i*.36; xx=-3.2+(.5 if i%2 else 0)-rr.uniform(0,.2)
        while xx<3.2: w=rr.uniform(.55,.95); K.box('blk',(w-.012,.4,.348),st_,.018,2,org=(w/2,.2,.174)).location=(xx,y0+rr.uniform(0,.035),zz); xx+=w
    for x in (-1.95,1.95):
        K.box('post',(.26,.26,4.6),wood,.02,2,org=(0,0,2.3)).location=(x,.15,0); K.box('post2',(.24,.24,4.6),wood,.02,2,org=(0,0,2.3)).location=(x,-1.35,0); K.box('rail',(.22,1.9,.26),wood,.02,2).location=(x,-.55,PZ-.24)
        o=K.box('brace',(.16,.18,2.0),wood,.02,2); o.location=(x,-.75,2.35); o.rotation_euler=(radians(38),0,0)
    K.box('beam',(4.4,.26,.30),wood,.02,2).location=(0,.15,PZ+.74); K.box('beam2',(4.4,.26,.30),wood,.02,2).location=(0,-1.35,PZ+.74)
    for y in (-1.35,.15):   # axle bearings carried on cross beams either side of the bell
        K.box('cross',(4.1,.24,.26),wood,.02,2).location=(0,y,PZ-.19); o=K.lathe('brg',[(.055,-.07),(.12,-.07),(.13,-.05),(.13,.05),(.12,.07),(.055,.07)],iron,48,.0); o.rotation_euler=(pi/2,0,0); o.location=(0,y,PZ)
    o=K.lathe('axle',[(0,-.95),(.05,-.95),(.05,.95),(0,.95)],iron,48,0); o.rotation_euler=(pi/2,0,0); o.location=(0,-.6,PZ)
    # ---- the bell, hung from the mark. The axle runs through the opening of the mark; the arch bears on it. Take the mark away and the bell falls.
    BELL=bpy.data.objects.new('bell',None); K.COL.objects.link(BELL); h=1.18; top=-(LIP-h); R=RL
    o_=[(.0,1.0),(.10,1.0),(.27,.985),(.40,.955),(.475,.90),(.505,.82),(.53,.70),(.565,.52),(.62,.33),(.70,.18),(.80,.085),(.915,.03),(1.,.0)]; i_=[(.985,-.012),(.93,.0),(.80,.055),(.70,.13),(.60,.29),(.535,.50),(.50,.70),(.475,.82),(.43,.89),(.25,.95),(0,.955)]
    P=[(q*R,top-h+zz*h) for q,zz in o_+i_]; b=K.lathe('bellb',P,bronze,200,.012,40); b.parent=BELL
    for zz,q,w in ((.075,.835,.010),(.115,.775,.007),(.80,.512,.008),(.845,.498,.006),(.50,.572,.006)): o=K.ring('mould',q*R,K.rprof(.010,w,.004),bronze,160); o.location=(0,0,top-h+zz*h); o.parent=BELL
    for i in range(40):   # raised band of leaves under the shoulder
        a=2*pi*i/40; q=.528*R; o=K.lathe('leaf',[(0,.004),(.010,.003),(.016,0)],bronze,10,0); o.scale=(1,2.,1); o.location=(q*cos(a),q*sin(a),top-h+.735*h); o.rotation_euler=(pi/2,0,a+pi/2); o.parent=BELL
    EH=.86; s8=EH/8; e=K.emblem('mark',EH,K.gold('yoke',tone=(.86,.56,.22),dark=(.40,.23,.08),ro=.26,scale=2.2,brush=.3,age=.15),.075); e.location=(0,0,-(7.2-4)*s8+.052); e.parent=BELL
    foot=-(7.2-4)*s8+.052-4*s8
    K.box('crown',(.30,.24,abs(top-foot)+.10),bronze,.03,3).parent=BELL; bpy.data.objects['crown'].location=(0,0,(top+foot)/2+.0)
    for k in(-1,1): o=K.tube('strap',[(k*.10,-.09,foot+.12),(k*.20,-.12,(top+foot)/2),(k*.26,-.10,top+.01)],.022,iron); o.parent=BELL; o=K.tube('strap',[(k*.10,.09,foot+.12),(k*.20,.12,(top+foot)/2),(k*.26,.10,top+.01)],.022,iron); o.parent=BELL
    K.mover(BELL,lambda f:K.M((0,-.0,PZ),K.ax((0,-1,0),th(f))))
    CLAP=bpy.data.objects.new('clap',None); K.COL.objects.link(CLAP); o=K.lathe('clapb',[(0,-1.13),(.05,-1.12),(.085,-1.05),(.085,-1.0),(.035,-.92),(.026,-.10),(.0,-.08)],iron,32,.01); o.parent=CLAP; K.mover(CLAP,lambda f:(lambda a:K.M((0,0,0),None) if 0 else K.M((sin(-0)*0-sin(-th(f))*(-(top-.10)),0,PZ-cos(th(f))*(-(top-.10))),K.ax((0,-1,0),a)))(th(f)+.42*sin(2*pi*f/T+2.6)))
    # ---- the two of them
    wool=clothmat(K,'wool',(.020,.021,.026),(.050,.050,.058)); lin=clothmat(K,'linen',(.20,.16,.115),(.32,.265,.195),.95,.15); trou=clothmat(K,'trou',(.022,.020,.019),(.052,.047,.043)); trou2=clothmat(K,'trou2',(.050,.045,.040),(.10,.09,.078)); lea=K.mat('lea',lambda t:dict(col=t.mix(t.noise(t.pos(),18.,4),(.020,.011,.007),(.060,.034,.020)),ro=t.add(.32,t.mul(t.noise(t.pos(),50.,3),.3)),coat=.15)); lea2=K.mat('lea2',col=(.030,.026,.026),ro=.38,coat=.2); gh=K.mat('grey',lambda t:dict(col=t.mix(t.noise(t.pos(),160.,3),(.10,.098,.095),(.34,.33,.32)),ro=.7,nor=t.bump(t.noise(t.pos(),260.,3),.8,.003))); dk=K.mat('dark',lambda t:dict(col=(.010,.008,.007),ro=.55,nor=t.bump(t.noise(t.pos(),220.,3),.8,.003)))
    yb=lambda b:FY+(-b.v0[:,1].min() if 0 else 0)
    def place(b,face=0,x=0,extra=0,**k):
        """stand so the nose is exactly at FY and the boots are in the hollows"""
        stand(b,x,FY+.17,-HD,face,w=.115*1.7/b.H,toe=7,**k); b.fk(); hd=b.verts()[D.wsum(['head'])>.9]; d=FY-hd[:,1].min(); b.set(spine05=(degrees(atan2(-d,.95))*.0,0,0)); return b
    def fit(b,**k):
        # lean from the ankles until the nose is at FY: feet stay in the hollows
        lo,hi=-12.,12.
        for _ in range(14):
            m=(lo+hi)/2; place(b,lean=m,**k); y=b.verts()[D.wsum(['head'])>.9][:,1].min()
            if y>FY: lo=m
            else: hi=m
        return b
    cb=K.mat('cb',col=(.011,.008,.007),ro=.45); cg=K.mat('cg',col=(.20,.19,.185),ro=.5)
    KP=Actor(K,'keeper',1.80,'deep',lambda b:fit(b),iris=(.05,.025,.012),brow=(.085,.080,.076)); KP.garment('pants',trou,ease=.022,leg=.95,top=-.02); KP.garment('coat',wool,ease=.030,skirt=.42,flare=.16,slit=.06,smooth=44,stiff=14.); KP.collar(wool,h=.045,flare=.12,fall=.35); KP.boots(lea,shaft=.6); KP.b.browlen=.7; KP.b.browfine=1; KP.body(); KP.coils(cg,N=24000,L=.010,r=.0012,line=-.010,wire=.00015,seed=2)
    NV=Actor(K,'novice',1.70,'brown',lambda b:fit(b),iris=(.10,.055,.025)); NV.garment('shirt',lin,ease=.026,smooth=40,hem=.075,sleeve=.95,stiff=2.5,mass=.25); NV.collar(lin,h=.034,flare=.10,fall=.35); NV.garment('pants',trou2,ease=.028,leg=.95,top=.145); NV.belt(lea); NV.boots(lea2,shaft=.72); NV.b.browlen=.7; NV.b.browfine=1; NV.body(); NV.coils(cb,N=26000,L=.028,r=.0021,line=-.022,wire=.00015,seed=3)
    KP.fit=lambda **k:fit(KP.b,**k); NV.fit=lambda **k:fit(NV.b,**k); KP.home=(fit(KP.b),KP.b.snap())[1]; NV.home=(fit(NV.b),NV.b.snap())[1]
    print('CLEARANCE lip at y=%.3f  keeper nose %.3f  gap %.0f mm | novice nose %.3f gap %.0f mm'%(RL,KP.b.load(KP.home).verts()[:,1].min(),1000*(KP.b.verts()[D.wsum(['head'])>.9][:,1].min()-RL),0,1000*(NV.b.load(NV.home).verts()[D.wsum(['head'])>.9][:,1].min()-RL)))
    # ---- keeper steps aside, novice steps in
    def kpose(x,lift=None,hand=None,look=(0,0),face=0):
        b=KP.b; stand(b,x,FY+.17,-.042+(.042 if abs(x)>.2 else 0),face,w=.115*1.7/b.H,toe=7,look=look,lean=0); an=b.h[BI['foot.L']][2]+D.SOLE*b.H/1.7
        if lift: k,dx,dz,dy=lift; w=b.j('foot.'+k)+np.array([dx,dy,dz]); b.leg(k,w,pole=(0,-1,.1),foot=rot((0,0,1),radians(face))@eul(12,0,0))
        if hand is not None: b.arm('R',hand,pole=(-.4,.5,-1.),hand=((.15,-.25,-1.),(-.95,-.15,-.12))); b.curl('R',(16,18,22,26),spread=5,thumb=(6,-10,8))
        return b.snap()
    # every planted boot stays where it was put: ankles are given in the world, the body follows between them
    def walk(b,plan,f,look,back=0):
        """plan per foot: [(start,end,x,floor)], first entry is where it stands"""
        u=b.H/1.7; P={}
        for k in 'LR':
            x,z=plan[k][0][2:]; lf=0.; tp=0.
            for a_,b_,x1,z1 in plan[k][1:]:
                if f>=b_: x,z=x1,z1
                elif f>a_: q=(f-a_)/(b_-a_); e=q*q*(3-2*q); dx=x1-x; x,z=x+dx*e,z+(z1-z)*sm(.0,.35,q) if z1>z else z+(z1-z)*sm(.7,1.,q); lf=(.085+.04*min(1,abs(dx)))*sin(pi*q)**.8; tp=22*sin(2*pi*min(1,q*1.0))*(1-q*.4); break
                else: break
            P[k]=(x,z,lf,tp)
        # weight goes over the standing foot while the other is in the air
        wl=.5+.30*np.clip((P['R'][2]-P['L'][2])/.09,-1,1); xc=P['L'][0]*wl+P['R'][0]*(1-wl); zc=min(P['L'][1],P['R'][1]); cr=.012+.050*min(1,abs(P['L'][0]-P['R'][0])/.75)
        stand(b,xc,FY+.17,zc,0,w=.115*1.7/b.H,toe=7,look=look,lean=back,crouch=cr); an=b.h[BI['foot.L']][2]+D.SOLE*u
        for k,s_ in (('L',1),('R',-1)): x,z,lf,tp=P[k]; b.leg(k,np.array([x,FY+.17,z+lf+an]),pole=(.12*s_,-1,.1),foot=rot((0,0,1),radians(7*s_))@eul(tp,0,0))
        return b.snap()
    h=.115; KPLAN=dict(L=[(0,0,h,-HD),(312,326,.43,0),(338,350,.76,0)],R=[(0,0,-h,-HD),(324,341,.30,0),(349,360,.53,0)]); s1=.645
    CK=[(0,KP.home),(308,KP.home)]+[(f,walk(KP.b,KPLAN,f,(-28*sm(326,362,f),8*sm(326,362,f)))) for f in range(312,366,2)]
    n_=NV.b; NPLAN=dict(L=[(0,0,-.80,0),(384,398,-.40,0),(410,427,h,-HD)],R=[(0,0,-1.03,0),(396,411,-.50,0),(425,440,-h,-HD)])
    CN=[(f,walk(n_,NPLAN,f,(18*(1-sm(400,440,f)),14+8*sm(400,436,f)))) for f in range(380,446,2)]+[(464,NV.home)]
    KP.clip=Clip(CK); NV.clip=Clip(CN)
    # teaching pose: keeper beside him, palm on his shoulder
    n_.load(NV.home); sh=n_.verts(); jt=n_.j('upperarm01.L'); sh=sh[np.linalg.norm(sh-jt-np.array([-.02,0,.05]),axis=1)<.05]; top_=sh[np.argmax(sh[:,2])]; KP.teach=kpose(.56,hand=top_+np.array([.092,.025,.030]),look=(-34,4),face=-10)
    KP.away=kpose(4.)
    # ---- light: one low slit, raking the floor, and the cold of a tower
    K.area('slit',(-2.6,.55,.42),(.3,FY+.02,.0),.16,74,(1.,.62,.32),.5); K.area('key',(-2.9,-1.5,3.0),(.0,.7,1.45),.45,150,(1.,.70,.42),1.2); K.area('cool',(3.1,-2.6,2.6),(0,.5,1.3),1.2,60,(.42,.60,1.)); K.area('bellk',(-1.4,-3.6,2.9),(0,0,2.2),1.2,42,(1.,.80,.58)); K.area('front',(0,-4.2,1.2),(0,1,1.4),1.6,9,(.75,.85,1.),glossy=False)
    K.area('rimL',(-2.4,1.2,2.6),(0,.8,1.5),.4,46,(1.,.80,.60)); K.world(lambda t,x,y,z:((.007,.009,.014,1),(.003,.003,.004,1)))
def pose(K,f):
    from figure import eul
    s,a,b=shot(SHOTS,f); br=.006*sin(2*pi*f/75.)
    kp=s in('front','side','floor','swap','teach'); nv=s in('teach','side2','close') or (s=='swap' and f>376)
    KP.show(kp); NV.show(nv)
    def blink(b,c,p,L=(0,)): return max([0]+[max(0,1-abs(p-q)/3.) for q in L])
    if kp:
        if s in('front','side','floor'): KP.b.load(KP.home)
        elif s=='swap': KP.b.load(KP.clip.at(f))
        else: KP.b.load(KP.teach)
        q=KP.b.snap(); 
        KP.b.set(spine03=q[0][BI_('spine03')]@eul(br*60,0,0)); KP.b.fw=dict(mouthPress=.15,eyeSquint=.12,eyeBlink=blink(0,0,f,(640,)) if s=='teach' else 0); KP.pose()
    if nv:
        NV.b.load(NV.clip.at(f) if s in('floor','swap') else NV.home)
        # he shuts his eyes on the first pass, half on the second, then he does not
        k=0
        if s in('teach','side2','close'):
            p=(f+T/4)%(T/2)-T/4; near=max(0,1-abs(p)/11); amt=np.interp(f,[520,600,680,740],[1.,.85,.35,0]); k=near*amt
            NV.b.set(head=NV.b.R[BI_('head')]@eul(-7*k*0+3*k,0,0),spine02=NV.b.R[BI_('spine02')]@eul(-2.5*k,0,0))
        NV.b.set(spine03=NV.b.R[BI_('spine03')]@eul(br*80,0,0)); NV.b.fw=dict(eyeBlink=min(1,1.0*k),eyeSquint=.6*k,browDown=.5*k,mouthPress=.5*k+.1,browInnerUp=.3*np.interp(f,[520,720],[1,0])); NV.pose()
def BI_(n):
    from figure import BI
    return BI[n]

def score(q):
    """creaking oak, a bell that is heard only as air until the very end, a held breath"""
    M=q; r=np.random.default_rng(4); half=T/2
    for k in range(24):
        f=k*half; big=1. if f in(0,37.5) else .8; pan=(1 if k%2==0 else -1); s=shot(SHOTS,f%900)[0]; near=dict(front=1.,side=.95,floor=.55,swap=.5,yoke=.8,teach=.9,side2=1.,close=1.15)[s]
        M.whoosh(f+3,1.05,70,900,.85*near*big,0,.55); M.whoosh(f+2,.7,500,3800,.16*near,pan*.5,.5); M.put(M.boom(60,33,1.3,.42,.2),f,.42*near,0,.3)
        c=f+half/2; u=M.tt(.62); cr=M.edge(M.bp(r.normal(size=len(u)),240,1100)*(1+.95*np.sin(2*pi*np.cumsum(17+16*u*(1 if k%2 else .7))/M.SR))*np.sin(pi*u/.62)**1.5,900); M.put(cr,c-8,.17*(1.8 if s=='yoke' else 1),-pan*.4,.45); M.put(M.knock(96+14*(k%3),.10),c+4,.17*(1.9 if s=='yoke' else 1),-pan*.35,.4)
    # the clapper never strikes while he is watched; one stroke, when the newcomer keeps his eyes open
    for h,g in ((NT(-5),.5),(NT(7),.34),(NT(10),.22),(NT(14),.20),(NT(19),.16),(NT(26),.10)): M.put(M.fork(h,8,3.4),788,g,0,.6)
    M.put(M.bell(NT(7),6,2.4),788,.42,0,.6); M.put(M.knock(620,.05),788,.35,0,.4)
    for f,g,h in ((323,.30,120),(338,.34,112),(347,.26,125),(357,.36,108),(395,.28,150),(408,.30,146),(424,.44,118),(437,.40,122)): M.put(M.knock(h,.045),f+3,g,.1,.3); M.put(M.crack(.03,500,4200),f+3,g*.42,.1,.3)
    for f in (100,260,560,660): u=M.tt(1.5); M.put(M.edge(M.bp(r.normal(size=len(u)),420,1900)*np.sin(pi*u/1.5)**2,3000),f,.045,0,.3)
    M.extra=M.drone(M.D1,[(0,.62),(112,.42),(345,.34),(515,.55),(712,.80),(788,1.),(900,.62)],[(0,.32),(200,.16),(366,.10),(440,.16),(600,.34),(788,.62),(900,.32)])+M.nz(90,420)*(.05)
    M.chord([M.NOTE(s) for s in (24,31,34)],-30,130,.34); M.chord([M.NOTE(s) for s in (20,27,34)],118,250,.28); M.chord([M.NOTE(s) for s in (22,29,36)],430,600,.34); M.chord([M.NOTE(s) for s in (20,27,32,39)],585,790,.5); M.chord([M.NOTE(s) for s in (24,31,36,40)],786,930,.8,14,70)
NT=lambda s:36.708*2**((s+12)/12)
