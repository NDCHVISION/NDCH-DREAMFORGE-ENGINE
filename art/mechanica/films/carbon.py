"""CARBON. A name is rubbed off a sheet until the paper gives. The carbon underneath had already taken it.
Metres, at desk scale. Stack, from the desk up: backing card, the copy, the carbon, the top sheet, all held in register by one spring clip: the mark is its upright, and it is what kept the copy exactly under the name."""
import numpy as np,os
from math import *
from clock import *
SHOTS=[('rub',0,112),('fibre',112,214),('slip',214,352),('name',352,486),('take',486,640),('keep',640,900)]
CAPS=[(['They rubbed out','*her* name.'],0,92,{'y':1300}),(['Down to the','*threads.*'],122,206),(['It had already','gone *through.*'],366,484,{'y':1555}),(['Somebody','*kept* it.'],668,834,{'y':330})]
SHUT={'rub':.12,'fibre':.12,'keep':.25}; BLEND=0
SW,SH=.152,.200; NY=.012   # sheet, and where the name sits
P=8.4   # frames a stroke
def _ph():
    # a hand, not a machine: strokes hurry and drag, and twice it stops to look
    r=np.random.default_rng(4); g=np.arange(-330,216,.5); w=sum(r.uniform(.05,.12)*np.sin(g*k+r.uniform(0,6)) for k in(.055,.12,.21,.33)); v=(1+w)*(.58-.28*np.interp(g,[84,100,214,216],[0,1,1,0]))   # about two strokes a second: faster than that and the eraser crossing white paper reads as flicker
    for a,b in((46,59),(-96,-80),(-190,-178)): v=v*(1-np.interp(g,[a-3,a,b,b+3],[0,1,1,0]))
    p=np.cumsum(v)*.5; return g,p-np.interp(0,g,p)
_G,_PH=_ph()
def ph(f): return float(np.interp(f,_G,_PH))
def stroke(f):
    """eraser contact point on the sheet"""
    if f>=214 and f<640: f=213.9
    g=f if f<640 else f-900+0   # the hand is back at it, out of focus, by the last shot
    h=ph(g); e=(.032+.012*sin(g*.17+1)*sin(g*.047))*(1-.42*sm(98,112,g)); return np.array([-.004+.030*sin(g*.027+.6)+e*sin(2*pi*h/P),NY+.004+.010*sin(g*.061+1)+.0035*sin(2*pi*h/P*.5+1)])
def camera(f):
    s,a,b=shot(SHOTS,f); t=(f-a)/(b-a); w=wob(f)*.0011; h_=ph(f if f<640 else f-900); j=.0016*np.array([sin(2*pi*h_/P+.5),cos(2*pi*h_/P*2),sin(2*pi*h_/P*2+1)])
    if s=='rub': return C((-.035+.02*t+w[0]+j[0],-.205+.02*t,.205-.02*t+w[2]+j[2]*.4),(.006,.018,.004),44,.02,.262,5.6)
    if s=='fibre': return C((-.075+.018*t+w[0]+j[0]*.6,-.070,.030+.006*t+w[2]*.5+j[2]*.3),(.004,.016,.004),46,0,.118,7.)
    if s=='slip': return C((-.01+w[0],-.245-.03*t,.300+.02*t+w[2]),(.012,.004,0),36,0,.385,5.6)
    if s=='name':   # read it the way a finger would: letter by letter, then stand back
        u=ss(.02,.80,t); o=sm(.78,1.,t); x=-.050+.092*u; return C((lerp([x-.016],[-.012],o)[0]+w[0],-.062-.120*o,.052+.110*o+w[2]*.6),(lerp([x],[.002],o)[0],.013-.008*o,.003),42,.02*(1-o),.0925+.153*o,9.)
    if s=='take': return C((-.03+w[0],-.255,.235+w[2]),(-.012-.03*sm(.4,1,t),-.018,.012),38,0,.340,5.6)
    r=ss(834,899.6,f); e=camera(0) if f>830 else None; p0=np.array([-.020+w[0]*1.4,-.660+.075*t,.350+w[2]*1.4]); q0=np.array([-.006,-.15,.060])
    if r<=0: return C(p0,q0,41,0,.390-.075*t,2.2)
    m=np.array([0,0,.050*sin(pi*r)]); return C(p0*(1-r)+(e['p'])*r+m,q0*(1-r)+e['t']*r,41+3*r,.02*r,(.320*(1-sm(832,850,f))+.56*sm(832,850,f))*(1-r)+.262*r,2.2+3.4*r)   # and back down to the hand that is still rubbing
def look(f,x):
    r=sm(840,899,f) if x.s=='keep' else 0; g=lambda a,b:tuple(p*(1-r)+q*r for p,q in zip(a,b)); return dict(ex={'keep':.95*(1-r)+.62*r,'name':.40,'take':.42,'slip':.42+.20*(1-sm(214,262,f)),'fibre':.70}.get(x.s,.62),bloom=.28,thr=1.15,tint=(.92,.95,1.),ca=.0008,streak=.06,grade=g((.96,1.,1.10),(.99,1.,1.03)) if x.s=='keep' else (.99,1.,1.03),sharp=.2)
