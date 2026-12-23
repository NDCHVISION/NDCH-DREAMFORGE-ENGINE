"""HOLD THE CENTER: five gimbal rings take a storm. The mark in the middle never moves."""
from clock import *
TITLE='HOLD THE CENTER'; BLEND=14; SHUT=dict(A=.4)
CZ=9.2; RR=[6.0,5.15,4.3,3.45,2.6]; AX=['x','z','x','z','x']; W0=[.052,-.071,.090,-.112,.137]
LOCK=[552,574,596,618,640]; GO=[812,806,800,794,788]
def _herm(t0,p0,v0,t1,p1,v1,t):
    h=t1-t0; u=(t-t0)/h; return (2*u**3-3*u*u+1)*p0+(u**3-2*u*u+u)*h*v0+(-2*u**3+3*u*u)*p1+(u**3-u*u)*h*v1
def th(i,f):
    w=W0[i]; bo=1+.55*0
    if f<LOCK[i]-90: return w*f+.35*sin(f*.021+i)*(f>0)*sm(0,60,f)
    t0=LOCK[i]-90; p0=w*t0+.35*sin(t0*.021+i); v0=w+.35*.021*cos(t0*.021+i)
    if f<LOCK[i]: p1=round((p0+w*42)/pi)*pi; return _herm(t0,p0,v0,LOCK[i],p1,0,f)
    p1=round((p0+w*42)/pi)*pi
    if f<GO[i]: d=(f-LOCK[i])/30; return p1+.030*exp(-d*3.2)*sin(d*21)*np.sign(w)   # settles with a ring
    q0=round(w*-52/pi)*pi; t1=886
    if f<t1: return _herm(GO[i],q0,0,t1,w*(t1-900),w,f)
    return w*(f-900)
STRIKE=(1,262,299)   # it opens on a hit
BOLT=[(1,0),(262,0),(299,1),(486,3)]
HITS=[(1,1.),(262,.9),(299,1.1)]+[(l,.20) for l in LOCK]+[(652,1.2)]
BREAK=652
SHOTS=[('A',-14,68),('B',68,158),('C',158,246),('D',246,330),('E',330,428),('F',428,524),('G',524,646),('H',646,686),('H',686,752),('I',752,812),('I',812,900)]
CAPS=[(['Everything around you','is *turning.*'],0,84),(["You can't stop",'the *storm.*'],90,176),(['You can build','what *holds.*'],182,264),(['Let the rings','take the *hit.*'],270,362),(['The middle','does not *move.*'],394,470),(['Then, one by one,','they come into *line.*'],512,630,dict(y=1500)),(['Hold the','*center.*'],672,750,dict(y=1500))]   # quick into the storm, then room to breathe
C0=np.array([0,0,CZ])
def storm(f): return 1-.86*ss(BREAK,BREAK+60,f)+.86*ss(800,880,f)
def camera(f):
    if f>=886: return camera(f-900)   # the push has already become the opening shot
    s,a,b=shot(SHOTS,f); t=(f-a)/(b-a); w=wob(f,9); e=.5*t+.5*ss(0,1,t); k=kicks(f,HITS,7)*.09
    if s=='A': g=(f+14)/82; g=.6*g+.4*ss(0,1,g); return C(C0+cr([(1.2,-9.0,-3.4),(.6,-6.3,-1.9),(-.7,-4.6,.1)],g)+w*.05+k*1.3,C0+np.array([.1,0,-.55*(1-g)-.35]),24,.22-.34*g)
    if s=='B': return C(cr([(-15,-28,1.7),(-9,-30,2.6),(-3,-31,4.0)],e)+w*.10+k,C0+cr([(0,0,-.6),(0,0,-.9),(0,0,-1.4)],e),29,.06-.08*e)
    if s=='C': an=-.95+1.0*e; R=7.6-.7*e; p=C0+np.array([R*sin(an),-R*cos(an),2.7-2.4*e]); return C(p+w*.03,C0+np.array([0,0,-.45]),27,-.10+.14*e,float(R),2.0)   # inside the rings, the mark held dead centre
    if s=='D': return C(cr([(9.5,-16,3.6),(6.4,-17.5,4.4),(3.4,-18.6,5.6)],e)+w*.08+k,C0+(0,0,.8-1.2*e),30,-.10+.1*e+k[0]*.1)
    if s=='E': an=.62-.95*e; R=5.3-.9*e; return C(C0+np.array([R*sin(an),-R*cos(an),-1.7+1.3*e])+w*.02,C0+np.array([0,0,-.35]),30,.06*sin(t*3))
    if s=='F': an=-.75+.9*e; return C(C0+np.array([13.5*sin(an),-13.5*cos(an),6.6-2.6*e])+w*.06+k,C0+(0,0,-.9),31,.14-.2*e)
    if s=='G': e=ss(-.1,1,t); return C(C0+cr([(-8.5,-14,-3.0),(-4.0,-17,-1.6),(0,-19.5,-.3)],e)+w*.05+k*.8,C0+np.array([0,0,-1.6*e]),32,-.08*(1-e))
    if a==686: return C(C0+cr([(-11.5,-8.6,-6.2),(-10.0,-9.6,-5.4),(-8.2,-10.6,-4.4)],e)+w*.05,C0+cr([(.9,0,1.5),(.7,0,1.0),(.5,0,.5)],e),27,.10-.08*e)   # low beside the plinth, the locked rings overhead
    if s=='H': t=(f-646)/106; e=1-(1-t)**2.2; return C(C0+cr([(0,-19.5,-.3),(2.5,-27,-3.2),(4.5,-33,-5.0)],e)+w*.06+k,C0+cr([(0,0,-1.6),(0,2,.4),(0,4,1.4)],e),32-3*e,k[0]*.2)
    if a==752: return C(C0+cr([(-1.7,-7.4,.6),(-.7,-6.9,.2),(.4,-6.3,-.3)],e)+w*.03,C0+np.array([0,0,-.35]),28,.05-.08*e)
    t=(f-752)/148; u=ss(.42,134/148,t); c0=camera(-14); p=C0+np.array([-5.0+4.6*t,-24.5+2*t,-2.6]); q=C0+np.array([0,0,-1.9]); return C(p*(1-u)+c0['p']*u+w*.05*(1-u),q*(1-u)+c0['t']*u,31-7*u,c0['roll']*u)
