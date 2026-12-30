"""OUT OF STEP: a pendulum wave. Ball n makes exactly 12+n swings in 30 s, so the film loops by physics."""
from clock import *
TITLE='OUT OF STEP'; BLEND=0; ZSHARP='ABCDE'
NB=15; SW=[12+n for n in range(NB)]; X0=1.6; L0=9.5; LN=[L0*(SW[0]/s)**2 for s in SW]; DY=1.45; YB=[n*DY for n in range(NB)]; RB=.56; Z0=RB-.05
def ph(n,f): return 2*pi*SW[n]*f/N
def bx(n,f): return X0*cos(ph(n,f))
def ball(n,f): x=bx(n,f); return np.array([x,YB[n],Z0+LN[n]-sqrt(LN[n]**2-x*x)])
def crossings(n):   # frames at which ball n skims the water, with direction
    T=N/SW[n]; return [((k+.5)*T/2,-1 if k%2==0 else 1) for k in range(2*SW[n])]
CR=[crossings(n) for n in range(NB)]
SHOTS=[('A',0,82),('B',82,232),('D',232,372),('E',372,900)]   # E is the film: one unbroken move, so the eye itself sees the disorder become two rows, then one
CAPS=[(["They'll say you fell",'out of *step.*'],0,80),(['Every one of these','keeps its *own* count.'],100,196),(['Up close, it looks','like *chaos.*'],228,350,dict(y=1500)),(['Keep','*watching.*'],376,456,dict(y=1470)),(['Nobody gave','a *signal.*'],486,572,dict(y=1470)),(['Nobody slowed down','to *match.*'],600,722,dict(y=1470)),(['Hold your','*count.*'],756,872,dict(y=1470))]
def camera(f):
    s,a,b=shot(SHOTS,f); t=(f-a)/(b-a); w=wob(f,2)*sm(0,30,f)*(1-sm(860,900,f)); e=.5*t+.5*ss(0,1,t)
    if s=='A': e=ss(-.4,1,t)-ss(-.4,1,0); return C(np.array([0,-9.0+4.2*e,2.7-1.2*e])+w*.03,(0,9,-.9+1.0*e),29,.0)
    if s=='B': return C(cr([(-4.7,-2.6,1.7),(-4.0,.4,1.45),(-3.2,3.4,1.75)],e)+w*.03,cr([(.4,2.2,.9),(.5,5.0,.8),(.4,8.6,.7)],e),23,.05-.10*e)   # from the side: one weight to a bay
    if s=='C': return C(cr([(-1.6,-9.2,6.4),(-.6,-7.6,7.4),(.8,-6.0,8.0)],e)+w*.05,cr([(.2,7.5,-.6),(0,8.5,-.7),(-.1,9.5,-.7)],e),30,.10-.2*e)   # high at the mouth of the hall: the snake
    if s=='D':   # inside the swing: between two of them, they whip past the glass
        y=YB[3]+.20; h=wob(f,5,3.2); p=cr([(-.75,y,1.50),(-.15,y+.02,1.44),(.65,y,1.50)],t)+h*np.array([.05,.02,.04]); return C(p,p+np.array([.55-1.1*t,3.,-.56])+h*np.array([.10,0,.06]),16.5,.13-.26*t+.02*h[0])
    # E: it rises until the two rows show, comes down the side to where they still disagree, and swings back round as they fall into line
    g=lambda A:np.array([_pch(ET,[a[i] for a in A])(f) for i in range(3)]); return C(g(EP)+w*.03,g(EQ),float(np.interp(f,[372,900],[27,29])),float(_pch(ET,[0,0,0,.05,.07,.02,-.03,0,0])(f)))
