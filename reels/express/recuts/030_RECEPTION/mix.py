import sys
from snd import *
from tl import *
N=int(END*SR);T=np.arange(N)/SR;rng=np.random.default_rng(30)
V=ld('/home/claude/rec2/w/narration.mp3','highpass=f=70,acompressor=threshold=0.06:ratio=2.2:attack=8:release=140:makeup=1.4')
vo=voice(V,L,N);tk=talk(vo);M=ld('/home/claude/rec2/w/song.mp3')
O=float(sys.argv[2]) if len(sys.argv)>2 else 12.20+2*b
s=int(O*SR);mu=M[s:s+N].copy();lead_in(mu,M,O,END,K(84.5),1.0,xf=1.2)
dark=lp(mu,620,1)*.80;k=np.interp(T,[0,K(71)-.03,K(71)+.25,K(85),END],[0,0,1,1,0])[:,None];mu=dark*(1-k)+mu*k*1.1
# the song leaves when pressing fails, and comes back with the light
mu*=np.interp(T,[0,K(13),K(38),K(43),K(43)+.15,K(52),K(59),K(68),K(70.3),K(70.6),K(71)-.02,K(71)+.04,END],[.62,.62,.72,.72,0,0,.34,.55,.55,.0,0,1,.95])[:,None]
mu*=np.interp(T,[0,K(71)-.05,K(71),END],[1.5,1.5,.78,.78])[:,None];mu*=(1-.48*tk)[:,None]
st=lambda x:np.stack([x,x],1)
def knock(p=1.):                                 # knuckles on a hollow panel door
    n=int(.5*SR);t=np.arange(n)/SR;x=sum(a*np.sin(2*np.pi*f*p*t+i)*np.exp(-t/d) for i,(f,a,d) in enumerate([(88,1.,.085),(152,.8,.060),(236,.55,.042),(391,.34,.026),(640,.2,.016),(1180,.12,.008)]))
    c=sosfiltfilt(butter(2,[900,4200],'bp',fs=SR,output='sos'),rng.normal(0,1,n))*np.exp(-t/.0045);return st((x+.55*c)*np.clip(t/.0007,0,1))
def board(g=1.):                                 # weight on a floorboard, other side of the door
    n=int(.55*SR);t=np.arange(n)/SR;x=np.sin(2*np.pi*(74*t-22*t*t))*np.exp(-t/.07)*np.clip(t/.008,0,1);c=sosfiltfilt(butter(2,[280,900],'bp',fs=SR,output='sos'),rng.normal(0,1,n))*np.exp(-((t-.10)/.06)**2)*.35;return st(x+c)
def latch():
    n=int(.35*SR);t=np.arange(n)/SR;z=lambda d:np.clip(t-d,0,9);o=0
    for d,g in((0,.6),(.075,1.)):o=o+(t>=d)*g*(np.sin(2*np.pi*1850*z(d))*np.exp(-z(d)/.006)+.7*np.sin(2*np.pi*3120*z(d)+1)*np.exp(-z(d)/.004)+.8*np.sin(2*np.pi*210*z(d))*np.exp(-z(d)/.022))
    return st(o)
dry=np.zeros((N,2))
for i,a in enumerate(KN):add(dry,knock([1.,1.03,.98][i%3]),a,.70*([.44,.30,.34][i%3] if i<3 else [.30,.27,.36,.32,.46,.40,.54][i-3]))
for a,g in((1.95,.13),(2.45,.10),(4.0,.14),(4.5,.11),(5.0,.07),(K(59)+.1,.12),(K(60.4),.13)):add(dry,board(),a,g)
for i in range(3):add(dry,board(),K(13+2*i)+.02,.11+.02*i)
add(dry,latch(),K(70.3),.13)
n=int(1.8*SR);t=np.arange(n)/SR;add(dry,lp(rng.normal(0,1,(n,2)),300)*(np.clip(t/.18,0,1)*np.exp(-t/.6))[:,None]+st(np.sin(2*np.pi*82.4*t)*np.clip(t/.05,0,1)*np.exp(-t/.5))*.5,K(71),.11)
ir=rng.normal(0,1,(int(1.6*SR),2))*np.exp(-np.arange(int(1.6*SR))/SR/.28)[:,None];ir=lp(ir,3000);ir/=np.sqrt((ir**2).sum(0));wet=np.stack([fftconvolve(dry[:,c],ir[:,c])[:N] for c in(0,1)],1)
air=bp(rng.normal(0,1,(N,2)),90,420);air/=air.std();fx=dry+wet*.42+air*.0016
mix=vo+mu+fx;q=lambda x,a,c:round(20*np.log10(x[int(a*SR):int(c*SR)].std()+1e-9),1)
for a,c in((0,1.3),(1.7,2.9),(5.6,7.8),(12.4,16.6),(17.4,19.3),(20,22.4),(25.8,29.7),(31.3,34.3),(36,38)):print(a,c,'vo',q(vo,a,c),'mu',q(mu,a,c),'fx',q(fx,a,c))
A=lambda l,a,c:(L[l][0]+a-L[l][1],L[l][0]+c-L[l][1])
R=[("You asked *again.*",*A(0,0,1.22)),("They answered *again.*",*A(1,2.26,3.28)),("Somehow you know",*A(2,4.2,5.44)),("them *less.*",*A(2,5.44,6.0)),("Every answer opens",*A(3,7.5,8.84)),("another *door.*",*A(3,8.84,9.6)),("One chair.",*A(4,13.28,13.9)),("One *empty* cup.",*A(5,14.62,15.64)),("Nothing of *them.*",*A(6,16.28,16.98)),("The person you came for",*A(7,17.72,19.24)),("is always *one room away.*",*A(7,19.24,21.74)),("Pressure can get you",*A(8,22.88,24.06)),("*answers.*",*A(8,24.06,24.62)),("Only *trust*",*A(9,25.42,26.28)),("gets you the *person.*",*A(9,26.28,27.66)),("So you stop *forcing it.*",*A(10,28.32,30.36)),("You become someone",*A(11,30.9,32.18)),("a closed door",*A(11,32.62,33.5)),("is *safe* around.",*A(11,33.98,34.72)),("One day,",*A(12,38.42,39.22)),("the door is *wide open.*",*A(12,39.68,41.52)),("Offered...",*A(13,42.18,42.84))]
ass(R,'c.ass',title('RECEPTION',R[-1][2]+.35,END-.1))
x=open('c.ass').read().replace('pos(360,912)','pos(360,925)').replace(',1,4,2,2,48',',1,2.6,2,2,48');
import re as _r
def mv(l):
    return l.replace('pos(360,925)','pos(360,1010)') if any(w in l for w in('gets you the','So you stop','}a closed door','}is ')) else l
x='\n'.join(mv(l) for l in x.split('\n'));x=x.replace('\\fsp22','\\fsp20\\t(\\fsp27)');open('c.ass','w').write(x)
if len(sys.argv)>1:master(mix,vo,'plate.mp4','c.ass',sys.argv[1],END)
