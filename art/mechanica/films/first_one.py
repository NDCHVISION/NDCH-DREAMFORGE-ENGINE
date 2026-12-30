"""FIRST ONE: fourteen dominoes, each 1.5 times the last. The fall is simulated, not keyed."""
from clock import *
TITLE='FIRST ONE'; BLEND=0; FLIP=''; ZSOFT=dict(P=3,J=3)
R=1.5; ND=14; H=[.1*R**k for k in range(ND)]; TH=[.17*h for h in H]; WD=[.52*h for h in H]
Y=[0.]
for k in range(1,ND): Y.append(Y[-1]+.55*H[k-1]+TH[k])   # pivot = front bottom edge
G=5.6
def _sim():
    a=np.zeros(ND); w=np.zeros(ND); on=[False]*ND; on[0]=True; w[0]=.83; a[0]=.13; sub=40; dt=1/30/sub; out=[a.copy()]; hit=[None]*ND; hit[0]=0
    def lim(k):   # largest lean of k before its tip enters k+1
        hk=H[k]; d=Y[k+1]-Y[k]; th=a[k+1]; t=TH[k+1]; lo,hi=0.,pi/2
        for _ in range(22):
            m=(lo+hi)/2; y,z=hk*sin(m),hk*cos(m); by,bz=d-t*cos(th),t*sin(th)
            if (y-by)*cos(th)-(z-bz)*sin(th)>0 and True: hi=m
            else: lo=m
        return lo
    for f in range(N):
        for _ in range(sub):
            for k in range(ND):
                if on[k]:
                    p=atan(TH[k]/H[k]); w[k]+=1.5*G/H[k]*sin(max(a[k]-p,0)+.035)*dt; a[k]+=w[k]*dt
                    if a[k]>pi/2: a[k]=pi/2; w[k]*=-.18 if w[k]>.3 else 0
            for k in range(ND-2,-1,-1):
                if on[k] and a[k]>.2:
                    l=lim(k)
                    if a[k]>l:
                        if not on[k+1]: on[k+1]=True; hit[k+1]=f; w[k+1]=.42*w[k]*H[k]*cos(a[k])/(H[k]*cos(a[k]))*H[k]/H[k+1]
                        a[k]=l; w[k]=min(w[k],w[k+1]*H[k+1]/H[k]*.6)
        out.append(a.copy())
    land=next(i for i,o in enumerate(out) if o[-1]>=pi/2-.03)
    return np.array(out),hit,land
A_,HIT,LAND=_sim()
def ang(k,f):
    f=cl(f,0,N-1); i=int(f); u=f-i; a=A_[i,k]*(1-u)+A_[i+1,k]*u
    if k==0: a=a*(1-ss(LAND+162,LAND+210,f))+A_[0,0]*ss(872,886,f)
    elif f>836: a*=1-ss(836+k*2.3,854+k*2.6,f)   # then the rest follow it up, smallest first, so the end really is the beginning
    return a
if __name__=='__main__': print('hits',HIT,'land',LAND,'y',[round(y,2) for y in Y],'h',[round(h,2) for h in H])
IMP=[(LAND,1.)]
SHOTS=[('P',-14,424),('F',424,LAND-50),('G',LAND-50,LAND+24),('H',LAND+24,LAND+98),('I',LAND+98,LAND+168),('J',LAND+168,LAND+232),('J',LAND+232,900)]
CAPS=[(['Smaller than','your *thumb.*'],0,78,dict(y=1490)),(['It can drop one','*half again* its size.'],98,196,dict(y=1490)),(['That one','drops the *next.*'],220,310,dict(y=1490)),(['Nobody watched','the *first* one fall.'],336,436,dict(y=1490)),(['Everybody looks up','for the *last.*'],470,LAND-30,dict(y=1490)),(['It opened on','a *tap.*'],LAND+12,LAND+146,dict(y=1560)),
      (['Tip the','*first one.*'],744,836,dict(y=1500))]