from scipy.interpolate import PchipInterpolator as _pch
ET=[372,452,540,612,672,728,790,856,900]
EP=[(0,-3.4,2.7),(0,-5.4,5.6),(-.5,-6.3,6.2),(-2.3,-4.6,3.7),(-3.6,-1.7,1.75),(-3.5,-2.0,1.35),(-1.9,-5.6,1.75),(-.1,-8.7,2.6),(0,-9.0,2.7)]
EQ=[(0,7.6,.35),(0,7.4,-.3),(0,7.4,-.6),(.1,6.2,-.1),(.4,5.4,.6),(.4,5.8,.7),(0,7.6,.1),(0,8.8,-.8),(0,9,-.9)]
def dim(f): return sm(545,640,f)*(1-sm(735,815,f))
def lift(f): return sm(765,828,f)*(1-sm(845,896,f))
def build(K):
    gb=K.gold('ball',ro=.10,brush=.3,scale=1.); rod=K.gold('rod',ro=.25,scale=3)
    def arch(t):
        p=t.pos(); q=t.tex(p,.12); i=t.a('Attribute',attribute_name='inl').outputs['Fac']; g=t.a('SeparateColor',{'Color':t.a('ObjectInfo').outputs['Color']}).outputs[0]
        c=t.mix(t.mul(q[0],.9),(.012,.012,.015),(.55,.34,.14)); c=t.mix(i,c,(.95,.58,.2))
        return dict(col=c,met=i,ro=t.add(.24,t.mul(q[2],.25)),em=(1.,.46,.12),es=t.mul(g,t.add(t.mul(i,5.),t.mul(q[0],.7))),nor=t.bump(q[2],.35,.05))
    am=K.mat('arch',arch); K.AR=[]
    for n in range(NB):
        top=Z0+LN[n]; r=max(2.7,top*.5+1.1); zc=top-r+.0; wd=.20+.02*r; P=[(-wd,.26),(-wd,-.18),(-wd+.05,-.23),(-.055,-.23),(-.04,-.245),(.04,-.245),(.055,-.23),(wd-.05,-.23),(wd,-.18),(wd,.26)]; inl=[0,0,0,0,1,1,0,0,0,0]
        path=[(r*cos(a),zc+r*sin(a),cos(a),sin(a)) for a in np.linspace(0,pi,97)]; path=[(r,-2.,1,0)]+path+[(-r,-2.,-1,0)]; k=len(P)
        v=[(x+nx*(p+wd),q_,z+nz*(p+wd)) for x,z,nx,nz in path for p,q_ in P]; fs=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(path)-1) for j in range(k)]
        o=K.mesh(f'arch{n}',v,fs,am,30); at=o.data.attributes.new('inl','FLOAT','POINT'); at.data.foreach_set('value',np.tile(inl,len(path)).astype('f4')); o.location=(0,YB[n]+.0,0); K.AR.append(o)
        pv=K.bpy.data.objects.new(f'pv{n}',None); K.COL.objects.link(pv); K.mover(pv,lambda f,n=n,top=top:K.M((0,YB[n],top),(0,-asin(bx(n,f)/LN[n]),0)))
        b=K.lathe('bob',[(.001,.66),(.085,.66),(.095,.64),(.095,.52),(.15,.49),(.155,.42),(.11,.385),(.13,.36),(.30,.29),(.45,.17),(.52,.05),(.535,.02),(.535,-.02),(.505,-.035),(.505,-.075),(.535,-.09),(.53,-.13),(.47,-.25),(.47,-.265),(.45,-.275),(.43,-.31),(.27,-.45),(.12,-.525),(.035,-.555),(.001,-.56)],gb,112,.006); b.parent=pv; b.location=(0,0,-LN[n])   # a turned plumb weight
        c=K.lathe('rod',[(.021,0),(.021,LN[n]-RB)],rod,12,0); c.parent=pv; c.location=(0,0,-LN[n]+RB)
        K.lathe('piv',[(.001,.12),(.14,.12),(.16,.10),(.16,-.10),(.14,-.12),(.001,-.12)],rod,40,.01).location=(0,YB[n],top)
    e=K.emblem('mark',5.4,K.gold('mk',scale=.6,ro=.2),depth=.12); e.location=(0,27.5,3.0)
    # the hall
    st=K.stone('hall',a=(.010,.012,.015),b=(.050,.052,.058),ro=.5,scale=.07,bump=.5,vein=.35)
    for s in (-1,1):
        for i in range(12):
            o=K.lathe('col',[(1.5,-1),(1.5,.5),(1.25,.8),(1.05,1.1),(.98,9),(.92,22),(.9,40)],st,64,.08); o.location=(s*(8.8+.15*i),-10+i*5.2,0)
    # black water, moved every frame
    nx,ny=300,640; xs=np.linspace(-1,1,nx); xs=np.sign(xs)*(np.abs(xs)*4.6+np.abs(xs)**5*30); ys=np.linspace(-16,40,ny); X,Y=np.meshgrid(xs,ys); K.WX,K.WY=X,Y; i=np.arange(nx*ny).reshape(ny,nx); q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    wm=K.mat('water',lambda t:dict(col=(.002,.004,.006),ro=.035,spec=.9,nor=t.bump(t.tex(t.pos(),.05)[2],.02,.05)))
    me=K.bpy.data.meshes.new('water'); me.vertices.add(nx*ny); me.loops.add(q.size); me.polygons.add(len(q)); K.WC=np.stack([X,Y,X*0],-1).reshape(-1,3).astype('f4'); me.vertices.foreach_set('co',K.WC.ravel()); me.loops.foreach_set('vertex_index',q.ravel().astype('i4')); me.polygons.foreach_set('loop_start',np.arange(0,q.size,4,dtype='i4')); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(q),bool)); K.obj('water',me,wm); K.WM=me
    def sky(az,el):
        z=np.sin(el)[...,None]; b=np.array([.006,.012,.018])+np.array([.030,.075,.095])*np.exp(-np.abs(z-.05)*4); s=np.clip(np.sin(az*7)*3-2,0,1)[...,None]*np.clip(z*2,0,1)*(z<.85); return b+s*np.array([.55,.38,.20])+np.exp(-((1-z)/.055)**1.5)*np.array([.62,.43,.24])
    K.bakeworld(sky)
    K.area('top',(0,9,19),(0,9,0),7,2600,(1,.80,.55),24); K.area('front',(5,-13,8),(0,2,1),4,900,(1,.74,.48),9); K.area('cool',(-13,8,7),(0,8,1.5),5,1300,(.36,.66,.95),26); K.area('back',(3,32,9),(0,22,1),5,1500,(1,.62,.30),8)
    dc=K.bpy.data.collections.new('dry'); K.COL.children.link(dc); [dc.objects.link(o) for o in list(K.COL.objects) if o.type in('MESH','CURVE') and o.name!='water']; [setattr(o.light_linking,'receiver_collection',dc) for o in list(K.COL.objects) if o.type=='LIGHT']; K.COLS=[o for o in K.COL.objects if o.name.split('.')[0]=='col']; K.PV=[o for o in K.COL.objects if o.name.split('.')[0]=='piv']
    K.PT=[K.point(f'tick{n}',(0,0,0),0,(1,.66,.30),.10) for n in range(NB)]
    for o in K.PT: o.visible_camera=False
