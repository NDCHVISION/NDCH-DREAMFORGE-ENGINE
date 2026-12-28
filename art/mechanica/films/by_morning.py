"""BY MORNING: a gold spider loses its web to a storm and spins it again before the sun. Every thread is computed."""
from clock import *
TITLE='BY MORNING'; ZSHARP='ADTGI'; ZSOFT=dict(B=2.5,C=2.5,E=2.5,F=2.5,H=2.5); SHUT=dict(E=.25,T=.3); BLEND=14; CYC=dict(trans=3,bounces=4)
HZ=7.6; RW=5.15; NR=26; NJ=27; _r=np.random.default_rng(15)
TH=np.sort((np.arange(NR)+_r.uniform(-.22,.22,NR))/NR*2*pi); KEEP=int(np.argmin(np.abs(TH-3.72)))   # KEEP: the one thread that holds
RL=np.where(np.sin(TH)<-.37,np.minimum((HZ-.05)/np.maximum(-np.sin(TH),1e-3),5.62/np.maximum(np.abs(np.cos(TH)),1e-3)),6.24)
def rad_pt(i,r): return np.stack([np.cos(TH[i])*r,np.zeros_like(r*1.),HZ+np.sin(TH[i])*r],-1)
SHOTS=[('A',-14,76),('B',76,160),('C',160,210),('C',210,250),('D',250,340),('E',340,398),('T',398,462),('F',462,552),('G',552,664),('H',664,752),('I',752,900)]
CAPS=[(['The wind took','*all* of it.'],0,84),(["A spider doesn't",'*count* the loss.'],100,184),(['It finds the thread','still *holding.*'],200,276),(['Ties *one.*'],290,336),(['Then the *next.*'],352,430),(['Nobody is','*watching.*'],472,548),(['By morning,','it holds *light.*'],580,700),(['Tie the','*first thread.*'],742,862)]
FL=[(27,.62),(58,.55)]     # lightning
def night(f):
    """0 storm night, 1 clear night, 2 dawn"""
    if f<120: return 0.
    if f<300: return sm(120,300,f)
    if f<800: return 1+ss(452,640,f)
    return 2-2*ss(806,890,f)
# the way back: dawn sinks straight into the storm (no clear night on the way), and the last shot lands on the opening frame
def nc(f): return cl(night(f)) if f<790 else 1-ss(790,820,f)
def nd(f): return cl(night(f)-1) if f<790 else 1-ss(800,874,f)
def gust(f): return (1-ss(70,170,f))*1.+ss(800,884,f) if f>=0 else 1.
def rprog(f): return 0. if f<250 else cl((f-256)/76)*NR if f<340 else NR
def sprog(f):
    if f<344: return 0. if f>60 else 1.
    if f<398: return .0062*cl((f-338)/60)
    if f<462: return .0062+.8538*(cl((f-398)/64))**.9
    if f<552: return .86+.0058*cl((f-462)/90)
    return 1.
NS_=NR*NJ
def spr(i,j):
    """crossing of spiral turn j and radius i: capture spiral runs from the outside in"""
    u=(j+i/NR)/NJ; return RW*(1-.86*u)
def sway(P,f):
    """gale and breath: pushes the web like a sail"""
    g=gust(f); r=np.hypot(P[...,0],P[...,2]-HZ); s=np.clip(1-(r/6.1)**2,0,1); t=f/30; o=2*pi/30; a=g*(.62+.35*sin(t*o*35)+.3*sin(t*o*57+1))+.05*sin(t*o*8)
    Q=P.copy(); Q[...,1]+=s*a+g*.10*s*np.sin(P[...,0]*2.3+t*o*91)*np.cos(P[...,2]*1.9-t*o*72); Q[...,0]+=g*.10*s*np.sin(P[...,2]*2+t*o*76); return Q
