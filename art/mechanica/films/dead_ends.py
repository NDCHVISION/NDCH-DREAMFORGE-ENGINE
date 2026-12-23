"""DEAD ENDS: a real maze (depth-first), three real dead ends, and the NDCH mark laid in gold under all of it."""
from clock import *
TITLE='DEAD ENDS'; BLEND=14; ZSOFT=dict(A=2,B=2,C=2,H=1.2); SHUT=dict(A=.17,B=.17,C=.17)
NC=75; CS=2.4; HW=NC*CS/2; WH=4.3; WT=.42
def _maze():
    r=np.random.default_rng(21); vis=np.zeros((NC,NC),bool); link=set(); st=[(37,0)]; vis[37,0]=True
    while st:
        i,j=st[-1]; n=[(i+a,j+b) for a,b in ((1,0),(-1,0),(0,1),(0,-1)) if 0<=i+a<NC and 0<=j+b<NC and not vis[i+a,j+b]]
        if not n: st.pop(); continue
        prev=st[-2] if len(st)>1 else None; w=np.array([2.0 if prev and (q[0]-i,q[1]-j)==(i-prev[0],j-prev[1]) else 1. for q in n]); q=n[r.choice(len(n),p=w/w.sum())]; vis[q]=True; link.add(((i,j),q)); link.add((q,(i,j))); st.append(q)
    return link
LINK=_maze()
def nb(c): return [(c[0]+a,c[1]+b) for a,b in ((1,0),(-1,0),(0,1),(0,-1)) if (c,(c[0]+a,c[1]+b)) in LINK]
def xy(c): return np.array([(c[0]+.5)*CS-HW,(c[1]+.5)*CS-HW])
def _runs():
    """longest twisty walks that end at a dead end, near the middle of the maze"""
    out=[]
    for e in [(i,j) for i in range(NC) for j in range(NC) if len(nb((i,j)))==1]:
        p=[e]; prev=None
        while len(p)<19:
            n=[q for q in nb(p[-1]) if q!=prev]
            if not n: break
            prev=p[-1]; n.sort(key=lambda q:(len(nb(q))==1,(q[0]*7+q[1]*13)%5)); p.append(n[0])
        if len(p)<19 or np.hypot(*xy(e))>30: continue
        p=p[::-1]; d=[(b[0]-a[0],b[1]-a[1]) for a,b in zip(p,p[1:])]; turns=sum(a!=b for a,b in zip(d,d[1:])); last=0
        for a in d[::-1]:
            if a==d[-1]: last+=1
            else: break
        out.append((-abs(turns-3)*1.5-abs(last-3)*1.5,p))
    out.sort(key=lambda q:-q[0]); sel=[]
    for s,p in out:
        if all(len(set(p)&set(q))<4 for q in sel): sel.append(p)
        if len(sel)==4: break
    return sel
RUN=_runs()
def _smooth(p):
    P=np.array([xy(c) for c in p]); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; s=np.linspace(0,d[-1],900); X=np.stack([np.interp(s,d,P[:,k]) for k in (0,1)],1); w=int(900*1.15/d[-1]); k=np.exp(-.5*(np.arange(-3*w,3*w+1)/w)**2); k/=k.sum()
    Y=np.pad(X,((3*w,3*w),(0,0)),mode='edge'); return np.stack([np.convolve(Y[:,i],k,'valid') for i in (0,1)],1),d[-1]
PATH=[_smooth(p) for p in RUN]
def at(n,s):
    P,Ln=PATH[n]; u=cl(s/Ln,0,1)*(len(P)-1); i=min(int(u),len(P)-2); return P[i]*(1-(u-i))+P[i+1]*(u-i)