def mid(k,h=.5): return np.array([0,Y[k],H[k]*h])
from scipy.interpolate import PchipInterpolator as _pch
def _kf():   # the lens grows with whatever is falling, a breath ahead of it, and never jerks
    x=np.arange(-20,440); k=np.interp(x,[-20]+HIT,[0]+list(range(ND)))+.12; k[x<26]=np.minimum(k[x<26],.0); w=np.hanning(75); w/=w.sum(); return x,np.convolve(np.pad(k,37,mode='edge'),w,'valid')
KF=_kf()
SUN=np.array([0,900,95.])
def camera(f):
    s,a,b=shot(SHOTS,f); t=(f-a)/(b-a); w=wob(f,1)
    if s=='P':   # one move, from a coin on the ground to the height of a house: it never cuts, it only gets bigger
        k=float(np.interp(f,KF[0],KF[1])); h=.1*R**k; y=float(np.interp(k,range(ND),Y)); T=[-20,0,34,85,150,215,280,345,424]
        # it walks round the line while it backs away: behind the coin, along the side, down in front of the fall, up past the lamp
        D=[(-.55,-4.4,.62),(-.55,-4.3,.62),(-1.35,-3.7,.80),(-2.95,-2.0,.60),(-3.3,-.10,.28),(-2.7,1.9,.24),(-3.3,.10,.45),(-3.0,-1.7,1.05),(-2.5,-2.3,1.50)]
        Q=[(.10,0,.42),(.10,0,.42),(.15,-.05,.50),(.10,-.18,.56),(.05,-.12,.60),(0,-.30,.66),(.10,-.10,.62),(.35,.10,.56),(.40,.12,.58)]
        g=lambda A:np.array([_pch(T,[a[i] for a in A])(f) for i in range(3)]); d,q=g(D),g(Q); p=np.array([0,y,0])+d*h; q=np.array([0,y,0])+q*h; p[2]=max(p[2],.035)
        return C(p+w*.012*h,q+w*.010*h,float(np.interp(f,[0,60,424],[40,29,25])),.04-.07*ss(0,70,f)+.05*sin(f*.011),float(np.linalg.norm(q-p)),2.4)
    if s=='A':
        e=ss(-.25,1,t); p=cr([(.27,-.36,.115),(.33,-.20,.13),(.50,.02,.20),(.78,.24,.36)],e); q=cr([(.01,.03,.052),(0,.11,.072),(0,.32,.13),(0,.62,.22)],e); k=front(f); fo=np.array([.03,Y[k]-.02,H[k]*.6]); return C(p+w*.0012,q+w*.0008,33,.03,float(np.dot(fo-p,(q-p)/np.linalg.norm(q-p))),7.)
    if s=='B':
        e=.4*t+.6*ss(-.1,1.1,t); p=cr([(-.75,-.35,.55),(-1.25,.2,.95),(-2.0,.9,1.55)],e); q=cr([(0,1.1,.35),(0,1.9,.7),(0,3.2,1.15)],e); return C(p+w*.01,q,30,-.05*(1-e))
    if s=='C':   # in front, low, they fall at the lens
        e=.5*t+.5*ss(0,1,t); p=cr([(-4.6,9.6,.5),(-5.6,11.6,.65),(-6.6,14.2,.9)],e); q=cr([(.3,3.6,1.35),(.3,5.0,2.0),(.3,7.4,3.0)],e); return C(p+w*.02,q+w*.02,27,-.06)   # same side as B, D and F: the chain always runs one way
    if s=='D':   # high side, the whole curve
        e=.5*t+.5*ss(0,1,t); p=cr([(-15,-3,6.5),(-17.5,0,8.),(-21,4,9.6)],e); q=cr([(0,6.4,2.2),(0,8.6,3.2),(0,12,4.6)],e); return C(p+w*.05,q,30,.0)
    if s=='E':   # ground, walking up under the big ones
        e=.5*t+.5*ss(0,1,t); p=cr([(-9.5,9.0,.7),(-11.5,11.5,.9),(-14.0,14.5,1.2)],e); q=cr([(0,13.2,3.2),(0,16.0,4.6),(0,20.0,6.6)],e); return C(p+w*.04,q+w*.05,25,.05)
    if s=='F':   # at the foot of it
        e=.5*t+.5*ss(0,1,t); p=cr([(-20,40,.9),(-12.5,45,1.2),(-4.0,51.5,1.9)],e); q=cr([(0,31.5,7.0),(0,31.5,9.),(0,32,11.4)],e); return C(p+w*.05,q+w*.06,23,.05-.10*e)
    if 0:
        e=.5*t+.5*ss(0,1,t); p=cr([(-26,-2,3.0),(-23,-5,2.2),(-18,-9,1.6)],e); q=cr([(0,25,8.2),(0,27,8.8),(0,30,9.4)],e); return C(p+w*.06,q+w*.06,27,.03)
    k=kicks(f,IMP,12)*.9
    if s=='G':   # from the side, low: the whole fall and what it throws
        e=.55*t+.45*ss(0,1,t); p=cr([(-27,15,2.6),(-25,17,2.0),(-23,19.5,1.6)],e); q=cr([(1,34,11.5),(1,37,9.),(0,41,5.6)],e); return C(p+k*.5+w*.05,q+k*.9,24,-.03+k[0]*.02)
    if s=='H':
        e=.65*t+.35*(1-(1-t)**2.4); p=cr([(-6.5,-7,10.5),(-4.6,-2.0,8.0),(-2.6,3.6,6.2)],e); q=cr([(0,40,9),(0,60,16),(0,75,20)],e); return C(p+k*.5+w*.04,q+k*.8,25,k[0]*.02)
    if s=='I':   # back down the line, over everything that fell, still facing the light
        e=.6*t+.4*ss(0,1,t); p=cr([(2.3,16,6.6),(.45,8.0,3.6),(.55,2.6,1.5)],e); q=cr([(-1.0,34,3.0),(-.8,22,2.2),(-.4,12,1.4)],e); return C(p+w*.02,q,25,.06-.10*e)
    if a<LAND+200: e=.5*t+.5*ss(0,1,t); p=cr([(.25,-.27,.035),(.15,-.29,.055),(.03,-.31,.08)],.75*t+.25*e); return C(p+w*.0008,(0,-.01,.052),42,.05-.06*e,float(np.linalg.norm(p-np.array([0,-.02,.05]))),3.5)   # it stands itself back up
    # the last shot eases into the exact lens, place and lean of the first, so the end is the beginning
    t=(f-LAND-232)/(900-LAND-232); e=ss(-.35,.90,t); Z=camera(f-900); p=cr([(-.62,-1.5,.62),(-.30,-.95,.24),(-.12,-.62,.105)],1-(1-cl(t))**2.2); p=p*(1-e)+Z['p']*e; q=np.array([0,1.6,.30])*(1-e)**2.2+Z['t']*(1-(1-e)**2.2); return C(p,q,27+(Z['lens']-27)*e,.02*(1-e)+Z['roll']*e,float(np.linalg.norm(p-np.array([0,-.01,.05])))*(1-e)+Z['foc']*e,1.4+(Z['fs']-1.4)*e)
