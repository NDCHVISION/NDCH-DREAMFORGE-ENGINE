"""I  THE FITTING. Units: 1 = 10 cm. Wall is y=0, table is z=0. The shadow and the suit are drawn on the unfolded sheet (u, v):
v>0 is up the wall, v<0 comes forward over the table, so both really cross the corner."""
import numpy as np
from math import *
import kit as K
from kit import C
from spider import spider,seg,ell
SEED=2027; CYC=dict(bounces=5,diffuse=3,trans=3,clamp=10.)
LAMP=np.array([-2.32,-6.55,.62]); SP=np.array([-.75,-4.75,.36]); X0=2.35
VIEWS={'final':dict(cam=C((-3.15,-11.3,2.2),(1.50,0,4.18),29.6)),
 'story':dict(cam=C((-3.15,-11.6,2.2),(1.45,0,4.35),23.6)),
 'a':dict(cam=C((1.75,-17.5,2.9),(1.95,0,4.35),58)),
 'b':dict(cam=C((-2.6,-9.6,1.15),(1.7,0,4.0),29)),
 'c':dict(cam=C((9.5,-12.,3.2),(1.6,-.8,3.9),50)),
 'd':dict(cam=C((1.2,-12.5,9.8),(1.6,-1.4,2.6),42)),
 'e':dict(cam=C((1.95,-19.,2.6),(1.62,0,4.55),55)),
 'z':dict(cam=C((1.95,-19.,2.6),(1.55,0,5.0),41))}
def look(v): return dict(ex=1.62,thr=1.9,bloom=.30,tint=(1.,.72,.42),grain=.010,lift=(.006,.0055,.008))
R0=.35   # corner radius of cloth
def uv(u,v,h):
    """unfolded sheet -> world, h is height off the surface"""
    if v>=R0: return (u,-h,v)
    if v<=-R0: return (u,v,h)
    a=(v+R0)/(2*R0)*pi/2; r=R0*4/pi*.78; c=(-r,r); return (u,c[0]+(r-h)*sin(a)+0*0,c[1]-(r-h)*cos(a)) if False else (u,-R0+R0*sin(a)*1.0-h*sin(a),R0-R0*cos(a)+h*cos(a))
def spl(P,n):
    P=[np.array(p,float) for p in P]; return np.array([K.cr(P,t) for t in np.linspace(0,1,n)])