SHOTS=[('A',-14,68),('B',68,142),('C',142,216),('D',216,304),('E',304,404),('F',404,512),('G',512,620),('H',620,716),('I',716,900)]
HITS=[(62,.9),(136,.9),(210,1.1)]; IGN=548
CAPS=[(['Another','*wall.*'],0,66),(['Another','*wrong turn.*'],80,150),(['You counted every one','as time *lost.*'],176,292),(['So','*climb.*'],316,396),(['Every dead end','drew a *line.*'],424,520),(["Look what you've",'been *drawing.*'],556,690),(['Keep','*walking.*'],734,868)]
def run(n,f,a,hit):
    """sprint, then the wall: covers the last stretch of run n and stops hard at frame hit"""
    P,Ln=PATH[n]; v=13.5; dt=(hit-f)/30; D=.62
    s=Ln-D-v*dt if f<hit else Ln-D+.10*sin(min((f-hit)/5,pi))*-1
    g=1. if f<hit else max(0,1-(f-hit)/4); st=f*2*pi*2.9/30
    p=at(n,s); q=at(n,s+2.6); d=q-p; 
    if np.hypot(*d)<.8: e=at(n,Ln)-at(n,Ln-.8); d=e/np.hypot(*e)*2.
    d2=at(n,s+4.2)-at(n,s+1.0); turn=float(np.cross(np.r_[d/np.hypot(*d),0],np.r_[d2/(np.hypot(*d2)+1e-6),0])[2]); k=kicks(f,HITS,5)
    sd=np.array([d[1],-d[0]])/np.hypot(*d); z=1.62+g*.075*abs(sin(st/2)); p3=np.r_[p+sd*g*.05*sin(st/2),z]; t3=np.r_[p+d,z-.10+g*.05*sin(st)]
    return C(p3+k*.10,t3+k*.22,21,-.30*turn*g+.022*g*sin(st/2)+k[0]*.03)
END=xy(RUN[2][-1])
def camera(f):
    if f>=886: return camera(f-900)   # the dive has already become the opening shot
    s,a,b=shot(SHOTS,f); t=(f-a)/(b-a); w=wob(f,3); e=.5*t+.5*ss(0,1,t)
    if s=='A':   # dropped into it from above, then the wall
        c=run(0,max(f,-14),a,62); h=1-ss(-34,15,f)
        if h<=0: return c
        fw=c['t']-c['p']; fw/=np.linalg.norm(fw); p=c['p']+np.array([-fw[0]*14,-fw[1]*14,74.])*h; d=fw*(1-h)**1.5+np.array([fw[0]*.25,fw[1]*.25,-1.])*min(1,h*1.6); return C(p,p+d*4,21+4*h,c['roll']*(1-h))
    if s=='B': return run(1,f,a,136)
    if s=='C': return run(2,f,a,210)
    dr=at(2,PATH[2][1])-at(2,PATH[2][1]-1.); dr/=np.hypot(*dr)
    if s=='D':   # facing the wall, breath, then the eyes go up
        up=ss(.42,1.,t); p=np.r_[END-dr*(.55+1.0*sm(0,.4,t)),1.55]; h=np.r_[dr,-.18]*(1-up)+np.r_[dr*.42,1.]*up; return C(p+w*.02,p+h*3+w*.05,21,.05*sin(t*5)*(1-up))
    if s=='E':
        e=t**2.3; z=1.7+46*e; p=np.r_[END-dr*(1.55-1.85*sm(0,.4,t)),z]; h=np.r_[dr*(.42+.0*t),1.]*(1-ss(.0,.42,t))+np.r_[dr*.9,-1.]*ss(.0,.42,t); h=h+np.r_[0,0,-1.2]*ss(.45,1,t); q=p+h*4; return C(p+w*.02,q,21+5*t,.3*t)
    if s=='F': an=-.9+1.0*e; R=34-4*e; return C(np.array([R*sin(an),-R*cos(an),15+9*e])+w*.1,(3*sin(an),-3*cos(an),-3),27,.05)
    if s=='G': return C(np.array([0,-26*(1-ss(0,.8,t))-19*ss(0,.8,t),72+52*ss(0,.85,t)])+w*[0,.1,.1],(0,-16*ss(0,.8,t),0),30,.0)
    if s=='H': an=-.62+.75*e; R=86-10*e; return C(np.array([R*sin(an),-R*cos(an)-6,62+16*e])+w*.08,(0,-3-3*e,0),30,.05-.08*e)   # walk around the whole drawing, never away from it
    c0=camera(-14); u=ss(.42,170/184,t); hi=np.array([0,-14+4*t,134.-40*sm(0,.62,t)])+w*.1; p=hi*(1-u)+c0['p']*u; d0=(c0['t']-c0['p'])/4; d=np.array([0.,.02,-1.])*(1-u)+d0*u; return C(p,p+d*4,30-(30-c0['lens'])*u,c0['roll']*u+.16*(1-sm(0,.5,t)))
def ignite(f): return sm(IGN,IGN+36,f)*(1-sm(838,886,f))
def glowf(f): return .10+.22*sm(330,470,f)*(1-sm(838,890,f))+1.1*ignite(f)
def _mask():
    import cv2,os,importlib
    n=2048; s=NC*CS; k=66/8.
    from kitshape import EMB
    a=np.zeros((n,n),'u1'); f=lambda P:np.round(((P*k)/s+.5)*n*16).astype(int); cv2.fillPoly(a,[f(EMB[0])],255,cv2.LINE_AA,4); cv2.fillPoly(a,[f(EMB[1])],0,cv2.LINE_AA,4)
    d=cv2.distanceTransform((a>127).astype('u1'),cv2.DIST_L2,5)*s/n; rim=np.exp(-((d-.75)/.22)**2)*(a>127); soft=cv2.GaussianBlur(a.astype('f4')/255,(0,0),14); return np.dstack([a.astype('f4')/255,rim,soft])