def build(K):
    fl=K.stone('floor',a=(.012,.011,.012),b=(.052,.045,.042),ro=.34,scale=.045,bump=.30,vein=.55,world=True,dist=.05,wet=.30)
    fl2=fl
    K.mesh('floor',[(-1500,-600,0),(1500,-600,0),(1500,1500,0),(-1500,1500,0)],[(0,1,2,3)],fl)
    g=K.gold('g0',scale=14,ro=.16); ge=[]
    for k in range(ND):
        h,t,w=H[k],TH[k],WD[k]; m=g if k==0 else K.marble(f'slab{k}',base=(.010,.0095,.0105),vein=(.62,.36,.13),ro=.20,scale=.55/h**.75,vs=.75,bump=.35)
        o=K.box(f'd{k}',(w,t,h),m,bev=.018*h,seg=3,org=(0,-t/2,h/2)); K.mover(o,lambda f,k=k:K.M((0,Y[k],0),(-ang(k,f),0,0)))
        if k:
            gm=K.gold(f'g{k}',scale=1.4/h**.8,ro=.22)
            for y_ in (-t-.002*h,.002*h):   # inlaid frame and mark, both faces
                r=K.mesh('fr',*_frame(w*.86,h*.93,.016*h,y_,.006*h),gm); r.parent=o; r.location=(0,0,h/2)
                e=K.emblem('mk',h*.30,gm,depth=.05,ridge=False); e.parent=o; e.location=(0,y_,h*.60)
        ge.append(o)
    coin=K.gold('coin',scale=22,ro=.20,age=.45); c_=K.lathe('coin',[(.001,0),(.041,0),(.0425,.0012),(.0425,.0050),(.041,.0062),(.0385,.0062),(.0375,.0048),(.001,.0048)],coin,96,.0006); c_.location=(.115,-.055,.0005); e=K.emblem('cm',.030,coin,depth=.10,ridge=False); e.rotation_euler=(-pi/2,0,.5); e.location=(.115,-.055,.0055)
    wd=K.stone('mw',a=(.30,.17,.07),b=(.52,.33,.16),ro=.6,scale=9.,bump=.3,vein=0.,dist=.01); m_=K.box('match',(.0085,.17,.0085),wd,bev=.0008,seg=2); m_.location=(-.095,-.02,.0045); m_.rotation_euler=(0,0,.42); hd=K.stone('mh',a=(.16,.008,.006),b=(.42,.025,.015),ro=.7,scale=30.,bump=.8,vein=0.,dist=.004); import mathutils; K.bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=1); h_=K.bpy.context.object; h_.scale=(.0082,.0165,.0080); h_.location=(-.095+.085*sin(.42)*-1,-.02+.085*cos(.42),.0075); h_.rotation_euler=(0,0,.42); h_.data.materials.append(hd); K.sharp(h_.data,60)
    wx=K.stone('wax',a=(.55,.40,.24),b=(.75,.60,.40),ro=.45,scale=3.,bump=.1,vein=0.,dist=.01); K.lathe('candle',[(.001,0),(.052,0),(.052,.40),(.046,.425),(.03,.415),(.001,.41)],wx,64,.006).location=(.40,.98,0); K.lathe('flame',[(.001,0),(.012,.012),(.014,.03),(.007,.06),(.001,.085)],K.emit('flm',(1.,.50,.14),26.),32,.0).location=(.40,.98,.425); K.point('cl',(.40,.98,.50),.55,(1,.55,.22),.02)
    cw=K.stone('chw',a=(.10,.045,.018),b=(.20,.10,.045),ro=.5,scale=1.2,bump=.3,vein=0.,dist=.02); cx,cy=2.35,6.6
    def leg(n,sz,at): b=K.box(n,sz,cw,bev=.02,seg=2); b.location=(cx+at[0],cy+at[1],at[2])
    for i,(a,b_) in enumerate(((-.7,-.7),(.7,-.7),(-.7,.7),(.7,.7))): hh=3.25 if b_>0 else 1.62; leg('chl%d'%i,(.13,.13,hh),(a,b_,hh/2))
    leg('chs',(1.62,1.62,.12),(0,0,1.64)); [leg('chb%d'%i,(1.4,.07,.22),(0,.7,z)) for i,z in enumerate((2.2,2.65,3.1))]; [leg('chr%d'%i,(.07,1.4,.07),(a,0,.7)) for i,a in enumerate((-.7,.7))]
    ir=K.stone('iron',a=(.008,.008,.010),b=(.03,.028,.028),ro=.4,scale=.6,bump=.3,vein=0.,dist=.05); lx,ly=8.2,25.5
    K.lathe('lamp',[(.001,0),(.75,0),(.75,.35),(.42,.6),(.36,1.6),(.20,2.0),(.15,11.2),(.30,11.5),(.30,11.7),(.001,11.7)],ir,48,.05).location=(lx,ly,0); K.lathe('lcap',[(.75,13.5),(.70,13.7),(.2,14.3),(.08,14.8),(.001,14.8)],ir,48,.03).location=(lx,ly,0); K.lathe('lglass',[(.001,11.7),(.34,11.75),(.62,13.45),(.001,13.5)],K.emit('lmp',(1.,.52,.18),9.),24,.02).location=(lx,ly,0); K.point('ll',(lx,ly,12.8),900,(1,.55,.24),.5)
    # the gate the last one was blocking
    G_=K.emit('gate',(1.,.50,.13),5.5); K.GATE=K.emblem('gate',74,G_,depth=.35); K.GATE.location=(0,330,37)
    st=K.stone('rock',a=(.012,.010,.011),b=(.05,.035,.030),scale=.006,bump=.8,dist=1.2)
    r=np.random.default_rng(4)
    for i in range(46):   # none near the line, only the far ones:
        # broken standing stones out to the horizon, for scale
        s=-1 if i%2 else 1; y=r.uniform(150,560); x=s*(24+y*.16+r.uniform(0,90)); hh=r.uniform(5,17)*(1+y/260); b=K.box(f'r{i}',(hh*r.uniform(.22,.5),hh*r.uniform(.2,.4),hh),st,bev=hh*.03,seg=2,org=(0,0,hh*.44)); b.location=(x,y,0); b.rotation_euler=(r.normal()*.07,r.normal()*.08,r.uniform(0,3))
    def sky(az,el):
        cl_=K.fbm2(az.shape,3,1.9,3,3.2); cl_=np.clip((cl_-.42)/.34,0,1); cl_=(cl_*cl_*(3-2*cl_))[...,None]; z=np.sin(el); hz=np.exp(-np.abs(z)*7)[...,None]; sd=np.exp(-(az**2*1.+(z-.10)**2)*5.5)[...,None]
        base=np.array([.010,.007,.012])*(1-hz)+np.array([.36,.075,.035])*hz; base=base*(1-sd)+np.array([1.9,.78,.26])*sd; lit=np.array([.012,.008,.012])*(1-sd)+np.array([.62,.16,.06])*sd; return base*(1-.72*cl_)+lit*.72*cl_
    K.bakeworld(sky)
    K.SN=K.sun('sun',(-.012,-1,-.13),4.2,(1,.55,.26),11.)
    K.LK=K.area('key',(0,0,0),(0,0,1),1,1,(1,.74,.48),glossy=True); K.LF=K.area('fill',(0,0,0),(0,0,1),1,1,(.62,.55,.9),glossy=True)