# ---- the shadow, as strips on the sheet. (dx from X0, v)
def side(k,P): return [(X0+k*a,b) for a,b in P]
LEGS={}
def legs():
    foot=[(SP[0]-.42,SP[1]+.18),(SP[0]+.40,SP[1]+.22)]
    L={}
    for k in(-1,1):
        L[(k,1)]=side(k,[(.45,7.4),(1.45,8.35),(2.25,9.45),(3.15,9.75),(3.75,9.0),(3.95,8.15)])
        L[(k,2)]=side(k,[(.55,7.0),(1.9,7.45),(3.05,7.35),(3.75,6.35),(4.05,5.25),(4.1,4.4)])
        L[(k,3)]=side(k,[(.55,6.6),(1.75,6.3),(2.85,5.45),(3.2,4.0),(3.1,2.7),(3.0,1.75)])
        L[(k,4)]=side(k,[(.45,6.5),(1.35,5.65),(2.0,4.2),(1.75,2.2),(1.35,.55)])+[(X0*(.72 if k>0 else .55)+k*.6+foot[(k+1)//2][0]*.35,-1.4),foot[(k+1)//2]]
    # the broken rule: his right arm is not where the spider's leg is. It has taken the needle.
    L[(1,1)]=side(1,[(.45,7.4),(1.45,8.35),(2.2,9.55),(3.1,10.1),(3.75,9.75),(3.7,9.05)])
    return L
def wleg(t,k): 
    b=.25*(1-t)**.6+.055; return b*(1+.28*exp(-((t-.36)/.035)**2)+.22*exp(-((t-.64)/.03)**2))
def caster(K,m,P,kf):
    """each sheet point pulled toward the lamp by kf: from the lamp, it covers exactly the shape drawn on the sheet"""
    V=[LAMP+(np.array(uv(u,v,.01))-LAMP)*(kf if not callable(kf) else kf(u,v)) for u,v in P]; return V
def build(K,view):
    global LEGS
    rng=np.random.default_rng(SEED); LEGS=legs(); T=K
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
    bright=K.mat('needle',col=(.96,.95,.92),met=1.,ro=.09,em=(1.,.93,.8),es=.35); black=K.mat('blk',col=(.012,.011,.012),ro=.28,coat=.6); silk=K.mat('silk',col=(1.,.80,.42),em=(1.,.66,.26),es=.42,ro=.35); reel=K.mat('reel',col=(.72,.52,.24),ro=.5,sh=.4); chalk=K.mat('chalk',col=(.82,.82,.80),ro=1.); baste=K.mat('baste',col=(.86,.80,.66),ro=.8,em=(.9,.8,.6),es=.018)
    # room
    K.box('wall',(60,1,40),plaster,0,org=(0,.5,18)); 
    for i in range(7): K.box(f'pl{i}',(40,1.38,.5),wood,.025,3,org=(0,-.70-i*1.40,-.25))
    # lamp: brass bowl, wick, one low flame
    lx,ly,lz=LAMP; K.lathe('lampb',[(0,0),(.46,0),(.50,.05),(.44,.10),(.24,.13),(.20,.20),(.34,.25),(.40,.32),(.36,.40),(.20,.445),(.105,.455),(.095,.50),(.055,.50),(.05,.44),(0,.44)],brass,96,.02).location=(lx,ly,0)
    K.tube('handle',[(lx-.36+.0-.26*sin(a),ly,.24+.17*cos(a)) for a in np.linspace(.1,pi-.1,24)],.028,brass)
    fl=K.emit('flame',(1.,.50,.13),26.); core=K.emit('fcore',(1.,.76,.36),60.)
    for nm,m,s in (('fl',fl,1.),('fc',core,.52)):
        o=K.lathe(nm,[(0.001,0),(.030*s,.03*s),(.047*s,.085*s),(.042*s,.15*s),(.022*s,.23*s),(.007*s,.29*s),(.001,.32*s)],m,32,0); o.location=(lx,ly,.505); o.visible_shadow=False; o.visible_diffuse=False
    K.tube('wick',[(lx,ly,.45),(lx+.004,ly,.54)],.013,black).visible_shadow=False
    key=K.point('lamp',tuple(LAMP),900,(1.,.56,.22),.034); 
    d=key.data; d.use_nodes=True; nt=d.node_tree; em=[n for n in nt.nodes if n.type=='EMISSION'][0]; fo=nt.nodes.new('ShaderNodeLightFalloff'); fo.inputs['Strength'].default_value=.235; nt.links.new(fo.outputs['Linear'],em.inputs['Strength'])
    # what the lamp cannot reach: a cold window somewhere behind us, very low
    sky=K.area('sky',(-9,-15,15),(2,0,4),9,1100,(.42,.58,1.),glossy=True); K.area('rim',(12,-5,9),(1,-2,3),4,55,(.55,.68,1.)); card=K.area('card',(-5.5,-11.5,3.4),(.4,-5.4,.5),2.6,300,(1.,.66,.36)); K.world(lambda t,x,y,z:((.0045,.0055,.0095,1),(.002,.002,.003,1)))
    # ---- shadow caster
    inv=K.mat('inv',col=(0,0,0),ro=1.); cast=[]
    def kw(u,v): return .34 if v>-R0 else .34+(.985-.34)*min(1,((-v-R0)/3.2))**.7
    def strip(P,w): 
        V=[];n=len(P); d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; N=np.c_[-d[:,1],d[:,0]]
        for i in range(n): V+=[P[i]+N[i]*w[i],P[i]-N[i]*w[i]]
        o=K.mesh('cast',caster(K,None,V,kw),[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n-1)],inv); cast.append(o)
    for (k,j),P in LEGS.items(): 
        S_=spl(P,160); tt=np.linspace(0,1,160); w=np.array([wleg(t,j) for t in tt]); 
        if j==4: w=np.interp(tt,[0,.55,.75,1],[.24,.17,.12,.045])*(1+.25*np.exp(-((tt-.30)/.03)**2))
        strip(S_,w)
    def blob(c,a,b,rot=0,fn=lambda q:1.):
        q=np.linspace(0,2*pi,90,endpoint=False); V=[(c[0]+a*cos(t)*fn(t)*cos(rot)-b*sin(t)*fn(t)*sin(rot),c[1]+a*cos(t)*fn(t)*sin(rot)+b*sin(t)*fn(t)*cos(rot)) for t in q]; cast.append(K.mesh('cast',caster(K,None,V,kw),[tuple(range(90))],inv))
    blob((X0,7.05),.92,1.05); blob((X0,8.2),.40,.6); blob((X0,9.18),.80,.70,0,lambda q:1+.05*cos(3*q)); blob((X0,5.75),.36,.4); blob((X0,3.75),1.45,2.0)
    for k in(-1,1): strip(spl([(X0+k*.22,9.6),(X0+k*.30,9.98),(X0+k*.17,10.22)],24),np.linspace(.21,.03,24)); strip(spl([(X0+k*.58,9.3),(X0+k*.98,9.50),(X0+k*1.12,9.82),(X0+k*1.08,10.06)],30),np.linspace(.13,.075,30))
    for o in cast: o.visible_camera=False; o.visible_glossy=False; o.visible_diffuse=False; o.visible_transmission=False
    # ---- the suit
    import bpy
    def panel(name,Lf,Rt,hf,m,nu=60,nv=240,thick=.022,back=lining):
        """cloth between two edge curves on the sheet; hf(s,t,u,v) is height off the wall"""
        A=spl(Lf,nv);B=spl(Rt,nv); V=[];U=[]
        for i in range(nv):
            for j in range(nu):
                s=j/(nu-1); p=A[i]*(1-s)+B[i]*s; V.append(uv(p[0],p[1],hf(s,i/(nv-1),p[0],p[1]))); U.append((p[0]*.1,p[1]*.1))
        o=K.mesh(name,V,[(i*nu+j,i*nu+j+1,(i+1)*nu+j+1,(i+1)*nu+j) for i in range(nv-1) for j in range(nu-1)],m,180)
        l=o.data.uv_layers.new(name='UVMap'); vi=np.empty(len(o.data.loops),int); o.data.loops.foreach_get('vertex_index',vi); l.data.foreach_set('uv',np.array(U,'f4')[vi].ravel())
        md=o.modifiers.new('s','SOLIDIFY'); md.thickness=thick; md.offset=0; o.data.materials.append(back); return o
    ns=lambda a,b,c=0: .5*sin(a*1.7+b*.9+c)+.3*sin(a*3.1-b*2.3+c*1.7+1)+.2*sin(a*5.3+b*4.1+2.2+c)
    FIT={(-1,1):.74,(-1,2):.74,(-1,3):.0,(-1,4):.50,(1,1):.60,(1,2):.72,(1,3):.74,(1,4):.50}
    BAST=[]
    def dash(P,m,r=.012,on=.13,off=.10,h=.03):
        L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; x=0; 
        while x<L[-1]-on: 
            q=[[np.interp(x+on*z,L,P[:,c]) for c in range(3)] for z in (0,.5,1)]; q[1][1]-=.012; K.tube('dash',q,r,m,res=1); x+=on+off
    for (k,j),P in LEGS.items():
        f=FIT[(k,j)]
        if not f: continue
        S_=spl(P,400); a,b=int(400*(.12 if j<4 else .13)),int(400*f); Q=S_[a:b]; d=np.gradient(Q,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; N=np.c_[-d[:,1],d[:,0]]; n=len(Q); tt=np.linspace(0,1,n)
        w=(np.interp(tt,[0,.25,.6,1],[.50,.40,.33,.30]) if j<4 else np.interp(tt,[0,.4,1],[.52,.46,.42]))*(1+.05*np.sin(tt*31+j)+.03*np.sin(tt*57+k)); kn=[.45,.62][j==1]
        def hf(s,t,u,v,j=j,k=k):
            x=2*s-1; r=sqrt(max(0,1-x*x*.985)); wr=.055*sin(38*t+3.2*x*k+2*sin(9*t))*exp(-((t-.42)/.16)**2)+.040*sin(52*t-4*x+j)*exp(-((t-.86)/.13)**2)+.03*ns(u*2.1,v*2.1,j)
            return .035+.215*r+wr*r
        ls=(Q+N*w[:,None])[::4]; rs=(Q-N*w[:,None])[::4]; panel(f'sl{k}{j}',ls,rs,hf,cloth,40,300)
        # cuff, two gold buttons, white basting left in
        c0=int(n*.93); hh=.30
        dash(np.array([uv(*(Q[i]-N[i]*w[i]*.86),.17) for i in range(4,n-4)]),baste)
        dash(np.array([uv(*(Q[c0]+N[c0]*w[c0]*x),.045+.225*sqrt(max(0,1-x*x))) for x in np.linspace(-.92,.92,40)]),baste,on=.10,off=.07)
        for z in (.955,.985): 
            i=int(n*z)-1; p=Q[i]-N[i]*w[i]*.55; o=ell(K,'btn',uv(p[0],p[1],.235),(.042,.022,.042),goldm,seg_=20)
    fold=lambda s,t,u,v:.125*sin(u*4.6+1.1*sin(v*.8))*min(1,max(0,(3.9-v)/2.6))*min(1,max(.35,(v+2.5)/2.5))+.035*ns(u*1.9,v*1.7)+.05*sin((u-X0)*9+abs(v-4.15)*3.)*exp(-((v-4.2)/.9)**2)*min(1,abs(u-X0))
    # the hem: comes down the wall, over the corner, and across the table to the spider, who has the edge of it up in one leg
    G=np.array([SP[0]+.80,SP[1]+.62])
    def hbody(s,t,u,v):
        b=.10+.13*sin(pi*min(1,max(0,s)))**.6*(1 if v>1.5 else max(.25,(v+1.5)/3)); w=fold(s,t,u,v); lift=.46*exp(-((u-G[0])**2/.10+(v-G[1])**2/.16)) if v<-1 else 0; rip=.075*max(0,min(1,(-v-.2)/1.4))*(1+sin(u*7.2+v*2.1+1.5*sin(v*2)))
        return max(.02,b+w+lift+rip)
    cx=X0
    panel('frontL',[(cx-.95,7.55),(cx-1.28,6.9),(cx-1.16,5.9),(cx-1.72,4.4),(cx-1.72,2.8),(cx-1.85,1.2),(cx-2.15,-.4),(cx-2.55,-2.1),(G[0]-.50,G[1]+.42),(G[0]-.34,G[1]-.10)],[(cx-.34,7.75),(cx-.10,7.0),(cx+.10,6.1),(cx+.12,4.4),(cx+.12,3.2),(cx+.10,1.7),(cx+.02,.45),(cx-.75,-1.3),(G[0]+.72,G[1]+.62),(G[0]+.50,G[1]+.16)],hbody,cloth,110,520)
    panel('frontR',[(cx+.34,7.75),(cx+.12,7.0),(cx-.10,6.1),(cx-.12,4.4),(cx-.10,3.0),(cx-.08,1.6),(cx-.02,.4),(cx+.30,-.75)],[(cx+.95,7.55),(cx+1.28,6.9),(cx+1.16,5.9),(cx+1.72,4.4),(cx+1.74,2.8),(cx+1.95,1.4),(cx+2.05,.3),(cx+1.95,-.95)],lambda s,t,u,v:hbody(s,t,u,v)+.045,cloth,90,360)
    for k in(-1,1):
        hl=lambda s,t,u,v:.32+.07*sin(pi*s)+.03*(1-s)*sin(7*t); e=.03*(k>0)
        panel('lapel',[(cx+k*.30,7.95),(cx+k*.10,7.2),(cx+k*-.02,6.3),(cx+k*-.05,5.35)],[(cx+k*.78,7.98),(cx+k*1.02,7.25),(cx+k*.70,6.35),(cx+k*-.02,5.30)],lambda s,t,u,v:hl(s,t,u,v)+e,lap,40,120)
        panel('collar',[(cx+k*.05,8.22),(cx+k*.42,8.08),(cx+k*.74,7.78)],[(cx+k*.05,7.92),(cx+k*.30,7.82),(cx+k*.52,7.50)],lambda s,t,u,v:.36+.06*sin(pi*s),lap,24,60)
        dash(np.array([uv(cx+k*(a),b,.44) for a,b in spl([(.70,7.86),(.92,7.22),(.62,6.42),(.03,5.45)],90)]),baste,on=.10,off=.08)
        dash(np.array([uv(cx+k*a,b,.27) for a,b in spl([(1.10,7.2),(1.02,5.95),(1.52,4.4),(1.52,2.8),(1.6,1.7)],140)]),baste)
    for v in (4.95,4.15,3.35): ell(K,'button',uv(cx+.02,v,.335),(.085,.03,.085),goldm,seg_=32)
    # one sleeve still in pieces: pattern chalked on the bare shadow, cloth waiting on the table
    P=spl(LEGS[(-1,3)],200)[26:150]; d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; N=np.c_[-d[:,1],d[:,0]]
    for q in(-1,1): dash(np.array([uv(*(P[i]+N[i]*q*(.42-.12*i/124)),.012) for i in range(124)]),chalk,r=.014,on=.20,off=.10)
    # pins through cloth into plaster
    pins=[(cx-1.05,7.35),(cx+1.05,7.35),(cx-1.62,3.6),(cx+1.64,3.6),(cx-1.75,1.6),(cx+1.72,1.15)]
    for (k,j),f in FIT.items():
        if f and j<4: S_=spl(LEGS[(k,j)],400); 
        else: continue
        for z in (.2,.5,.78): i=int(400*f*z+20); dd=S_[i+1]-S_[i]; dd/=np.linalg.norm(dd); pins.append(tuple(S_[i]+np.array([-dd[1],dd[0]])*.33*k))
    for i,(u,v) in enumerate(pins):
        a=np.array(uv(u,v,.02)); t=np.array([.16*rng.normal(),-1,.45+.15*rng.normal()]); t/=np.linalg.norm(t); seg(K,'pin',a,a+t*.36,.009,.009,steel,0,8); ell(K,'pinh',a+t*.37,(.034,)*3,goldm if i%3 else K.mat('red',col=(.6,.03,.02),ro=.2,coat=1),seg_=16)
    # ---- the needle in the shadow's own grip, and the long thread
    tip=np.array(LEGS[(1,1)][-1]); nd=np.array([-.55,.0,.0]); a=np.array(uv(tip[0]-.62,tip[1]+.02,.42)); b=np.array(uv(tip[0]+.80,tip[1]+.42,.62)); seg(K,'ndl',b,a,.007,.036,bright,0,16); dn=(b-a)/np.linalg.norm(b-a)
    K.tube('eye_',[tuple(a+dn*(.07+.11*cos(q))+np.array([.0,-.02,.034*sin(q)])) for q in np.linspace(0,2*pi,30)],.013,bright,True); a=a+dn*.08
    eyep=a; hole=np.array(uv(X0+.46,9.12,.03)); 
    # thread leaves the eye, dives into the dark of the head, runs under it, comes out at the far shoulder and drops to the spider
    def hang(p,q,sag,n=80): p=np.array(p,float);q=np.array(q,float); t=np.linspace(0,1,n)[:,None]; o=p*(1-t)+q*t; o[:,2]-=sag*4*(t*(1-t))[:,0]; o[:,1]-=.25*sag*4*(t*(1-t))[:,0]; return o
    K.tube('th1',hang(eyep,hole,.75),.0082,silk); K.tube('pucker',[tuple(hole+np.array([.09*cos(q),-.012,.055*sin(q)])) for q in np.linspace(0,2*pi,24)],.012,inv)
    out=np.array(uv(X0-.46,9.02,.03)); st=[hole]; 
    for i,z in enumerate(np.linspace(0,1,7)[1:-1]): p=hole*(1-z)+out*z; K.tube('st',[tuple(p+np.array([-.05,-.02,.0])),tuple(p+np.array([0,-.05,.02])),tuple(p+np.array([.05,-.02,0]))],.0082,silk)
    # ---- Anansi
    z0=SP[2]; F=lambda x,y,z=0.012:(SP[0]+x,SP[1]+y,z); yaw=radians(24)
    lift=np.array([G[0]-.02,G[1]-.03,.50])
    tips=[F(.10,.80),F(-.50,.62),F(-.82,.05),F(-.76,-.58),tuple(lift),F(.80,.05),F(.62,-.46),F(.02,-.80)]
    W,LL=spider(K,SP,yaw,1.62,goldm,gdark,eye,tips,lift=.40,hairs=110,pitch=.16)
    sp=W(-.53,0,.03); K.tube('th2',hang(out,np.array([X0-3.2,-.42,4.2]),.2),.0082,silk) if False else None
    K.tube('th2',np.vstack([hang(out,sp,1.15,140)]),.0082,silk)
    # shears, open, for scale
    def blade(k):
        import bpy
        sh=[(0,-.16),(.9,-.17),(2.05,-.02),(2.12,.03),(1.2,.10),(0,.13),(-.25,.10),(-.3,-.08)]; c=bpy.data.curves.new('bl','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=.028; c.bevel_depth=.018; c.bevel_resolution=3; q=c.splines.new('POLY'); q.points.add(len(sh)-1); [setattr(q.points[i],'co',(x,y*k,0,1)) for i,(x,y) in enumerate(sh)]; q.use_cyclic_u=True; c.materials.append(steel); o=bpy.data.objects.new('bl',c); K.COL.objects.link(o)
        R=[(-.25,0,0),(-.62,.13*k*-1,.0)]+[(-1.22+.52*cos(t),-k*(.42)+k*.30*sin(t)*-1,0) for t in np.linspace(.5,2*pi+.2,40)]; h=K.tube('hd',R,.075,black,res=6); h.parent=o; return o
    for k,ang,z in ((1,.17,.075),(-1,-.17,.15)):
        o=blade(k); o.rotation_euler=(0,0,radians(196)+ang); o.location=(2.55,-2.75,z)
    ell(K,'screw',(2.55,-2.75,.20),(.10,.10,.05),brass,seg_=32)
    # the measuring tape, buckled with the mark
    tp=K.mat('tape',lambda t:(lambda x:dict(col=t.mix(t.mul(t.m('LESS_THAN',t.m('FRACT',t.mul(x[0],1.)),.10),t.m('LESS_THAN',x[1],t.add(.30,t.mul(t.m('LESS_THAN',t.m('FRACT',t.mul(x[0],.2)),.021),.4)))),t.mix(t.tex(t.pos(),.3)[2],(.74,.60,.33),(.86,.74,.47)),(.03,.02,.02)),ro=.5,nor=t.bump(t.tex(t.pos(),.9)[1],.15,.01)))(t.xyz(t.a('UVMap').outputs[0])))
    Pp=spl([(6.4,-3.6,.0),(4.3,-2.9,.0),(3.0,-3.9,.0),(2.0,-4.6,.0),(1.35,-4.9,.0),(.72,-5.50,.0)],400); d=np.gradient(Pp,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; N=np.c_[-d[:,1],d[:,0],0*d[:,0]]; al=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Pp,axis=0),axis=1))]
    V=[];U=[]
    for i in range(400):
        zz=.02+.06*abs(sin(al[i]*1.4))*sm01(al[i],al[-1])
        for j in range(5): V.append(Pp[i]+N[i]*(j/4-.5)*.34+np.array([0,0,zz+.012*sin(al[i]*3)*(j-2)*.5])); U.append((al[i]/.1/ .5,j/4))
    o=K.mesh('tape',V,[(i*5+j,i*5+j+1,(i+1)*5+j+1,(i+1)*5+j) for i in range(399) for j in range(4)],tp,180); l=o.data.uv_layers.new(name='UVMap'); vi=np.empty(len(o.data.loops),int); o.data.loops.foreach_get('vertex_index',vi); l.data.foreach_set('uv',np.array(U,'f4')[vi].ravel()); o.modifiers.new('s','SOLIDIFY').thickness=.014
    e=K.emblem('buckle',1.02,brass,.032); e.location=(.62,-5.72,.505); e.rotation_euler=(radians(-13),0,radians(-26))
    K.tube('bar',[(.40,-5.42,.10),(.98,-5.70,.10)],.035,brass)
    # chalk, spool, snips of cloth
    K.box('chk',(.34,.22,.07),chalk,.03,3).location=(1.75,-5.9,.05); 
    o=K.lathe('spool',[(0,0),(.20,0),(.20,.05),(.11,.09),(.11,.47),(.20,.51),(.20,.56),(0,.56)],wood,48,.01); o.location=(-2.35,-3.3,0)
    o=K.lathe('wind',[(.11,.095),(.17,.12),(.175,.28),(.17,.44),(.11,.465)],reel,48,0); o.location=(-2.35,-3.3,0)
    # shadow linking: the lamp ignores the gold spider's own body, the drawn shadow takes its place from the feet out
    col=bpy.data.collections.new('noblock')
    for o in K.COL.objects:
        if o.name.startswith(('ceph','head','waist','abd','band','spin','eye','chel','fang','palp','L0','L1','L2','L3','L4','L5','L6','L7','hairs','lampb','handle')): col.objects.link(o)
    key.light_linking.blocker_collection=col
    rc=bpy.data.collections.new('nowall')
    for o in K.COL.objects:
        if o.name.startswith('wall'): rc.objects.link(o)
    sky.light_linking.receiver_collection=rc
    for c in rc.collection_objects: c.light_linking.link_state='EXCLUDE'
    r2=bpy.data.collections.new('metal')
    for o in list(K.COL.objects):
        if o.name.startswith(('buckle','bar','ceph','head','abd','waist','chel','fang','palp','eye','L0','L1','L2','L3','L4','L5','L6','L7','ndl','screw','button','btn')): r2.objects.link(o)
    card.light_linking.receiver_collection=r2
    for c in col.collection_objects: c.light_linking.link_state='EXCLUDE'
def sm01(x,L): return min(1,max(0,min(x,L-x)/.6))
