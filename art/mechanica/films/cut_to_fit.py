"""CUT TO FIT: a pin tumbler lock that really works. Every pin height comes from the key profile under it."""
from clock import *
TITLE='CUT TO FIT'; BLEND=14; LOOPCUT=1; SHUT=dict(A=.35,B=.35)
PX=[1.25+1.36*i for i in range(5)]; TOP=.95; HC=[.18,.58,-.06,.42,.06]; SL=.85; FL=.17; SH=1.6; PR=.37; LEN=8.1; KP=[SH-h-0. for h in HC]
def prof(x,cuts):
    """top edge of the key at distance x from the shoulder; cuts = how deep each notch is, 0..1"""
    x=np.asarray(x,float); z=np.full_like(x,TOP); 
    for p,h,c in zip(PX,HC,cuts):
        if c>0: z=np.minimum(z,TOP-(TOP-h)*c+np.maximum(np.abs(x-p)-FL,0)*SL)
    return np.minimum(z,-.35+np.maximum(LEN-x,0)*1.15)
_dx=np.linspace(-PR,PR,41)
def pinz(i,off,cuts):
    """bottom of pin i when the key has slid off units short of home"""
    x=PX[i]+off+_dx; z=np.where(x>LEN,-9,prof(x,cuts))-np.maximum(np.abs(_dx)-.10,0)*.8; return max(float(z.max()),-.55)
ON=[1]*5; NO=[0]*5
CUT0,CUT1=74,150   # when the 3rd and 4th cuts bottom out
JAM=[(196,.6),(214,.8),(232,.5)]
S0,S1=262,448   # the slide
def off(f):
    """key travel: pushes, each settling as a pin drops into its cut"""
    t=cl((f-S0)/(S1-S0)); steps=[0,.30,.46,.60,.73,.86,1.]; v=[8.6,PX[4]-.0,PX[3],PX[2],PX[1],PX[0]*.98,0.]
    for (a,b),(p,q) in zip(zip(steps,steps[1:]),zip(v,v[1:])):
        if t<=b: u=(t-a)/(b-a); u=u*u*(3-2*u); return p*(1-u)+q*u
    return 0.
HOME=S1; TURN=(556,604); OPEN=(650,800)
CLICK=[S0+(S1-S0)*q for q in (.30,.46,.60,.73,.86,1.)]
HITS=[(HOME,.35),(TURN[1],.8),(TURN[1]+26,1.)]
SHOTS=[('A',-14,84),('B',84,168),('C',168,250),('D',250,342),('E',342,440),('F',440,528),('G',528,612),('H',612,716),('I',716,900)]
CAPS=[(['Every cut took','something *off* you.'],0,90),(['It never told you','*why.*'],108,166),(['But a smooth key','turns *nothing.*'],180,250),(['Watch where','the cuts *go.*'],290,372,dict(y=1590)),(['Every one of them','finds its *pin.*'],398,508,dict(y=1590)),(['*Turn* it.'],540,604),(['The door was waiting','on that *shape.*'],634,736,dict(y=1500)),(['Cut to','*fit.*'],770,868,dict(y=1560))]
DV=np.array([0,200.,0])
def cutv(f):
    """notch depths and wheel position in the grinding shots"""
    if f<84: c=[1,1,ss(-26,CUT0,f)*.98+.02,0,0]; i=2; d=c[2]
    else: d=ss(86,CUT1,f); c=[1,1,1,d,0]; i=3
    lift=2.4*sm(CUT1+6,CUT1+26,f) if f>=84 else 0
    return c,PX[i],TOP-(TOP-HC[i])*d+lift,d