def _frame(w,h,b,y,d):
    a=[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]; c=[(-w/2+b,-h/2+b),(w/2-b,-h/2+b),(w/2-b,h/2-b),(-w/2+b,h/2-b)]; s=1 if y>0 else -1
    v=[(x,y+s*d*0,z) for x,z in a]+[(x,y+s*d,z) for x,z in [(p[0]*.995,p[1]*.997) for p in a]]+[(x,y+s*d,z) for x,z in c]+[(x,y,z) for x,z in c]
    f=[]
    for i in range(4):
        j=(i+1)%4
        for r in range(3): q=(r*4+i,r*4+j,r*4+4+j,r*4+4+i); f.append(q if s<0 else q[::-1])
    return v,f
def front(f):
    """where the action is: height and place of the domino now falling"""
    k=max([i for i in range(ND) if HIT[i]<=f] or [0]); return k
def pose(K,f):
    s,a,b=shot(SHOTS,f); c=camera(f); d=float(np.linalg.norm(c['t']-c['p'])); fw=(c['t']-c['p'])/d; side=np.array([fw[1],-fw[0],0])
    # a key and a cool fill that travel with the camera, scaled to what it is looking at
    k=c['t']+side*d*.9*(1 if s in 'ACEHJP' else -1)-fw*d*.35+np.array([0,0,d*.95]); K.aim(K.LK,k,c['t']); K.LK.data.size=d*.5; K.LK.data.energy=(30 if s=='G' else 26 if s in 'DAEP' else 5 if s in 'HI' else 14)*d*d
    K.SN.visible_glossy=s not in 'FGHI'; [setattr(o,'hide_render',s not in 'HIJ') for o in K.GATE.children]
    u=ss(846,897,f) if a>=LAND+200 else 0; K.LK.data.energy*=1+u*(26/14-1)
    q=c['t']-side*d*1.1*(1 if s in 'ACEHJP' else -1)-fw*d*.6+np.array([0,0,d*.35]); K.aim(K.LF,q,c['t']); K.LF.data.size=d*.8; K.LF.data.energy=(30-24*u if s=='J' else 6)*d*d
    if s=='J' and a<LAND+200: K.LF.data.energy*=.05; K.LK.data.energy*=.32   # the little gold one swings through both reflections as it stands up
