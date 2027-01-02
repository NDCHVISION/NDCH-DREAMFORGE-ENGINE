import sys;sys.path.insert(0,'..')
from snd import *
from tl import *
N=int(END*SR);T=np.arange(N)/SR;rng=np.random.default_rng(3)
vo=voice(ld('NDCH_034_RUN_narration.mp3',VAF),L,N);tk=talk(vo)
M=ld('/home/claude/hub-frames/reels/express/music/NDCH_034_RUN/chosen.mp3');o=.07
r=[np.sqrt((M[int((o+k*b)*SR):int((o+(k+4)*b)*SR)]**2).mean()) for k in range(0,76,4)];print([round(x,3) for x in r])
mu=np.zeros((N,2))
def lay(k0,k1,src,g,fi=.006,fo=.02,low=None):
    i,j=int(K(k0)*SR),min(N,int(K(k1)*SR));s=int((o+src*b)*SR);x=M[s:s+j-i].copy()
    if low:x=lp(x,low)
    n=len(x);t=np.arange(n)/SR;mu[i:i+n]+=x*(g*np.clip(t/fi,0,1)*np.clip((n/SR-t)/fo,0,1))[:,None]
top=int(np.argmax(r[6:13])+6)*4;print('drop from beat',top)
lay(0,7,top,.55,fi=.002,fo=.006)            # the copy: the song goes underwater, then nothing
lay(10,14,8,.40);lay(14,19,12,.42,low=900,fo=.5)
lay(24,40.35,top+(-44)%16-4 if False else top,.55,fo=.004)
mu*=.62*(1-.60*tk)[:,None]
def st(x):return np.stack([x,x],1) if x.ndim==1 else x
def chuff(d=.10,g=1.):
    n=int(.3*SR);t=np.arange(n)/SR;x=rng.normal(0,1,(n,2));y=bp(x,170,1500);y/=y.std();h=bp(x,2200,6500);h/=h.std()
    return (y*(np.exp(-t/d)*np.clip(t/.006,0,1))[:,None]+.28*h*np.exp(-t/(d*.4))[:,None]*np.clip(t/.004,0,1)[:,None])*g
def clink(f=1,d=.05):
    n=int(.4*SR);t=np.arange(n)/SR;return st(sum(a*np.sin(2*np.pi*p*f*t+i)*np.exp(-t/(d*q)) for i,(p,a,q) in enumerate([(1240,1,1),(1985,.7,.8),(3120,.5,.6),(4470,.3,.4)]))*np.clip(t/.0008,0,1))
def knock():
    n=int(.25*SR);t=np.arange(n)/SR;return st(np.sin(2*np.pi*(118*t-90*t*t))*np.exp(-t/.05)+.5*np.sin(2*np.pi*331*t)*np.exp(-t/.018))
fx=np.zeros((N,2))
def engine(k0,k1,g):                     # one turn a beat: push, return, pin
    k=k0
    while k<k1-.01:
        t=K(k);add(fx,knock(),t,.15*g);add(fx,chuff(.085),t+.01,.040*g);add(fx,chuff(.05),t+b*.5,.022*g);add(fx,clink(1+.01*rng.normal()),t+b*.25,.010*g);add(fx,clink(.83),t+b*.75,.007*g);k+=1
    i,j=int(K(k0)*SR),min(N,int(K(k1)*SR));x=bp(rng.normal(0,1,(j-i,2)),90,520);x/=x.std();tt=np.arange(j-i)/SR;fx[i:j]+=x*(.020*g*(1+.5*np.cos(2*np.pi*tt/b)))[:,None]*np.clip((j-i-np.arange(j-i))/200,0,1)[:,None]
engine(0,7,2.5);engine(24,34.5,2.3);engine(36.3,41,2.0);engine(41,41.5,1.2)
# the iron turns to clay: the running dies under a dry crust that spreads over it
i,j=int((K(4)+.12)*SR),int(K(7)*SR);n=j-i;u=np.linspace(0,1,n);fx[i:j]*=(1-.80*u**1.4)[:,None]
cr=(rng.random(n)<(40+150*np.sin(np.pi*u))/SR)*rng.uniform(.2,1,n);cr=bp(np.stack([cr*(1-u),cr*u],1)*2+1e-9*rng.normal(0,1,(n,2)),500,3800);cr/=np.abs(cr).max();gr=bp(rng.normal(0,1,(n,2)),220,1100);gr/=gr.std();fx[i:j]+=cr*.16+gr*(.014*np.sin(np.pi*u)**.7)[:,None]
def heave(d):                            # two hands start a heavy wheel
    n=int(d*SR);t=np.linspace(0,1,n);x=bp(rng.normal(0,1,(n,2)),110,620);x/=x.std();a=np.sin(2*np.pi*np.cumsum(5+22*t**1.5)/SR);return x*((.35+.65*np.clip(a,0,1)**2)*np.sin(np.pi*t**.7)**.6)[:,None]
add(fx,heave(K(2)),0,.030);add(fx,heave(K(38)-K(36.3)),K(36.3),.045);add(fx,knock(),K(36.3)+.03,.3);add(fx,clink(.42,.012),K(34.5),.10);add(fx,clink(.5,.03),K(38),.05)
def stop():                              # the shaft binds: one dry scrape and a seized knock
    n=int(.22*SR);t=np.arange(n)/SR;x=bp(rng.normal(0,1,(n,2)),900,2600);x/=x.std();return x*(np.exp(-t/.05)*(.5+.5*np.sign(np.sin(2*np.pi*38*t))))[:,None]