def ripples(X,Y,f):
    z=.006*np.sin(X*1.7+Y*.9+2*pi*f/N*9)+.005*np.sin(Y*1.3-X*.8-2*pi*f/N*7)
    for n in range(NB):
        for t0,d in CR[n]:
            dt=((f-t0)%N)/30
            if dt<2.4:
                r=np.hypot((X-d*0.)/1.0,Y-YB[n]); R=1.75*dt+.12; q=(r-R)/(.16+.12*dt); z+=.052*exp(-dt*1.5)*min(1,dt*9)*np.exp(-q*q)*np.cos((r-R)*13)/(.5+.6*R)
        x=bx(n,f); q=np.hypot(X-x,Y-YB[n])/RB; zb=ball(n,f)[2]-RB
        if zb<.10: z+=-.05*np.exp(-q*q*2.2)*(1-zb/.10)+.03*np.exp(-((q-1.25)/.3)**2)*(1-zb/.10)
    return z
def pulse(n,f): return max(exp(-((f-t0)%N)/9.) for t0,_ in CR[n])
def apex(n,f):   # 1 at the top of each swing: every ball marks its own count
    T=N/SW[n]/2; d=(f+T/2)%T-T/2; return exp(-(d/3.4)**2)
def pose(K,f):
    K.WC[:,2]=ripples(K.WX,K.WY,f).ravel(); K.WM.vertices.foreach_set('co',K.WC.ravel()); K.WM.update()
    f_top=False
    for o in K.PV: o.hide_render=False
    for o in K.COLS: o.hide_render=False
    for n,o in enumerate(K.AR): g=(.05+.95*pulse(n,f))*(1-.5*dim(f)+.35*lift(f)); o.color=(g,0,0,1); o.hide_render=f_top
    for n,o in enumerate(K.PT): x=bx(n,f); o.location=ball(n,f)+np.array([.30*np.sign(x),.62,.62]); o.data.energy=95*apex(n,f)*(.55 if min(f,N-f)<40 else 1)