def torches():
    """one at every dead end near a run, and along long straights"""
    T=[]
    for i in range(NC):
        for j in range(NC):
            c=(i,j); n=nb(c); 
            if len(n)==1 or (i*31+j*17)%3==0:
                w=[q for q in ((1,0),(-1,0),(0,1),(0,-1)) if (i+q[0],j+q[1]) not in n]
                if w:
                    q=w[(i*5+j*3)%len(w)]
                    if len(n)==1: o=(i-n[0][0],j-n[0][1]); w2=[a for a in w if a!=o]; q=w2[(i+j)%len(w2)] if w2 else q
                    T.append((np.r_[xy(c)+np.array(q)*(CS/2-WT/2-.16),2.55],q))
    return T
TOR=torches()
def build(K):
    M=_mask(); im=K.bpy.data.images.new('mask',2048,2048,float_buffer=True); im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(np.dstack([M,np.ones((2048,2048),'f4')]).astype('f4').ravel()); im.pack()
    def mk(t):
        p=t.xyz(t.pos(True)); s=NC*CS; v=t.a('CombineXYZ',{'X':t.add(t.mul(p[0],1/s),.5),'Y':t.add(t.mul(p[1],1/s),.5),'Z':0.}).outputs[0]; q=t.a('SeparateColor',{'Color':t.a('TexImage',{'Vector':v},image=im,extension='CLIP').outputs[0]}).outputs; return q,p
    def floor(t):
        q,p=mk(t); P=t.pos(True); a=t.tex(P,.11); b=t.tex(P,.53,(.4,.2,.6)); c_=t.tex(P,1.9,(.1,.8,.3)); g=K.val(t,'G',.2)
        # flagstones
        fx=t.m('ABSOLUTE',t.m('SUBTRACT',t.m('FRACT',t.mul(p[0],1/1.2)),.5)); fy=t.m('ABSOLUTE',t.m('SUBTRACT',t.m('FRACT',t.mul(p[1],1/1.2)),.5)); jt=t.ramp(t.m('MAXIMUM',fx,fy),.478,.494)
        st=t.mix(t.ramp(b[2],.3,.75),(.010,.009,.010),(.050,.042,.040)); st=t.mix(jt,st,(.003,.003,.003)); wet=t.ramp(t.add(a[1],t.mul(b[2],.3)),.52,.76)
        gm=t.mul(q[0],t.inv(t.mul(jt,.8))); c=t.mix(gm,st,(.95,.58,.20)); wr=t.ramp(b[1],.2,.8)
        ro=t.m('MAXIMUM',.045,t.m('SUBTRACT',t.add(.42,t.mul(c_[2],.25)),t.mul(wet,.55))); h=t.add(t.mul(b[2],.5),t.add(t.mul(c_[2],.25),t.mul(jt,-1.1)))
        es=t.mul(g,t.add(t.mul(t.mul(q[0],t.add(.25,t.mul(wr,.75))),t.add(.35,t.mul(jt,1.2))),t.mul(q[1],2.4)))
        return dict(col=c,met=t.mul(gm,.9),ro=ro,nor=t.bump(h,t.m('SUBTRACT',.5,t.mul(wet,.42)),.05),em=(1.,.47,.12),es=t.mul(es,1.35))
    def wall(t):
        q,p=mk(t); P=t.pos(True); a=t.tex(P,.13,(.2,.6,.1)); b=t.tex(P,.61); c_=t.tex(P,2.3,(.3,.3,.7)); g=K.val(t,'G',.2)
        zc=t.m('FRACT',t.mul(p[2],1/.86)); row=t.m('FLOOR',t.mul(p[2],1/.86)); u=t.m('FRACT',t.add(t.mul(t.add(p[0],p[1]),1/1.7),t.mul(row,.5))); j=t.m('MAXIMUM',t.ramp(t.m('ABSOLUTE',t.m('SUBTRACT',zc,.5)),.462,.492),t.ramp(t.m('ABSOLUTE',t.m('SUBTRACT',u,.5)),.482,.495))
        c=t.mix(t.ramp(t.add(t.mul(b[2],.6),t.mul(c_[2],.4)),.3,.72),(.014,.012,.013),(.085,.068,.062)); c=t.mix(t.mul(a[0],.75),c,(.60,.34,.13)); c=t.mix(j,c,(.004,.004,.004))
        cap=t.ramp(p[2],WH-.10,WH-.02); c=t.mix(t.mul(cap,.6),c,(.12,.08,.055))
        lum=t.mul(t.mul(q[2],t.m('EXPONENT',t.mul(p[2],-.75))),g); h=t.add(t.add(t.mul(b[2],.55),t.mul(c_[2],.22)),t.mul(j,-1.0))
        return dict(col=c,met=t.mul(a[0],.5),ro=t.add(.38,t.mul(c_[2],.35)),nor=t.bump(h,.55,.06),em=t.mix(b[2],(.55,.18,.03),(1.,.46,.13)),es=t.mul(lum,.42))
    K.mesh('floor',[(-400,-400,0),(400,-400,0),(400,400,0),(-400,400,0)],[(0,1,2,3)],K.mat('floor',floor)); wm=K.mat('wall',wall)
    seg=[]
    for ax in (0,1):   # merge straight wall runs
        for a in range(NC+1):
            r0=None
            for b in range(NC+1):
                c1=(a-1,b) if ax==0 else (b,a-1); c2=(a,b) if ax==0 else (b,a); on=b<NC and (a in(0,NC) or (c1,c2) not in LINK)
                if on and r0 is None: r0=b
                if not on and r0 is not None: seg.append((ax,a,r0,b)); r0=None
    bm=K.bmesh.new()
    for ax,a,u,v in seg:
        L=(v-u)*CS+WT+(.004 if ax else 0); c=(a*CS-HW,(u+v)/2*CS-HW) if ax==0 else ((u+v)/2*CS-HW,a*CS-HW); hz=WH-(.006 if ax else 0); s=(WT,L,hz) if ax==0 else (L,WT-.004,hz); e0=len(bm.verts); K.bmesh.ops.create_cube(bm,size=1.); bm.verts.ensure_lookup_table()
        for q in bm.verts[e0:]: q.co=(q.co.x*s[0]+c[0],q.co.y*s[1]+c[1],(q.co.z+.5)*s[2])
    K.bmesh.ops.bevel(bm,geom=[e for e in bm.edges if e.calc_length()>0],offset=.045,segments=2,affect='EDGES'); me=K.bpy.data.meshes.new('walls'); bm.to_mesh(me); bm.free(); K.sharp(me,30); K.obj('walls',me,wm)
    # someone has been counting: tally marks cut into the third dead end
    ch=K.mat('chalk',col=(.62,.56,.46),ro=.9); r=np.random.default_rng(2); d=(at(2,PATH[2][1])-at(2,PATH[2][1]-1.)); d/=np.hypot(*d); sd=np.array([-d[1],d[0]]); w0=END+d*(CS/2-WT/2+.003)
    for row in range(5):
        for g in range(4):
            if row*4+g>17: break
            for m in range(5):
                u=(g-1.5)*.46+(m-1.5)*.075; z=2.72-row*.36
                if m<4: a=(u+r.normal()*.008,z+.12+r.normal()*.012); b=(u+r.normal()*.012,z-.12+r.normal()*.015)
                else: a=((g-1.5)*.46-.17,z-.07+r.normal()*.02); b=((g-1.5)*.46+.17,z+.08+r.normal()*.02)
                n=7; P=[np.r_[w0+sd*(a[0]+(b[0]-a[0])*i/n+r.normal()*.003),a[1]+(b[1]-a[1])*i/n] for i in range(n+1)]; K.tube('tally',P,.0085,ch,res=1,rad=r.uniform(.25,1.15,n+1))
    ir=K.mat('iron',col=(.02,.017,.015),met=1.,ro=.42); fl=K.emit('flame',(1.,.40,.08),26.); cup=[(.001,-.34),(.02,-.33),(.03,-.1),(.10,-.02),(.115,.03),(.095,.03),(.08,-.01),(.001,-.01)]
    a=K.lathe('cup',cup,ir,20,0); b=K.lathe('flame',[(.001,-.02),(.052,.02),(.060,.07),(.040,.15),(.014,.23),(.001,.27)],fl,12,0); near=[t for t in TOR if min(np.hypot(*(PATH[n][0]-t[0][:2]).T).min() for n in range(3))<9]; K.FL=[]
    for i,(p,q) in enumerate(near):
        for src in (a,b): o=src.copy(); K.COL.objects.link(o); o.location=p; src is b and K.FL.append((o,i))
    a.location=b.location=(0,0,-50); K.TL=[K.point(f't{i}',(0,0,0),0,(1,.40,.12),.10) for i in range(9)]
    def sky(az,el):
        c=K.fbm2(az.shape,8,1.9,3,2.4)[...,None]; z=np.sin(el)[...,None]; pl=np.clip((np.abs(z)-.72)/.22,0,1); c=c*(1-pl)+.42*pl; return (np.array([.020,.010,.018])+np.array([.26,.045,.030])*np.exp(-np.abs(z)*3.2))*(.35+1.3*c)
    K.bakeworld(sky); K.sun('moon',(.45,.55,-.62),1.3,(.70,.52,.80),3.)