def camera(f):
    s,a,b=shot(SHOTS,f); t=(f-a)/(b-a); w=wob(f,4); e=.5*t+.5*ss(0,1,t); k=kicks(f,HITS,8)
    if s=='A': p=cr([(PX[2]-2.6,-4.4,.35),(PX[2]-1.7,-4.0,.75),(PX[2]-.5,-3.7,1.25)],e); q=np.array([PX[2]+.15,0,.78]); return C(p+w*.025,q+w*.01,40,.08-.1*e,float(np.linalg.norm(p-q)),1.1)
    if s=='B': p=cr([(PX[3]+3.4,-3.2,2.5),(PX[3]+2.6,-3.6,1.9),(PX[3]+1.0,-4.4,1.35)],e); q=np.array([PX[3]-.2-.5*e,0,.75]); return C(p+w*.025,q,36,-.08+.1*e,float(np.linalg.norm(p-q)),1.3)
    if s=='C': j=kicks(f,JAM,4)*.05; return C(cr([(2.0,-11.5,2.6),(3.2,-10.4,2.4),(4.2,-9.4,2.3)],e)+j,np.array([3.6+.3*e,0,1.55])+j*2,36,.02)
    if s=='D': tx=-.5+3.3*e; return C(np.array([tx-2.6+1.4*e,-4.3,1.9-.3*e])+w*.02,np.array([tx+.35,0,.75+.2*e]),30,-.05+.07*e,5.4,3.)
    if s=='E': tx=min(LEN-off(342+(f-342)*.96)-1.3,5.9); q=np.array([tx-1.2*e,0,1.05+.25*e]); return C(q+np.array([1.7-2.2*e,-5.6-.9*e,1.5])+w*.02,q,34,.05-.08*e)
    if s=='F': return C(cr([(2.2,-6.4,2.2),(3.4,-8.0,2.5),(3.9,-10.8,2.6)],e)+k*.05,(3.7,0,1.35),36,.0)
    if s=='G': return C(DV+cr([(9.5,-10.5,-5.2),(7.6,-12.2,-3.9),(4.6,-14.4,-2.0)],e)+k*.08,DV+cr([(-.6,-2.8,.9),(-.4,-2.6,.6),(0,-2.4,.2)],e),37,-.26+.22*e)
    if s=='H': return C(DV+cr([(0,-15,-1.0),(-3,-24,-3.4),(-5,-31,-5.6)],e)+k*.25+w*.05,DV+cr([(0,0,-.6),(0,0,-1.5),(0,0,-2.2)],e)+k*.4,30,k[0]*.02)
    e=t**2.4; return C(DV+cr([(3.6,-33,-6.6),(2.5,-24,-5.2),(1.0,-8,-1.6),(0,20,.5)],e)+w*.05,DV+cr([(0,0,-2.4),(0,8,-1.),(0,30,1),(0,60,2.0)],e),28,.0)
def turn(f): return -ss(*TURN,f)*pi/2
def door(f): return ss(OPEN[0],OPEN[1],f)*1.45
def keypts(cuts):
    x=np.linspace(0,LEN+1.0,260); z=np.maximum(prof(x,cuts),-.62); m=x<=LEN+.02; x,z=x[m],z[m]
    return np.vstack([[(-.35,-1.2),(-.35,1.25),(-.02,1.25)],np.c_[x,z],[(LEN+.02,-.62),(LEN-.45,-1.12),(.0,-1.12),(-.02,-1.2)]])
