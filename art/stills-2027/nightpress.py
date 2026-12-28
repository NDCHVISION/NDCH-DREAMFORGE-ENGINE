"""III  THE NIGHT PRESS. Metres. The sky is one hanging sheet of wet ink at y=SK. The roller walks down it. Paper is pinned between roller and sky,
goes over the top, and comes down to the catcher ink side up: so what is on the page is the bare strip above, mirrored across the roller.
The catcher is posed and dressed in code on an open parametric body (Anny, Apache-2.0); everything else is built here."""
import numpy as np,bpy,os
from math import *
import kit as K
from kit import C
import figure as F, dress as D
from figure import Body,FACES,eul,nrm
SEED=2029; CYC=dict(bounces=6,diffuse=2,trans=4,clamp=8.)
SK,RC,RR,ZC=8.0,1.25,1.25,6.35; RY=SK-RC-.02; HW=1.80; PW=2.02   # sky plane, roller, half width of ink, of paper
HAND=np.array([0.,-.75,1.66]); CH=.54   # where the catcher holds it, half distance between the hands
VIEWS={'final':dict(cam=C((-9.6,-4.3,4.7),(-.38,3.9,5.72),26.5)),
 'a':dict(cam=C((-7.2,-8.6,1.9),(.10,3.4,6.0),25)),'b':dict(cam=C((-.6,-9.6,1.1),(0,4,6.4),26)),'c':dict(cam=C((-9.5,-1.,9.5),(.6,4.6,5.6),26)),'d':dict(cam=C((-3.4,-7.4,.35),(.2,3.4,5.9),20)),
 'story':dict(cam=C((-9.6,-4.5,4.7),(-.18,3.9,6.35),20))}