def tw(p,f): h=float((p[0]*12.9+p[1]*78.2)%6.28); return 1+.16*sin(f*.61+h)+.12*sin(f*1.13+h*2)+.08*sin(f*2.07+h*3)
def pose(K,f):
    K.setv('G',glowf(f)); c=camera(f)['p']; T=sorted(TOR,key=lambda t:np.linalg.norm(t[0]-c))[:9]; far=np.linalg.norm(T[-1][0]-c) if c[2]<9 else 1e9
    for l,(p,q) in zip(K.TL,T): d=np.linalg.norm(p-c); l.location=p+np.array([-q[0]*.12,-q[1]*.12,.12]); l.data.energy=0 if c[2]>14 else 210*tw(p,f)*(1-sm(.72,1.,d/far))*(1-sm(6,14,c[2]))
    for o,i in K.FL: k=tw(o.location,f); o.scale=(1.05-.1*k,1.05-.1*k,.55+.5*k)
_r=np.random.default_rng(6); EN=9000; EP=_r.uniform(0,1,(EN,3)); EQ=_r.uniform(0,6.28,(EN,3))
def embers(f,c,R):
    """drifting embers in a box that wraps around the camera"""
    b=np.array([R,R,R*.6]); q=EP*b+np.array([.6,.3,1.1])*f/30*(.5+EP[:,:1])+.25*np.sin(EQ+f/30*np.array([1.7,1.3,.9])); return np.mod(q-c+b/2,b)+c-b/2