M=9; _S=np.linspace(0,1,M)
ORD=None
_bn=_r.uniform(0,1,(NJ,NR)); _br=_r.uniform(0,1,NR)
def web(f):
    """all threads as [T,M,3] points and [T,M] radii"""
    P=[];R=[]; t=f/30; torn=0<=f<250; rp=NR if (f<0 or f>=340) else rprog(f) if f>=250 else NR
    order=[(KEEP+(k//2+1)*(1 if k%2 else -1)*1+(NR//2)*(k%2))%NR for k in range(NR*3)]; seq=[KEEP]; [seq.append(q) for q in order if q not in seq]; rank={q:n for n,q in enumerate(seq)}
    tb=lambda x,z,n:18+38*(.5+.5*(.72*x-.6*(z-HZ))/6.)+16*n   # the tear crosses from the left
    def flap(A,L,s,k,age):
        d=np.array([.92,.22,-.18-.25*min(age,2.)]); w=np.stack([.10*np.sin(s*5+t*15+k),.28*np.sin(s*4-t*17+k*2),.20*np.sin(s*6-t*13+k*3)],-1)*s[:,None]*gust(max(f,0)); return A+(s*L)[:,None]*d+w*L*.7
    for i in range(NR):
        e=RL[i]; r=.14+(e-.14)*_S; w=np.full(M,.0125)
        if i==KEEP and 60<=f<250: o=RL[int(np.argmin(np.abs(np.cos(TH-TH[KEEP]-pi)-1)))]; r=-o+(e+o)*_S   # the thread that holds runs arch to arch
        p=rad_pt(i,r)
        if torn and i!=KEEP:
            b=tb(p[5,0],p[5,2],_br[i])
            if f>b: age=(f-b)/30; L=(1.1+2.0*_br[i])*(1-.55*sm(100,240,f)); p=flap(rad_pt(i,np.array([e]))[0],L*min(1,.6+age),_S,i*1.7,age); w*=.9
            else: p=sway(p[None],f)[0]
        elif 250<=f<340 and i!=KEEP:
            u=cl(rp-rank[i]); p=rad_pt(i,.14+(e-.14)*_S*u); w*=(u>0); w[:]=w*(1+.8*(u<1)); p=sway(p[None],f)[0]
            if u==0:   # the old rag still hanging there
                p=flap(rad_pt(i,np.array([e]))[0],(1.1+2.*_br[i])*.45,_S,i*1.7,2.); w=np.full(M,.010)
        else: p=sway(p[None],f)[0]
        P.append(p);R.append(w)
    sp=sprog(f)*NS_
    J,Ii=np.meshgrid(np.arange(NJ),np.arange(NR),indexing='ij'); n=(J*NR+Ii).ravel(); i=Ii.ravel(); j=J.ravel(); r0=spr(i,j); r1=np.where(i+1<NR,spr(i+1,j),spr(0,j+1)); i1=(i+1)%NR; A=np.stack([np.cos(TH[i])*r0,0*r0,HZ+np.sin(TH[i])*r0],-1); B=np.stack([np.cos(TH[i1])*r1,0*r1,HZ+np.sin(TH[i1])*r1],-1)
    u=np.clip(sp-n,0,1); s=_S[None,:,None]*u[:,None,None]; Q=A[:,None]*(1-s)+B[:,None]*s; L=np.linalg.norm(B-A,axis=1); sag=(4*s*(1-s))[...,0]*(L*.085)[:,None]; d=-(A+B)/2+[0,0,HZ]; d/=np.linalg.norm(d,axis=1)[:,None]+1e-6; Q=Q+sag[...,None]*d[:,None]; Q[...,2]-=sag*.30; Q=sway(Q,f); W=np.where(u>0,.0072,0.)[:,None]*np.ones(M)
    if torn:
        C_=(A+B)/2; b=tb(C_[:,0],C_[:,2],_bn.ravel()); age=(f-b)/30; k=np.where((age>0)&(f>0))[0]
        for q in k: Q[q]=A[q]+(flap(np.zeros(3),L[q]*1.5+age[q]*(1.2+5*_bn.ravel()[q]),_S,q*.7,age[q]))+np.array([age[q]*5.5*_bn.ravel()[q],0,-age[q]*1.0]); W[q]=.0068*max(0,1-age[q]/.75)
    P=np.concatenate([np.array(P),Q]);R=np.concatenate([np.array(R),W]); return P,R
# hub coil and frame lines
def extra(f):
    vis=1. if (f<0 or f>=338) else sm(326,338,f) if f>=250 else float(f<44); a=np.linspace(0,2*pi*4,M*8); r=.16+.075*a/(2*pi); H=np.stack([np.cos(a)*r,0*a,HZ+np.sin(a)*r],-1).reshape(8,M,3); return sway(H,f),np.full((8,M),.0085*vis)
# ---------- the spider
SC=1.12; HIP=[(.20,.34),(.25,.14),(.24,-.08),(.19,-.27)]; REST=[(.62,1.38),(1.10,.74),(1.06,-.28),(.66,-1.22)]; FEM,TIB=.78,.86
def onkeep(r): return np.array([cos(TH[KEEP])*r,HZ+sin(TH[KEEP])*r])
def track(f):
    """body centre on the web plane, and heading"""
    ka=TH[KEEP]
    if f<76: return np.r_[0.,HZ,pi/2+.12*sin(f*.35)*gust(f)] if f<20 else np.r_[onkeep(4.9*sm(20,60,f)),pi/2*(1-sm(20,55,f))+(ka+pi-2*pi)*sm(20,55,f)]
    if f<160: return np.r_[onkeep(4.75-.10*sm(120,160,f)),ka+pi-2*pi]
    if f<250: return np.r_[onkeep(4.6-3.3*cl((f-164)/86)),ka+pi-2*pi]
    if f<340: u=cl((f-250)/90); return np.r_[0.,HZ,(ka+pi-2*pi)*(1-u)+(pi/2)*u] 
    if 398<=f<462:   # hours in two seconds: held poses, not a smear
        g=floor((f+.5)/5.)*5; q=sprog(g+2)*NS_; a=1.9*floor((f+.5)/5.)+.6; r=RW*(1-.86*(q/NR)/NJ)-.62; return np.r_[cos(a)*r,HZ+sin(a)*r,a+pi/2-.35]
    if f<552:
        q=sprog(f)*NS_; j=int(q)//NR; i=int(q)%NR; u=q-int(q); r=RW*(1-.86*(q/NR)/NJ); a0=TH[i]; a1=TH[(i+1)%NR]+(2*pi if i==NR-1 else 0); a=a0+(a1-a0)*u; r-=.62; return np.r_[cos(a)*r,HZ+sin(a)*r,a+pi/2-.35]
    return np.r_[0.,HZ,pi/2]
def period(f): return 15. if f<340 else 13. if f<398 else 1e9 if f<462 else 22. if f<552 else 40.
def basis(f):
    x,z,h=track(f); y=float(sway(np.array([[x,0.,z]]),f)[0,1]); lift=.27+.02*sin(f*.13); fw=np.array([cos(h),0,sin(h)]); up=np.array([0,-1.,0]); sd=np.cross(fw,up); return np.array([x,y-lift*SC,z]),fw,sd,up
def foot(i,side,f):
    T=period(f); g=((i+(side>0))%2)*.5+i*.06; c=f/T+g; n=floor(c); u=c-n; a,b=shot(SHOTS,f)[1:]
    def plant(k):
        m=cl((k-g+.35)*T,a,b-1); m=cl(m,a,b-1.); x,z,h=track(m); fw=np.array([cos(h),sin(h)]); sd=np.array([-sin(h),cos(h)])*-1; p=np.array([x,z])+(fw*REST[i][1]+sd*side*REST[i][0])*SC*.98; return p
    p=plant(n); sw=0.
    if u>.68: v=(u-.68)/.32; v=v*v*(3-2*v); p=p*(1-v)+plant(n+1)*v; sw=sin(pi*v)*.24
    still=f>=552 or 76<=f<150 or f<20
    q=np.array([p[0],0.,p[1]]); q[1]=float(sway(q[None],f)[0,1])-(0 if still else sw)-.01; return q
_pc={}
def spider(f):
    k=float(f)
    if k in _pc: return _pc[k]
    if len(_pc)>12: _pc.clear()
    c,fw,sd,up=basis(f); legs=[]
    for side in (-1,1):
        for i in range(4):
            h=c+(sd*side*HIP[i][0]+fw*(HIP[i][1]+.12)-up*.02)*SC; F=foot(i,side,f); d=F-h; dist=np.linalg.norm(d); out=d-up*np.dot(d,up); out/=np.linalg.norm(out)+1e-6
            an=F+up*.26*SC-out*.20*SC; v=an-h; D=min(np.linalg.norm(v),(FEM+TIB)*SC*.995); vh=v/np.linalg.norm(v); a=(FEM**2*SC*SC-TIB**2*SC*SC+D*D)/(2*D); hh=sqrt(max((FEM*SC)**2-a*a,1e-6)); pr=up-vh*np.dot(up,vh); pr/=np.linalg.norm(pr); kn=h+vh*a+pr*hh; legs.append((h,kn,h+vh*D,F))
    _pc[k]=(c,fw,sd,up,legs); return _pc[k]
def camera(f):
    if f>=886: return camera(f-900)
    s,a,b=shot(SHOTS,f); t=(f-a)/((886 if a==752 else b)-a); w=wob(f,7); e=.5*t+.5*ss(0,1,t); g=gust(f)
    if s=='A': j=np.array([sin(f*1.9),cos(f*2.3),sin(f*2.9)])*.035*g; return C(cr([(1.8,-10.5,5.6),(.4,-9.4,6.0),(-2.2,-8.0,5.7)],(f+14)/90)+w*.05+j,cr([(.2,0,7.4),(-.6,0,7.0),(-2.9,0,5.75)],(f+14)/90)+j*1.4,30,.07-.12*t)
    if s=='B': q=np.r_[onkeep(4.65),0][[0,2,1]]; p=q+cr([(1.5,-2.6,-.9),(1.0,-2.7,-.45),(.45,-2.6,.1)],e); return C(p+w*.02,q+np.array([.10,-.2,.10]),36,-.10+.12*e,2.75,1.6)
    if a==210: return C(cr([(-.5,-20.4,5.3),(-.4,-19.8,5.5),(-.3,-19.2,5.7)],t)+w*.04,(-.3,0,6.2),28,.02)   # the empty arch, one thread, one spider
    if s=='C': t=(f-160)/90; e=.5*t+.5*ss(0,1,t); x,z,h=track(f); q=np.array([x+.55,-.15,z+.35]); return C(q+np.array([1.5-1.5*e,-4.3,-1.3+1.1*e])+w*.02,q,31,.12-.10*e,4.3,2.)
    if s=='D': return C(cr([(1.5,-6.2,5.6),(.6,-6.8,6.4),(-.5,-8.0,6.9)],e)+w*.03,(0,0,7.45),32,.10-.16*e)
    if s=='E': x,z,h=track(f); q=np.array([x,-.1,z]); return C(q+cr([(-1.5,-3.9,-.6),(-.5,-3.8,.1),(.8,-3.9,.7)],e)+w*.015,q+np.array([.15,0,.05]),33,.12-.16*e,3.9,4.5)   # laying the first turn
    if s=='T': return C(cr([(-1.6,-13.2,3.4),(-.5,-13.8,3.9),(.7,-14.6,4.6)],e)+w*.04,cr([(0,0,7.0),(0,0,6.9),(0,0,6.8)],e),27,.0)
    if s=='F': x,z,h=track(f); q=np.array([x,-.1,z]); return C(q+cr([(-.9,-2.7,.8),(-.3,-2.8,.35),(.4,-2.7,-.2)],e)+w*.015,q+np.array([.05,0,-.05]),37,.08-.1*e,2.8,1.6)
    if s=='G': return C(cr([(3.8,-10.5,3.2),(1.9,-12.0,4.2),(0,-13.0,5.0)],e)+w*.04,cr([(.3,0,6.6),(0,0,6.9),(0,0,7.0)],e),28,.03-.03*e)
    if s=='H': return C(cr([(2.6,-2.8,9.3),(1.7,-2.9,8.8),(.6,-3.3,8.1)],e)+w*.015,cr([(1.7,0,8.75),(.9,0,8.2),(0,0,7.6)],e),40,-.06+.08*e,3.0,1.8)
    return C(cr([(0,-9.5,6.6),(0,-14.5,5.2),(1.5,-15.2,5.0),(1.8,-10.8,5.55)],.62*t+.38*ss(0,1,t))+w*.05+np.array([sin(f*1.9),0,sin(f*2.9)])*.02*ss(820,890,f),cr([(0,0,7.3),(0,0,6.6),(0,0,6.6),(.2,0,7.5)],t),28,.07*ss(.6,1,t))
def build(K):
    g=K.gold('sp',ro=.15,scale=2.6,brush=.4,axis=(1,1,9)); g2=K.gold('sp2',tone=(.92,.50,.16),dark=(.42,.19,.045),ro=.22,scale=3.,axis=(1,1,14)); bk=K.mat('enamel',col=(.006,.005,.006),ro=.12,coat=1.,cr=.05)
    def seg(name,r0,r1,m):   # unit-length limb along +z with a waist and collars
        z=np.linspace(0,1,40); rr=r0+(r1-r0)*z+.22*r0*np.exp(-((z-.05)/.05)**2)+.35*r1*np.exp(-((z-.97)/.03)**2)+.12*r0*np.sin(pi*z)+.10*r0*np.exp(-((z-.16)/.012)**2)+.10*r0*np.exp(-((z-.84)/.012)**2); return K.lathe(name,[(.001,-.02)]+list(zip(rr,z))+[(.001,1.02)],m,28,0,60)
    def seat(o,fn): K.mover(o,fn)
    from mathutils import Matrix,Vector
    def along(A,B,L):
        d=Vector(B-A); q=d.to_track_quat('Z','Y'); return K.M(A,q,(SC,SC,d.length))
    def bristle(name,r0,r1,m,n,seed,L):   # stiff hairs, leaning toward the foot
        q=np.random.default_rng(seed); v=[];fc=[]
        for i in range(n):
            z=q.uniform(.08,.93); a=q.uniform(0,2*pi); r=(r0+(r1-r0)*z)*.9; l=L*q.uniform(.6,1.2); b_=.0055; d=np.array([cos(a),sin(a),0]); s_=np.array([-sin(a),cos(a),0]); c=d*r+[0,0,z]; t=c+d*l*.75+[0,0,l*.95]; e0=len(v); v+=[tuple(c+s_*b_),tuple(c-s_*b_*.5+[0,0,b_]),tuple(c-s_*b_*.5-[0,0,b_]),tuple(t)]; fc+=[(e0,e0+1,e0+3),(e0+1,e0+2,e0+3),(e0+2,e0,e0+3)]
        return K.mesh(name,v,fc,m)
    for n in range(8):
        for k,(nh,rr) in enumerate(((46,(.074,.046)),(54,(.046,.027)),(18,(.026,.010)))): seat(bristle(f'h{n}{k}',rr[0],rr[1],bk,nh,n*9+k,.10 if k<2 else .05),lambda f,n=n,k=k:along(spider(f)[4][n][k],spider(f)[4][n][k+1],1))
        for k,(r0,r1,m) in enumerate(((.074,.046,g),(.046,.027,g2),(.026,.007,g2))): seat(seg(f'l{n}{k}',r0,r1,m),lambda f,n=n,k=k:along(spider(f)[4][n][k],spider(f)[4][n][k+1],1))
        for k,r_ in ((0,.074),(1,.050),(2,.030)):
            K.bpy.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=16,radius=r_); o=K.bpy.context.object; o.data.materials.append(g2 if k else g); K.sharp(o.data,60); seat(o,lambda f,n=n,k=k:K.M(spider(f)[4][n][k],None,SC))
    def bq(f):
        c,fw,sd,up,_=spider(f); return Matrix((sd,fw,up)).transposed().to_quaternion(),c,fw,sd,up
    def bodypart(name,prof,off,tilt,sc,m,wob_=0.):
        """lathe whose axis is the body axis; off = (forward, up)"""
        o=K.lathe(name,prof,m,96,0,60)
        def fn(f): q,c,fw,sd,up=bq(f); t=tilt+wob_*sin(f*.21); return K.M(c+(fw*off[0]+up*off[1])*SC,q@K.ax((1,0,0),-pi/2+t),tuple(np.array(sc)*SC))
        seat(o,fn); return o,fn
    z=np.linspace(0,1,120); r=.56*np.sin(pi*z**.80)**.72*(1-.10*z); r=r*(1+.020*np.sign(np.sin(z*58))*(z>.15)*(z<.9)); r[0]=r[-1]=.001
    ab,abf=bodypart('abd',list(zip(r,-z*1.42)),(-.30,.10),.20,(1,.86,1),g,.02); K.lathe
    q=np.random.default_rng(77); v=[];fc=[]
    for i in range(420):
        z_=q.uniform(.12,.97); a=q.uniform(0,2*pi); r_=float(np.interp(z_,z,r)); l=.10*q.uniform(.6,1.2); d=np.array([cos(a),sin(a),0]); s_=np.array([-sin(a),cos(a),0]); c=d*r_*.985+[0,0,-z_*1.42]; t=c+d*l*.7-[0,0,l*.8]; e0=len(v); v+=[tuple(c+s_*.006),tuple(c-s_*.006),tuple(c-[0,0,.008]),tuple(t)]; fc+=[(e0,e0+1,e0+3),(e0+1,e0+2,e0+3),(e0+2,e0,e0+3)]
    seat(K.mesh('abh',v,fc,bk),abf)
    o,_=bodypart('cph',list(zip(.33*np.sin(pi*np.linspace(0,1,50)**.9)**.62*(1-.05*np.exp(-((np.linspace(0,1,50)-.62)/.035)**2)-.03*np.exp(-((np.linspace(0,1,50)-.40)/.02)**2))+.001,np.linspace(-.36,.40,50))),(.12,.02),.0,(1,.62,1),g2); o,_=bodypart('head',list(zip(.20*np.sin(pi*np.linspace(0,1,40))**.55+.001,np.linspace(-.18,.20,40))),(.50,.07),-.05,(1,.80,1),g); o,_=bodypart('waist',[(.001,-.12),(.09,-.1),(.075,0),(.09,.1),(.001,.12)],(-.26,.04),0,(1,1,1),bk)
    e=K.emblem('sig',.60,K.gold('sigm',ro=.12,scale=3.),depth=.10); 
    def sigf(f): q,c,fw,sd,up=bq(f); return K.M(c+(-fw*.96+up*(.10+.470))*SC,q@K.ax((1,0,0),-pi/2-.02)@K.ax((0,0,1),0) if False else q@K.ax((1,0,0),-pi/2+.0),SC)
    K.mover(e,sigf)
    for sx,fy,uz,rr in ((-.07,.655,.13,.042),(.07,.655,.13,.042),(-.135,.61,.10,.030),(.135,.61,.10,.030),(-.05,.60,.205,.026),(.05,.60,.205,.026)):
        K.bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=rr); o=K.bpy.context.object; o.data.materials.append(bk); K.sharp(o.data,60)
        def ef(f,sx=sx,fy=fy,uz=uz): q,c,fw,sd,up=bq(f); return K.M(c+(sd*sx+fw*fy+up*uz)*SC,q,SC)
        seat(o,ef)
    for sx in (-1,1):   # fangs
        o=K.tube('fang',[(0,0,0),(.02*sx,.10,-.02),(.01*sx,.19,-.09),(-.02*sx,.22,-.18)],.035,bk,rad=[1,1,.7,.15]); 
        def ff(f,sx=sx): q,c,fw,sd,up=bq(f); return K.M(c+(sd*sx*.07+fw*.62+up*.0)*SC,q,SC)
        seat(o,ff)
    # threads: one mesh, rebuilt each frame
    P,R=web(-1); E,ER=extra(-1); T=len(P)+len(E); K.TN=T; K5=5; n=T*M*K5; i=np.arange(n).reshape(T,M,K5); q=np.stack([i[:,:-1],np.roll(i,-1,2)[:,:-1],np.roll(i,-1,2)[:,1:],i[:,1:]],-1).reshape(-1,4); me=K.bpy.data.meshes.new('web'); me.vertices.add(n); me.loops.add(q.size); me.polygons.add(len(q)); me.loops.foreach_set('vertex_index',q.ravel().astype('i4')); me.polygons.foreach_set('loop_start',np.arange(0,q.size,4,dtype='i4')); me.vertices.foreach_set('co',np.zeros(n*3,'f4')); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(q),bool)); K.WEB=me
    K.obj('web',me,K.mat('silk',lambda t:dict(col=(.95,.80,.56),met=.55,ro=.26,em=(1.,.62,.28),es=t.add(K.val(t,'silk',.06),t.mul(t.a('Attribute',attribute_name='mk').outputs['Fac'],K.val(t,'mark'))))))
    import cv2; from kitshape import EMB; pc=P.reshape(-1,3); ins=lambda L_,a,z: cv2.pointPolygonTest((L_*100).astype('i4').astype('f4'),(float(a*106),float((z-HZ)*106)),False)>0; mk=np.array([ins(EMB[0],a,z) and not ins(EMB[1],a,z) for a,_,z in pc]).reshape(len(P),M); mk=np.concatenate([mk,np.zeros((len(E),M),bool)]); at=me.attributes.new('mk','FLOAT','POINT'); at.data.foreach_set('value',np.repeat(mk.ravel(),K5).astype('f4'))
    # dew: a drop where threads cross, more along the mark
    D=dewlist()
    K.D=D; K.bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); o=K.bpy.context.object; bv=np.array([v.co for v in o.data.vertices]); bf=np.array([p.vertices for p in o.data.polygons]); o.hide_render=True; o.location=(0,0,-90); nv=len(bv); K.BV=bv; me=K.bpy.data.meshes.new('dew'); F=(bf[None]+np.arange(len(D))[:,None,None]*nv).reshape(-1,3); me.vertices.add(nv*len(D)); me.loops.add(F.size); me.polygons.add(len(F)); me.loops.foreach_set('vertex_index',F.ravel().astype('i4')); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3,dtype='i4')); me.vertices.foreach_set('co',np.zeros(nv*len(D)*3,'f4')); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); K.DEW=me; K.DO=K.obj('dew',me,K.mat('dewm',col=(1,1,1),tr=1.,ro=0.,ior=1.33,em=(1.,.7,.4),es=.02))
    # the broken gate it hangs in
    st=K.stone('gate',a=(.010,.010,.012),b=(.060,.052,.050),ro=.52,scale=.11,bump=.8,vein=.55,dist=.10); r3=np.random.default_rng(9); nb=25
    for i in range(nb):
        a0=-.42+(pi+.84)*i/nb; a1=-.42+(pi+.84)*(i+1)/nb; ri,ro_=6.10+r3.uniform(-.05,.06),7.55+r3.uniform(-.14,.24); yy=.85+r3.uniform(-.08,.1); g_=.008
        v=[(rr*cos(a),y,rr*sin(a)) for y in (-yy,yy) for a,rr in ((a0+g_,ri),(a1-g_,ri),(a1-g_,ro_),(a0+g_,ro_))]; o=K.mesh('vs',v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],st); o.location=(0,0,HZ); bm=K.bmesh.new(); bm.from_mesh(o.data); K.bmesh.ops.recalc_face_normals(bm,faces=bm.faces); K.bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=3,use_grid_fill=True)
        for q_ in bm.verts: q_.co+=K.Vector(r3.normal(size=3)*.012)
        K.bmesh.ops.bevel(bm,geom=[e_ for e_ in bm.edges if len(e_.link_faces)==2 and e_.calc_face_angle(0)>.7],offset=.045,segments=2,affect='EDGES'); bm.to_mesh(o.data); bm.free(); K.sharp(o.data,40)
    fr_=K.ring('core',6.82,[(-.52,-.70),(.52,-.70),(.52,.70),(-.52,.70)],st,200,a0=-.42,a1=pi+.42); fr_.rotation_euler=(pi/2,0,0); fr_.location=(0,0,HZ)   # no daylight between the stones
    gm=K.gold('inl',ro=.25,scale=.6,age=.5)
    for y in (-.93,): o=K.ring('inl',6.84,K.rprof(.05,.04,.015),gm,200,a0=-.40,a1=pi+.40); o.rotation_euler=(pi/2,0,0); o.location=(0,y,HZ)
    for s in (-1,1):
        for k in range(5): h=1.12+r3.uniform(-.1,.12); o=K.box('pier',(1.75+r3.uniform(-.1,.15),1.9+r3.uniform(-.1,.12),h),st,.06,2); o.location=(s*6.35+r3.normal()*.04,r3.normal()*.04,4.35-k*1.12); o.rotation_euler=(0,0,r3.normal()*.02)
    gx=np.linspace(-1,1,260); gx=np.sign(gx)*np.abs(gx)**1.7*60; gy=np.r_[np.linspace(-34,-3,90),np.linspace(-2.8,9,70),np.linspace(9.4,14,20)]; X,Y=np.meshgrid(gx,gy); n1=K.fbm2((180,260),4,1.7,2)-.5; n2=K.fbm2((180,260),5,1.2,9)-.5; Z=n1*2.6+n2*.9-.35-np.clip(Y-7,0,9)**2*.55+np.clip(np.abs(X)-9,0,50)*.05; Z=Z*(1-.75*np.exp(-(X/7)**2-(Y/9)**2)); i=np.arange(X.size).reshape(X.shape); K.mesh('rock',np.stack([X,Y,Z],-1).reshape(-1,3),np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4),K.stone('rk',a=(.010,.010,.011),b=(.050,.044,.042),ro=.45,scale=.10,bump=.9,vein=.2,dist=.15,wet=.35),50)
    for L,(y,h,sd_) in enumerate(((90,17,1),(150,30,2),(240,52,3),(360,84,4))):   # ranges behind the cloud sea
        x=np.linspace(-420,420,700); q=np.random.default_rng(sd_); hh=sum(np.abs(np.sin(x*fr+q.uniform(0,6)))*am for fr,am in ((.011,.55),(.027,.30),(.061,.14),(.14,.06),(.33,.025))); hh=(hh-.2)*h-9; K.mesh('mt',np.r_[np.stack([x,0*x+y,hh],-1),np.stack([x,0*x+y,0*x-60],-1)],[(k,k+1,701+k,700+k) for k in range(699)],K.mat('mtm',col=(.012,.012,.016),ro=.9))
    # sky: storm, stars, dawn
    W=2048; az,el=np.meshgrid((np.arange(W)+.5)/W*2*pi-pi,(np.arange(W//2)+.5)/(W//2)*pi-pi/2); z=np.sin(el)[...,None]; cd=K.fbm2(az.shape,7,1.8,4,2.6)[...,None]; q=np.random.default_rng(1)
    storm=(np.array([.020,.024,.034])+np.array([.055,.058,.075])*np.clip(cd*2-.6,0,1)**1.5)*(1.1-.5*np.abs(z)); stars=np.zeros(az.shape+(3,),'f4'); ys=q.integers(W//4-40,W//2-8,3400); xs_=q.integers(0,W,3400); m=q.random(3400)**5; tint=np.array([[1,.86,.66]]) *(1-q.random((3400,1))*.0)+q.normal(size=(3400,1))*np.array([[-.10,0,.12]]); stars[ys,xs_]=np.clip(tint,0,2)*(m*9+.35)[:,None]; band=np.exp(-((np.sin(el)-.55-.35*np.sin(az+.6))/.20)**2)[...,None]*K.fbm2(az.shape,11,1.5,5)[...,None]**2
    clear=np.array([.008,.012,.024])+np.array([.020,.030,.050])*np.exp(-np.abs(z)*4)+band*np.array([.060,.050,.060]); sun=np.exp(-((az/.42)**2+((el-.015)/.20)**2))[...,None]; core=np.exp(-((az)**2+(el-.045)**2)/.0016)[...,None]
    dawn=np.array([.035,.045,.085])*np.clip(1.2-z,0,2)+np.array([.62,.17,.09])*np.exp(-np.abs(z-.02)*5.5)*np.exp(-(az/1.7)**2)[...,None]+sun*np.array([1.5,.60,.18])+core*np.array([26,15,6.]); dawn=dawn*(1-.55*np.clip(cd*2.2-.9,0,1)*np.clip(z*5,0,1))
    def img(nm,a): im=K.bpy.data.images.new(nm,W,W//2,float_buffer=True); im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(np.dstack([a,np.ones(az.shape)]).astype('f4').ravel()); im.pack(); return im
    I=[img('storm',storm),img('clear',clear),img('stars',stars),img('dawn',dawn)]
    def wf(t,x,y,z_):
        u=t.add(t.mul(t.m('ARCTAN2',x,y),1/(2*pi)),.5); v=t.add(t.mul(t.m('ARCSINE',z_),1/pi),.5); tx=lambda im,o:t.a('TexImage',{'Vector':t.a('CombineXYZ',{'X':t.add(u,o),'Y':v,'Z':0.}).outputs[0]},image=im).outputs[0]
        a=t.mix(K.val(t,'n1'),tx(I[0],K.val(t,'drift')),tx(I[1],0.)); st_=t.a('Mix',{},data_type='RGBA',blend_type='ADD'); st_.inputs[0].default_value=1.; t.l.new(a,st_.inputs[6]); sc=t.mix(K.val(t,'star'),(0,0,0),tx(I[2],K.val(t,'spin'))); t.l.new(sc,st_.inputs[7]); c=t.mix(K.val(t,'n2'),st_.outputs[2],tx(I[3],0.)); f2=t.a('Mix',{},data_type='RGBA',blend_type='ADD'); f2.inputs[0].default_value=1.; t.l.new(c,f2.inputs[6]); t.l.new(t.mix(K.val(t,'bolt'),(0,0,0),(.55,.62,.85)),f2.inputs[7]); return f2.outputs[2],f2.outputs[2]
    K.world(wf)
    K.SUN=K.sun('sun',(.02,-1,-.07),0,(1,.56,.26),.8); K.MOON=K.sun('moon',(.55,.62,-.60),0,(.55,.68,1.),1.5); K.KY=K.area('key',(-5,-9,11),(0,0,7),4,0,(1,.74,.46),6,glossy=True); K.RM=K.area('rim',(5.5,4,10.5),(0,0,7.4),3,0,(.60,.72,1.),6)
def pose(K,f):
    P,R=web(f); E,ER=extra(f); P=np.concatenate([P,E]); R=np.concatenate([R,ER]); d=np.gradient(P,axis=1); d/=np.linalg.norm(d,axis=2,keepdims=True)+1e-9; u=np.cross(d,[0,1.,.02]); u/=np.linalg.norm(u,axis=2,keepdims=True)+1e-9; v=np.cross(d,u); a=np.arange(5)/5*2*pi
    c=camera(f); sc=1. if c['foc'] else 1.25; V=P[:,:,None]+(R*sc)[:,:,None,None]*(u[:,:,None]*np.cos(a)[None,None,:,None]+v[:,:,None]*np.sin(a)[None,None,:,None]); K.WEB.vertices.foreach_set('co',V.astype('f4').ravel()); K.WEB.update()
    K.DO.hide_render=not 664<=f<752      # glass drops only up close; from afar dew is light
    if not K.DO.hide_render: q,s=dew(K.D,f); K.DEW.vertices.foreach_set('co',(q[:,None]+K.BV[None]*(s[:,None,None])*np.array([1,1,1.12])).astype('f4').ravel()); K.DEW.update()
    n=night(f); bolt=sum(a*(exp(-(f-k)/3.)+.7*exp(-abs(f-k-7)/1.5)) for k,a in FL if f>=k); K.setv('n1',nc(f)); K.setv('n2',nd(f)); K.setv('star',cl(n)*(1-cl((n-1)*1.4)) if f<790 else 0.); K.setv('spin',.16*ss(340,470,f)+.0002*f); K.setv('drift',-(f-900 if f>800 else f)*.0006); K.setv('bolt',min(bolt,1.4)*.8)
    K.SUN.data.energy=5.2*nd(f)**1.5; K.MOON.data.energy=.55*nc(f)*(1-nd(f))+.35*(1-nc(f))+5.5*bolt; mac=1 if c['foc'] else 0; x,z,_=track(f); q=np.array([x,-.2,z]); K.aim(K.KY,q+np.array([-3.4,-4.8,3.4]) if mac else np.array([-6,-11,12.]),q); K.KY.data.size=1.6 if mac else 4; K.KY.data.energy=(125 if mac else 620)*(1-.35*nd(f)); K.aim(K.RM,q+np.array([2.6,2.6,2.8]) if mac else np.array([5.5,5,12.]),q); K.RM.data.energy=(190 if mac else 620); K.RM.data.color=tuple(lerp((.55,.70,1.),(1.,.56,.26),nd(f)))
    K.setv('mark',3.2*ss(752,815,f)*(1-ss(836,878,f))); K.setv('silk',.05+.05*nd(f)+.25*(250<=f<340)+.10*(340<=f<552))
def dewlist():
    r2=np.random.default_rng(3); n=int(NJ*NR*1.05); return [(int(r2.integers(NR)),int(r2.integers(NJ)),float(r2.random()),float(r2.uniform(.40,1.)**2.0)) for _ in range(n)]
def dew(D,f):
    i,j,u,s=np.array(D).T; i=i.astype(int); r0=spr(i,j); i1=(i+1)%NR; r1=np.where(i+1<NR,spr(i+1,j),spr(0,j+1)); A=np.stack([np.cos(TH[i])*r0,0*r0,HZ+np.sin(TH[i])*r0],-1); B=np.stack([np.cos(TH[i1])*r1,0*r1,HZ+np.sin(TH[i1])*r1],-1); L=np.linalg.norm(B-A,axis=1); q=A*(1-u[:,None])+B*u[:,None]; d=-q+[0,0,HZ]; d/=np.linalg.norm(d,axis=1)[:,None]; g=4*u*(1-u)*L*.085; q=q+d*g[:,None]; q[:,2]-=g*.3+.01; fs=ss(552,640,f) if f>=552 else 1.; return sway(q,f),(.017+.030*s)*fs*(1-.6*ss(830,880,f) if f>800 else 1)
_u=np.random.default_rng(2); RN=2600; RP=_u.uniform(0,1,(RN,3)); RQ=_u.uniform(0,6.28,(RN,3))
_D=None
def look(f,x):
    n=night(f); fl=flash(f,FL,4); return dict(ex=1.45-.40*nd(f)+.30*fl,bloom=.6,thr=.9,tint=(1,.84,.68),streak=.30*nd(f)+.05)
def air(f,x):
    global _D
    n=night(f); d=nd(f); s=x.s; c=x.c; foc=c['foc']; st=1-nc(f)
    x.fog(.0022 if not foc else .00001,hfall=.17,h0=-2.5,far=900,noise=.0 if foc else .9,ns=.12,wind=(3+9*st,-.3),base=lerp(lerp((.050,.056,.075),(.030,.040,.062),nc(f)),(.20,.10,.085),d),glow=np.array([1.5,.62,.22])*d,dir=(0,1,.04),pw=7)
    if d>0 and s in 'GI': x.glow((0,120,8),9,np.array([.16,.075,.026])*d,cut=8)
    if gust(f)>.02:   # rain on the gale
        v=np.array([15.,3.,-17.]); b=np.array([15,15,13.]) if not foc else np.array([6,6,6.]); q=np.mod(RP*b+v*f/30*(1+.2*RP[:,:1])-c['p']+b/2,b)+c['p']-b/2; x.dust(q,q-v/30*.62*(1+.2*RP[:,:1]),np.outer(.5+.5*RP[:,1],[.62,.72,.95])*.55*gust(f)*(1+1.5*flash(f,FL,4)),np.full(RN,.0065 if not foc else .0035),foc=foc or 9,ap=.02 if foc else 0,bias=.02,mind=1.0 if not foc else .5)
    else:
        b=np.array([16,14,12.]); m=RP[:700]*b+np.array([.16,.05,.07])*f/30; m=np.mod(m-c['p']+b/2,b)+c['p']-b/2; x.dust(m,m-np.array([.16,.05,.07])/30,np.outer(.2+.8*RP[:700,0]**3,lerp((.5,.6,.9),(1.,.62,.30),d))*(.10+1.15*d),.009*(.5+RP[:700,1]),foc=foc or 9,ap=.03,bias=.05,mind=.9 if foc else 4.)
    if (f>=552 and d>.1):   # sun caught in the dew
        if _D is None:
            _D=dewlist()
        q,sz=dew(_D,f); q0,_=dew(_D,f-1); k=np.arange(len(q)); tw=np.clip(np.sin(k*7.77+f*.06*(1+(k%5)*.3)+c['p'][0]*1.7),0,1)**4; from kitshape import EMB; import cv2
        h=np.array([[cv2.pointPolygonTest((EMB[0]*100).astype('i4'),(float(a*108),float((z-HZ)*108-5)),False)>0 and cv2.pointPolygonTest((EMB[1]*100).astype('i4'),(float(a*108),float((z-HZ)*108-5)),False)<0 for a,_,z in q]])[0]; mk=ss(752,815,f)*(1-ss(842,885,f)); q=q-[0,.05,0]; q0=q0-[0,.05,0]
        x.dust(q,q0,np.outer(((.10 if foc else .34)+2.4*tw)*(1-.75*mk*(~h))+mk*h*1.5,[1.,.60,.26])*d*(.8 if not foc else .30),sz*(.62 if not foc else .5)*(1+.35*mk*h),foc=foc or 10,ap=.05 if foc else 0,bias=.12)
CAPEND=[84, 184, 288, 336, 430, 548, 700, 820]  # a caption never clears before the voice does, and does not hang long after it
CAPS=[(c[0],c[1],e,*c[3:]) for c,e in zip(CAPS,CAPEND)]