def start(): return None
def air(f,x):
    r=np.random.default_rng(9); n=260; p=r.uniform([-.22,-.22,.0],[.22,.16,.20],(n,3)); v=r.normal(0,.00007,(n,3)); q=p+v*f; q[:,2]+=.004*np.sin(f*.03+p[:,0]*40); x.dust(q,q-v,np.tile([.7,.82,1.],(n,1))*r.uniform(.02,.12,(n,1)),np.full(n,.00012),x.c['foc'],.0008,.0005,.006)
def ERC(gx,gy,f):
    """how much each point of the sheet has been rubbed by frame f"""
    F_=min(int(f),213); o=np.zeros_like(gx)
    for k in range(-70,F_+1):
        c=np.array([stroke(k),stroke(k+.5)]); 
        for q in c: o+=np.exp(-(((gx-q[0])/.0085)**2+((gy-q[1])/.0062)**2))
    return o
def textures():
    from PIL import Image,ImageDraw,ImageFont,ImageFilter
    H=os.path.dirname(os.path.abspath(__file__)); fn=lambda s:ImageFont.truetype(H+'/../fonts/hand.ttf',s); S=4000; W=int(S*SW/SH); px=S/SH
    for nm in ('ink','press'):
        im=Image.new('L',(W,S),0); d=ImageDraw.Draw(im); 
        if nm=='ink':
            for i in range(9): y=int(S*(.16+.088*i)); d.line([(W*.09,y),(W*.91,y)],fill=70,width=5)
            d.rectangle([W*.09,S*.055,W*.55,S*.058],fill=150)
            for i in range(5): d.rectangle([W*.09,S*(.075+.013*i),W*(.40-.05*(i%2)),S*(.079+.013*i)],fill=70)
        f1=fn(413); t='Ruth Okafor'; w=d.textlength(t,font=f1); 
        while w>W*.80: f1=fn(int(f1.size*.95)); w=d.textlength(t,font=f1)
        y=S*(.5-NY/SH); d.text(((W-w)/2,y),t,fill=255,font=f1,anchor='lm',stroke_width=5 if nm=='ink' else 6)
        f2=fn(123)
        for i,l in enumerate(('received in full','14 March')): d.text((W*.11,S*(.72+.085*i)),l,fill=210,font=f2,anchor='lm',stroke_width=2)
        if nm=='press': im=im.filter(ImageFilter.GaussianBlur(3.))
        im.save(f'carbon_{nm}.png')
def torn(x,nm,top=True):
    """where a sheet parts, just below the jaw: ragged, and different for each sheet"""
    k={'top':1.3,'car':4.1,'cop':7.7}[nm]; return SH/2-.0150-.0016*np.sin(x*61+k)-.0009*np.sin(x*173+2*k)-.0005*np.sin(x*517+3*k)-.0003*np.sin(x*1310+k)