def look(f,x):
    fl=flash(f,HITS,4); ig=exp(-abs(f-IGN-10)/9.) if f>IGN else 0; lo=1-sm(5,16,x.c['p'][2]); return dict(ex=((1.75 if x.s=='F' else 1.4 if x.s in 'EH' else 1.25)+.75*lo*(x.s!='F'))*(1-.35*fl)+.35*ig+(1.1*(1-lo)*(1-ignite(f)) if x.s in 'AI' else 0),bloom=.6+.3*ig,thr=.9,ca=.0013+.005*min(fl,1),streak=.2)
def air(f,x):
    c=x.c['p']; hi=sm(5,30,c[2]); g=glowf(f)
    x.fog(.026*(1-hi)+.0035*hi,hfall=.22*(1-hi)+.10*hi,far=260,noise=.9,ns=2.2*(1-hi)+.5*hi,wind=(1.4,-.2),base=np.array([.052,.022,.018])*(1-hi)+np.array([.060,.024,.020])*hi,glow=(.10,.03,.02),dir=(0,1,.1),pw=2)
    if c[2]<14:
        for p,q in sorted(TOR,key=lambda t:np.linalg.norm(t[0]-c))[:9]:
            d=np.linalg.norm(p-c); fw=(x.c['t']-c); 
            if np.dot(p-c,fw)>-1.5: x.glow(p+[0,0,.1],.16,np.array([.42,.15,.035])*tw(p,f)*(1-sm(10,16,d)),cut=11)
    R=16 if c[2]<9 else 60+c[2]*.4; ctr=c if c[2]<9 else np.array([0,0,12.]); q=embers(f,ctr,R); q0=embers(f-1,ctr,R); k=(np.abs(q-q0).max(1)<1)&(q[:,2]>0); n=3600 if c[2]>9 else 900; k[n:]=False
    a=.35+.65*np.abs(np.sin(EQ[:,0]+f*.11)); x.dust(q[k],q0[k],np.outer(a[k]*(1.3 if c[2]<9 else .4+1.5*ignite(f)),[1.5,.55,.14]),(.006+.007*EP[k,0])*(1 if c[2]<9 else 3.0),foc=6,ap=.008 if c[2]<9 else 0,bias=.05,mind=1.6)
CAPEND=[66, 150, 292, 396, 520, 690, 816]  # a caption never clears before the voice does, and does not hang long after it
CAPS=[(c[0],c[1],e,*c[3:]) for c,e in zip(CAPS,CAPEND)]