_r=np.random.default_rng(31); NK=230
RK=[dict(r=float(_r.uniform(11,20) if i<60 else _r.uniform(18,62)),h=float(_r.uniform(.2,1)**1.2*30),a=float(_r.uniform(0,2*pi)),s=float(_r.gamma(2.0,.30)+.12),sp=float(_r.uniform(.8,1.25)),ax=_r.normal(size=3),w=float(_r.uniform(.03,.14)),v=int(_r.integers(0,6)),b=float(_r.uniform(0,6.28))) for i in range(NK)]
_om=np.cumsum(np.r_[0,[storm(f)*.021 for f in range(-40,930)]])
def swirl(f): x=f+40; i=int(x); return float(_om[i]*(1-(x-i))+_om[min(i+1,len(_om)-1)]*(x-i))
def rock(k,f): s=swirl(f)*k['sp']*(15/k['r'])**.62; a=k['a']+s; R=k['r']+30*(1-exp(-max(0,f-BREAK)/16.))*(1-sm(800,884,f)); return np.array([R*cos(a),R*sin(a)+2,k['h']+1.2*sin(f*.02+k['b'])]),s*9*k['w']/.021*.25
def build(K):
    def ring(t):   # black enamel, gold edges, engraved degree marks that can light up
        p=t.xyz(t.pos()); a=t.mul(t.m('ARCTAN2',p[1],p[0]),180/pi); q=t.tex(t.pos(),.35); fine=t.tex(t.pos(),1.7); R=t.m('SQRT',t.add(t.mul(p[0],p[0]),t.mul(p[1],p[1]))); u=t.m('SUBTRACT',R,t.a('SeparateColor',{'Color':t.a('ObjectInfo').outputs['Color']}).outputs[1])
        f1=t.m('ABSOLUTE',t.m('SUBTRACT',t.m('FRACT',t.mul(a,1/3.)),.5)); f2=t.m('ABSOLUTE',t.m('SUBTRACT',t.m('FRACT',t.add(t.mul(a,1/15.),.5)),.5)); face=t.m('GREATER_THAN',t.m('ABSOLUTE',p[2]),.13)
        tk=t.mul(t.m('LESS_THAN',f1,.07),t.mul(t.m('GREATER_THAN',u,.02),t.m('LESS_THAN',u,.14))); tk=t.m('MAXIMUM',tk,t.mul(t.m('LESS_THAN',f2,.030),t.mul(t.m('GREATER_THAN',u,-.13),t.m('LESS_THAN',u,.14)))); ln=t.m('LESS_THAN',t.m('ABSOLUTE',t.m('SUBTRACT',t.m('ABSOLUTE',u),.185)),.014); tk=t.mul(t.m('MAXIMUM',tk,ln),face)
        ed=t.m('GREATER_THAN',t.m('ABSOLUTE',u),.255); g=t.m('MAXIMUM',tk,ed); G=t.a('SeparateColor',{'Color':t.a('ObjectInfo').outputs['Color']}).outputs[0]
        c=t.mix(g,t.mix(q[1],(.006,.007,.009),(.022,.024,.028)),t.mix(fine[1],(.62,.33,.10),(1.,.66,.27))); return dict(col=c,met=t.m('MAXIMUM',g,.35),ro=t.add(.13,t.mul(fine[1],.16)),coat=t.mul(t.inv(g),.7),cr=.06,em=(1.,.50,.14),es=t.mul(tk,t.add(.12,t.mul(G,9.))),nor=t.bump(t.add(t.mul(fine[2],.15),t.mul(tk,-1.)),.25,.02))
    rm=K.mat('ring',ring); g=K.gold('gd',ro=.16,scale=1.1,brush=.6); ga=K.gold('ga',ro=.24,scale=.6,age=.55); st=K.stone('st',a=(.012,.013,.015),b=(.055,.055,.058),ro=.42,scale=.07,bump=.55,vein=.5)
    pr=[(-.30,-.10),(-.24,-.16),(.24,-.16),(.30,-.10),(.30,.10),(.24,.16),(-.24,.16),(-.30,.10)]
    from mathutils import Matrix,Quaternion
    AXV={'x':(1,0,0),'z':(0,0,1)}
    def rot(i,f):
        q=Quaternion()
        for j in range(i+1): q=q@K.ax(AXV[AX[j]],th(j,f))
        return q
    base=K.ax((1,0,0),pi/2); K.RG=[]
    for i,R in enumerate(RR):
        o=K.ring(f'r{i}',R,pr,rm,320); K.mover(o,lambda f,i=i:K.M(C0,rot(i,f)@base)); K.RG.append(o)
        for s in (-1,1):   # bearing pins to the ring outside
            L=RR[i-1]-R-.44 if i else 1.0; v=np.array(AXV[AX[i]],float)*s
            p=K.lathe('pin',[(.001,-.12),(.17,-.12),(.17,-.02),(.085,.02),(.085,L-.02),(.17,L+.02),(.17,L+.12),(.001,L+.12)],g,36,.02); al=K.Vector(v).to_track_quat('Z','Y')
            K.mover(p,lambda f,i=i,v=v,al=al,R=R:K.M(C0+np.array(rot(i,f)@K.Vector(v*(R+.24))),rot(i,f)@al))
        for k in range(8):
            a=k*pi/4+pi/8; p=K.lathe('stud',[(.001,.05),(.045,.04),(.07,.0),(.07,-.36),(.045,-.40),(.001,-.41)],g,24,0); K.mover(p,lambda f,i=i,a=a,R=R:K.M(C0+np.array(rot(i,f)@K.Vector((cos(a)*(R-.02),-.18,sin(a)*(R-.02)))),rot(i,f)@base))
    e=K.emblem('core',2.75,K.gold('cg',ro=.17,scale=.45,axis=(1,40,1)),depth=.16); e.location=C0
    # yoke and plinth
    R=RR[0]+1.35; y=K.ring('yoke',R,[(-.34,-.42),(.10,-.42),(.34,-.18),(.34,.18),(.10,.42),(-.34,.42)],st,200,a0=pi,a1=2*pi); y.rotation_euler=(pi/2,0,0); y.location=C0; y=K.ring('yk2',R+.02,K.rprof(.05,.46,.02),ga,200,a0=pi,a1=2*pi); y.rotation_euler=(pi/2,0,0); y.location=C0
    for s in (-1,1): o=K.lathe('hub',[(.001,-.55),(.52,-.55),(.60,-.45),(.60,.45),(.52,.55),(.001,.55)],ga,60,.03); o.rotation_euler=(0,pi/2,0); o.location=C0+(s*R,0,0)
    zb=CZ-R; K.lathe('plinth',[(.001,zb+.1),(.75,zb+.1),(.85,zb-.05),(.62,zb-.3),(.62,1.5),(.9,1.25),(1.6,1.1),(1.7,.95),(3.3,.8),(3.4,.6),(5.0,.45),(5.1,-1)],st,160,.06); 
    for r_,z in ((1.66,1.02),(3.36,.70),(5.06,.36)): o=K.ring('pl',r_,K.rprof(.05,.05,.02),ga,200); o.location=(0,0,z)
    # broken plateau
    gx=np.linspace(-1,1,300); gx=np.sign(gx)*np.abs(gx)**1.6*170; X,Y=np.meshgrid(gx,gx); n1=K.fbm2((300,300),4,1.6,2)-.5; n2=K.fbm2((300,300),5,1.1,12)-.5; rr=np.hypot(X,Y); Z=(n1*5+n2*1.4)*np.clip((rr-5)/22,0,1)+np.clip(rr-60,0,200)*.10; i=np.arange(X.size).reshape(X.shape)
    K.mesh('ground',np.stack([X,Y,Z],-1).reshape(-1,3),np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4),K.stone('gr',a=(.010,.011,.012),b=(.050,.050,.052),ro=.34,scale=.045,bump=.9,vein=.75,dist=.25,wet=.35),50)
    V=[]
    for v in range(6):
        q=np.random.default_rng(100+v); bm=K.bmesh.new(); K.bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1); P=q.normal(size=(9,3)); P/=np.linalg.norm(P,axis=1)[:,None]; d=q.uniform(.55,.95,9); sc=q.uniform(.6,1.25,3)
        for u in bm.verts:   # cut an icosphere with planes: broken stone, not potatoes
            c=np.array(u.co)
            for n,h in zip(P,d):
                x=c@n
                if x>h: c=c-n*(x-h)
            u.co=c*sc+q.normal(size=3)*.008
        me=K.bpy.data.meshes.new('rk'); bm.to_mesh(me); bm.free(); K.sharp(me,22); me.materials.append(K.stone(f'rk{v}',a=(.014,.014,.016),b=(.080,.076,.076),ro=.6,scale=.35,bump=.7,vein=.35)); V.append(me)
    for k in RK:
        o=K.bpy.data.objects.new('rock',V[k['v']]); K.COL.objects.link(o)
        def rf(f,k=k): p,a=rock(k,f); cp=camera(f)['p']; d=float(np.linalg.norm(p-cp)); v=C0-cp; u=float(np.dot(p-cp,v)/np.dot(v,v)); off=float(np.linalg.norm(p-cp-v*u)); cn=sm(6.5,9.5,off/max(u,.05)-k['s']) if 0<u<1 and f>=524 else 1.; return K.M(p,K.ax(k['ax'],a+k['b']),max(1e-3,k['s']*cn*sm(k['s']*1.2+.8,k['s']*1.2+5.,d)))   # nothing crosses the mark once the rings start to lock
        K.mover(o,rf)
    # lightning, four strokes, two of them into the outer ring
    K.BL=[]; bm_=K.emit('bolt',(.72,.82,1.),60)
    for n,(A,B) in enumerate((((-16,14,48),C0+np.array([-4.6,0,3.9])),((14,10,50),C0+np.array([3.0,-.5,5.3])),((-34,70,60),(-22,70,0)),((30,60,60),(24,62,0)))):
        q=np.random.default_rng(40+n); P=[np.array(A,float),np.array(B,float)]
        for lv in range(6): P=sum([[a,(a+b)/2+q.normal(size=3)*np.linalg.norm(b-a)*.13] for a,b in zip(P,P[1:])],[])+[P[-1]]
        ob=[K.tube('bolt',P,.085,bm_,res=1,rad=np.linspace(1.3,.7,len(P)))]
        for j in range(4):
            i0=int(q.integers(8,44)); d=np.array([q.normal(),q.normal(),-1.2]); Q=[P[i0],P[i0]+d*q.uniform(3,7)]
            for lv in range(4): Q=sum([[a,(a+b)/2+q.normal(size=3)*np.linalg.norm(b-a)*.14] for a,b in zip(Q,Q[1:])],[])+[Q[-1]]
            ob.append(K.tube('bolt',Q,.040,bm_,res=1,rad=np.linspace(1,.2,len(Q))))
        K.BL.append(ob)
    # sky: the wall of the storm, and the opening above it
    Wd=2048; az,el=np.meshgrid((np.arange(Wd)+.5)/Wd*2*pi-pi,(np.arange(Wd//2)+.5)/(Wd//2)*pi-pi/2); z=np.sin(el); sh=np.clip(z,0,1)
    n=K.fbm2(az.shape,21,1.75,3,3.6); n2=K.fbm2(az.shape,22,1.5,6,2.2); ro=(np.clip((az+pi)/(2*pi)+.55*sh**1.5,0,None)%1*Wd).astype(int)%Wd; row=np.arange(Wd//2)[:,None]; c=n[row,ro]*.65+n2[row,ro]*.35; c=np.clip((c-.32)/.42,0,1); c=c*c*(3-2*c); lit=(.30+.70*np.exp(-np.abs(z-.05)*3))[...,None]
    S1=(np.array([.018,.027,.034])+np.array([.120,.165,.185])*c[...,None]**1.4)*lit; eye=np.exp(-((1-sh)/.10)**1.3)[...,None]; S1=S1+eye*np.array([.10,.12,.12]); br=np.exp(-((1-sh)/.34)**1.6)[...,None]
    S2=S1*np.array([.75,.62,.60])+br*np.array([.95,.50,.22])*(.18+.95*c[...,None]**1.5)+np.exp(-np.abs(z-.03)*9)[...,None]*np.array([.42,.17,.06])*np.exp(-(az/1.5)**2)[...,None]
    def img(nm,a): im=K.bpy.data.images.new(nm,Wd,Wd//2,float_buffer=True); im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(np.dstack([a,np.ones(az.shape)]).astype('f4').ravel()); im.pack(); return im
    I1,I2=img('s1',S1),img('s2',S2)
    def wf(t,x,y,z_):
        u=t.add(t.add(t.mul(t.m('ARCTAN2',x,y),1/(2*pi)),.5),0.); v=t.add(t.mul(t.m('ARCSINE',z_),1/pi),.5); tx=lambda im,o:t.a('TexImage',{'Vector':t.a('CombineXYZ',{'X':t.add(u,o),'Y':v,'Z':0.}).outputs[0]},image=im).outputs[0]
        a=t.mix(K.val(t,'open'),tx(I1,K.val(t,'spin')),tx(I2,0.)); b=t.a('Mix',{},data_type='RGBA',blend_type='ADD'); b.inputs[0].default_value=1.; t.l.new(a,b.inputs[6]); t.l.new(t.mix(K.val(t,'bolt'),(0,0,0),(.42,.52,.66)),b.inputs[7]); return b.outputs[2],b.outputs[2]
    K.world(wf)
    K.area('key',(-9,-14,17),C0,5,2700,(1,.77,.50),9); K.area('rim',(12,11,14),C0,6,2600,(.62,.80,1.),12); K.area('front',(8,-20,6),C0,4,650,(1,.70,.42),14); K.TOP=K.area('eye',(0,0,46),(0,0,0),16,5000,(.75,.88,1.),glossy=False); K.CR=K.point('cr',C0+(0,-1.1,-.2),90,(1,.62,.28),.4); K.FLS=K.point('fl',(-10,8,24),0,(.70,.82,1.),1.)
def boltv(f,k): d=f-k; return 0. if d<0 or d>9 else (1.,.55,.05,.85,.5,.3,.15,.08,.04,.02)[int(d)]
def pose(K,f):
    for n in range(4):
        v=max([boltv(f,k) for k,m in BOLT if m==n] or [0])
        for o in K.BL[n]: o.hide_render=v<.25
    s_=shot(SHOTS,f)[0]; fl=sum(boltv(f,k) for k,_ in BOLT); K.setv('bolt',min(fl,1)*.55); K.setv('spin',-swirl(f)*.34); op=ss(BREAK,BREAK+70,f)*(1-ss(806,884,f)); K.setv('open',op); K.TOP.data.energy=5000+15000*op; K.TOP.data.color=tuple(lerp((.75,.88,1.),(1.,.78,.50),op)); K.FLS.data.energy=26000*fl; K.CR.data.energy=(170 if s_ in 'CF' else 90)+210*op
    for i,o in enumerate(K.RG):
        lk=(1-exp(-max(0,f-LOCK[i])/5.)) if f>=LOCK[i] else 0; lk*=(.40+.75*exp(-max(0,f-LOCK[i])/22.))*(1-ss(GO[i]-6,GO[i]+30,f)); h=.8*max((exp(-(f-k)/10.) for k in STRIKE if f>=k),default=0)*(i<2); o.color=(min(1,lk+h),RR[i],0,1)
_q=np.random.default_rng(8); ND=11000; DR=10+_q.uniform(0,1,ND)**1.3*46; DA=_q.uniform(0,2*pi,ND); DH=_q.uniform(0,1,ND)**1.5*34; DS=_q.uniform(.8,1.3,ND); DB=_q.uniform(0,1,ND)
def cyc(f): a=DA+swirl(f)*DS*(15/DR)**.62*1.5; return np.stack([DR*np.cos(a),DR*np.sin(a)+2,DH+.6*np.sin(a*3+DB*6)],1)
def look(f,x):
    fl=sum(boltv(f,k) for k,_ in BOLT); b=exp(-(f-BREAK)/8.) if f>=BREAK else 0; d=dict(ex=1.35-.50*ss(BREAK+10,BREAK+70,f)*(1-ss(806,884,f))+.35*fl+.5*b,bloom=.6+.3*b,thr=.95,tint=(1,.88,.76),streak=.28)
    if BREAK<=f<BREAK+40: r=(f-BREAK)/30; cx,cy,_=x.proj(C0); d['lens']=(cx,cy,[.03+1.35*r],[.024*exp(-r*2.6)])
    return d
def air(f,x):
    s=x.s; op=ss(BREAK,BREAK+70,f)*(1-ss(806,884,f)); st=storm(f); fl=sum(boltv(f,k) for k,_ in BOLT); foc=x.c['foc']
    x.fog(.0062*(.55+.45*st),hfall=.05,far=170,noise=.0 if foc else 1.05,ns=.55,wind=(9*st+1,-.5),base=lerp((.050,.070,.080),(.050,.031,.021),op)*(1+1.6*fl),glow=np.array([.13,.07,.03])*op,dir=(0,1,.12),pw=4)
    if s!='E': x.glow(C0,1.25,np.array([.075,.034,.010])*(1+.2*op),cut=6)
    if op>.02 and s in 'HI':
        x.shaft((0,3,62),(0,-.05,-1),62,5,12,np.array([.17,.105,.055])*op,.45); x.shaft((-13,16,60),(.14,-.12,-1),60,1.5,5,np.array([.17,.11,.06])*op,.4); x.shaft((15,22,60),(-.10,-.14,-1),60,1.2,4.6,np.array([.15,.10,.055])*op,.4)
    p,p0=cyc(f),cyc(f-1); x.dust(p,p0,np.outer((.15+DB**4*1.3),lerp((.55,.66,.74),(1.,.66,.34),max(op,.25)))*(.55+.8*fl),.018*(.5+DB)*(1+.0*DR),foc=foc or 22,ap=.03 if foc else 0,bias=.2,mind=.8)
    for k in STRIKE:   # what the strike throws off the ring
        d=(f-k)/30
        if 0<=d<1.1:
            q=np.random.default_rng(k); n=1500; o=C0+np.array([-4.6,0,3.9]) if k!=299 else C0+np.array([3.0,-.5,5.3]); v=q.normal(size=(n,3))*[3.2,3.2,2.6]*q.gamma(2,.6,(n,1))+[0,-1.5,2.]; pp=lambda u:o+v*(1-np.exp(-1.6*u))/1.6+np.array([0,0,-4.6])*u*u; L=.25+.8*q.random(n); m=d<L; x.dust(pp(d)[m],pp(max(d-1/30,0))[m],np.outer((1-d/L[m])*1.8,[1.,.52,.18]),np.full(m.sum(),.020),foc=foc or 18,bias=.1)
    if BREAK<=f<BREAK+70:   # the wave that clears the air
        d=(f-BREAK)/30; q=np.random.default_rng(5); n=9000; a=q.uniform(0,2*pi,n); r=lambda u:(3+34*(1-np.exp(-.95*u)))*(1+.10*q2); q2=q.normal(size=n); h=q.normal(size=n)*.4; fp=lambda u:np.stack([np.cos(a)*r(u),h*(1+u),np.sin(a)*r(u)+CZ],1); m=fp(d)[:,2]>.2; x.dust(fp(d)[m],fp(max(d-1/30,0))[m],np.outer((.3+.9*q.random(n)[m])*exp(-d*1.15),[1.,.60,.24])*1.6,np.full(m.sum(),.030),bias=.2)