def part(gx,gy,nm,on): return np.minimum(gy,torn(gx,nm)) if on else gy
def build(K):
    global TOP,CAR,COP,FIB,CRB,ERS,A1,A2,G,CLIP
    import bpy
    from cast import Actor,clothmat
    import dress as D
    from figure import eul,nrm,rot,BI
    textures(); L=lambda n:bpy.data.images.load(os.path.abspath(n))
    ink,press=L('carbon_ink.png'),L('carbon_press.png'); 
    for i in (ink,press): i.colorspace_settings.name='Non-Color'
    tx=lambda t,im:t.a('TexImage',{'Vector':t.a('UVMap').outputs[0]},image=im,extension='EXTEND').outputs[0]
    fib=lambda t:t.add(t.mul(t.noise(t.a('UVMap').outputs[0],240.,5,.7),.7),t.mul(t.noise(t.a('Mapping',{'Vector':t.a('UVMap').outputs[0],'Scale':(1.,.12,1.)}).outputs[0],620.,3),.5))
    def top(t):
        er=t.a('Attribute',attribute_name='er').outputs['Fac']; uv=t.a('UVMap').outputs[0]; n=t.noise(uv,95.,5,.7); f=fib(t); k=t.ramp(t.add(er,t.mul(t.m('SUBTRACT',n,.5),1.1)),.10,.62); i=t.mul(tx(t,ink),t.inv(k)); sm_=t.mul(t.ramp(er,.03,.3),t.inv(t.ramp(er,.3,1.2))); c=t.mix(f,(.66,.62,.53),(.80,.765,.67)); c=t.mix(t.mul(sm_,.30),c,(.20,.20,.22)); c=t.mix(t.ramp(er,.7,1.6),c,(.86,.84,.78)); c=t.mix(i,c,(.012,.011,.016))
        hole=t.ramp(t.add(er,t.mul(t.m('SUBTRACT',t.noise(uv,52.,6,.72),.5),3.4)),2.35,2.50); return dict(col=c,ro=.94,al=t.inv(hole),nor=t.bump(t.add(t.mul(f,.35),t.mul(t.mul(n,t.ramp(er,.1,1.2)),2.4)),.6,.0004))
    topm=K.mat('top',top); 
    cam=K.mat('carbon',lambda t:dict(col=t.mix(t.mul(tx(t,press),.8),t.mix(t.noise(t.a('UVMap').outputs[0],14.,4),(.006,.009,.040),(.014,.022,.085)),(.045,.055,.11)),ro=t.add(.22,t.mul(t.noise(t.a('UVMap').outputs[0],30.,4),.25)),coat=.35,cr=.18,nor=t.bump(t.add(fib(t),t.mul(tx(t,press),1.6)),.18,.0003)))
    copm=K.mat('copy',lambda t:(lambda i,f:dict(col=t.mix(t.mul(t.mul(t.ramp(t.add(i,t.mul(t.m('SUBTRACT',t.noise(t.a('UVMap').outputs[0],330.,4,.7),.5),1.1)),.42,.60),t.ramp(t.noise(t.a('UVMap').outputs[0],520.,3,.75),.30,.52)),.96),t.mix(t.mul(t.ramp(t.noise(t.a('UVMap').outputs[0],9.,5),.5,.8),.22),t.mix(f,(.72,.68,.59),(.84,.80,.71)),(.30,.36,.62)),(.006,.016,.22)),ro=.92,nor=t.bump(f,.3,.0003),ss=.0))(tx(t,press),fib(t)))
    def sheet(name,m,nx=230,ny=300):
        X=np.linspace(-SW/2,SW/2,nx); Y=np.linspace(-SH/2,SH/2,ny); gx,gy=np.meshgrid(X,Y); o=K.mesh(name,np.c_[gx.ravel(),gy.ravel(),0*gx.ravel()],[(i*nx+j,i*nx+j+1,(i+1)*nx+j+1,(i+1)*nx+j) for i in range(ny-1) for j in range(nx-1)],m,180); l=o.data.uv_layers.new(name='UVMap'); vi=np.empty(len(o.data.loops),int); o.data.loops.foreach_get('vertex_index',vi); U=np.c_[gx.ravel()/SW+.5,gy.ravel()/SH+.5]; l.data.foreach_set('uv',U[vi].astype('f4').ravel()); o['n']=1; return o,gx,gy
    TOP=sheet('topsheet',topm); TOP[0].data.attributes.new('er','FLOAT','POINT'); CAR=sheet('carbon',cam,90,120); COP=sheet('copy',copm,90,120)
    card=K.mat('card',lambda t:dict(col=t.mix(t.noise(t.pos(),60.,5),(.16,.115,.075),(.24,.175,.115)),ro=.9,nor=t.bump(t.noise(t.pos(),220.,4),.4,.0006))); K.box('cardb',(SW+.012,SH+.012,.0022),card,.0006,2,org=(0,-.001,.0011))
    desk=K.mat('desk',lambda t:(lambda n,s:dict(col=t.mix(n,(.018,.016,.015),(.060,.050,.043)),ro=t.add(.30,t.mul(s,.35)),coat=.2,cr=.2,nor=t.bump(t.add(n,t.mul(s,.6)),.3,.0008)))(t.noise(t.a('Mapping',{'Vector':t.pos(),'Scale':(2.,26.,1.)}).outputs[0],3.4,7,.62,.8),t.noise(t.pos(),34.,5))); K.box('deskt',(1.6,1.2,.03),desk,.002,2,org=(0,.18,-.015))
    # loose fibres raised by the rubbing
    r=np.random.default_rng(6); n=2600; FIB=dict(p=np.c_[r.normal(0,.030,n),NY+.004+r.normal(0,.0085,n)],a=r.uniform(0,2*pi,n),l=r.uniform(.0010,.0042,n),h=r.uniform(.2,1.,n),thr=r.uniform(.5,2.0,n),c=r.normal(0,1.,n)); V=np.zeros((n*8,3)); Fc=[]
    for i in range(n):
        for q in range(3): Fc+=[(i*8+q*2,i*8+q*2+1,i*8+q*2+3,i*8+q*2+2)]
    FIB['o']=K.mesh('fib',V,Fc,K.mat('fibm',col=(.84,.81,.73),ro=.9),180)
    # crumbs
    m=420; CRB=dict(t=np.sort(r.uniform(-60,212,m)),d=r.uniform(0,2*pi,m),s=r.uniform(.00028,.00085,m),L=r.uniform(2.2,6.5,m),v=r.uniform(.010,.050,m),a=r.uniform(0,2*pi,m)); V=[];Fc=[]
    for i in range(m):
        k=len(V)
        for a in range(4):
            for q in range(6): V.append((0,0,0))
        Fc+=[(k+a*6+q,k+a*6+(q+1)%6,k+(a+1)*6+(q+1)%6,k+(a+1)*6+q) for a in range(3) for q in range(6)]
    CRB['o']=K.mesh('crumb',V,Fc,K.mat('crumbm',col=(.20,.17,.17),ro=.95),180)
    # the clip
    steel=K.mat('spring',lambda t:dict(col=(.55,.55,.56),met=1.,ro=t.add(.18,t.mul(t.noise(t.pos(),60.,4),.2)))); gm=K.gold('clipg',tone=(.93,.64,.27),dark=(.50,.29,.10),ro=.24,scale=16,brush=.3,age=.2); ty=SH/2-.004
    JAW=[K.box('jaw',(.092,.011,.0035),steel,.001,3)]; JAW[0].location=(0,ty,.0072); K.box('jawb',(.092,.006,.020),steel,.001,3).location=(0,ty+.0095,.006); K.tube('hinge',[(-.044,ty+.010,.0135),(.044,ty+.010,.0135)],.0032,steel)
    for i in range(9): K.tube('coil',[(-.0165+.0041*i+.0008*sin(a),ty+.010+.0046*cos(a),.0135+.0046*sin(a)) for a in np.linspace(0,2*pi,18)],.0008,steel,True)
    CLIP=K.emblem('mark',.072,gm,.0042); CLIP.location=(0,ty+.0165,.0450); CLIP.rotation_euler=(radians(-24),0,0); JAW+=[CLIP,K.tube('foot',[(0,ty+.004,.0085),(0,ty+.009,.0125)],.0045,gm)]
    global STUB
    STUB=[]
    for nm,z,m_,t0 in(('top',.0053,topm,218),('car',.0041,cam,236),('cop',.0031,copm,562)):
        X=np.linspace(-SW/2,SW/2,420); e=torn(X,nm); V=np.r_[np.c_[X,0*X+SH/2,0*X+z],np.c_[X,e+.0012,0*X+z],np.c_[X,e,0*X+z+.0007+.0005*np.sin(X*700)]]; o=K.mesh('stub_'+nm,V,[(k*420+i,k*420+i+1,(k+1)*420+i+1,(k+1)*420+i) for k in range(2) for i in range(419)],m_,180); l=o.data.uv_layers.new(name='UVMap'); vi=np.empty(len(o.data.loops),int); o.data.loops.foreach_get('vertex_index',vi); l.data.foreach_set('uv',np.c_[V[:,0]/SW+.5,V[:,1]/SH+.5][vi].astype('f4').ravel())
        if nm=='top': o.data.attributes.new('er','FLOAT','POINT')
        STUB.append((o,t0))
    HG=bpy.data.objects.new('hinge_',None); K.COL.objects.link(HG); hp=(0,ty+.010,.0135)
    for o in JAW: o.parent=HG; o.location=tuple(np.array(o.location)-np.array(hp))
    gape=lambda f:0.   # it never lets go (both reviewers, Jan 1: a clip that opens by itself). The sheets tear off under it and leave their stubs
    K.mover(HG,lambda f:K.M(hp,K.ax((1,0,0),-radians(46)*gape(f))))
    # the eraser
    rb=K.mat('rubber',lambda t:dict(col=t.mix(t.ramp(t.xyz(t.pos())[2],.004,-.004) if 0 else t.noise(t.pos(),50.,4),(.30,.125,.115),(.42,.20,.18)),ro=.85,nor=t.bump(t.noise(t.pos(),260.,4),.5,.0006))); ERS=K.box('eraser',(.020,.0125,.046),rb,.0030,4,org=(0,0,.0225)); wn=K.box('worn',(.0205,.0128,.007),K.mat('worn',lambda t:dict(col=t.mix(t.noise(t.pos(),240.,4),(.05,.045,.05),(.24,.13,.125)),ro=.95,nor=t.bump(t.noise(t.pos(),300.,4),.7,.0008))),.0030,4,org=(0,0,.0033)); wn.parent=ERS
    # ---- the hand that rubs
    blk=clothmat(K,'serge',(.012,.013,.018),(.034,.036,.046),weave=5200.); lin=clothmat(K,'lin',(.34,.10,.055),(.46,.15,.085),.95,.2,weave=4200.)
    ER0=eul(-20,16,-14)   # tilt of the eraser: leaning back toward the hand
    def ehand(b,p,lift=0.):
        """wrist follows the eraser: same grip, every frame"""
        b.R[:]=E0[0]; b.loc=E0[1].copy(); b.Rw=E0[2]; c=np.array([p[0],p[1],.0066+lift]); b.arm('R',c+EW,pole=(.55,-.55,.9),hand=EH_,tw=.5); return c
    def setup(b):
        b.reset((.23,-.66,-.93)); b.set(spine03=(18,0,0),spine02=(12,0,0)); b.Rw=rot((0,0,1),pi+radians(16)); b.fk(); b.loc=b.loc+np.array([.27,-.33,.27])-b.j('upperarm01.R'); b.fk(); g=np.array([0,0,.0066]); up=ER0@np.array([0,0,1.]); hold=g+up*.034; b.pinch('R',hold,nrm((-.42,.28,-.72)),nrm((-.62,.62,-.46)),pole=(.55,-.55,.9),curl=((40,44,14),(44,46,16),(50,52,22),(56,56,28)),gap=.0240); ax_=ER0.T@(b.tip('R',1)-b.tip('R',2)); global ERZ; ERZ=rot((0,0,1),atan2(-ax_[0],ax_[1]))   # the thin way of the block lies between thumb and finger
    A1=Actor(K,'worker',1.80,'fair',lambda b:setup(b.slimhands(.90) or b),close=True); b=A1.b; print('eraser grip miss mm',round(b.miss*1000,2)); EW=b.j('wrist.R')-np.array([0,0,.0066]); EH_=b.G[BI['wrist.R']].copy(); E0=(b.R.copy(),b.loc.copy(),b.Rw.copy()); A1.garment('coat',blk,ease=.016,sleeve=.96,smooth=20,stiff=6.,frames=26,arms=True); A1.body(hide=('spine','pelvis','upperleg','lowerleg','foot','toe','clavicle','shoulder01','breast','head','neck','upperarm'),eyes=False,sub=2); A1.eh=ehand
    ERS.rotation_mode='QUATERNION'; from mathutils import Matrix
    er_q=Matrix((ER0@ERZ).tolist()).to_quaternion(); K.mover(ERS,lambda f:K.M(tuple(epos(f)),er_q))
    # ---- the hand that keeps
    def setup2(b): b.reset((-.36,-.62,-.86)); b.Rw=rot((0,0,1),pi-radians(30)); b.set(spine03=(16,0,0),spine02=(10,0,0)); b.fk(); b.loc=b.loc+np.array([-.30,-.40,.26])-b.j('upperarm01.L'); b.fk(); b.pinch('L',np.array([-.062,-.088,.006]),nrm((.30,.30,-.90)),nrm((.42,.84,-.28)),pole=(-.6,-.5,.6),curl=((34,36,14),(38,40,16),(46,46,22),(52,50,26)),gap=.007)
    A2=Actor(K,'woman',1.68,'deep',lambda b:setup2(b.slimhands(.84) or b),close=True); b=A2.b; print('taking grip miss mm',round(b.miss*1000,2)); A2.TW=b.j('wrist.L')-np.array([-.062,-.088,.006]); A2.TH=b.G[BI['wrist.L']].copy(); A2.T0=(b.R.copy(),b.loc.copy(),b.Rw.copy()); b.reset((0,0,0)); b.Rw=rot((0,0,1),pi-radians(20)); b.fk(); b.loc=np.array([-.36,-.60,-.10])-b.j('upperarm01.L'); g=np.array([-.070,-.325,.075]); b.pinch('L',g,nrm((.30,-.86,.25)),nrm((.80,.25,.52)),pole=(-.5,-.3,-1.),curl=((30,34,14),(34,38,16),(40,42,20),(46,46,24)),gap=.008); print('keeping grip miss mm',round(b.miss*1000,2)); A2.K0=b.snap(); A2.KW=b.j('wrist.L')-g; A2.KH=b.G[BI['wrist.L']].copy(); b.R[:]=A2.T0[0]; b.loc=A2.T0[1].copy(); b.Rw=A2.T0[2]; b.fk(); A2.garment('coat',lin,ease=.016,sleeve=.96,smooth=20,stiff=4.,frames=26,arms=True); A2.body(hide=('spine','pelvis','upperleg','lowerleg','foot','toe','clavicle','shoulder01','breast','head','neck','upperarm'),eyes=False,sub=2)
    G=dict(k=None)
    K.area('win',(-.62,.42,.62),(0,.0,0),.42,17,(.72,.84,1.),.5); K.area('rake',(-.40,.10,.055),(0,.012,0),.06,1.5,(.80,.90,1.),.05); K.area('fill',(.45,-.5,.5),(0,0,0),.5,3.2,(1.,.82,.62)); K.area('kp',(-.30,-.62,.55),(0,-.32,.10),.22,5.0,(1.,.93,.84)); K.area('backl',(.12,.62,.42),(0,-.1,.1),.35,7.5,(.86,.93,1.))
    K.world(lambda t,x,y,z:((.020,.026,.036,1),(.008,.010,.014,1)))
