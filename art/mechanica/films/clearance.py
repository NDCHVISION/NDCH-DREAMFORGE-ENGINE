"""CLEARANCE. A bell passes a hand's width from a still man's face. Metres. The swing plane is y=0, the pivot hangs at PZ; the bell is a true pendulum, 75 frames a swing, 12 swings, so the loop is exact.
Swept volume: the lip never comes nearer the wall than y=RL. The hollows put the nose at y=RL+GAP. That gap is measured in gap(), not claimed."""
import numpy as np,os
from math import *
from clock import *
T=75; A=radians(58); PZ=3.36; LIP=1.86; RL=.74; GAP=.115; FY=RL+GAP   # FY: where the nose is
SHOTS=[('front',0,75),('side',75,150),('swap',150,309),('over',309,326),('near',326,354),('grab',354,416),('teach',416,500),('hand',500,580),('side2',580,690),('close',690,800),('give',800,900)]
GV=525      # seven whole swings after he was pulled back himself, he does the pulling: the last frame is the bell crossing, and so is the first
SH=75; SW=156      # the rescue was timed for f-75; the handing over for f+156
OUT=.26; PULL=286   # how far past the marks he creeps, and when the hand takes him back. The bell crosses at 262.5 and at 300: he is only ever out between the two.
CAPS=[(['It has *never*','touched him.'],2,66,{'y':470}),(['Someone stood here','*before* him.'],196,292,{'y':470}),(['Now it was','*his* turn.'],818,884,{'y':470})]
SHUT={'front':.5,'close':.5,'near':.5,'grab':.5}; BLEND=0; ZSOFT={}
def th(f): 
    """large-angle pendulum, close enough to the elliptic solution"""
    p=2*pi*(f)/T; return A*(sin(p)+.018*sin(3*p))
def nose(who): return FY
HD=.036   # how deep the hollows are worn
HOL=[(.118,FY+.108),(-.118,FY+.108)]   # centres of the two hollows, x and y (toes point at the bell)
def camera(f):
    s,a,b=shot(SHOTS,f); t=(f-a)/(b-a); w=wob(f)*.006
    P=lambda x,l:C((x+w[0],FY-.045+w[1]*.5,1.632+w[2]*.5),(0,FY-.025,1.640),l,0,abs(x)-.02,3.2)
    if s=='front': return C((.03+w[0],-3.05+.75*sm(0,1,t),1.62+w[2]),(0,.6,1.56+.04*t),44,0,3.7,4.5)
    if s=='side': return P(3.15,(66+16*t))
    if s=='swap': return C((-.62+.22*t+w[0],-.42-.05*t,.86-.06*t),(.02,FY+.05,.03),34,0,1.55,4.)
    if s=='over': return C((.62-.06*t+w[0]*.5,FY-.52,.44),(-.01,FY-.01,.0),34,0,.93,4.)
    if s=='near': k=kicks(f,[(375,.02)],6); return C((-2.75+.10*t+w[0]+k[0],FY-.30+k[1],1.58+k[2]),(.10,FY-.06,1.53),58,0,2.75,2.6)
    if s=='grab': k=kicks(f,[(PULL+SH+1,.030)],6); return C((-.92+.10*t+w[0]+k[0],-1.02+.05*t+k[1],1.80+k[2]),(.17,FY+.03,1.44),46,0,1.72,4.)
    if s=='teach': return C((-.52+.24*t+w[0],-1.90+.25*t,1.63+w[2]),(.14,FY+.05,1.56),66,0,2.62,3.4)
    if s=='hand': return C((-.42+w[0],-1.12,1.76+w[2]),(.25,FY+.12,1.42),68,0,2.2,2.6)
    if s=='side2': return P(3.15,82+20*t)
    if s=='give': k=kicks(f,[(PULL+SH+GV+1,.030)],6); e=sm(0,1,t); return C((-.98+.08*t+w[0]+k[0],-1.28+.20*e+k[1],1.80+k[2]),(.20,FY+.03,1.42+.02*e),40+5*e,0,1.95-.18*e,4.)
    return C((0+w[0]*.4,-1.95+.45*t,1.575),(0,FY,1.565),62+4*t,0,2.75-.45*t,3.6)