_r=np.random.default_rng(5); ND=60
DR=[[( _r.normal(size=(ND,3))*[.55,.7,.5]+[0,0,1.5],_r.uniform(.4,1,ND)) for _ in CR[n]] for n in range(NB)]
MT=_r.uniform(0,1,(900,3)); MP=_r.uniform(0,6.28,(900,3))
def spray(f):
    P=[];S=[];V=[]
    for n in range(NB):
        for (t0,d),(v,s) in zip(CR[n],DR[n]):
            dt=((f-t0)%N)/30
            if dt<.55:
                q=v*dt+[d*1.9*dt,0,-.5*7.5*dt*dt]; q=q+[0,YB[n],.02]; k=q[:,2]>0; P.append(q[k]); V.append((v+[d*1.9,0,-7.5*dt])[k]); S.append((s*(1-dt/.55)+.05)[k])
    return (np.vstack(P),np.concatenate(S),np.vstack(V)) if P else (np.zeros((0,3)),np.zeros(0),np.zeros((0,3)))
def motes(f): b=np.array([14,40,9.]); return MT*b+[-7,-10,.1]+.35*np.sin(MP+2*pi*f/N*np.array([3,2,4]))
def look(f,x): return dict(ex=1.15*(1-.10*dim(f)+.10*lift(f)),bloom=.6+.15*lift(f),thr=.9,tint=(1,.84,.66))
def air(f,x):
    x.fog(.016,hfall=.16,far=60,noise=0 if x.c['foc'] else .8,ns=1.6,wind=(0,0),base=(.016,.034,.044),glow=(.30,.17,.07),dir=(0,1,.05),pw=5)
    for n in range(NB):
        a=apex(n,f)
        if a>.03: x.glow(ball(n,f)+np.array([.1*np.sign(bx(n,f)),0,.35]),.16,np.array([.30,.16,.06])*a,cut=9)
    x.glow((0,27.2,3),2.2,(.10,.055,.02),cut=5)
    x.shaft((0,27,15),(0,-.10,-1),15,1.6,4.0,(.34,.24,.13)); 
    x.shaft((-5,9,14),(.35,0,-1),15,.8,2.2,(.09,.16,.20))
    p,s,v=spray(f)
    if len(p): x.dust(p,p-v/30*.8,np.outer(s**1.5,[1.1,.95,.75])*1.2,.003+.007*s**2.5,foc=x.c['foc'] or 10,ap=.02 if x.c['foc'] else 0,bias=.05,mind=2.2 if x.s=='D' else .1)
    x.dust(motes(f),motes(f-1),np.outer(.25+.5*MT[:,0],[1.,.70,.42])*.8,.008+.006*MT[:,1],foc=x.c['foc'] or float(np.linalg.norm(x.c['t']-x.c['p']))*.7,ap=.03,bias=.05,mind=1.6)
CAPEND=[84, 196, 350, 456, 572, 722, 840]  # a caption never clears before the voice does, and does not hang long after it
CAPS=[(c[0],c[1],e,*c[3:]) for c,e in zip(CAPS,CAPEND)]
