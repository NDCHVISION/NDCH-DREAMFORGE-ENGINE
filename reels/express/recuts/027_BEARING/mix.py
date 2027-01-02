import sys;sys.path.insert(0,'..')
from snd import *
from tl import *
N=int(END*SR);T=np.arange(N)/SR;rng=np.random.default_rng(11)
vo=voice(ld('NDCH_033_BEARING_narration.mp3',VAF),L,N);tk=talk(vo)
M=ld('/home/claude/hub-frames/reels/express/music/NDCH_033_BEARING/chosen.mp3')
mu=np.zeros((N,2))
def lay(a,z,src,g,fi=.01,fo=.05,low=None):
    i,j=int(a*SR),min(N,int(z*SR));s=int(src*SR);x=M[s:s+j-i].copy()
    if low:x=lp(x,low)
    n=len(x);t=np.arange(n)/SR;mu[i:i+n]+=x*(g*np.clip(t/fi,0,1)*np.clip((n/SR-t)/fo,0,1))[:,None]
lay(0,K(8.6),4.27,1.0,fo=.5)                       # bed
lay(K(13),SNAP-.10,5.69,.9,fi=.8,fo=.03,low=500)   # a held breath before the break
# the song's loudest hit lands on the break
w=np.abs(M).mean(1);q=np.convolve(w,np.ones(960)/960,'same')[::480];d=np.diff(q);d[:int(40*100)]=0;d[int(118*100):]=0;hit=(np.argmax(d)*480)/SR;print('hit',hit)
lay(SNAP-.02,END,hit-.02,.95,fi=.004,fo=.05)
lead_in(mu,M,4.27,END,BACK-.3,1.0,xf=.9)
mu*=(1-.5*tk)[:,None]
mu*=np.interp(T,[0,17.72+O,17.90+O,19.02+O,19.25+O,END],[1,1,.16,.16,1,1])[:,None]
def st(x):return np.stack([x,x],1) if x.ndim==1 else x
def link(f,d):                                     # one heavy link striking another
    n=int(.35*SR);t=np.arange(n)/SR;ph=rng.uniform(0,6,6);p=f*np.array([1,1.47,2.09,2.56,3.39,4.1])*(1+rng.normal(0,.01,6));a=[1,.8,.6,.45,.3,.2]
    x=sum(a[i]*np.sin(2*np.pi*p[i]*t+ph[i])*np.exp(-t/(d/(1+.5*i))) for i in range(6));x+=rng.normal(0,1,n)*np.exp(-t/.0016)*1.2;l=rng.uniform(.25,.75);return np.stack([x*(1-l)*1.4,x*l*1.4],1)
def chain(dur,rate0,rate1,f=900,d=.045):           # a run of links, getting denser or thinner
    x=np.zeros((int((dur+.4)*SR),2));t=0
    while t<dur:add(x,link(f*rng.uniform(.75,1.6),d*rng.uniform(.6,1.4)),t,rng.uniform(.35,1));t+=rng.exponential(1/(rate0+(rate1-rate0)*t/dur))
    return x
def crack():
    n=int(1.1*SR);t=np.arange(n)/SR;x=bp(rng.normal(0,1,(n,2)),250,7000);x/=x.std();y=x*(np.exp(-t/.018)+.35*np.exp(-np.clip(t-.045,0,9)/.05)*(t>.045))[:,None]
    th=np.sin(2*np.pi*(92*t-38*t*t))*np.exp(-t/.16);return y*.8+st(th)*1.3
fx=np.zeros((N,2))
def rewind(at,dur,g):                              # the same break, played backwards, closing with a clasp
    x=crack()[:int(.5*SR)]*.6;y=np.zeros((int(dur*SR),2));add(y,x,0,1);add(y,chain(dur-.1,34,10),0.02,.5);y=y[::-1]*np.linspace(.15,1,len(y))[:,None]**1.3;add(fx,y,at,g);add(fx,link(620,.10),at+dur,.30*g/.2*.5);add(fx,link(410,.07),at+dur+.03,.12)