def look(f,x):
    s=x.s; return dict(ex={'side':1.75,'side2':1.95,'near':1.8,'grab':1.75,'over':1.7,'swap':1.65,'hand':1.6,'close':1.40,'give':1.75}.get(s,1.5),bloom=.42,thr=1.1,tint=(1.,.80,.58),ca=.0008,streak=.10,grade=(.94,.99,1.08),sharp=.18)
def start(): return None
def air(f,x):
    x.fog(.012,.10,0,16,.8,1.1,(.05,.02),(.006,.008,.013),(.045,.060,.085),(-.8,.5,.35),5)
    x.shaft((-3.6,2.0,3.1),(3.2,-1.2,-2.6),6.,.20,.62,(.050,.068,.098),.4)
    r=np.random.default_rng(5); n=900; p=r.uniform([-2,-2.2,0],[2,1.4,3],(n,3)); v=r.normal(0,.0016,(n,3)); q=p+v*f+np.c_[.05*np.sin(f*.02+p[:,2]*3),0*p[:,0],-.0012*f+0*p[:,0]]; q[:,2]%=3.; d=np.cos(2*pi*f/T)*np.exp(-((q[:,1])/.8)**2)*np.exp(-((q[:,2]-1.6)/.9)**2); q[:,0]+=.14*np.sin(2*pi*f/T-.6)*np.exp(-((q[:,1])/.8)**2); x.dust(q,q-v,np.tile([.62,.74,.95],(n,1))*r.uniform(.03,.20,(n,1)),np.full(n,.0016),x.c['foc'],.010)
