"""WHERE IT LANDED: an hourglass, and what the sand was building at the bottom."""
from clock import *
from scipy.interpolate import PchipInterpolator
TITLE='WHERE IT LANDED'; BLEND=14; ZSHARP='BCDHI'; ZC=10.
_p=PchipInterpolator([0,.03,.08,.16,.26,.38,.52,.66,.80,.90,.96,.99,1.],[.25,.255,.33,.72,1.75,3.2,4.45,5.0,4.85,4.05,2.9,1.6,.02])
def RAD(z): return float(_p(cl(abs(z-ZC)/9.4)))
SHOTS=[('A',-14,78),('B',78,166),('C',166,262),('D',262,352),('E',352,440),('F',440,556),('G',556,642),('H',642,716),('H',716,760),('I',760,900)]
CAPS=[(['You keep watching it','*run out.*'],0,86),(['Every hour','you call *gone.*'],100,186),(['Everybody','counts the *top.*'],204,288),(['Look *down.*'],304,364),(['It was','*landing.*'],384,446),(['Grain','on *grain.*'],470,552),(['Look what','it *built.*'],580,694,dict(y=1540)),(['Turn it','*over.*'],726,858,dict(y=1560))]
T0,T1=786,848
def rotg(f): return pi*ss(T0,T1,f)
def level(f):
    """height of the sand left on top"""
    if f<0: return level(f+N)
    if f>=(T0+T1)/2: return ZC+.30+(14.9-ZC)*(.06*sm((T0+T1)/2,(T0+T1)/2+4,f)+.94*cl((f-(T0+T1)/2)/45.)**.62)   # it pours in: fills from the neck up
    return 15.2-4.2*cl(f/660)
def heap(f): return 1.05+1.25*sm(0,420,f)-.40*sm(505,560,f)          # top of the heap below
def front(f): return .9+6.9*sm(446,632,f)-9*sm(T0-52,T0-4,f)   # how high the building stands
HITS=[(T1,.5)]
def camera(f):
    if f>=886: return camera(f-900)   # the dive has already become the opening shot, at its speed
    s,a,b=shot(SHOTS,f); t=(f-a)/(b-a); w=wob(f,5); e=.5*t+.5*ss(0,1,t)
    if s=='A':
        g=(f+14)/92; g=1-(1-g)**1.9   # already falling toward the neck
        p=cr([(-3.0,-7.4,12.7),(-1.3,-4.6,10.7),(.25,-3.1,9.35)],g); q=cr([(0,0,10.35),(0,0,9.9),(0,0,9.25)],g); return C(p+w*.012,q+w*.008,38,.05-.09*g,float(np.linalg.norm(p-q)),2.0)
    if s=='B': an=-.5+1.1*e; r=1.5-.25*e; return C(np.array([r*sin(an),-r*cos(an),3.1+1.5*e])+w*.02,cr([(0,0,9.2),(0,0,9.8),(0,0,10.4)],e),48,.25-.5*e)   # under it, looking up
    if s=='C': return C(cr([(-13,-24,1.6),(-7.5,-26,2.8),(-1.5,-27,4.6)],e)+w*.05,cr([(0,0,11.2),(0,0,10.6),(0,0,10.2)],e),34,.02)
    if s=='D':   # follow it down, outside the glass, all the way to where it lands
        z=cr([(13.4,0,0),(12.4,0,0),(9.2,0,0),(5.0,0,0),(2.9,0,0),(2.6,0,0)],.35*t+.65*ss(0,1,t))[0]; an=-.45+.75*e; return C(np.array([8.4*sin(an),-8.4*cos(an),z+.9])+w*.03,np.array([0,0,z-.5]),30,.12-.16*e)
    if s=='E': p=cr([(2.9,-3.0,1.75),(2.2,-2.7,1.95),(1.2,-2.7,2.45)],e); q=np.array([0,0,heap(f)+.25+.35*e]); return C(p+w*.02,q,34,-.05+.07*e,float(np.linalg.norm(p-q)),3.)
    if s=='F': an=.62-.8*e; r=5.2+.3*e; return C(np.array([r*sin(an),-r*cos(an),1.9+.6*e])+w*.03,cr([(0,0,3.35),(0,0,3.5),(0,0,3.8)],e),21,-.03)
    if s=='G': return C(cr([(-.55,-1.75,2.5),(-.15,-1.95,2.45),(.35,-2.05,2.5)],e)+w*.02,cr([(.25,0,4.5),(.05,0,4.6),(-.1,0,4.4)],e),17,.12-.2*e)   # standing inside it, looking up
    if s=='H' and a==716: an=.62-.5*e; r=5.0-.7*e; return C(np.array([r*sin(an),-r*cos(an),5.6-.9*e])+w*.03,(0,0,4.9-1.5*e),25,-.05+.08*e)   # it goes back to grains
    if s=='H': return C(cr([(4.8,-10.5,3.0),(2.6,-14.5,3.7),(0,-22,5.6)],e)+w*.04,cr([(0,0,4.4),(0,0,5.0),(0,0,7.6)],e),32,.0)
    k=kicks(f,HITS,8)*.06; u=ss(.50,126/140,t); c0,c1=camera(-14),camera(-13); c0={**c0,'p':c0['p']+(c1['p']-c0['p'])*(f-886),'t':c0['t']+(c1['t']-c0['t'])*(f-886)}; p=np.array([0,-27.5+1.5*t,8.4])+w*.04*(1-u); q=np.array([0,0,9.4]); return C(p*(1-u)+c0['p']*u+k,q*(1-u)+c0['t']*u+k,lerp(33,38,u)[()],c0['roll']*u)