add(fx,stop(),K(7)-.03,.16);add(fx,knock(),K(7),.5)
for k in range(10,14):add(fx,knock(),K(k),.42);add(fx,clink(.5,.02),K(k),.07)    # dead copies set down one after another
for k in(14,15.2,16.6,17.8):add(fx,clink(.42,.012),K(k),.14);add(fx,knock(),K(k),.24)
p0=int(K(14)*SR);p1=int(K(24)*SR);tt=np.arange(p1-p0)/SR;mu[p0:p1]+=st(np.sin(2*np.pi*55*tt)*(.016*(.55+.45*np.cos(2*np.pi*tt/b)))*np.clip(tt/.3,0,1)*np.clip((tt[-1]-tt)/.02,0,1))
# mold: the body drains away as air through a small hole
i,j=int(K(20)*SR),int(K(23.4)*SR);x=bp(rng.normal(0,1,(j-i,2)),1500,4200);x/=x.std();u=np.linspace(0,1,j-i);fx[i:j]+=x*(.010*np.sin(np.pi*u)**1.5)[:,None]
# dive: wheel sound closes into the bore, then opens
ir=rng.normal(0,1,(int(.5*SR),2))*np.exp(-np.arange(int(.5*SR))/SR/.09)[:,None];ir/=np.sqrt((ir**2).sum(0));wet=np.stack([fftconvolve(fx[:,c],ir[:,c])[:N] for c in(0,1)],1)
w=np.interp(T,[K(4),K(4)+.01,K(7)-.01,K(7),K(10),K(23.9),K(24),K(27),K(28.8),K(29.2)],[.18,.3,.3,.15,.2,.2,.14,.14,.7,.14])[:,None];fx=fx+wet*w
gate=np.interp(T,[K(7)+.28,K(7)+.45,K(10)-.02,K(10)-.005],[1,0,0,1])[:,None];fx*=gate;mu*=gate
dk=np.interp(T,[K(24),K(24.3),K(40.7),K(40.8)],[1,.66,.66,1])[:,None];mu*=dk;fx*=dk
lay2=int(K(40.9)*SR);n=N-lay2;t=np.arange(n)/SR;mu[lay2:]+=lp(M[int((o+32*b)*SR):int((o+32*b)*SR)+n],180)*(1.3*np.exp(-t/.9)*np.clip((n/SR-t)/.05,0,1))[:,None]
n=int(1.6*SR);t=np.arange(n)/SR;add(mu,st(np.sin(2*np.pi*(55*t-8*t*t))*np.exp(-t/.5)*np.clip(t/.004,0,1)),19.0,.19);add(fx,knock(),19.0,.48);add(fx,clink(.33,.06),19.0,.16);add(fx,clink(.36,.02),K(24)+.10,.16);add(fx,clink(.40,.02),K(24)+.52,.13)     # spanner on the nut
m0=np.zeros_like(mu);lead_in(m0,M,o+(top+4)*b,END,K(40.9),.50,xf=.12);mu+=m0;add(fx,heave(K(44.5)-K(41.5)),K(41.5),.035);fx[:1]*=1
fx*=np.interp(T,[K(10),K(10.1),K(40),K(40.5)],[1,1.4,1.4,1])[:,None]
mix=vo+mu+fx;q=lambda x,a,c:round(20*np.log10(x[int(a*SR):int(c*SR)].std()+1e-9),1)
for a,c in((0,1.8),(2,3.1),(3.8,4.6),(4.7,6.4),(6.6,8.7),(9,10.8),(11.2,13),(13.5,16.9),(17.8,19),(19.2,20.4)):print(a,c,'vo',q(vo,a,c),'mu',q(mu,a,c),'fx',q(fx,a,c))
CA,CB=K(14)+.07,K(19)+.07
def splice(x):
    i,j=int(CA*SR),int(CB*SR);f=int(.03*SR);w=np.linspace(0,1,f)[:,None];y=np.concatenate([x[:i],x[j:]]);y[i:i+f]=x[i:i+f]*(1-w)+x[j:j+f]*w;return y
A=lambda l,a,c:(L[l][0]+a-L[l][1],L[l][0]+c-L[l][1])
R=[("Someone copied",*A(0,0,.8)),("your work.",*A(0,.8,1.44)),("Perfect copy.",*A(1,2.16,3.0)),("*Dead* engine.",*A(2,3.72,4.45)),("They copied everything",*A(3,6.54,7.46)),("they could see.",*A(3,7.46,8.33)),("A mold takes",*A(6,16.5,17.68)),("the shape.",*A(6,17.68,18.25)),("Not the work",*A(7,18.98,19.64)),("that keeps it *turning.*",A(7,19.64,0)[0],12.72),("Run your mind.",*A(8,23.2,23.95)),("Run your systems.",*A(9,24.5,25.4)),("Build the next one.",*A(10,25.96,26.88)),("And let them *copy.*",*A(11,28.48,29.42))]
D=K(19)-K(14);R=[(s,a-D,c-D) if a>K(14) else (s,a,min(c,K(14)+.05)) for s,a,c in R]
ts=lambda t:f"0:00:{t:05.2f}"
ass(R,'c.ass',title('RUN',R[-1][2]+.25,END-D).replace('fs76','fs104').replace('pos(371,154)','pos(374,190)'))
if len(sys.argv)>1:master(splice(mix),splice(vo),'plateT.mp4','c.ass',sys.argv[1],END-D)