def build(K):
    global N3,KP,NV,CK,CN,BELL,STEP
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
        uu=uu/1.10; vv=vv/1.07; q=np.interp(vv,[-.172,-.160,-.135,-.075,-.02,.035,.075,.110,.137,.150],[0,.030,.049,.060,.055,.045,.046,.047,.034,0]); w_=.003+.0009*(np.sin(gx*90+gy*37)+np.sin(gy*120-gx*61)); e=np.clip((q+w_-abs(uu))/.017+.35,0,1)*(q>0); e=e*e*(3-2*e); return -HD*e*(1+.10*np.exp(-((vv+.08)/.05)**2)-.16*np.exp(-((vv-.02)/.03)**2))-.0035*np.exp(-np.hypot(uu/.085,vv/.17)**4)
    z=np.zeros_like(gx); 
    for i,(cx,cy) in enumerate(HOL): z=np.minimum(z,boot(cx,cy,1 if i==0 else -1))
    jy=[-2.4,-1.5,-.62,.30,1.35]; joint=np.zeros_like(gx)
    for q in jy: joint=np.maximum(joint,np.exp(-((gy-q)/.010)**2))
    for i,q in enumerate(jy): m=(gy>q)&(gy<(jy+[9])[i+1]); 
    for x0,y0,y1 in ((-.95,.30,1.35),(1.05,.30,1.35),(.2,-.62,.30),(-1.6,-.62,.30),(1.9,-.62,.30),(-.7,-1.5,-.62),(1.2,-1.5,-.62)): joint=np.maximum(joint,np.exp(-((gx-x0)/.010)**2)*((gy>y0)&(gy<y1)))
    z-=.012*joint; z+=.0035*np.sin(gx*2.1+gy)*np.sin(gy*1.7)
    V=np.c_[gx.ravel(),gy.ravel(),z.ravel()]; nx,ny=len(X),len(Y); worn=K.mat('worn',lambda t:(lambda p,w:dict(col=t.mix(w,t.mix(t.noise(p,3.4,6),(.050,.054,.060),(.14,.148,.160)),(.030,.034,.042)),ro=t.m('SUBTRACT',.80,t.mul(w,.52)),nor=t.bump(t.mul(t.add(t.noise(p,22.,6),t.mul(t.noise(p,90.,4),.4)),t.inv(t.mul(w,.55))),.55,.010)))(t.pos(True),t.a('Attribute',attribute_name='wear').outputs['Fac']))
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
    ru=clothmat(K,'rust',(.20,.070,.030),(.34,.135,.060),.95,.15); N3=Actor(K,'woman',1.64,'deep',lambda b:fit(b),iris=(.06,.03,.015)); N3.garment('shirt',ru,ease=.024,smooth=40,hem=.075,sleeve=.95,stiff=2.5,mass=.25); N3.collar(ru,h=.034,flare=.10,fall=.35); N3.garment('pants',trou,ease=.030,leg=.95,top=.145); N3.belt(lea); N3.boots(lea2,shaft=.72); N3.b.browlen=.7; N3.b.browfine=1; N3.body(); N3.coils(cb,N=24000,L=.020,r=.0019,line=-.016,wire=.00015,seed=5); N3.home=(fit(N3.b),N3.b.snap())[1]
    KP.fit=lambda **k:fit(KP.b,**k); NV.fit=lambda **k:fit(NV.b,**k); KP.home=(fit(KP.b),KP.b.snap())[1]; NV.home=(fit(NV.b),NV.b.snap())[1]
    print('CLEARANCE lip at y=%.3f  keeper nose %.3f  gap %.0f mm | novice nose %.3f gap %.0f mm'%(RL,KP.b.load(KP.home).verts()[:,1].min(),1000*(KP.b.verts()[D.wsum(['head'])>.9][:,1].min()-RL),0,1000*(NV.b.load(NV.home).verts()[D.wsum(['head'])>.9][:,1].min()-RL)))
    # ---- keeper steps aside, novice steps in
    def kpose(x,lift=None,hand=None,look=(0,0),face=0,b=None):
        b=b or KP.b; stand(b,x,FY+.17,-.042+(.042 if abs(x)>.2 else 0),face,w=.115*1.7/b.H,toe=7,look=look,lean=0); an=b.h[BI['foot.L']][2]+D.SOLE*b.H/1.7
        if lift: k,dx,dz,dy=lift; w=b.j('foot.'+k)+np.array([dx,dy,dz]); b.leg(k,w,pole=(0,-1,.1),foot=rot((0,0,1),radians(face))@eul(12,0,0))
        if hand is not None: b.arm('R',hand,pole=(-.4,.5,-1.),hand=((-.05,.45,-.90),(-.42,-.80,-.42))); b.curl('R',(16,18,22,26),spread=5,thumb=(6,-10,8))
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
        wl=.5+.36*np.clip((P['R'][2]-P['L'][2])/.09,-1,1); xc=P['L'][0]*wl+P['R'][0]*(1-wl); zc=min(P['L'][1],P['R'][1]); cr=.010+.026*min(1,abs(P['L'][0]-P['R'][0])/.75)
        stand(b,xc,FY+.17,zc,0,w=.115*1.7/b.H,toe=7,look=look,lean=back,crouch=cr); an=b.h[BI['foot.L']][2]+D.SOLE*u
        for k,s_ in (('L',1),('R',-1)): x,z,lf,tp=P[k]; b.leg(k,np.array([x,FY+.17,z+lf+an]),pole=(.12*s_,-1,.1),foot=rot((0,0,1),radians(7*s_))@eul(tp,0,0))
        return b.snap()
    h=.115; KPLAN=dict(L=[(0,0,h,-HD),(312,326,.43,0),(338,350,.76,0)],R=[(0,0,-h,-HD),(325,340,.245,0),(350,362,.53,0)]); s1=.645
    CK=[(0,KP.home),(308,KP.home)]+[(f,walk(KP.b,KPLAN,f,(-28*sm(326,362,f),8*sm(326,362,f)))) for f in range(312,366,2)]
    n_=NV.b; NPLAN=dict(L=[(0,0,-.80,0),(384,398,-.40,0),(410,427,h,-HD)],R=[(0,0,-1.03,0),(396,411,-.50,0),(425,440,-h,-HD)])
    CN=[(f,walk(n_,NPLAN,f,(18*(1-sm(400,440,f)),14+8*sm(400,436,f)))) for f in range(380,446,2)]+[(464,NV.home)]
    KP.clip=Clip(CK); NV.clip=Clip(CN)
    # teaching pose: keeper beside him, palm on his shoulder
    n_.load(NV.home); sh=n_.verts(); jt=n_.j('upperarm01.L'); sh=sh[np.linalg.norm(sh-jt-np.array([-.02,0,.05]),axis=1)<.05]; top_=sh[np.argmax(sh[:,2])]; KP.teach=kpose(.56,hand=top_+np.array([.092,-.008,.050]),look=(-34,4),face=-10)
    KP.away=kpose(4.); KP.kpose=kpose; KP.top=top_+np.array([.092,-.008,.050])
    n3=N3.b; n3.load(N3.home); v3=n3.verts(); j3=n3.j('upperarm01.L'); v3=v3[np.linalg.norm(v3-j3-np.array([-.02,0,.05]),axis=1)<.05]; N3.top=v3[np.argmax(v3[:,2])]+np.array([.092,-.008,.050]); NV.top=KP.top
    for A_ in(NV,N3):
        q_=A_.b; A_.HM={k:q_.load(A_.home).j('foot.'+k).copy() for k in 'LR'}; A_.HG={k:q_.G[BI['foot.'+k]].copy() for k in 'LR'}; A_.HW={k:q_.j('wrist.'+k).copy() for k in 'LR'}; A_.HR={k:q_.G[BI['wrist.'+k]].copy() for k in 'LR'}; A_.SH0=q_.j('upperarm01.L').copy()
    def out_(A_,f):
        """he starts past the marks; the hand takes the shoulders first and his feet have to follow"""
        n_=A_.b; HM,HG,HW,HR=A_.HM,A_.HG,A_.HW,A_.HR
        q=ss(263,276,f)*(1-ss(PULL,PULL+11,f)); o=sm(258,264,f)*(1-sm(PULL-2,PULL+12,f)); b=n_.load(A_.home); l0=A_.home[1]; dy=-OUT*q; cu=sm(262,276,f)*(1-ss(PULL,PULL+5,f))
        b.loc=l0+np.array([0,dy,HD*o-.050*sin(pi*cl((f-PULL)/26.))**.8-.012*(sm(238,246,f)-sm(262,268,f))]); jr=ss(PULL,PULL+6,f)*(1-ss(PULL+8,PULL+34,f)); tr=np.interp(f,[150,PULL,PULL+20,405,560,600],[.15,.2,1.,.8,.25,0.])
        b.loc=b.loc+np.array([.0016*sin(f*2.9)+.0011*sin(f*4.3+1),0,0])*tr
        tw=ss(PULL-1,PULL+4,f)*(1-ss(PULL+12,PULL+40,f)); wh=ss(PULL+1,PULL+5,f)*(1-ss(PULL+6,PULL+15,f)); b.set(spine05=R_(b,'spine05')@eul(5*cu-7*jr,0,0),spine03=R_(b,'spine03')@eul(4*cu-11*jr,0,9*tw),spine01=R_(b,'spine01')@eul(-3*jr,0,9*tw),neck01=R_(b,'neck01')@eul(4*cu+16*wh+5*jr,0,-6*tw),head=R_(b,'head')@eul(10*wh+4*jr-3*cu,0,-9*tw)); b.fk()
        for k,a0,t0 in(('L',240,PULL+1),('R',252,PULL+6)):
            i_=ss(a0,a0+10,f); e=ss(t0,t0+8,f); u_=i_*(1-e); t=HM[k]+np.array([0,-OUT*u_,HD*u_+.030*sin(pi*cl((f-a0)/10.))+.05*sin(pi*cl((f-t0)/8.))]); b.leg(k,t,pole=((.12 if k=='L' else -.12)+.03*tr*sin(f*2.3),-1,.1),foot=HG[k])
        hu=.62*ss(PULL+1,PULL+8,f)*(1-sm(PULL+12,PULL+44,f))
        lag=.34*ss(PULL+2,PULL+11,f)*(1-sm(PULL+14,PULL+50,f))
        for k,sg in(('L',1),('R',-1)):
            h_=hu if k=='R' else lag; Hu=b.handrot(k,nrm(np.array([-.35*sg,-.90,.10])),nrm(np.array([.42*sg,-.30,.86]))); b.arm(k,HW[k]+np.array([(.10*sg if k=='R' else -.05)*h_,dy-.24*h_,.40*h_+HD*o]),pole=(.8*sg,.6,-.5),hand=slm(HR[k],Hu,h_)); b.curl(k,tuple((10+q*h_,16+(q+6)*h_,8+8*h_) for q in(4,8,14,22)),spread=2+7*h_,thumb=(6,-14*h_,10)); b.fk()
        return jr
    NV.out=lambda f:out_(NV,f); N3.out=lambda f:out_(N3,f)
    def elder_(E,A_,f):
        """hand comes up, takes the shoulder, hauls with the whole back, stays; at the end it lets go"""
        g=ss(PULL-12,PULL-1,f)*(1-ss(472,494,f)); NV_=A_.out(f); T_=A_.top+A_.b.j('upperarm01.L')-A_.SH0; z_=E.b.H/1.8; rest=np.array([.51-.24,FY+.03,.955*z_]); dn=f>440; up_=np.array([.02 if dn else 0,-.10 if dn else -.03,.02 if dn else .07])*sin(pi*g)
        h=ss(PULL-1,PULL+5,f)*(1-ss(PULL+12,PULL+46,f)); cr=sm(PULL-14,PULL,f)*(1-sm(PULL+20,PULL+60,f))
        kpose(.51,look=(-34*sm(PULL-30,PULL-14,f)*(1-sm(490,512,f)),4),face=-10,b=E.b); b=E.b; ft={k:(b.j('foot.'+k).copy(),b.G[BI['foot.'+k]].copy()) for k in 'LR'}
        b.loc=b.loc+np.array([.045*h,.035*h,-.030*cr]); b.set(spine05=R_(b,'spine05')@eul(-6*h+5*cr,0,0),spine03=R_(b,'spine03')@eul(-7*h,0,-9*h),spine01=R_(b,'spine01')@eul(0,0,-5*h)); b.fk()
        for k in 'LR': b.leg(k,ft[k][0],pole=(0,-1,.1),foot=ft[k][1])
        w=rest*(1-g)+T_*g+up_; f0=np.array([-.10,-.25,-1.]); n0=np.array([-1.,.1,.05]); b.arm('R',w,pole=(-.4,.5,-1.),hand=(n0*(1-g)+np.array([-.05,.45,-.90])*g,f0*(1-g)+np.array([-.42,-.80,-.42])*g)); c=1.5*ss(PULL-3,PULL,f)*(1-ss(PULL+22,PULL+60,f))+.35*sm(PULL-3,PULL,f)*(1-ss(472,486,f)); b.curl('R',(16+30*c,18+40*c,22+30*c,26+20*c),spread=5,thumb=(6+20*c,-10,8+20*c)); b.fk()
    KP.elder=lambda f:elder_(KP,NV,f); NV.elder=lambda f:elder_(NV,N3,f)
    # ---- light: one low slit, raking the floor, and the cold of a tower
    K.area('slit',(-2.6,.55,.42),(.3,FY+.02,.0),.16,74,(1.,.70,.42),.5); K.area('key',(-2.9,-1.5,3.0),(.0,.7,1.45),.45,130,(1.,.76,.52),1.2); K.area('cool',(3.1,-2.6,2.6),(0,.5,1.3),1.2,64,(.46,.64,1.)); bk=K.area('bellk',(-1.4,-3.6,2.9),(0,0,2.2),1.2,120,(1.,.62,.28)); bk2=K.area('bellk2',(2.6,-1.6,1.2),(0,0,2.),.8,20,(1.,.58,.24)); gl=K.area('bellg',(0,.70,-1.62),(0,1.5,-1.60),.34,5.5,(1.,.58,.24),glossy=False); gl.parent=BELL; rc=bpy.data.collections.new('bellonly'); [rc.objects.link(o) for o in [BELL]+list(BELL.children_recursive) if o.type!='LIGHT' and o.name in K.COL.objects]; bk.light_linking.receiver_collection=rc; bk2.light_linking.receiver_collection=rc; K.area('front',(0,-4.2,1.2),(0,1,1.4),1.6,9,(.75,.85,1.),glossy=False)
    K.area('rimL',(-2.4,1.2,2.6),(0,.8,1.5),.4,50,(.62,.78,1.)); K.world(lambda t,x,y,z:((.007,.009,.014,1),(.003,.003,.004,1)))