def look(v): return dict(ex=1.35,thr=1.3,bloom=.30,tint=(1.,.84,.62),grain=.011,lift=(.007,.008,.012),sharp=.2)
# ---- one crooked constellation. u across, s = distance along the strip from the roller line. Four stars are inside the strip, four stay behind.
CON=[(-4.9,6.1),(-3.0,3.9),(-1.25,5.75),(-.50,3.70),(.55,5.05),(1.25,3.55),(2.95,4.75),(4.3,6.9)]; BIG=[.10,.12,.13,.11,.17,.11,.12,.10]
def path():
    """the paper's line in the (y,z) plane: up behind the roller, over it, off the front and down to the hands"""
    a=[(RY+(RR+.012)*cos(q),ZC+(RR+.012)*sin(q)) for q in np.linspace(-.35,radians(148),120)]
    p0=np.array(a[-1]); d0=np.array([-sin(radians(148)),cos(radians(148))])*1.; p1=np.array([HAND[1],HAND[2]]); L=np.linalg.norm(p1-p0)
    t=np.linspace(0,1,170)[1:,None]; b=p0*(2*t**3-3*t**2+1)+d0*L*.95*(t**3-2*t**2+t)+p1*(-2*t**3+3*t**2)+np.array([-1.,-.12])*L*.75*(t**3-t**2)
    P=np.vstack([a,b]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; i0=int(np.argmin(abs(np.linspace(-.35,radians(148),120)))); return P,s-s[i0]   # s=0 where it left the sky
PT,PS=path()
def page(u,s,h=0.):
    """a point on the paper: u across, s metres since it left the sky, h above the inked face"""
    y,z=np.interp(s,PS,PT[:,0]),np.interp(s,PS,PT[:,1]); e=.02; ty,tz=np.interp(s+e,PS,PT[:,0])-np.interp(s-e,PS,PT[:,0]),np.interp(s+e,PS,PT[:,1])-np.interp(s-e,PS,PT[:,1]); n=hypot(ty,tz)+1e-9; ny,nz=tz/n,-ty/n   # outward: away from the roller
    k=max(0.,(s-PS[118])/(PS[-1]-PS[118])); k=k*k*(3-2*k); w=u/PW; ch=1-(1-CH/PW)*k**1.6; sag=.62*k**1.5*(1-w*w); rip=.035*k*(1-k)*4*sin(5*w+3*s)+.05*k*sin(2.2*s+1.5*w)
    x=u*ch; q=h+rip-sag; return np.array([x,y+ny*q,z+nz*q])
def build(K,view):
    rng=np.random.default_rng(SEED)
    # ---- ink: thick, tacky, wet. Nothing like paper.
    def ink(t,world=True):
        p=t.pos(True) if world else t.a('UVMap').outputs[0]; sc=t.a('Mapping',{'Vector':p,'Scale':(1.,1.,.16)}).outputs[0]; dr=t.noise(sc,2.6,6,.6,.6); st=t.noise(p,38.,3); st2=t.noise(p,9.,4); return dict(col=t.mix(t.ramp(dr,.35,.7),(.0035,.0065,.021),(.009,.017,.052)),ro=t.add(.13,t.mul(st2,.16)),coat=1.,cr=.07,spec=.6,nor=t.bump(t.add(t.mul(dr,1.3),t.add(t.mul(st,.32),t.mul(st2,.35))),.55,.035))
    night=K.mat('night',ink)
    bare=K.mat('bare',lambda t:(lambda p:(lambda w1,w2,n,g:dict(col=t.mix(t.mul(t.ramp(n,.50,.72),.35),t.mix(g,(.47,.46,.43),(.58,.565,.52)),(.17,.20,.29)),ro=.92,nor=t.bump(t.add(t.mul(w1,.5),t.add(t.mul(w2,.5),t.mul(g,.6))),.35,.012)))(t.m('SINE',t.mul(t.xyz(p)[0],210.)),t.m('SINE',t.mul(t.xyz(p)[2],210.)),t.noise(t.a('Mapping',{'Vector':p,'Scale':(3.,1.,.35)}).outputs[0],1.8,6),t.noise(p,3.,5)))(t.pos(True)))
    def pap(t):
        uv=t.a('UVMap').outputs[0]; x=t.xyz(uv); n=t.noise(uv,3.,5); f=t.noise(t.a('Mapping',{'Vector':uv,'Scale':(1.,1.,1.)}).outputs[0],46.,5,.7); au=t.m('ABSOLUTE',x[0]); edge=t.add(HW,t.mul(t.m('SUBTRACT',t.noise(uv,24.,3),.5),.016)); ms=t.m('LESS_THAN',au,edge); s1=t.m('GREATER_THAN',x[1],t.add(-.4,t.mul(n,.01))); s2=t.m('LESS_THAN',x[1],t.add(SMAX,t.mul(t.m('SUBTRACT',t.noise(uv,20.,3),.5),.02))); msk=t.mul(ms,t.mul(s1,s2)); hol=t.ramp(t.noise(uv,70.,3),.33,.36); m2=t.mul(msk,t.add(.0,hol)); dr=t.noise(t.a('Mapping',{'Vector':uv,'Scale':(1.,.16,1.)}).outputs[0],2.6,6)
        c=t.mix(m2,t.mix(f,(.70,.63,.49),(.83,.77,.63)),t.mix(t.ramp(dr,.35,.7),(.0045,.0085,.028),(.012,.022,.064))); return dict(col=c,ro=t.mix(m2,(.93,)*3,(.24,)*3),coat=t.mul(m2,.75),cr=.12,nor=t.bump(t.add(t.mul(f,.8),t.add(t.mul(n,.5),t.mul(m2,.22))),.42,.006))
    global SMAX; SMAX=9.1
    paper=K.mat('paper',pap); back=K.mat('pback',col=(.74,.67,.53),ro=.95); star=K.mat('star',col=(1.,.86,.55),em=(1.,.80,.46),es=4.2,ro=.15); wet=K.mat('wetstar',col=(1.,.80,.42),em=(1.,.74,.34),es=1.9,ro=.10,coat=1.,cr=.03); line=K.mat('line',col=(.9,.75,.45),em=(1.,.78,.44),es=.75,ro=.4); wline=K.mat('wline',col=(.95,.76,.42),em=(1.,.74,.36),es=.5,ro=.2,coat=.6)
    iron=K.mat('iron',lambda t:(lambda p,n:dict(col=t.mix(t.ramp(n,.5,.72),(.030,.032,.036),(.085,.050,.032)),met=.75,ro=t.add(.30,t.mul(n,.3)),nor=t.bump(t.add(t.noise(p,16.,5),t.mul(n,.4)),.30,.012)))(t.pos(),t.noise(t.pos(),2.1,6))); steel=K.mat('steel',lambda t:dict(col=(.52,.53,.55),met=1.,ro=t.add(.16,t.mul(t.noise(t.a('Mapping',{'Vector':t.pos(),'Scale':(1.,1.,30.)}).outputs[0],2.,5),.22))))
    grease=K.mat('grease',lambda t:dict(col=(.030,.014,.005),ro=.10,coat=1.,cr=.04,nor=t.bump(t.noise(t.pos(),15.,5),.9,.03))); brass=K.gold('brass',tone=(.93,.63,.27),dark=(.50,.30,.11),ro=.34,scale=.35,brush=.15,age=.10); rub=K.mat('rubber',lambda t:dict(col=t.mix(t.noise(t.pos(),5.,5),(.11,.035,.022),(.17,.060,.036)),ro=.55,nor=t.bump(t.noise(t.pos(),40.,4),.3,.006)))
    # ---- the sky sheet: hung, lipped where the strip was lifted
    def sheet(x0,x1,z0,z1,m,y=SK,lip=None):
        nx,nz=max(2,int((x1-x0)/.12)),max(2,int((z1-z0)/.12)); V=[]
        for i in range(nz+1):
            for j in range(nx+1):
                x=x0+(x1-x0)*j/nx; z=z0+(z1-z0)*i/nz; d=min(abs(x-x0),abs(x1-x)) if lip else 1; V.append((x+(.006*sin(z*23)+.004*sin(z*61+1) if lip and ((j==0 and lip>0) or (j==nx and lip<0)) else 0),y-.05*exp(-(( (x-x0) if lip and lip>0 else (x1-x) )/.035)**2)*(1 if lip else 0)+.05*sin(x*.55)*sin(z*.4+x*.2),z))
        return K.mesh('sky',V,[(i*(nx+1)+j,i*(nx+1)+j+1,(i+1)*(nx+1)+j+1,(i+1)*(nx+1)+j) for i in range(nz) for j in range(nx)],m,180)
    sheet(-34,-HW,-6,42,night,lip=-1); sheet(HW,34,-6,42,night,lip=1); sheet(-HW,HW,-6,ZC,night); sheet(-HW-.02,HW+.02,ZC,42,bare,y=SK+.035)
    # ---- stars. The ones over the strip are gone from the sky and sit on the page, the same distance from the roller.
    def disc(lst,m,name):
        V=[];Fc=[]
        for c,n,r in lst:
            n=nrm(n); a=nrm(np.cross(n,[.2,.3,.93])); b=np.cross(n,a); k=len(V); V.append(c+n*r*.42); 
            for rr,h in((.62,.30),(1.,.0)):
                for q in range(12): V.append(c+(a*cos(q*pi/6)+b*sin(q*pi/6))*r*rr+n*r*h)
            Fc+=[(k,k+1+q,k+1+(q+1)%12) for q in range(12)]+[(k+1+q,k+13+q,k+13+(q+1)%12,k+1+(q+1)%12) for q in range(12)]
        K.mesh(name,V,Fc,m,180)
    sk=lambda u,s:np.array([u,SK-.012+.05*sin(u*.55)*sin((ZC+s)*.4+u*.2),ZC+s]); pn=lambda u,s:nrm(np.cross(page(u+.02,s)-page(u-.02,s),page(u,s+.02)-page(u,s-.02)))
    sgn=1 if pn(0,1.)@np.array([0,0,1])>0 else -1
    S1=[];S2=[];G=[]
    for i in range(1500):
        u,s=rng.uniform(-26,26),rng.uniform(-7,20); r=.011+.040*rng.random()**7
        if min(hypot(u-a,s-b) for a,b in CON)<.42: continue
        if abs(u)<HW-.03 and s>0:
            G.append((np.array([u,SK+.028,ZC+s]),(0,-1,0),r*1.2)); 
            if s<SMAX-.05: S2.append((page(u,s,.004),sgn*pn(u,s),r*.95))
        elif abs(abs(u)-HW)>.05: S1.append((sk(u,s),(0,-1,0),r))
    for (u,s),r in zip(CON,BIG):
        if abs(u)<HW: S2.append((page(u,s,.004),sgn*pn(u,s),r)); G.append((np.array([u,SK+.026,ZC+s]),(0,-1,0),r*1.05))
        else: S1.append((sk(u,s),(0,-1,0),r))
    disc(S1,star,'stars'); disc(S2,wet,'wetstars'); disc(G,K.mat('ghost',col=(.20,.22,.29),ro=.9),'ghosts')
    # chart lines: they run to the cut and stop. The missing part is on the page.
    for (u0,s0),(u1,s1) in zip(CON,CON[1:]):
        run=[];inside=None
        def flush():
            if len(run)>1: K.tube('chart',run,.0105 if inside else .011,wline if inside else line,res=2)
        for t in np.linspace(.0,1,160):
            u,s=u0+(u1-u0)*t,s0+(s1-s0)*t; L=hypot(u1-u0,s1-s0)
            if t*L<.17 or (1-t)*L<.17: continue
            ins=abs(u)<HW
            if ins!=inside: flush(); run=[]; inside=ins
            run.append(tuple(page(u,s,.006) if ins else sk(u,s)))
        flush()
    # ---- the page
    nu,ns=110,420; ss=np.linspace(PS[0],PS[-1],ns); V=[];U=[]; from_=__import__('scipy.ndimage',fromlist=['x']).gaussian_filter1d; ed=[(lambda n1,n2:.020*n1/n1.std()+.011*n2/n2.std())(from_(rng.normal(size=ns),5),from_(rng.normal(size=ns),1.1)) for q in(0,1)]; en=from_(rng.normal(size=nu),2.2); en=en/en.std()+.5*rng.normal(size=nu)
    for i,s in enumerate(ss):
        for j in range(nu):
            w=-1+2*j/(nu-1); u=w*(PW+(ed[int(w>0)][i] if abs(w)>.0 else 0)*abs(w)**20); s_=min(PS[-1]-.004,s-(.018*(en[j]+1) if i==ns-1 else 0)); V.append(page(u,s_)); U.append((u,s_))
    o=K.mesh('page',V,[(i*nu+j,i*nu+j+1,(i+1)*nu+j+1,(i+1)*nu+j) for i in range(ns-1) for j in range(nu-1)],paper,180); l=o.data.uv_layers.new(name='UVMap'); vi=np.empty(len(o.data.loops),int); o.data.loops.foreach_get('vertex_index',vi); l.data.foreach_set('uv',np.array(U,'f4')[vi].ravel()); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=.020; md.offset=1. if sgn<0 else -1.; o.data.materials.append(back); md.material_offset_rim=1
    # torn fibres along the deckle
    fib=[]; 
    for _ in range(1500): s=rng.uniform(1.,PS[-1]-.05); k=rng.choice([-1,1]); e=PW+np.interp(s,ss,ed[int(k>0)]); a=page(k*(e-.01),s); b=page(k*(e+rng.uniform(.006,.035)),s+rng.normal()*.02); fib.append((a,b+rng.normal(size=3)*.005))
    V=[];Fc=[]
    for a,b in fib: n=len(V); V+=[a+[0,0,.0016],a-[0,0,.0016],a+[0,.002,0],b]; Fc+=[(n,n+1,n+3),(n+1,n+2,n+3),(n+2,n,n+3)]
    K.mesh('fib',V,Fc,back)
    # ---- roller, axle, bearings
    def cyl(nm,r,x0,x1,m,n=192,ch=.02,y=RY,z=ZC): o=K.lathe(nm,[(0,x0),(r-ch,x0),(r,x0+ch),(r,x1-ch),(r-ch,x1),(0,x1)],m,n,.0); o.rotation_euler=(0,pi/2,0); o.location=(0,y,z); return o
    cyl('drum',RR,-2.12,2.12,rub); 
    for k in(-1,1):
        cyl('cap',RR+.05,k*2.15-.07,k*2.15+.07,steel,ch=.03); cyl('hub',.62,k*2.30-.10,k*2.30+.10,iron,ch=.04); cyl('axle',.30,2.0 if k>0 else -3.7,3.7 if k>0 else -2.0,steel)
        for q in range(12):
            a=q*pi/6; o=cyl('bolt',.055,k*2.23-.05,k*2.23+.05,steel,12,.01,RY+1.02*cos(a),ZC+1.02*sin(a))
        for q in range(8):   # spokes cast into the end plate
            a=q*pi/4+.2; K.tube('spoke',[(k*2.23,RY+.55*cos(a),ZC+.55*sin(a)),(k*2.23,RY+1.12*cos(a),ZC+1.12*sin(a))],.075,iron)
    gr=[(-2.33-.075,RY+.655*cos(a)+.02*sin(7*a),ZC+.655*sin(a)+.02*cos(5*a)) for a in np.linspace(0,2*pi,120)]; K.tube('greasering',gr,.045,grease,True)
    for a,L in ((-1.9,.42),(-1.3,.75),(-1.62,1.05)): K.tube('gdrip',[(-2.40,RY+.66*cos(a),ZC+.66*sin(a)-L*t+.0*t) for t in np.linspace(0,1,12)],.022,grease,rad=list(np.linspace(1,.7,11))+[1.7])
    # the mark is the near bearing support: the axle lies in the fork, under the arch
    EH=4.3; s8=EH/8; bx=-3.15; bz=ZC-1.62*s8; 
    e=K.emblem('mark',EH,brass,.30); e.location=(bx,RY,bz); e.rotation_euler=(0,0,radians(-72))
    o=K.lathe('bush',[(.31,-.26),(.60,-.26),(.64,-.22),(.64,.22),(.60,.26),(.31,.26)],steel,96,.0); o.rotation_euler=(0,pi/2,0); o.location=(bx,RY,ZC)
    K.tube('bgrease',[(bx-.27,RY+.33*cos(a),ZC+.33*sin(a)) for a in np.linspace(0,2*pi,80)],.035,grease,True)
    for a in (-1.75,-1.45): K.tube('gdrip',[(bx-.29,RY+.33*cos(a),ZC+.33*sin(a)-.9*t*(1+.3*sin(a*9))) for t in np.linspace(0,1,12)],.020,grease,rad=list(np.linspace(1,.6,11))+[1.8])
    foot=bz-4*s8
    def tower(x):
        for sx in(-.42,.42):
            for sy in(-.75,.75): K.tube('leg',[(x+sx*1.5,RY+sy*1.5,-.3),(x+sx,RY+sy,foot-.1)],.085,iron)
        n=4
        for i in range(n):
            for (ax,ay),(cx,cy) in (((-1,-1),(1,-1)),((-1,1),(1,1)),((-1,-1),(-1,1)),((1,-1),(1,1))):
                f0,f1=1.5-.5*i/n,1.5-.5*(i+1)/n; z0,z1=-.3+(foot+.2)*i/n,-.3+(foot+.2)*(i+1)/n; P=lambda a,b,f,z:(x+a*.42*f,RY+b*.75*f,z)
                K.tube('br',[P(ax,ay,f0,z0),P(cx,cy,f1,z1)],.038,iron); K.tube('br',[P(cx,cy,f0,z0),P(ax,ay,f1,z1)],.038,iron); K.tube('br',[P(ax,ay,f1,z1),P(cx,cy,f1,z1)],.05,iron)
        K.box('bed',(1.15,2.0,.22),iron,.03).location=(x,RY,foot-.09)
    tower(bx); tower(3.15); K.box('farpost',(.5,1.1,ZC-foot+.5),iron,.05).location=(3.15,RY,(ZC+foot)/2+.2)
    # drive: a toothed wheel on the far side, seen over the top
    T=[];n=72
    for i in range(n*4): a=2*pi*i/(n*4); r=1.72+(.11 if i%4 in(1,2) else 0); T.append((r*cos(a),r*sin(a)))
    c=bpy.data.curves.new('gear','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=.11; c.bevel_depth=.02
    for Q in (T,[(1.42*cos(a),1.42*sin(a)) for a in np.linspace(0,2*pi,90,endpoint=False)]): q=c.splines.new('POLY'); q.points.add(len(Q)-1); [setattr(q.points[i],'co',(x,y,0,1)) for i,(x,y) in enumerate(Q)]; q.use_cyclic_u=True
    c.materials.append(iron); o=bpy.data.objects.new('gear',c); K.COL.objects.link(o); o.rotation_euler=(0,pi/2,0); o.location=(2.62,RY,ZC)
    for q in range(6): a=q*pi/3+.1; K.tube('gs',[(2.62,RY+.3*cos(a),ZC+.3*sin(a)),(2.62,RY+1.5*cos(a),ZC+1.5*sin(a))],.09,iron)
    # paper supply, coming up out of the building behind the roller
    # ---- roof we stand on, and the sleeping city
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
    # ---- the catcher
    skin=K.mat('skin',lambda t:(lambda p,a:dict(col=t.mix(t.ramp(a,.35,.7),(.23,.115,.070),(.36,.195,.125)),ro=.42,ss=.06,nor=t.bump(t.noise(p,300.,3),.2,.001)))(t.pos(True),t.noise(t.pos(True),14.,4)))
    fabric=lambda nm,a,b_,r=.9:K.mat(nm,lambda t:(lambda q:dict(col=t.mix(t.noise(q,14.,5),a,b_),ro=r,sh=.25,nor=t.bump(t.add(t.noise(q,60.,4),t.mul(t.m('SINE',t.mul(t.add(t.xyz(q)[0],t.xyz(q)[2]),1800.)),.15)),.35,.003)))(t.a('Attribute',attribute_name='rest').outputs['Vector']))
    shirt=fabric('shirt',(.42,.39,.33),(.56,.52,.45)); trous=fabric('trous',(.035,.033,.034),(.075,.070,.068)); lea=K.mat('lea',col=(.045,.022,.012),ro=.4,coat=.3); apr=fabric('apron',(.060,.040,.026),(.13,.085,.052),.6)
    b=Body('printer',1.76); cL,cR=page(PW-.04,PS[-1]-.05),page(-PW+.04,PS[-1]-.05); yb=HAND[1]-.115
    b.reset((0,yb,0),F.rot((0,0,1),pi)); b.set(spine05=(-3,0,0),spine03=(-6,0,3),spine02=(-5,0,3),neck01=(-6,0,0),neck02=(-8,0,-4),head=(-16,3,-8)); s_=D.SOLE; an=b.h[F.BI['foot.L']][2]; b.loc[2]=s_-.045
    b.leg('L',[-.20,yb+.26,s_+an],pole=(-.05,1,.1),foot=F.rot((0,0,1),pi)@eul(0,0,8)); b.leg('R',[.17,yb-.30,s_+an+.012],pole=(.05,1,.1),foot=F.rot((0,0,1),pi)@eul(7,0,-14))
    print('corners',cL,cR)
    for k,c,sg in (('R',cL,1),('L',cR,-1)):
        fd=nrm(np.array([-sg*.18,.80,.42])); b.pinch(k,c,nrm(np.array([-sg*.85,.10,-.55])),fd,pole=(sg*.9,-.3,-1.)); print('pinch miss mm',round(b.miss*1000,1))
    b.fk(); hid=D.wsum(['spine','pelvis','upperleg','lowerleg','foot','toe','clavicle','shoulder01','breast'])>.7; o=K.mesh('body',b.verts(),FACES,skin,180); sd=o.modifiers.new('d','SUBSURF'); sd.levels=sd.render_levels=1; D.eyes(K,b,o,look=(0,14))
    from highwater import drop_hidden; drop_hidden(o,b,hid)
    g=D.cut(b,'shirt',ease=.022,smooth=16,sleeve=.42,hem=.095); g['cuffs']=False; w=D.drape(b,g,45,stiff=2.,mass=.25); D.cloth_obj(K,'shirt',w,g,shirt,.004,1); D.collar(K,b,g,w,shirt,h=.036,flare=.10,fall=.3)
    p=D.cut(b,'pants',ease=.030,leg=.95,top=.135); p['kind']='pants'; pw=D.drape(b,p,35); D.cloth_obj(K,'trousers',pw,p,trous,.004,1); D.boots(K,b,lea,laces=trous,shaft=.72); D.hair(K,b,K.mat('hair',col=(.008,.006,.005),ro=.6,sh=.1),vol=.007,noise=.0015)
    # ---- light: one work lamp on the parapet, the lamps under the press, and a very little sky
    lamp=K.lathe('shade',[(.02,.20),(.05,.20),(.20,.02),(.205,.0),(.19,.01),(.04,.18)],iron,48,.0); LP=np.array([-3.30,3.55,2.35]); lamp.location=tuple(LP); lamp.rotation_euler=(radians(18),radians(-52),0); K.tube('lpole',[(-3.6,3.75,.3),(-3.6,3.75,2.5),(-3.30,3.55,2.58)],.03,iron); bl=K.lathe('bulb',[(0,-.05),(.05,-.02),(.055,.03),(.03,.09),(0,.10)],K.emit('bulb',(1.,.66,.32),40.),24,0); bl.location=tuple(LP+[.02,0,.0])
    K.spot('work',(-5.6,-3.4,3.2),(.3,3.4,5.0),1900,(1.,.72,.45),70,.12,.8); K.spot('work2',tuple(LP+[.05,.05,.0]),(-3.1,6.7,6.4),700,(1.,.66,.36),80,.08,.7); K.area('up',(-7.2,3.0,3.6),(-3.0,6.7,6.2),1.0,520,(1.,.60,.30),glossy=False); K.area('page',(-5.5,-6.5,9.5),(0,1.5,4.2),2.6,170,(1.,.86,.70),glossy=False); K.area('moon',(9,-9,17),(0,5,8),4,1500,(.50,.64,1.),glossy=False); K.area('skyl',(-16,-3,18),(-3,8,9),6,1300,(.46,.60,1.),glossy=False)
    card=K.area('card',(-9.5,1.0,8.5),(-3.1,6.7,6.2),3.2,900,(1.,.74,.44)); rc=bpy.data.collections.new('mk')
    for o in list(K.COL.objects):
        if o.name.startswith(('mark','bush','cap','hub','axle','bolt','spoke','bgrease','greasering','gdrip')): rc.objects.link(o)
    card.light_linking.receiver_collection=rc
    K.world(lambda t,x,y,z:((.010,.013,.022,1),(.004,.005,.010,1)))