def _noise(X,Y,s,sc):
    r=np.random.default_rng(s); o=0
    for k in range(9): a=r.uniform(0,6.28); fr=sc*r.uniform(.6,2.2); o=o+np.sin((X*cos(a)+Y*sin(a))*fr+r.uniform(0,6.28))*r.uniform(.4,1)/fr*sc
    return o/4.5
NR,NA=150,240
def crater(r,L):
    """the hollow the sand leaves as it goes, with the throat at its centre"""
    r1=RAD(L)-.035; D=min(1.9,(L-ZC)*.42); z=L-D*(1-np.clip(r/r1,0,1))**1.25; return z-(z-ZC+.02)*np.exp(-(np.maximum(r-.10,0)/.20)**2)
def surf(kind,f):
    """closed skin of sand: [radius,z] rings. top = what is left, low = the heap"""
    th=np.linspace(0,2*pi,NA,endpoint=False); m=NR//2
    if kind=='top':
        L=level(f); z=np.linspace(ZC-.02,L,NR-m); wall=np.array([RAD(v)-.035 for v in z]); r1=wall[-1]; r=np.linspace(1,0,m)**1.0*r1; R=np.r_[wall,r]; zz=crater(r,L); Z=np.r_[z,zz]
        RR,TT=np.meshgrid(R,th,indexing='ij'); X,Y=RR*np.cos(TT),RR*np.sin(TT); ZZ=np.repeat(Z[:,None],NA,1); amt=np.r_[np.zeros(NR-m),np.sin(np.linspace(0,pi,m))**.5*.10*np.clip((r-.35)/1.2,0,1)][:,None]; ZZ=ZZ+amt*(1.1*_noise(X,Y,3,2.2)+.42*np.abs(np.sin(RR*8.5+1.6*_noise(X,Y,9,1.4)+(L*6 if L<15.1 else 0)))+.30*_noise(X,Y,11,6.5)); return X,Y,ZZ
    H=heap(f); z0=.85; r=np.linspace(0,1,NR-m)**.8; rw=RAD(H-.0); R=r*4.35; ZF=lambda r:np.maximum(H-np.sqrt(r*r+.10)*.16-.02*r*r,.7); zz=ZF(R); 
    for _ in range(3): R=np.minimum(R,r*np.array([RAD(v) for v in zz])*.985)
    zz=ZF(R); zb=np.linspace(zz[-1],.62,m); Rb=np.array([RAD(v)*.985 for v in zb]); Rr=np.r_[R,Rb]; Z=np.r_[zz,zb]; RR,TT=np.meshgrid(Rr,th,indexing='ij'); X,Y=RR*np.cos(TT),RR*np.sin(TT); a=np.r_[np.clip(R*1.2,0,1)*np.clip((R[-1]-R)*2,0,1),np.zeros(m)][:,None]; return X,Y,np.repeat(Z[:,None],NA,1)+a*(.055*_noise(X,Y,5,2.6)+.030*np.sin(np.hypot(X,Y)*9+1.6*_noise(X,Y,8,1.5)))