def start(): return dict(p=np.zeros((0,3),'f4'),v=np.zeros((0,3),'f4'),l=np.zeros(0,'f4'),s=np.zeros(0,'f4'),r=np.random.default_rng(3))
def step(st,f):
    r=st['r']; new=[]
    for k in range(ND):
        if k<ND-1 and A_[cl_(f),k]>=1.33 and A_[cl_(f-1),k]<1.33 and f>0 or (k==ND-1 and f==LAND):
            n=26000 if k==ND-1 else int(260+90*k*k*.35); h=H[k]; x=r.uniform(-WD[k]*.55,WD[k]*.55,n); y=Y[k]+h*r.uniform(.05,1.02,n); sd=np.sign(x)
            big=k==ND-1; p=np.stack([x*1.05,y,np.full(n,.01*h)],1); v=np.stack([sd*r.gamma(1.6,.34,n)*h**.5*(2.0 if big else .8),(r.normal(size=n)*.5+(r.random(n)**2)*(2.6 if big else .5))*h**.5,r.gamma(1.5,.30,n)*h**.5*(2.3 if big else .8)],1); new.append((p,v,np.full(n,h),))
    st['pp']=st['p'].copy(); p,v=st['p'],st['v']
    if len(p):
        h=st['s']; t=f/30; dr=.045; wn=np.stack([np.sin(p[:,1]/h*2+t+p[:,2]),np.cos(p[:,0]/h*2.3-t),np.sin(p[:,0]/h*1.7+t*.7)],1)*(h**.5*.12)[:,None]; v+=(wn-v)*dr; v[:,2]-=.0035*h**.5; p+=v/30; lo=p[:,2]<.004*h; p[lo,2]=(.004*h)[lo]; v[lo,2]*=-.2; st['l']+=1/30
    for q in new:
        st['p']=np.vstack([st['p'],q[0].astype('f4')]); st['pp']=np.vstack([st.get('pp',st['p'][:0]),q[0].astype('f4')]); st['v']=np.vstack([st['v'],q[1].astype('f4')]); st['s']=np.r_[st['s'],q[2].astype('f4')]; st['l']=np.r_[st['l'],np.zeros(len(q[0]),'f4')]