def slm(A,B,t):
    from mathutils import Matrix
    return np.array(Matrix(A.tolist()).to_quaternion().slerp(Matrix(np.array(B).tolist()).to_quaternion(),float(t)).to_matrix())
def R_(b,n): return b.R[BI_(n)]
def eul_(*a):
    from figure import eul
    return eul(*a)
def gust(f):
    """the air the bell pushes: a shove as it goes by, then it drags back"""
    p=(f+T/4)%(T/2)-T/4; d=1 if int(floor((f+T/4)/(T/2)))%2==0 else -1; return d*(exp(-((p-2.)/4.2)**2)-.45*exp(-((p-11)/6.)**2))
def blow(A,f,amp=1.):
    """cloth and collar take the gust: loose edges most"""
    g=gust(f)*amp
    if abs(g)<.01: return
    for o,_,_,_ in A.P:
        n=o.name
        if not n.startswith(('coat','shirt','collar')): continue
        v=np.empty(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); z=v[:,2]; k=(.020 if n.startswith('collar') else .004+.030*np.clip((1.02-z)/.35,0,1)+.006*np.clip((z-1.30)/.12,0,1)*(v[:,1]<FY+.12)); r_=1+.5*np.sin(z*31+f*1.7)+.4*np.sin(v[:,0]*23-f*1.3); v[:,0]+=g*k*r_; v[:,1]+=abs(g)*k*.7*np.sin(z*19+f); o.data.vertices.foreach_set('co',v.ravel()); o.data.update()