def build(K):
    def sand(t):
        p=t.pos(); a=t.tex(p,.35); b=t.tex(p,2.1,(.3,.6,.1)); g=t.tex(p,9.,(.7,.2,.4)); c=t.mix(t.add(t.mul(a[1],.5),t.mul(b[1],.5)),(.36,.19,.065),(.80,.53,.24)); c=t.mix(t.ramp(g[1],.38,.62),t.mix(.55,c,(.16,.07,.02)),c); sp=t.ramp(g[2],.70,.80)
        return dict(col=c,ro=t.m('SUBTRACT',.72,t.mul(sp,.45)),met=t.mul(sp,.6),nor=t.bump(t.add(t.mul(g[1],.7),t.mul(b[2],.5)),.9,.014),ss=0.)
    sm_=K.mat('sand',sand)
    def built(t,full=False):   # sandstone that only exists below the building line, gold once it is finished
        p=t.pos(True); x=t.xyz(p); a=t.tex(p,.5); b=t.tex(p,2.4,(.3,.6,.1)); g=t.tex(p,8.,(.7,.2,.4)); F=99. if full else K.val(t,'front'); Gd=K.val(t,'gild'); st=t.m('SINE',t.add(t.mul(x[2],38.),t.mul(a[1],7.)))
        h=t.add(t.m('SUBTRACT',F,x[2]),t.mul(t.m('SUBTRACT',a[2],.5),.55)); al=t.m('GREATER_THAN',h,0.); edge=t.mul(t.m('EXPONENT',t.mul(h,-9.)),K.val(t,'hot'))
        c=t.mix(t.add(t.mul(b[1],.6),t.mul(st,.12)),(.44,.24,.085),(.84,.55,.24)); gd=t.mul(Gd,K.val(t,'one',1.)); c=t.mix(gd,c,(1.,.62,.23)); return dict(col=c,met=t.mul(gd,1.),ro=t.m('SUBTRACT',.70,t.mul(gd,t.m('SUBTRACT',.52,t.mul(b[1],.14)))),al=al,em=(1.,.50,.14),es=t.mul(edge,5.),nor=t.bump(t.add(t.mul(g[1],.5),t.add(t.mul(b[2],.5),t.mul(st,.10))),t.m('SUBTRACT',.5,t.mul(gd,.38)),.014))
    bm=K.mat('built',built)
    bf=K.mat('builtstep',lambda t:built(t,True))
    def ston(t): d=built(t); return d
    bs=K.mat('builtstone',ston)
    for nd in K.VAL['one'][1:]: nd.outputs[0].default_value=.12   # the temple keeps its stone, only the mark is gilded
    R=K.bpy.data.objects.new('rig',None); K.COL.objects.link(R); K.mover(R,lambda f:K.M((0,0,ZC),K.ax((0,1,0),rotg(f))))
    def par(o): o.parent=R; o.location=(o.location[0],o.location[1],o.location[2]-ZC); return o
    # glass, two skins
    zs=np.r_[np.linspace(.60,2,26),np.linspace(2.1,8.6,44),np.linspace(8.7,11.3,46),np.linspace(11.4,17.9,44),np.linspace(18,19.4,26)]
    gl=K.thinglass(); pr=[(RAD(z)+.10,z) for z in zs]; pi_=[(RAD(z),z) for z in zs][::-1]
    K.GLASS=par(K.lathe('glass',pr,gl,200,0,80)); K.GLASS.visible_shadow=False
    # frame
    st=K.marble('fst',base=(.008,.007,.008),vein=(.6,.35,.13),ro=.16,scale=.10); g=K.gold('fg',ro=.2,scale=.5,axis=(1,1,10)); ga=K.gold('fga',ro=.24,scale=.5,age=.5,axis=(1,1,10))
    for s in (0,1):
        P=[(.001,0),(6.6,0),(6.75,.10),(6.75,.42),(6.45,.58),(6.0,.62),(5.8,.80),(3.0,.80),(2.9,.70),(.001,.70)]; o=K.lathe('pl',P,st,200,.05); q=K.lathe('plr',[(6.72,.14),(6.82,.18),(6.82,.34),(6.72,.38)],g,200,.02); c=K.lathe('cup',[(5.72,.78),(5.72,.86),(4.1,1.0),(3.6,.95),(3.6,.78)],g,200,.03); e=[o,q,c]
        for i in range(24): v=K.lathe('stud',[(.001,.10),(.07,.09),(.12,.03),(.12,0)],g,24,0); a=2*pi*i/24; v.location=(6.22*cos(a),6.22*sin(a),.60); e.append(v)
        if s: K.TOPP=e
        else: K.CUPS=[c]
        for q in e:
            if s: q.location=(q.location[0],q.location[1],20-q.location[2]); q.scale=(1,1,-1)
            par(q)
    K.PIL=[]
    for i in range(4):
        a=pi/4+i*pi/2+.18; h=np.linspace(0,1,120); prf=[(.30+.09*(1-abs(2*x-1))**.7+.05*(cos(x*2*pi*9)>.93),.8+18.4*x) for x in h]; o=K.lathe('col',prf,st,64,0); o.location=(5.95*cos(a),5.95*sin(a),0); par(o); K.PIL.append(o)
        for z in (1.1,5.4,ZC,14.6,18.9): r=K.ring('cr',.40,K.rprof(.055,.13,.03),g,80); r.location=(5.95*cos(a),5.95*sin(a),z); par(r); K.PIL.append(r)
    r=K.ring('neck',.62,K.rprof(.06,.05,.02),g,120); r.location=(0,0,ZC); K.NK=par(r)
    # sand
    i=np.arange(NR*NA).reshape(NR,NA); q=np.stack([i[:-1],np.roll(i,-1,1)[:-1],np.roll(i,-1,1)[1:],i[1:]],-1).reshape(-1,4); K.SD={}
    for n in('top','low'):
        me=K.bpy.data.meshes.new(n); me.vertices.add(NR*NA); me.loops.add(q.size); me.polygons.add(len(q)); me.vertices.foreach_set('co',np.stack(surf(n,0),-1).astype('f4').ravel()); me.loops.foreach_set('vertex_index',q.ravel().astype('i4')); me.polygons.foreach_set('loop_start',np.arange(0,q.size,4,dtype='i4')); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(q),bool)); K.SD[n]=K.obj('s'+n,me,sm_)
    K.STR=K.lathe('stream',[(.055+.02*sin(z*3.1)+.012*sin(z*7.7),z) for z in np.linspace(1.4,10.4,240)],sm_,24,0)
    # what it built
    B=[]; e=K.emblem('mk',4.0,bm,depth=.17); e.location=(0,0,4.0); e.scale=(1,1,1); B+=list(e.children)
    for r_,z in ((3.35,1.55),(3.0,1.78),(2.65,2.01)): B.append(K.lathe('step',[(r_-.6,z-1),(r_,z-1),(r_,z),(.001,z)],bf,180,.03))
    for i in range(14):
        a=2*pi*(i+.5)/14
        if abs(((a+pi/2+pi)%(2*pi))-pi)<.35: continue
        o=K.lathe('pil',[(.17,2.0),(.17,2.10),(.125,2.16),(.110,3.55),(.105,3.62),(.16,3.70),(.18,3.82)],bs,28,.012); o.location=(2.32*cos(a),2.32*sin(a),0); B.append(o)
    a0=-pi/2+.42; o=K.ring('ent',2.32,K.rprof(.21,.11,.03),bs,200,a0=a0,a1=a0+2*pi-.84); o.location=(0,0,3.93); B.append(o); o=K.ring('ent2',2.32,K.rprof(.26,.035,.01),bs,200,a0=a0,a1=a0+2*pi-.84); o.location=(0,0,4.07); B.append(o); K.B=B; K.STEP=[o for o in B if o.name.startswith('step')]; mc=K.bpy.data.collections.new('mg'); K.COL.children.link(mc); [mc.objects.link(o) for o in B]; K.MC=mc
    # the hall: velvet folds and dark marble
    n=1800; hh=60; xs=np.linspace(-150,150,n); ys=22+1.15*np.sin(xs*1.15+.9*np.sin(xs*.31))+.5*np.sin(xs*2.6+1)+.0012*xs**2; lv=12; v=[(x+.25*sin(k*1.1+x),y+.35*sin(x*.8+k*.35),-1+hh*k/(lv-1)) for k in range(lv) for x,y in zip(xs,ys)]; K.mesh('velvet',v,[(k*n+i,k*n+i+1,(k+1)*n+i+1,(k+1)*n+i) for k in range(lv-1) for i in range(n-1)],K.mat('velvet',lambda t:(lambda q:dict(col=t.mix(q[1],(.022,.0006,.002),(.115,.004,.010)),ro=.8,sh=1.,sr=.3,st=(.8,.05,.07),nor=t.bump(q[1],.3,.08)))(t.tex(t.pos(),.12))),180)
    K.mesh('fl',[(-90,-90,0),(90,-90,0),(90,90,0),(-90,90,0)],[(0,1,2,3)],K.marble('flm',ro=.07,scale=.055,base=(.007,.006,.007)))
    def sky(az,el):
        z=np.sin(el)[...,None]; s=(np.exp(-((np.abs(az)-1.5)/.10)**2)+.8*np.exp(-((np.abs(az)-2.5)/.07)**2))[...,None]*np.clip(1-np.abs(z-.35)/.6,0,1); return np.array([.004,.003,.004])+s*np.array([1.25,.80,.46])
    K.bakeworld(sky)
    K.LB=[K.area('kf',(-9,-17,13),(0,0,10),5,3000,(1,.76,.50),9,glossy=False), K.area('top',(3,-5,34),(0,0,8),7,5200,(1,.74,.46),glossy=False)]; K.area('rim',(-17,13,15),(0,0,9),5,5200,(1,.42,.22),14,glossy=False); K.area('cool',(18,-6,9),(0,0,8),5,1500,(.52,.62,1.),14,glossy=False); K.area('vel',(0,-3,30),(0,22,12),16,4200,(1,.34,.24),glossy=False)
    K.IN=K.spot('in',(0,0,9.9),(0,0,0),0,(1,.70,.38),62,.12,.8); K.IP=K.point('ip',(-1.6,-3.0,5.5),0,(1,.66,.36),.5); K.IU=K.point('iu',(-1.9,-1.4,15),0,(.92,.92,.86),.35); K.MG=K.area('mg',(-3.5,-10,7.5),(0,0,3.8),4.5,0,(1,.80,.52),8); K.MG.light_linking.receiver_collection=K.MC; K.IC=K.point('ic',(3.,2.4,5.2),0,(.55,.6,1.),.7)