def epos(f):
    p=stroke(f); s,a,b=shot(SHOTS,f); z=.0066
    if 214<=f<640:
        q=sm(222,284,f); u=sm(214,222,f); d=.0095*u*(1-q); x=p[0]+.172*q; y=p[1]-.047*q; z+=.0*u+.055*sm(238,270,f)*0+.004*q
        return np.array([x+d*0,y,z])
    return np.array([p[0],p[1],z])
def sheets(f):
    """displacements of each sheet: (dx,dy,rot,lift) for top, carbon, copy; and the copy's bend toward the hand that takes it"""
    q=sm(224,284,f); jolt=.004*exp(-max(0,f-222)/6.)*sin((f-222)*1.3)*(f>222); q2=sm(238,334,f)
    return dict(top=(.172*q,-.047*q,-.33*q,0),car=(.0045+.124*q2,-.0035-.009*q2,.030+.39*q2,0),cop=(jolt*.25,0,0,0),card=jolt)
def curl(V,gx,gy,a,L,r):
    """the near left corner lifts and rolls over as the sheet is dragged away: L is how far in from the corner it has come loose"""
    if L<=1e-4: return
    c=((gx+SW/2)*.62+(gy+SH/2)*.785); th=np.clip((L-c)/r,0,None); k=th>0; n=np.array([.62*cos(a)-.785*sin(a),.62*sin(a)+.785*cos(a)]); big=np.maximum(th-pi*.95,0); t2=np.minimum(th,pi*.95); d=(L-r*np.sin(t2)-big*r*cos(pi*.95))-c; z=r*(1-np.cos(t2))+big*r*sin(pi*.95)
    V[...,0]+=np.where(k,d*n[0],0); V[...,1]+=np.where(k,d*n[1],0); V[...,2]+=np.where(k,z,0)