def build(K):
    kg=K.gold('key',ro=.17,scale=.9,axis=(20,.8,.8),brush=.8); kg2=kg
    def key(name,cuts):
        """blade, warding groove and a bow that carries the mark; shoulder at x=0, blade toward +x"""
        e=K.bpy.data.objects.new(name,None); K.COL.objects.link(e); c=K.bpy.data.curves.new(name,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=.13; c.bevel_depth=.035; c.offset=-.035; c.bevel_resolution=2; c.materials.append(kg); o=K.bpy.data.objects.new(name+'b',c); K.COL.objects.link(o); o.parent=e; o.rotation_euler=(pi/2,0,0); e['c']=c.name; setkey(K,c,cuts)
        g=K.box('groove',(LEN-.4,.05,.16),K.DK,.02); g.parent=e; g.location=(LEN/2-.1,-.155,-.52); g=K.box('groove2',(LEN-.9,.05,.07),K.DK,.01); g.parent=e; g.location=(LEN/2-.3,-.155,-.86)
        n=K.box('neck',(1.0,.44,1.5),kg,.10,4); n.parent=e; n.location=(-.75,0,0); r=K.ring('bow',2.05,K.rprof(.24,.24,.10),kg,160); r.parent=e; r.rotation_euler=(pi/2,0,0); r.location=(-3.25,0,0)
        m=K.emblem('mk',3.35,kg,depth=.18); m.parent=e; m.location=(-3.25,0,.0); m.rotation_euler=(0,0,0); K.mark=m; return e
    K.DK=K.mat('dark',col=(.012,.009,.007),met=.6,ro=.5); K.KEY=key('key',ON); K.BL=key('blank',NO); K.DKEY=key('doorkey',ON)
    # ---- the cutaway lock
    steel=K.gold('steel',tone=(.085,.080,.082),dark=(.030,.028,.030),ro=.26,scale=.5,axis=(1,1,34)); brass=K.gold('brass',tone=(.62,.34,.12),dark=(.34,.17,.055),ro=.24,scale=.5,axis=(.7,1,26),age=.35); inner=K.mat('inner',col=(.010,.009,.009),ro=.6,met=.3)
    def plate(name,loops,m,ext,y,bev=.045):
        c=K.bpy.data.curves.new(name,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=ext; c.bevel_depth=bev; c.offset=-bev; c.bevel_resolution=2; c.materials.append(m)
        for P in loops:
            q=c.splines.new('POLY'); q.points.add(len(P)-1); q.points.foreach_set('co',np.c_[np.array(P,float),np.zeros(len(P)),np.ones(len(P))].astype('f4').ravel()); q.use_cyclic_u=True
        o=K.bpy.data.objects.new(name,c); K.COL.objects.link(o); o.rotation_euler=(pi/2,0,0); o.location=(0,y,0); return o
    X0,X1=-.05,8.75; g=.045; w=PR+.05
    up=[(X0-.5,SH+g),(X0-.5,6.7),(X1+.6,6.7),(X1+.6,SH+g)]
    for p in PX[::-1]: up+=[(p+w,SH+g),(p+w,6.05),(p-w,6.05),(p-w,SH+g)]
    plate('house',[up],steel,.40,.42); plate('houseb',[[(X0-.5,-SH-g),(X1+.6,-SH-g),(X1+.6,-3.5),(X0-.5,-3.5)]],steel,.40,.42)
    pl=[(X0,.0+1.02),(X0,SH-g)]
    for p in PX: pl+=[(p-w,SH-g),(p-w,1.02),(p+w,1.02),(p+w,SH-g)]
    pl+=[(X1,SH-g),(X1,1.02)]; seg=[pl[i:i+1] for i in range(0)]
    xs=[X0]+[v for p in PX for v in (p-w,p+w)]+[X1]
    for i in range(0,len(xs),2): plate('plug',[[(xs[i],1.02),(xs[i],SH-g),(xs[i+1],SH-g),(xs[i+1],1.02)]],brass,.38,.42)
    plate('plugb',[[(X0,-1.24),(X1,-1.24),(X1,-SH+g),(X0,-SH+g)]],brass,.38,.42); plate('back',[[(X0-.5,-3.5),(X1+.6,-3.5),(X1+.6,6.7),(X0-.5,6.7)]],inner,.2,1.06)
    for sx in (X0-.25,X1+.3):
        for z in (6.2,-3.05): o=K.lathe('screw',[(.001,.05),(.13,.05),(.17,.0)],brass,40,.02); o.rotation_euler=(pi/2,0,0); o.location=(sx,-.02,z)
    red=K.mat('driver',lambda t:dict(col=(.33,.010,.018),ro=t.add(.20,t.mul(t.tex(t.pos(),.4)[1],.15)),coat=.8,cr=.08,met=.35)); pg=K.gold('pin',ro=.14,scale=1.,brush=.4); sp=K.gold('spring',tone=(.75,.72,.70),dark=(.4,.38,.37),ro=.2)
    K.LNS=[]; shear=K.emit('shear',(1.,.50,.13),0)
    def pstate(i,f):
        if f<168: return -.55
        if f<250: return pinz(i,0,NO)
        return pinz(i,off(f),ON)
    for i,x in enumerate(PX):
        L=KP[i]; a=K.lathe('kp',[(.001,0),(.10,.0),(PR,.27*1.),(PR,L-.03),(PR-.04,L),(.001,L)],pg,64,.02); K.mover(a,lambda f,i=i,x=x:K.M((x,0,pstate(i,f))))
        D=1.05; d=K.lathe('dr',[(.001,.0),(PR-.04,0),(PR,.04),(PR,.36),(PR-.07,.42),(PR-.07,.62),(PR,.68),(PR,D-.04),(PR-.04,D),(.001,D)],red,64,.01); K.mover(d,lambda f,i=i,x=x:K.M((x,0,pstate(i,f)+KP[i]+.012)))
        th=np.linspace(0,2*pi*9,420); q=K.tube('sp',np.c_[.275*np.cos(th),.275*np.sin(th),3.*th/th[-1]],.030,sp,res=3); q.data.bevel_depth=.030
        def sm_(f,i=i,x=x,D=D): z=pstate(i,f)+KP[i]+D; return K.M((x,0,z),None,(1,1,(6.03-z)/3.))
        K.mover(q,sm_)
    for i in range(6):
        a=X0 if i==0 else PX[i-1]+w; b=X1 if i==5 else PX[i]-w; o=K.box('ln',(b-a,.03,.05),shear,0); o.location=((a+b)/2,-.03,SH)
    # ---- the grinding wheel
    wp=[(.001,-.36),(1.2,-.36),(1.95,-.30),(2.35,-.06),(2.35,.06),(1.95,.30),(1.2,.36),(.001,.36)]
    wm=K.mat('wheel',lambda t:(lambda q,q2:dict(col=t.mix(t.ramp(q2[1],.3,.75),(.030,.026,.024),(.20,.16,.13)),ro=.55,met=.5,nor=t.bump(q2[1],.7,.04)))(t.tex(t.pos(),.2),t.tex(t.pos(),1.3)))
    wh=K.lathe('wheel',wp,wm,160,.02); hub=K.lathe('hub',[(.001,-.7),(.42,-.7),(.5,-.62),(.5,.62),(.42,.7),(.001,.7)],steel,48,.03); hub.parent=wh
    for j in range(6): h=K.lathe('hole',[(.001,-.375),(.16,-.375),(.16,.375),(.001,.375)],K.DK,24,0); h.parent=wh; h.location=(.95*cos(j*pi/3),.95*sin(j*pi/3),0)
    def wf(f): c,x,z,d=cutv(f); return K.M((x,0,z+2.35-.02) if f<168 else (0,0,-90),K.ax((0,1,0),pi/2) @ K.ax((0,0,1),-f*1.9))
    K.mover(wh,wf); K.HOT=K.emit('hot',(1.,.36,.06),0); h=K.lathe('hotn',[(.001,0),(.13,.0),(.001,.03)],K.HOT,20,0); K.mover(h,lambda f:K.M((cutv(f)[1],0,cutv(f)[2]+.0) if f<168 else (0,0,-90),None,(1.4,1.1,1)))
    jaw=K.box('jaw',(11,.9,.5),steel,.06); K.JAW=jaw; jaw.location=(4.5,0,-1.45)
    K.mover(K.KEY,lambda f:K.M((-off(f),0,0) if f>=250 else (0,0,0))); K.mover(K.BL,lambda f:K.M((0,0,0),K.ax((1,0,0),(kicks(f,JAM,5)[0])*.05)))
    # ---- the vault door, and what is behind it
    n0=set(o.name for o in K.S.objects)
    D=K.bpy.data.objects.new('door',None); K.COL.objects.link(D); hx=-9.9; K.mover(D,lambda f:K.M(DV+(hx,0,0),K.ax((0,0,1),-door(f))))
    dst=K.stone('dstone',a=(.012,.011,.012),b=(.055,.048,.045),ro=.34,scale=.06,bump=.35,vein=.5); dg=K.gold('dgold',ro=.22,scale=.35,axis=(8,1,8),age=.25)
    def dl(name,pr,m,n=200,r=.05): o=K.lathe(name,pr,m,n,r); o.parent=D; o.location=(-hx,0,0); o.rotation_euler=(pi/2,0,0); return o
    dl('d0',[(.001,-1.6),(9.4,-1.6),(9.4,.30),(8.9,.62),(8.0,.62),(7.85,.40),(5.4,.40),(5.25,.78),(4.4,.78),(4.25,.52),(2.7,.52),(2.55,.95),(1.75,.95),(1.62,1.02),(.001,1.02)],dst); 
    for R_,z,w_ in ((8.45,.63,.10),(4.82,.80,.09),(2.14,.98,.08),(6.6,.42,.05)): o=K.ring('inl',R_,K.rprof(w_,.05,.02),dg); o.parent=D; o.location=(-hx,0,0); o.rotation_euler=(pi/2,0,0); o.location=(-hx,-z,0)
    for j in range(24): a=2*pi*(j+.5)/24; o=K.lathe('rv',[(.001,.16),(.10,.14),(.17,.05),(.18,-.05)],dg,32,.01); o.parent=D; o.rotation_euler=(pi/2,0,0); o.location=(-hx+7.45*cos(a),-.40,7.45*sin(a))
    for j in range(8):   # spokes that carry the bolts
        a=2*pi*(j+.5)/8; o=K.box('bolt',(4.2,.95,.95),dg,.10,3); o.parent=D; O=np.array([-hx,-.62,0]); o.rotation_mode='QUATERNION'
        K.mover(o,lambda f,a=a:K.M(O+np.array([cos(a),0,sin(a)])*(8.1-1.35*ss(TURN[1]-6,TURN[1]+26,f)),K.ax((0,1,0),-a)))
        o=K.box('guide',(1.5,1.3,1.4),dst,.12,3); o.parent=D; o.location=O+np.array([cos(a),0,sin(a)])*6.6; o.rotation_euler=(0,-a,0)
    for R_ in (8.6,5.6,2.4): o=K.ring('bk',R_,K.rprof(.22,.16,.04),dg); o.parent=D; o.rotation_euler=(pi/2,0,0); o.location=(-hx,1.66,0)
    for j in range(8):   # the working side of the door: ribs, bolts, a hub
        a=2*pi*j/8; o=K.box('rib',(5.9,.5,.8),dst,.08,3); o.parent=D; o.location=(-hx+5.5*cos(a),1.72,5.5*sin(a)); o.rotation_euler=(0,-a,0)
        for r_ in (4.0,7.0): q=K.lathe('rv2',[(.001,.22),(.16,.20),(.24,.08),(.25,-.05)],dg,32,.01); q.parent=D; q.rotation_euler=(-pi/2,0,0); q.location=(-hx+r_*cos(a+.39),1.62,r_*sin(a+.39))
    o=dl('hub2',[(.001,.0),(1.5,.0),(1.9,-.2),(1.9,-.9)],dg,120,.05); o.rotation_euler=(-pi/2,0,0); o.location=(-hx,2.2,0)
    plug=dl('plug',[(.001,1.18),(1.25,1.18),(1.40,1.08),(1.40,.9)],dg,120,.04); slot=K.box('slot',(.44,.1,2.6),K.DK,.03); slot.parent=D; K.mover(slot,lambda f:K.M((-hx,-1.16,0),K.ax((0,1,0),-turn(f))))
    K.DKEY.parent=D; K.mover(K.DKEY,lambda f:K.M((-hx,-1.55,0),K.ax((0,1,0),-turn(f))@K.ax((0,0,1),pi/2)))
    wl=K.stone('wall',a=(.012,.011,.012),b=(.045,.038,.036),ro=.5,scale=.035,bump=.6,vein=.3)
    fr=K.ring('frame',10.9,[(-1.42,-1.8),(-1.42,.5),(-1.1,.85),(.9,.85),(1.3,.5),(1.3,-1.8)],dst,220); fr.rotation_euler=(pi/2,0,0); fr.location=DV; i2=K.ring('fi',10.8,K.rprof(.12,.05,.02),dg); i2.rotation_euler=(pi/2,0,0); i2.location=DV+(0,-.86,0)
    th=np.linspace(0,2*pi,161)[:-1]; n=160; v=[(12*cos(a),0,12*sin(a)) for a in th]+[(60*cos(a),0,60*sin(a)) for a in th]; o=K.mesh('wallm',v,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],wl); o.location=DV
    fl=K.stone('dfloor',a=(.010,.009,.010),b=(.05,.042,.038),ro=.25,scale=.05,bump=.2,vein=.4,wet=.2); o=K.mesh('df',[(-60,-70,-12.4),(60,-70,-12.4),(60,160,-12.4),(-60,160,-12.4)],[(0,1,2,3)],fl); o.location=DV
    e=K.emblem('beyond',26,K.gold('bg',scale=.1,ro=.25),depth=.2); e.location=DV+(0,70,1.5)
    for i,R_ in enumerate((17,21,25.5)): o=K.ring('halo',R_,K.rprof(.22,.3,.05),K.HALO if hasattr(K,'HALO') else setattr(K,'HALO',K.emit('halo',(1.,.52,.18),5.)) or K.HALO); o.rotation_euler=(pi/2,0,0); o.location=DV+(0,74+i*3,1.5)
    K.DSET=[o for o in K.S.objects if o.name not in n0 and o.type in('MESH','CURVE')]+[o for o in K.DKEY.children_recursive]
    # ---- light
    def sky(az,el):
        z=np.sin(el)[...,None]; s=np.exp(-((np.abs(az)-1.9)/.16)**2)[...,None]*np.clip(1-np.abs(z-.3)/.55,0,1); t=np.exp(-((z-.80)/.07)**2); return np.array([.006,.005,.006])+s*np.array([1.1,.72,.42])+t*np.array([.75,.52,.34])
    K.bakeworld(sky)
    K.area('k',(-5,-9,9),(3.5,0,1),4,900,(1,.76,.50),6); K.area('f',(14,-8,2),(4,0,1),4,340,(.55,.66,1.),7); K.area('r',(3,-3,13),(4,0,0),8,420,(1,.55,.30),2); K.GL=K.point('grind',(0,0,0),0,(1,.46,.14),.12)
    K.area('eb',DV+(10,44,22),DV+(0,70,2),14,15000,(1,.74,.42)); K.area('eb2',DV+(-22,50,-4),DV+(0,70,2),10,6000,(1,.42,.18))
    K.area('dk',DV+(-13,-24,14),DV,9,5200,(1,.72,.45),9); K.area('df',DV+(18,-22,-3),DV,9,1500,(.55,.62,1.),14); K.BK=K.area('bk',DV+(0,40,6),DV+(0,0,-3),16,0,(1,.60,.27),16)
def setkey(K,c,cuts):
    c=c if not isinstance(c,str) else K.bpy.data.curves[c]; P=keypts(cuts); c.splines.clear(); s=c.splines.new('POLY'); s.points.add(len(P)-1); s.points.foreach_set('co',np.c_[P,np.zeros(len(P)),np.ones(len(P))].astype('f4').ravel()); s.use_cyclic_u=True
_last=[None]
def pose(K,f):
    s=shot(SHOTS,f)[0]; c=cutv(f)[0] if f<168 else ON; k=tuple(np.round(c,4))
    if _last[0]!=k: setkey(K,K.KEY['c'],c); _last[0]=k
    lock=f>=168
    for o in K.S.objects:
        n=o.name.split('.')[0]
        if n in('house','houseb','plug','plugb','back','screw','kp','dr','sp','ln') and o.parent is None: o.hide_render=not lock
    for o in K.BL.children_recursive: o.hide_render=s!='C'
    for o in K.KEY.children_recursive: o.hide_render=s=='C'
    for o in K.DSET: o.hide_render=f<528
    K.JAW.hide_render=lock
    d=cutv(f)[3]; on=(0 if f>=168 else 1)*(1 if (f<CUT0+8 or 85<f<CUT1+6) else .0); K.GL.location=(cutv(f)[1],-.5,cutv(f)[2]+.1); K.GL.data.energy=on*17*(1+.4*sin(f*2.7)+.25*sin(f*4.9)); K.setv('hot',on*5)
    K.setv('shear',26*ss(HOME-2,HOME+10,f)*(1-.6*sm(HOME+16,HOME+60,f)) if f>=342 else 0); K.BK.data.energy=26000*ss(OPEN[0]-10,OPEN[1],f)
def start(): return dict(p=np.zeros((0,3)),pp=np.zeros((0,3)),v=np.zeros((0,3)),l=np.zeros(0),T=np.zeros(0),r=np.random.default_rng(8))
def step(st,f):
    r=st['r']; c,x,z,d=cutv(f); on=f<CUT0+4 or 85<f<CUT1+2; st['pp']=st['p'].copy(); st['p']=st['p']+st['v']/30; st['v'][:,2]-=13/30; st['v']*=.985; st['l']=st['l']+1/30
    b=st['p'][:,2]<-1.15; hit=b&(np.abs(st['p'][:,1])<.5)&(st['p'][:,0]>-1)&(st['p'][:,0]<10); st['v'][hit,2]=np.abs(st['v'][hit,2])*.4
    k=(st['l']<st['T'])&(st['p'][:,2]>-9)
    for q in ('p','pp','v','l','T'): st[q]=st[q][k]
    if on and f<168:
        n=int(430*(.7+.5*r.random())); a=r.normal(-.30,.20,n); sp=r.gamma(5,2.1,n)+3; v=np.stack([r.normal(size=n)*.10*sp,-np.cos(a)*sp,np.sin(a)*sp+.8],1); p=np.stack([x+r.normal(size=n)*.10,-.18+0*sp,z+.05+r.normal(size=n)*.03],1); u=r.random(n)[:,None]; p=p+v*u/30
        st['p']=np.vstack([st['p'],p]); st['pp']=np.vstack([st['pp'],p-v/30]); st['v']=np.vstack([st['v'],v]); st['l']=np.r_[st['l'],np.zeros(n)]; st['T']=np.r_[st['T'],r.gamma(2.2,.22,n)+.08]
_r=np.random.default_rng(4); MP=_r.uniform(0,1,(1500,3)); MQ=_r.uniform(0,6.28,(1500,3))
def look(f,x):
    s=x.s; w=ss(842,899,f); d=dict(ex=1.15,bloom=.6,thr=.95,tint=(1,.78,.55),streak=.25)
    if s=='D': d['ex']=1.55
    if s=='I': d['ex']=1.05+2.6*w; d['bloom']=.6+.8*w
    if s=='A': d['ex']=1.15+1.6*(1-ss(-14,4,f))*(f<4)
    return d
def air(f,x):
    s=x.s; st=x.st
    if s in 'AB':
        x.fog(.010,hfall=0.,far=40,noise=0.,base=(.03,.016,.010)); c,X,z,d=cutv(f); on=f<CUT0+4 or 85<f<CUT1+2
        if on: x.glow((X,-.2,z),.35,np.array([.26,.090,.018])*(1+.3*sin(f*2.7)),cut=9)
        l=st['l']/st['T']; e=(1-l)**.7*(.35+1.3*(np.sin(np.arange(len(l))*7.7)**2)); col=np.stack([e*1.15,e*(.52-.30*l),e*(.17-.15*l)],1); x.dust(st['p'],st['pp'],col,.007+.006*(1-l),foc=x.c['foc'],ap=.055,bias=.06,mind=.2)
    elif s in 'CDEF':
        x.fog(.006,hfall=0.,far=40,noise=.0,base=(.035,.026,.024)); g=ss(HOME-2,HOME+10,f)*exp(-max(0,f-HOME-10)/26.)
        for X in (1,3.7,6.6): 
            if g>.02 and s in 'EF': x.glow((X,-.1,SH),.5,np.array([.34,.14,.03])*g,cut=8)
    else:
        o=ss(OPEN[0]-4,OPEN[1],f); x.fog(.0014,hfall=.02,h0=-12,far=170,noise=.8,ns=.6,base=np.array([.030,.018,.014])*(1+2.2*o),glow=np.array([.36,.15,.045])*o,dir=(0,1,.02),pw=5)
        if o>.01:
            x.glow(DV+(0,66,1.5),16,np.array([.075,.030,.009])*o,cut=5)
            x.glow(DV+(0,8,-2),7,np.array([.045,.020,.007])*o*(1-ss(800,850,f)),cut=4)
    c=x.c['p']; R=9. if s in 'ABCDEF' else 46.; b=np.array([R,R,R]); q=MP*b+np.array([.12,.05,.10])*f/30*R*.12+.02*R*np.sin(MQ+f/30); q=np.mod(q-c+b/2,b)+c-b/2; q0=q-np.array([.12,.05,.10])*R*.12/30
    x.dust(q,q0,np.outer(.15+.5*MP[:,0]**2,[1.,.66,.36])*(.34 if R<20 else .32),.0011*R*(.6+.7*MP[:,1]),foc=x.c['foc'] or R*.8,ap=.02 if R<20 else .05,bias=.03)
CAPEND=[90, 166, 274, 372, 508, 604, 736, 847]  # a caption never clears before the voice does, and does not hang long after it
CAPS=[(c[0],c[1],e,*c[3:]) for c,e in zip(CAPS,CAPEND)]