def pose(K,f):
    s=shot(SHOTS,f)[0]; mid=(T0+T1)/2
    for n,o in K.SD.items(): X,Y,Z=surf(n,f if f>=0 else f+N); o.data.vertices.foreach_set('co',np.stack([X,Y,Z],-1).astype('f4').ravel()); o.data.update()
    a=rotg(f)
    if T0<f<T1:   # the load turns with the glass
        up=f>=mid
        for n,o in K.SD.items(): o.rotation_euler=(0,(a if n=='low' else a-pi),0); th=o.rotation_euler[1]; o.location=(-ZC*sin(th),0,ZC-ZC*cos(th)); o.hide_render=(n=='low')==up
    else:
        for n,o in K.SD.items(): o.rotation_euler=(0,0,0); o.location=(0,0,0); o.hide_render=(n=='low' and f>=T1)
    run=not(T0-22<f<T1+4); K.STR.hide_render=True; K.SD['top'].hide_render=K.SD['top'].hide_render or 640<f<=T0; q=f*.42%(2*pi/3.1*1.0); K.STR.location=(0,0,0); K.STR.rotation_euler=(0,0,f*.9)
    for l,e in zip(K.LB,(3000,5200)): l.data.energy=e*1
    K.setv('front',front(f)); fin=ss(610,650,f); K.setv('gild',fin); K.setv('hot',(1-ss(628,650,f))*sm(2.0,2.5,front(f)) if f<700 else 0.)
    for o in K.B: o.hide_render=f<440 or f>=T0-3
    for k,o in enumerate(K.STEP): o.location=(0,0,-.30*(1-sm(452+k*9,500+k*9,f)))
    K.GLASS.hide_render=s in 'EFG'; [setattr(o,'hide_render',s in 'FG' or (s=='D' and o in K.PIL)) for o in K.PIL+K.CUPS]
    lo=1. if s in 'BDEFGH' else 0; K.IN.data.energy=1050*lo*(1 if f<T0 else 0); K.IP.data.energy=(105 if s in 'FG' else 90 if s=='E' else 120 if s=='H' else 0)*(1+.5*fin); K.IU.location=(3.0,2.6,level(max(f,0))+.35); K.IU.data.energy=0; K.MG.data.energy=420*fin if s in 'GH' else 0; K.IC.data.energy=130 if s in 'EFG' else 0