def pose(K,f):
    s,a,b=shot(SHOTS,f); br=.006*sin(2*pi*f/75.); p=(f+T/4)%(T/2)-T/4; near=max(0,1-abs(p)/11)
    kp=s in('front','side','swap','over','near','grab','teach') or (s=='hand'); nv=s not in('front','side') and not (s=='swap' and f+SW<=376); KP.show(kp); NV.show(nv); gv=s=='give'; N3.show(gv); g=f-SH
    if kp:
        if s in('front','side'): KP.b.load(KP.home)
        elif s=='swap': KP.b.load(KP.clip.at(f+SW))
        else: KP.elder(g)
        KP.b.set(spine03=R_(KP.b,'spine03')@eul_(br*60,0,0)); KP.b.fw=dict(mouthPress=.15,eyeSquint=.10+.12*near*(s=='side')); KP.pose(); KP._last=None; blow(KP,f,1. if s in('front','side') else .6)
    if gv:
        NV.elder(g-GV); b_=NV.b; b_.set(spine03=R_(b_,'spine03')@eul_(br*60,0,0)); hi=sm(PULL+SH+GV-26,PULL+SH+GV-12,f); b_.fw=dict(mouthPress=.2+.3*hi,browDown=.35*hi,eyeSquint=.10+.15*hi); NV.pose(); NV._last=None; blow(NV,f,.6)
    if nv:
        A_=N3 if gv else NV; f_=f; b_=A_.b; jr=0.
        if gv: f=f-GV; g=g-GV
        if s=='swap': b_.load(NV.clip.at(f+SW))
        elif s in('side2','close'): b_.load(NV.home)
        else: jr=A_.out(g)
        # shut tight as the bell passes, less on each one after, open by the time he is alone
        amt=float(np.interp(f,[309,342,375,440,520,600,660],[.4,.4,1.,1.,.6,.2,0.])); k=near*amt if (f>PULL+SH+4 or f<342) else 0.; big=f>PULL+SH
        br2=.010*sin(2*pi*(f-580)/58.)*(s=='side2')      # he lets the breath go
        b_.set(head=R_(b_,'head')@eul_(6*k,0,(26*sin(2*pi*(g-5)/T)*(1-sm(300,320,g)) if s in('near','grab','give') else 0)-20*sm(744,764,f)*(s=='close')),spine02=R_(b_,'spine02')@eul_(-5*k,0,0),spine03=R_(b_,'spine03')@eul_((br+br2)*(80+160*amt*big),0,0))
        b_.fw=dict(eyeBlink=min(1,max(k,max(0,1-abs(f-742)/3.))),eyeSquint=.55*k,eyeWide=.75*jr+.25*amt*(1-k)*big,jawOpen=.30*jr+.05*amt*big+.10*sm(584,598,f)*(1-sm(612,630,f)),browDown=.5*k,mouthPress=.5*k+.12*sm(630,648,f),browInnerUp=.55*amt*big); A_.pose(); A_._last=None; blow(A_,f_)