def take(f): return sm(556,632,f)
def setmesh(K,o,V): o.data.vertices.foreach_set('co',V.astype('f4').ravel()); o.data.update()
def pose(K,f):
    s,a,b=shot(SHOTS,f); g=f if f<640 else f-900; M=sheets(f if f<640 else 0); keep=s=='keep'
    def rt(gx,gy,m,z):
        c,sn=cos(m[2]),sin(m[2]); py=SH/2; return np.stack([gx*c-(gy-py)*sn+m[0],gx*sn+(gy-py)*c+py+m[1],np.zeros_like(gx)+z],-1)
    # top sheet: dented under the rubber, crease humped ahead of it when it catches
    for o,t0 in STUB: o.hide_render=not(t0<=f<(641 if 0 else 640))
    o,gx,gy=TOP; er=ERC(gx,gy,g)/14.; gy=part(gx,gy,'top',218<=f<640); o.data.attributes['er'].data.foreach_set('value',er.astype('f4').ravel()); p=stroke(f); V=rt(gx,gy,M['top'],.0052)
    live=(f<240 or keep); st=2*pi*ph(g)/P; dirn=cos(st)
    if live: d2=((gx-p[0])/.016)**2+((gy-p[1])/.013)**2; V[...,2]+=-.0007*np.exp(-d2)+.0011*np.exp(-(((gx-p[0]-.021*np.sign(dirn))/.0075)**2+((gy-p[1])/.022)**2))*abs(dirn)
    catch=exp(-((g-196)/9.)**2) if g<=214 else exp(-max(0,g-214)/12.); V[...,2]+=.0085*catch*np.exp(-(((gx-p[0]-.030)/.0085)**2+((gy-p[1])/.040)**2)); er2=np.clip(er/2.5,0,1); V[...,2]+=.0007*er2*np.sin(gx*900+gy*400)*np.sin(gy*1100-gx*300)
    q=sm(224,284,f) if not keep else 0; V[...,2]+=.020*q*np.exp(-((gx+.06)/.05)**2)*(1+.4*np.sin(gy*30))+.0015*q; curl(V,gx,gy,M['top'][2],.105*sin(pi*min(1,q*1.0))**.6*(q>0)*(1-.55*q),.017); setmesh(K,o,V.reshape(-1,3)); o.hide_render=False
    o,gx,gy=CAR; gy=part(gx,gy,'car',236<=f<640); m=M['car']; V=rt(gx,gy,m,.0040); q=sm(238,334,f) if not keep else 0; V[...,2]+=q*(.0022+.011*np.exp(-((gx-.076)/.03)**2)*(.5+.5*np.sin(gy*22+1))); curl(V,gx,gy,m[2],.120*sin(pi*min(1,q))**.6*(q>0)*(1-.5*q),.019); setmesh(K,o,V.reshape(-1,3))
    # the copy
    o,gx,gy=COP; gy=part(gx,gy,'cop',f>=562); m=M['cop']
    if keep:
        u=gx; v=gy+SH/2; t=(f-640)/260; sw=.05*sin(f*.045); bend=.35+.06*sin(f*.06); ang=radians(68)+.03*sin(f*.05); dr=ss(826,856,f)**1.4; C0=np.array([-.006-.40*dr,-.350-.05*dr,.004+.045*sm(0,.5,dr)]); ang+=.10*dr;   # the hand that holds it draws it out to the left, over the desk; it used to sink through the wood
        zz=v*sin(ang); yy=v*cos(ang)+.020*np.sin(v/SH*pi*.9); cur=(u/SW)**2*.030*bend*4+.004*np.sin(u*30+v*20+f*.05); far=np.clip((u+SW*.30)/SW,0,1)**1.7; cur=cur+far*(v/SH)**1.3*(.030+.005*sin(f*.052+.6)); zz=zz-far*(v/SH)**1.2*(.016+.003*sin(f*.052))-far*.006; V=np.stack([C0[0]+u,C0[1]+yy-cur+sw*.0,C0[2]+zz],-1)
    else:
        tk=take(f); V=rt(gx,gy,m,.0030); pull=sm(585,640,f); c=np.array([-.068,-.092]); d=np.hypot(gx-c[0],gy-c[1]); lift=tk*.055*np.exp(-(d/.085)**2)+tk*.010*np.exp(-(d/.16)**2); V[...,2]+=lift; V[...,0]+=-.200*pull*pull; V[...,1]+=-.110*pull*pull; V[...,2]+=.05*pull*pull
    setmesh(K,o,V.reshape(-1,3)); cop=V
    # fibres
    F=FIB; e=np.interp(np.arange(len(F['a'])),np.arange(len(F['a'])),ERpts(F['p'],g)); k=np.clip((e-F['thr'])/.8,0,1)*(1 if live or s=='slip' else 0); n=len(k); d=np.stack([np.cos(F['a']),np.sin(F['a'])],-1); base=F['p']; pts=[]
    near=np.exp(-(((base[:,0]-p[0])/.013)**2+((base[:,1]-p[1])/.010)**2)) if live else 0; ht=F['h']*(1-.92*near); mt=M['top']; c_,s_=cos(mt[2]),sin(mt[2])
    for j in range(4):
        t=j/3; an=F['c']*t*1.4+.5*dirn*t*(1 if live else 0); dx=np.stack([d[:,0]*np.cos(an)-d[:,1]*np.sin(an),d[:,0]*np.sin(an)+d[:,1]*np.cos(an)],-1); q_=base+dx*(F['l']*k*t)[:,None]; z=.0054+F['l']*k*ht*np.sin(t*2.2)*.9; sd=np.stack([-dx[:,1],dx[:,0]],-1)*.000060*(1-.5*t)
        for sg in(1,-1): w=q_+sd*sg; pts.append(np.stack([w[:,0]*c_-(w[:,1]-SH/2)*s_+mt[0],w[:,0]*s_+(w[:,1]-SH/2)*c_+SH/2+mt[1],z+k*0-.004*(k<=0)],-1))
    setmesh(K,F['o'],np.stack(pts,1).reshape(-1,3))
    # crumbs
    B=CRB; age=np.clip(g-B['t'],0,None); on=(g>=B['t']); sp=np.array([stroke(t) for t in B['t']]); tr=1-np.exp(-age/5.); pos=sp+np.stack([np.cos(B['d']),np.sin(B['d'])*.8],-1)*(B['v']*tr)[:,None]; hop=.010*np.maximum(0,np.sin(np.clip(age/7.,0,1)*pi)); 
    if s in('slip','name','take'):
        mt=M['top']; px,py=pos[:,0].copy(),pos[:,1]-SH/2; on_=(abs(pos[:,0])<SW/2)&(abs(pos[:,1])<SH/2); qz=sm(224,284,f); hop=hop+np.where(on_,.020*qz*np.exp(-((px+.06)/.05)**2)*(1+.4*np.sin(pos[:,1]*30))+.0015*qz,-.0053); pos[:,0]=np.where(on_,px*cos(mt[2])-py*sin(mt[2])+mt[0],px); pos[:,1]=np.where(on_,px*sin(mt[2])+py*cos(mt[2])+SH/2+mt[1],pos[:,1])
    jig=(.0009*np.sin(g*2.4+B['a']*7) if live else 0); ca,sa=np.cos(B['a']+age*.25*(age<12)),np.sin(B['a']+age*.25*(age<12)); X=np.zeros((len(ca),4,6,3))
    for a_ in range(4):
        l=(a_/3-.5)*B['s']*B['L']; rad=B['s']*(.55 if a_ in(0,3) else 1.)
        for q_ in range(6): w=2*pi*q_/6; oy=rad*cos(w); X[:,a_,q_]=np.stack([pos[:,0]+jig+l*ca-oy*sa+.3*l*l/B['s']*sa,pos[:,1]+l*sa+oy*ca,.0056+rad*(1+sin(w))+hop],-1)
    X[~on]=[0,0,-.05]; setmesh(K,B['o'],X.reshape(-1,3)); 
    # hands
    A1.show(f<300 or keep)
    if f<300 or keep: c=epos(f); A1.eh(A1.b,(c[0],c[1]),c[2]-.0066); A1.pose()
    on=486<=f<640 or(keep and f<860); A2.show(on); COP[0].hide_render=keep and f>=864; bpyh=ERS; ERS.hide_render=not(f<300 or keep); [setattr(ch,'hide_render',ERS.hide_render) for ch in ERS.children]
    if on:
        b=A2.b; b.R[:]=A2.T0[0]; b.loc=A2.T0[1].copy(); b.Rw=A2.T0[2]
        if keep:
            i0=int(cop.shape[0]*.38); h=(cop[i0,3]+cop[i0,4])/2; b.load(A2.K0); b.arm('L',h+A2.KW,pole=(-.5,-.3,-1.),hand=A2.KH)
        else:
            i=(3,3); corner=cop[4,4]; appr=1-sm(482,534,f); b.arm('L',corner+A2.TW+np.array([-.16,-.12,.10])*appr+np.array([0,0,.012*sin(pi*sm(482,534,f))]),pole=(-.6,-.5,.6),hand=A2.TH)
        A2.pose()