_r=np.random.default_rng(12); NS=52000; U=_r.uniform(0,1,(NS,5)); G=_r.normal(size=(NS,3))
def stream(f):
    """grains in free fall from the neck: position is a pure function of time"""
    ZT=10.6; low=heap(max(f,0)); T=sqrt(2*(ZT-low)/14.); t=(U[:,0]+f/30/T)%1*T; v=1.1; z=ZT-v*t-.5*14*t*t*.88; r=(.050+.055*np.abs(G[:,0])+.05*t*np.abs(G[:,1])); a=U[:,1]*6.283+t*(U[:,2]-.5)*5; return np.stack([r*np.cos(a),r*np.sin(a),z],1),t/T
def rain(f):
    """grains leaving the neck for the wall that is being built"""
    T=1.05; t=(U[:,0]+f/30/T)%1; tz=min(max(front(f),heap(f)),5.4); ring=U[:,3]<.45; R=np.where(ring,2.32+.16*G[:,0]*.6,np.abs(U[:,4])**.6*2.2); a=np.floor(U[:,1]*999)*2.399; tx=np.where(ring,R*np.cos(a),(U[:,1]*2-1)*2.6); ty=np.where(ring,R*np.sin(a),.22*G[:,1]); sp=t**1.15; z=10.1-(10.1-tz)*(t*.35+.65*t*t); k=.05*np.sin(t*9+U[:,2]*6.28)
    return np.stack([tx*sp+k,ty*sp+k*np.cos(U[:,2]*9),z],1),t