def BI_(n):
    from figure import BI
    return BI[n]

def score(q):
    """creaking oak, a bell that is heard only as air until the very end, a held breath"""
    M=q; r=np.random.default_rng(4); half=T/2
    for k in range(24):
        f=k*half; big=1. if f in(0,37.5) else .8; pan=(1 if k%2==0 else -1); s=shot(SHOTS,f%900)[0]; near=dict(front=1.1,side=1.1,swap=.5,over=.7,near=1.25,grab=1.25,teach=.9,hand=.8,side2=1.1,close=1.2,give=1.25)[s]
        M.whoosh(f+3,1.05,70,900,.85*near*big,0,.55); M.whoosh(f+2,.7,500,3800,.16*near,pan*.5,.5); M.put(M.boom(60,33,1.3,.42,.2),f,.42*near,0,.3)
        c=f+half/2; u=M.tt(.62); cr=M.edge(M.bp(r.normal(size=len(u)),240,1100)*(1+.95*np.sin(2*pi*np.cumsum(17+16*u*(1 if k%2 else .7))/M.SR))*np.sin(pi*u/.62)**1.5,900); M.put(cr,c-8,.17*1,-pan*.4,.45); M.put(M.knock(96+14*(k%3),.10),c+4,.17*1,-pan*.35,.4)
    # the clapper never strikes while he is watched; one stroke, when the newcomer keeps his eyes open
    for h,g in ((NT(-5),.5),(NT(7),.34),(NT(10),.22),(NT(14),.20),(NT(19),.16),(NT(26),.10)): M.put(M.fork(h,8,3.4),PULL+SH+GV,g,0,.6)
    M.put(M.bell(NT(7),6,2.4),PULL+SH+GV,.46,0,.6); M.put(M.knock(620,.05),PULL+SH+GV,.35,0,.4)
    M.hush(268+SH,282+SH,.4); M.hush(268+SH+GV,282+SH+GV,.4)
    u=M.tt(.16); M.put(M.bp(r.normal(size=len(u)),700,4200)*np.exp(-u/.05),PULL+SH+GV-1,.55,.2,.3); M.put(M.knock(150,.06),PULL+SH+GV,.5,.1,.3)
    for f,g,h in ((734,.18,120),(749,.24,114),(765,.30,122),(781,.36,112),(790,.34,118),(840,.20,128)): M.put(M.knock(h,.045),f,g,-.4+.02*(f-734)/4,.3); M.put(M.crack(.03,500,4200),f,g*.42,-.3,.3)      # someone else is coming up
    for f,d,g in ((382,.5,.11),(430,1.3,.07),(478,1.4,.05),(588,1.6,.085)): u=M.tt(d); M.put(M.edge(M.bp(r.normal(size=len(u)),520,2400)*np.sin(pi*u/d)**(.7 if d<1 else 1.6),1200),f,g,.05,.15)      # his breath: caught, then slower, then let go
    u=M.tt(.16); M.put(M.bp(r.normal(size=len(u)),700,4200)*np.exp(-u/.05),PULL+SH-1,.55,.2,.3); M.put(M.knock(150,.06),PULL+SH,.5,.1,.3)
    for f,g,h in ((PULL+SH+8,.5,118),(PULL+SH+14,.55,110)): M.put(M.knock(h,.05),f,g,0,.35); M.put(M.crack(.04,400,3800),f,g*.45,0,.35)
    M.whoosh(300+SH,1.0,90,2400,1.0,0,.6); M.put(M.boom(64,30,2.2,1.,.9),300+SH,.55,0,.5); u=M.tt(.34); M.put(M.bp(r.normal(size=len(u)),900,3600)*np.sin(pi*u/.34)**.7*(1+.6*np.sin(2*pi*31*u)),PULL+SH+3,.30,.1,.25)
    for k in range(9): f=312+SH+17*k+k*k*.5; M.put(M.boom(56,40,.32,.5,.2),f,.42*(1-k/11.),0,.1); M.put(M.boom(52,38,.30,.4,.2),f+5,.28*(1-k/11.),0,.1)
    u=M.tt(.7); M.put(M.edge(M.bp(r.normal(size=len(u)),600,3200)*np.sin(pi*u/.7)**1.2,3000),302+SH,.13,0,.25)
    for f,h,g in ((245+SH,128,.22),(258+SH,124,.26)): M.put(M.knock(h,.05),f+4,g,0,.35); M.put(M.crack(.04,400,3400),f+4,g*.4,0,.3)
    for f in (100,): u=M.tt(1.5); M.put(M.edge(M.bp(r.normal(size=len(u)),420,1900)*np.sin(pi*u/1.5)**2,3000),f,.045,0,.3)
    for f,g,h in ((326,.30,120),(340,.34,112),(350,.26,125),(362,.36,108),(398,.28,150),(411,.30,146),(427,.44,118),(440,.40,122)): M.put(M.knock(h,.045),f-SW,g,.1,.3); M.put(M.crack(.03,500,4200),f-SW,g*.42,.1,.3)
    M.put(M.crack(.05,300,1800),549,.10,.2,.3)      # the hand coming off the cloth
    M.extra=M.drone(M.D1,[(0,.75),(112,.5),(240,.4),(299,.9),(345,.5),(515,.55),(712,.80),(788,1.),(900,.75)],[(0,.32),(200,.16),(366,.10),(440,.16),(560,.12),(640,.34),(800,.5),(886,.7),(900,.32)])+M.nz(90,420)*(.05)
    M.chord([M.NOTE(s) for s in (24,31,34)],-30,130,.34); M.chord([M.NOTE(s) for s in (20,27,34)],118,250,.28); M.chord([M.NOTE(s) for s in (22,29,36)],430,600,.34); M.chord([M.NOTE(s) for s in (20,27,32,39)],585,790,.5); M.chord([M.NOTE(s) for s in (24,31,36,40)],786,930,.8,14,70)
NT=lambda s:36.708*2**((s+12)/12)