def rotx(a): return np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
def ERpts(p,f): return ERC(p[:,0],p[:,1],f)/14.
def score(M):
    """Low and close. Her name is four pipes of a small wooden organ: Ruth, O, ka, for. While she is being rubbed out nobody hears it, only rubber, paper, the desk, and the bottom string tolled like something being decided. The sheet underneath has all four. Nothing else is music here. Each pipe stays down once it is pressed, the way the carbon keeps what is written on it."""
    import real as R
    q=np.random.default_rng(12); P=lambda x,f,g,pan=0,w=.3:M.put(x,f,g,pan,w); PI='Upright Piano, Knight'; HP_='Harpsichord, Italian'; fr=M.F_
    NM=['A2','C3','E3','D3']; felt=lambda x,hi=1100:M.bp(x,None,hi)
    key=lambda n_,f,g:P(R.note(PI,n_,'_rel_',d=.35,rel=.12),f,g,.12,.15)
    def say(f0,gaps,have,g,oct_=0,vl='vl1',w=.4,d=3.2,keyg=.8):
        f=f0
        for i,n_ in enumerate(NM):
            if i in have: P(felt(R.note(PI,R.midi(n_)+12*oct_,vl+'_',d=d,rel=.9),1000 if f<300 else 1900),f,1.15*g*(1,.72,.86,.94)[i],-.10+.07*i,w)
            key(n_,f,keyg*(1 if i not in have else .25)); f+=gaps[i]
    for k,(f,n_,g) in enumerate(((1,'A-1',1.15),(58,'A#-1',1.0),(106,'A-1',1.1),(146,'A#-1',1.05),(176,'A-1',1.15),(198,'A#-1',1.25))): P(M.bp(R.note(PI,n_,'vl2',d=3.6 if f<170 else 1.2,rel=.9),26,240),f,g,0,.35)      # the bottom string of the piano, tolled. It comes round sooner each time
    for k,f in enumerate((0,31,67,90,121,139,163,178,190,201,209)): P(R.hit('Cajon','hit1_mp',-17+q.uniform(-2,2),k%2,.20,None,260),f+q.uniform(-1,1),.62+.04*k,0,.10)      # the desk, under his weight
    # rubber on paper, drawn by the hand itself
    src=M.nz(700,5200); lo=M.nz(140,640); g=np.where(fr<214,fr,np.where(fr>=640,fr-900,-1e6)); H_=np.interp(g,_G,_PH); dv=np.clip(np.interp(g,_G,np.gradient(_PH,_G)),0,1.6); v=(np.abs(np.cos(2*pi*H_/8.4))**.8)*dv*(g>-1e5); lvl=np.where(fr<112,1.,np.where(fr<214,1.3,np.where(fr>=640,np.interp(fr,[640,834,880,900],[.07,.07,.7,1.]),0))); M.extra=(src*(.15*v**1.6)[:,None]+lo*(.24*v)[:,None])*lvl[:,None]*3.2
    w_=np.cos(2*pi*np.interp(np.arange(0,214,.25),_G,_PH)/8.4); t0=np.arange(0,214,.25); cr_=[t0[k] for k in range(1,len(w_)-1) if abs(w_[k])<abs(w_[k-1]) and abs(w_[k])<=abs(w_[k+1])]
    for k,f in enumerate(cr_): P(R.hit('Guiro','Fast',-8+2*(k%2),k%2,.11,240,3000,.07),f,.50*(1.2 if k%4==0 else .8),(-.2,.2)[k%2],.10)
    # the sheet gives
    for f,a in ((186,.4),(196,.8),(205,.5)): P(M.crack(.018,900,6500),f,a*.4,0,.2)
    u=M.tt(.55); P(M.edge(M.bp(q.normal(size=len(u)),1100,8500)*(q.random(len(u))>.55)*np.interp(u,[0,.05,.4,.55],[0,1,.7,0]),200),218,.85,.2,.2); M.hush(215,217.5,.8)
    for f,g_ in((218,1.),(301,.7),(567,.8),(631,.7)): P(R.hit('Cajon','hit2_mp',-4,int(f)%2,.12,120,1700,.08),f,.8*g_,-.05,.16); P(R.hit('Claves','',-11,int(f)%3,.05,None,3000,.03),f+1.3,.45*g_,-.05,.16)
    for f,d,g_ in((232,1.0,1.5),(276,1.6,1.1),(588,1.1,1.3),(826,.7,.8)):
        u=M.tt(d); n_=len(u); tick=np.zeros(n_); t_=.02
        while t_<d-.03: tick[int(t_*M.SR)]=q.uniform(.3,1)*np.sin(pi*t_/d); t_+=q.exponential(.011)+.002
        kern=q.normal(size=120)*np.exp(-np.arange(120)/26.); x=M.bp(np.convolve(tick,kern)[:n_],500,5200)+.10*M.bp(q.normal(size=n_),300,2600)*np.sin(pi*u/d)**2; P(M.edge(x,600),f,g_,.3 if f<500 else -.4,.14)
    # underneath: the whole name, pressed one pipe at a time. Each one stays down, the way the carbon keeps it. Small wooden organ, close enough to hear the wind
    OR="Renaissance Organ"; PH=(1,.86,.84,.92)
    def pipes(f0,gaps,end,g,lo=()):
        f=f0; tot=(end-f0)/30
        for i,n_ in enumerate(NM):
            d=(end-f)/30; x=R.play(OR,n_,'8foot',0,d,.10,.9,22,6,.10,.05,seed=31+i); u=np.arange(len(x))/M.SR; x=x*np.interp(u,[0,.5,1.6,d],[1,1,.50,.42])
            P(M.bp(x,70,1500+150*i),f,g*PH[i],-.16+.11*i,.34); P(R.hit('Cajon','hit1_mp',-9+i,i%2,.10,120,900,.07),f,.22*g,-.1+.06*i,.12); f+=gaps[i]
        for f_,n_,d,g_ in lo: P(M.bp(R.play(OR,n_,'8foot',0,d,.22,.9,15,6,.15,.03,seed=int(f_)),45,420),f_,g_,-.05,.34)
    pipes(366,(33,26,28,0),556,.44)
    # somebody kept it: the same four, and now they have a floor under them
    pipes(660,(27,20,22,0),888,.48,((660,"D2",2.3,.44),(729,"A#1",2.0,.48),(790,"D2",3.1,.52)))
NT=lambda s:41.2*2**(s/12)
ROOM=(1.6,.38)