def splash(f):
    T=.42; t=(U[:,0]+f/30/T)%1*T; a=U[:,1]*6.283; v=.5+2.6*U[:,2]**2; H=heap(f); r=.06+v*t; z=H-.03+(1.1+1.7*U[:,3])*t-.5*11*t*t; g=H-r*.16; return np.stack([r*np.cos(a),r*np.sin(a),np.maximum(z,g)],1),t/T
_ri=U[:,4]**.5*(NR-NR//2-2); _ra=U[:,1]*NA; _rl=(.10+1.1*U[:,3]**5)*(1-np.clip((U[:,4]**.5-.72)/.26,0,1)**1.5)
def rest(f):
    X,Y,Z=surf('low',max(f,0)); i=_ri.astype(int); j=_ra.astype(int)%NA; k=(j+1)%NA; u=(_ri-i)[:,None]; v=(_ra-_ra.astype(int))[:,None]; P=np.stack([X,Y,Z],-1)
    return P[i,j]*(1-u)*(1-v)+P[i+1,j]*u*(1-v)+P[i,k]*(1-u)*v+P[i+1,k]*u*v+[0,0,.006],_rl
def slide(f):
    """grains sliding down the crater, faster as it narrows"""
    L=level(f); T=1.5+1.5*U[:,3]; t=(U[:,0]+f/30/T)%1; r=4.2*U[:,4]**.5*(1-t)**.75+.10; a=U[:,1]*6.283+1.1*np.log(1/(r+.05)); z=crater(r,L)+.02+.04*U[:,2]*np.sin(t*40+U[:,1]*9)**2; return np.stack([r*np.cos(a),r*np.sin(a),z],1),t
def look(f,x):
    s=x.s; return dict(ex={'B':1.1,'C':1.75,'E':1.0,'F':1.0,'G':1.0,'I':1.4}.get(s,1.2)+.5*exp(-abs(f-648)/7.),bloom=.55,thr=.95,tint=(1,.82,.60),streak=.2)
def air(f,x):
    s=x.s; c=x.c; foc=c['foc']; inn=s in 'EFG'; tw=(.25+1.6*(U[:,4]**5))
    x.fog(.010 if inn else .0045,hfall=.10,far=60,noise=0. if foc else .8,ns=2.4 if inn else .9,wind=(.5,-.2),base=(.055,.030,.016) if inn else (.030,.012,.010),glow=(.03,.015,.006),dir=(0,1,0),pw=3)
    if s in 'CHI': x.shaft((0,0,40),(0,0,-1),40,3.0,8.5,np.array([.105,.066,.036])*(1-ss(830,886,f)),.45)
    if inn: x.shaft((0,0,10.2),(0,0,-1),10,.22,3.6,(.20,.115,.048),.3)
    if s in 'H': x.glow((0,0,4.6),1.8,np.array([.10,.045,.012]),cut=4)
    run=f<T0-20 or f>T1+2; hid=T0-20<=f<T1+2
    if not hid:
        p,t=stream(f); p0,t0=stream(f-1); k=(np.abs(p[:,2]-p0[:,2])<2)&((t<ss(T1,T1+34,f) if f>T1 else True)); n={'A':1.,'E':1.}.get(s,.7); k&=U[:,3]<n
        if f<T1: age=t*sqrt(2*(10.6-heap(max(f,0)))/14.)*30; k&=(f-age)<598   # the last of it lands before the reveal
        if s in 'FG': k&=p[:,2]>max(front(f),0)+.1
        x.dust(p[k],p0[k],np.outer(tw[k],[1.,.60,.26])*({'A':.20,'B':.26,'E':.13,'D':.16}.get(s,.16)),(.0065 if s in 'ABE' else .011)*(.6+.8*U[k,2]),foc=foc or 10,ap=.05 if foc else 0,bias=.03,mind=.05)
    if s in 'DEF' and f<560:   # single grains catching the light on the heap: without them it is a smooth brown hill
        p,l=rest(f); p0,_=rest(f-1); x.dust(p,p0,np.outer(l*(1-sm(500,552,f)),[1.,.66,.34])*{'D':.19,'E':.34,'F':.17}[s],(.0045+.0065*U[:,2]**2)*(1.1 if s!='E' else 1.),foc=foc or 10,ap=.05 if foc else 0,bias=.05,mind=.3)
    if s in 'DE' : p,t=splash(f); p0,_=splash(f-1); k=(np.hypot(*(p-p0)[:,:2].T)<.4)&(U[:,3]<.5); x.dust(p[k],p0[k],np.outer(tw[k]*(1-t[k])*.35,[1.,.58,.24]),(.008 if s=='E' else .014)*(.6+.8*U[k,2]),foc=foc or 10,ap=.05 if foc else 0,bias=.03)
    if s in 'FGH' and 446<f<700:
        p,t=rain(f); p0,t0=rain(f-1); k=(t>t0)&(U[:,2]<1.05*(1-ss(622,655,f))); x.dust(p[k],p0[k],np.outer(tw[k]*(.35+.9*t[k]),[1.,.56,.21])*.22,.0085*(.6+.8*U[k,2]),bias=.04)
    if s=='I' and f>T0-20:   # it comes down as dust when the glass turns
        w=sm(T0-14,T0+16,f)*(1-sm(T1-4,T1+16,f)); a=rotg(f); q=np.stack([(U[:,0]*2-1)*3.6,(U[:,1]*2-1)*3.6,U[:,2]*7.5+1.2],1); rr=np.hypot(q[:,0],q[:,1]); ok=np.array(rr<np.interp(q[:,2],np.linspace(.6,10,60),[RAD(v)*.95 for v in np.linspace(.6,10,60)])); 
        def at_(g):
            aa=rotg(g); q2=q+.35*np.sin(q[:,[1,2,0]]*2.1+g*.07+U[:,:3]*6); dn=max(g-(T0+T1)/2,0)/30.; q2[:,2]+=(2.2+2.6*U[:,3])*dn+1.6*dn*dn; q2[:,2]=np.maximum(q2[:,2],.7); wl=np.interp(np.minimum(q2[:,2],ZC-.02),np.linspace(.6,ZC,80),[RAD(v)*.93-.05 for v in np.linspace(.6,ZC,80)]); h_=np.hypot(q2[:,0],q2[:,1])+1e-6; k_=np.minimum(1,wl/h_)[:,None]; q2[:,:2]*=k_; q2[:,2]-=ZC; return np.stack([q2[:,0]*cos(aa)+q2[:,2]*sin(aa),q2[:,1],-q2[:,0]*sin(aa)+q2[:,2]*cos(aa)+ZC],1)
        P_=at_(f); lim=2*ZC-level(f) if f>=(T0+T1)/2 else ZC
        dn=max(f-(T0+T1)/2,0)/30.; zb=q[:,2]+(2.2+2.6*U[:,3])*dn+1.6*dn*dn; ok&=zb<lim-.05   # a grain that reaches the pile becomes part of it
        x.dust(P_[ok],at_(f-1)[ok],np.outer(tw[ok],[1.,.56,.22])*.22*w,.016*(.6+.8*U[ok,3]),bias=.05)
    b=np.array([14,14,12.]) if not inn else np.array([7,7,8.]); m=U[:1100,:3]*b+np.array([.10,.05,-.09])*f/30*(1+U[:1100,3:4]); m=np.mod(m-c['p']+b/2,b)+c['p']-b/2; x.dust(m,m-np.array([.10,.05,-.09])/30,np.outer(.2+.6*U[:1100,4]**2,[1.,.68,.40])*.5,.007*(.6+.8*U[:1100,2]),foc=foc or 9,ap=.03,bias=.05)
CAPEND=[86, 186, 288, 364, 446, 537, 682, 799]  # a caption never clears before the voice does, and does not hang long after it
CAPS=[(c[0],c[1],e,*c[3:]) for c,e in zip(CAPS,CAPEND)]