rewind(0,1.05,.24);add(fx,chain(.5,5,9,1300,.09),K(5.85),.05);add(fx,chain(.95,26,9,840),K(7)+.03,.11);add(fx,link(330,.12),K(7)+.95,.10)
add(fx,chain(1.1,9,16,760),K(2),.045)              # dragged over the crack
n=int(.9*SR);t=np.arange(n)/SR;sc=bp(rng.normal(0,1,(n,2)),1800,5200);sc/=sc.std();add(fx,sc*(np.clip(np.sin(2*np.pi*3.4*t),0,1)**2*(.6+.4*np.sin(2*np.pi*90*t)))[:,None],K(3.85)+.15,.022)   # nail across the plate
i,j=int(K(13)*SR),int((SNAP-.06)*SR);tt=np.linspace(0,1,j-i);f0=150+150*tt**2;cr=np.sign(np.sin(2*np.pi*np.cumsum(9+26*tt**2)/SR));cr=np.maximum(np.diff(np.r_[0,cr]),0);body=np.zeros((j-i,2))
for k in np.nonzero(cr)[0]:add(body,link(300+500*k/(j-i),.03),k/SR,.3+.9*k/(j-i))
fx[i:j]+=body*.055                                 # metal ticking as it takes the strain
add(fx,crack(),SNAP-.005,.42);add(fx,chain(1.5,42,5,1150),SNAP+.04,.13)
for a,g in((SNAP+.95,.14),(SNAP+1.28,.09),(SNAP+1.5,.06)):add(fx,link(1500,.12),a,g)
for a in np.arange(K(17.3),K(19),.95):             # the lantern's hook, swinging
    n=int(.5*SR);t=np.arange(n)/SR;x=np.sin(2*np.pi*np.cumsum(520+130*np.sin(np.pi*t/.5))/SR)*np.sin(np.pi*t/.5)**2;add(fx,st(x*(.6+.4*np.sign(np.sin(2*np.pi*47*t)))),a+.1,.018)
add(fx,chain(.5,8,16,700),K(21.3),.07);add(fx,chain(1.9,10,14,640),K(24),.05);add(fx,link(300,.10),K(24.6)+.02,.10);add(fx,link(260,.14),K(24.6)+.58,.20);add(fx,chain(1.3,26,9,820),K(24.6)+.60,.11)
add(fx,link(360,.16),18.72+O,.12)
ir=rng.normal(0,1,(int(1.3*SR),2))*np.exp(-np.arange(int(1.3*SR))/SR/.30)[:,None];ir=lp(ir,3800);ir/=np.sqrt((ir**2).sum(0));wet=np.stack([fftconvolve(fx[:,c],ir[:,c])[:N] for c in(0,1)],1);fx+=wet*.42     # a stone room
rt=bp(rng.normal(0,1,(N,2)),70,300);fx+=rt/rt.std()*.0022
x=chain(1.4,4,26,840);add(fx,x*np.linspace(.1,1,len(x))[:,None],BACK+.05,.10)     # links stirring
mu*=np.interp(T,[6.0,6.15,SNAP-1.85,SNAP-1.8,SNAP+2.1,SNAP+2.4],[1,.62,.62,.68,.68,1])[:,None]
fx*=np.interp(T,[1.1,1.4,SNAP-.3,SNAP-.05,SNAP+2,SNAP+2.3,18+O,18.2+O,19.2+O,19.4+O],[1,1.7,1.5,1,1,2.3,2.3,1,1,1.6])[:,None]
mix=vo+mu+fx;q=lambda x,a,c:round(20*np.log10(x[int(a*SR):int(c*SR)].std()+1e-9),1)
for a,c in((0,1.2),(1.4,2.6),(2.8,4),(4.1,5.8),(6.1,9),(9.2,11),(11.05,11.5),(11.5,13),(13.4,15.3),(15.5,17.7),(18,19),(19.3,21.2),(21.3,22.6)):print(a,c,'vo',q(vo,a,c),'mu',q(mu,a,c),'fx',q(fx,a,c))
A=lambda l,a,c:(L[l][0]+a-L[l][1],L[l][0]+c-L[l][1])
R=[("You can still repeat",*A(0,0,1.14)),("what they said.",*A(0,1.14,2.46)),("Word for word.",*A(1,2.86,4.02)),("Every name.",*A(2,5.54,6.04)),("Every date.",*A(3,6.66,7.34)),("Now name one thing",*A(4,8.06,9.1)),("you did *right* by yourself.",*A(4,9.1,10.54)),("Sometimes the person",*A(5,13.12,14.26)),("who hurt you",*A(5,14.26,14.96)),("breaks a *pattern*",*A(5,14.96,15.84)),("you hadn't.",*A(5,15.84,16.88)),("Don't mistake that",*A(6,20.02,21.24)),("for a *favor.*",*A(6,21.24,21.84)),("They don't get credit",*A(7,22.62,23.74)),("for where *you* turn.",*A(7,23.74,24.64)),("*You do.*",18.05+O,19.0+O),("Now choose",*A(9,29.0,29.96)),("your *bearing.*",*A(9,29.96,30.66))]
ts=lambda t:f"0:00:{t:05.2f}"
ass(R,'c.ass',title('BEARING',R[-1][2]+.4,END))
if len(sys.argv)>1:master(mix,vo,'plate.mp4','c.ass',sys.argv[1],END)