def cl_(f): return int(cl(f,0,N-1))
PUFF=np.random.default_rng(9).random((44,3))
def look(f,x):
    fl=flash(f,IMP,7); d=dict(ex={'P':1.45+.75*sm(60,120,f)*(1-sm(300,370,f)),'D':1.95,'C':1.3,'A':1.3,'G':1.35,'H':.60,'I':.62,'J':.74+.71*(ss(846,897,f) if f>LAND+232 else 0)}.get(x.s,1.12)+.35*fl,bloom=.55+.4*fl,ca=.0011+.004*min(fl,1),thr=1.0)
    if f>=LAND and f<LAND+30: dd=(f-LAND)/30; cx,cy,_=x.proj((0,40,2)); d['lens']=(cx,cy,[.04+1.5*dd],[.02*exp(-dd*3)])
    return d
def air(f,x):
    s=x.s; hc=float(np.linalg.norm(x.c['t']-x.c['p'])); op=ss(LAND+2,LAND+45,f)
    sc={'A':.05,'B':.03,'C':.016,'D':.009,'E':.010,'F':.0065,'G':.006,'H':.0050}.get(s,.005)
    x.fog({'P':.0125*sm(.7,3.5,hc)*max(hc,3.5)**-.27+.00002,'A':.00002,'B':.012,'C':.010,'D':.0065,'E':.007,'F':.0060,'G':.006,'H':.0030,'I':.0042,'J':.00002}[s],hfall=.055,far=900,noise=0. if x.c['foc'] and s!='P' else .7*(sm(2,8,hc) if s=='P' else 1),ns=.10 if s in 'FGHDEI' else .5,wind=(1.6,-.3),base=(.055,.020,.017),glow=np.array([.95,.36,.115])*(.42 if s in 'HIJ' else 1),dir=SUN,pw=9)
    if s in 'FGHI': x.glow((0,440,60),46,np.array([.30,.115,.034])*(.25+.75*op)*(.5 if s in 'HIJ' else 1),cut=7)
    if LAND-1<=f<LAND+100:   # the billow: soft, low, rolling out from under the slab on the frame it lands
        dt=(f-LAND+1)/30
        for i,(a_,b_,c_) in enumerate(PUFF): sd=-1 if i%2 else 1; R=1.0+4.6*b_*(1-exp(-dt*2.2)); x.glow((sd*(5.2+8.5*c_*(1-exp(-dt*1.9))),31+21*a_,.5+R*.42+.5*dt),R,np.array([.0095,.0052,.0031])*min(1,dt*12)*exp(-dt*1.25)*(1.6 if s=='G' else .8),cut=5)
    st=x.st
    if len(st['p']):
        h=st['s']; l=st['l']; T=1.1*h**.5+.5; e=np.clip(1-l/T,0,1)**1.3*np.minimum(1,l*20+.3); u=np.abs(np.sin(np.arange(len(h))*12.9898)*43758.5)%1; big=h>15
        col=np.array([1.,.52,.23])*(e*(.05+.55*u**4)*np.where(big,.9,1.1))[:,None]; col=np.where(big[:,None],np.array([.13,.078,.048])*(e*(.35+.5*u))[:,None],col); pp=np.where(big[:,None],st['p']-(st['p']-st['pp'])*.22,st['pp']); col=np.where(big[:,None],col*.30,col); x.dust(st['p'],pp.astype('f4'),col,h*np.where(big,.0042+.0075*u**2,.0016+.0040*u**2),foc=x.c['foc'] or 10,ap=.004 if x.c['foc'] else 0,bias=.02*h.mean(),mind=.03)
CAPEND=[78, 218, 310, 424, 545, 693, 822]  # clear of the screen before every cut, and after the voice
CAPS=[(c[0],c[1],e,dict(y=1425)) for c,e in zip(CAPS,CAPEND)]
CAPS[5]=(CAPS[5][0],LAND+25,*CAPS[5][2:]); CAPS[6]=(CAPS[6][0],746,*CAPS[6][2:])
