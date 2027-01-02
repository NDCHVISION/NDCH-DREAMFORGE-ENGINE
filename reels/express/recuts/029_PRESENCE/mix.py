import sys;sys.path.insert(0,'..')
from snd import *
from tl import *
N=int(END*SR);T=np.arange(N)/SR;rng=np.random.default_rng(21)
V=ld('voice.wav','highpass=f=75,afftdn=nr=8:nf=-52,acompressor=threshold=0.05:ratio=2.2:attack=8:release=140:makeup=1.5')
vo=voice(V,L,N);tk=talk(vo)
M=ld('/home/claude/hub-frames/reels/express/music/NDCH_035_PRESENCE/chosen.mp3')
st0=lambda x:np.stack([x,x],1)
mu=np.zeros((N,2));o=3.95-2*b                       # a felt-piano note under each cut
def lay(a,z,src,g,fi=.02,fo=.3):
    i,j=int(a*SR),min(N,int(z*SR));s=int(src*SR);x=M[s:s+j-i].copy();n=len(x);t=np.arange(n)/SR;mu[i:i+n]+=x*(g*np.clip(t/fi,0,1)*np.clip((n/SR-t)/fo,0,1))[:,None]
lay(0,K(36),o,1.0,fo=.9);lay(K(36),END,18.0,1.0,fi=.05,fo=.05)
lead_in(mu,M,o,END,K(58.6),1.0,xf=1.0)
mu=lp(mu,820,1)*.66+lp(mu,240)*.50;mu*=np.interp(T,[0,K(30)-.1,K(30)+.3,K(40),K(40)+.3,K(58),END],[1,1,.50,.50,.9,.9,1])[:,None];mu*=(1-.5*tk)[:,None]
dr=sum(np.sin(2*np.pi*f*T+p)*a for f,p,a in((73.4,0,1),(73.9,1,.8),(110.1,2,.5),(146.6,.5,.25)));mu+=st0(dr)*(.0155*np.interp(T,[0,3,K(53.2),K(53.9),K(58),END],[.5,1,1.5,0,0,.5]))[:,None]
# the shell: whenever it is on screen the whole world is heard from inside it
hol=np.zeros(N)
hol+=np.interp(T,[1.94,1.99,K(10)-.02,K(10)+.01],[0,.8,.8,0])
for a,z in((46,51.5),):hol+=np.interp(T,[K(a)-.01,K(a)+.02,K(z)-.02,K(z)+.01],[0,1,1,0])
hol=np.clip(hol,0,1)[:,None]
def cav(x):return bp(x,330,760,1)*1.25+bp(x,1050,1500,1)*.4
mu=mu*(1-hol)+cav(mu)*hol*1.15
sea=bp(rng.normal(0,1,(N,2)),300,900);sea/=sea.std();fx=sea*(.0100*hol[:,0]*(1+.55*np.sin(2*np.pi*.31*T)))[:,None]
e1=np.zeros((N,2))
for d,g in((.0083,.34),(.0147,.26),(.0231,.19)):k=int(d*SR);e1[k:]+=vo[:-k]*g
vo2=vo+bp(e1,250,2400,1)*hol*.9
def st(x):return np.stack([x,x],1)
def tick(f=2100,d=.035):n=int(.3*SR);t=np.arange(n)/SR;return st(sum(a*np.sin(2*np.pi*f*r*t+i)*np.exp(-t/(d/(1+.6*i))) for i,(r,a) in enumerate([(1,1),(1.83,.5),(2.71,.35)]))*np.clip(t/.0005,0,1))
def step(l):
    n=int(.28*SR);t=np.arange(n)/SR;x=rng.normal(0,1,n);y=np.sin(2*np.pi*(135*t-120*t*t))*np.exp(-t/.030)+.35*sosfiltfilt(butter(2,[900,3600],'bp',fs=SR,output='sos'),x)*np.exp(-t/.010)+.16*sosfiltfilt(butter(2,[1500,5200],'bp',fs=SR,output='sos'),x)*np.exp(-np.clip(t-.07,0,9)/.02)*(t>.07);return np.stack([y*(1-l),y*l],1)*1.5
def breath(d,pk,f0,f1):
    n=int(d*SR);t=np.arange(n)/n;x=bp(rng.normal(0,1,(n,2)),f0,f1);x/=x.std();return x*np.where(t<pk,(t/pk)**1.6,((1-t)/(1-pk))**2)[:,None]
dry=np.zeros((N,2))
for k,g in((1.97/b,.06),(46,.05),(50,.06)):add(dry,tick(rng.uniform(1700,2400)),K(k),g)     # a fingernail on porcelain
for i in range(4):add(dry,step(.62-.06*i),K(15)+.10+.53*i,.085-.012*i)
for i in range(4):add(dry,step(.5),K(20)+.9+.56*i,.030-.005*i)
n=int(.3*SR);t=np.arange(n)/SR                     # a door shuts somewhere behind her, and the smile goes
add(dry,st((np.sin(2*np.pi*(96*t-70*t*t))*np.exp(-t/.05)+.5*np.sin(2*np.pi*610*t)*np.exp(-t/.012)+.3*np.sin(2*np.pi*1480*np.clip(t-.06,0,1))*np.exp(-np.clip(t-.06,0,1)/.010))*np.clip(t/.001,0,1)),K(30)+.42,.085)
n=int(1.45*SR);t=np.linspace(0,1,n);sc=bp(rng.normal(0,1,(n,2)),2200,6200);sc/=sc.std();g=np.abs(np.interp(t,np.linspace(0,1,40),rng.uniform(.1,1,40)));add(dry,sc*(g*np.sin(np.pi*t)**.5)[:,None],K(37.9)+.02,.0045)   # the edge drawn across her face
for i in range(7):add(dry,tick(rng.uniform(3200,5200),.010),K(37.9)+.02+.07*i,.013)
add(dry,breath(.95,.72,700,3600),K(54)+.02,.055)     # she breathes in, the eyes open
n=int(1.6*SR);t=np.arange(n)/SR;subh=st(np.sin(2*np.pi*(49*t-5*t*t))*np.exp(-t/.5)*np.clip(t/.003,0,1))
ir=rng.normal(0,1,(int(2.2*SR),2))*np.exp(-np.arange(int(2.2*SR))/SR/.42)[:,None];ir=lp(ir,4200);ir/=np.sqrt((ir**2).sum(0));wet=np.stack([fftconvolve(dry[:,c],ir[:,c])[:N] for c in(0,1)],1)
dry*=2.7;wet*=2.7;fx+=dry+wet*.6;r=bp(rng.normal(0,1,(N,2)),60,260);fx+=r/r.std()*.0016
du=np.interp(T,[0,23.92,23.97,24.50,24.52,26.4,END-.5,END],[1,1,0,0,.34,.34,.95,1])[:,None]            # the inside of the shell is silent
mix=vo2+(mu+fx)*du;add(mix,subh,24.52,.11);q=lambda x,a,c:round(20*np.log10(x[int(a*SR):int(c*SR)].std()+1e-9),1)
for a,c in((0,2),(2.3,4.4),(4.7,6.6),(6.8,8.9),(9.1,11.7),(12,16.3),(16.4,18),(18.2,20.7),(21,23.9),(24.7,26.6)):print(a,c,'vo',q(vo,a,c),'mu',q(mu,a,c),'fx',q(fx,a,c))
A=lambda l,a,c:(L[l][0]+a-L[l][1],L[l][0]+c-L[l][1])
R=[("You can see someone",*A(0,0.02,1.0)),("every day",*A(0,1.0,1.78)),("and *mistake* it",*A(1,2.46,3.2)),("for *knowing* them.",*A(1,3.2,4.3)),("You know their voice.",*A(2,6.26,7.2)),("Their laugh.",*A(3,7.75,8.35)),("The way they",*A(4,8.97,9.38)),("cross a room.",*A(4,9.38,10.4)),("Familiarity",*A(5,11.25,12.36)),("hides *distance* well.",*A(5,12.36,13.7)),("What someone",*A(6,20.28,20.72)),("lets you see",*A(6,20.72,21.62)),("and who they are",*A(6,21.75,22.95)),("when no one",*A(6,23.0,23.6)),("is watching",*A(6,23.6,24.3)),("are not always",*A(7,24.72,25.48)),("*the same.*",*A(7,25.48,26.0)),("You can know every",*A(8,29.28,30.14)),("expression on a face",*A(8,30.14,31.5)),("and still *never see*",*A(9,31.7,33.34)),("what lives *behind it.*",*A(9,33.34,34.8)),("Presence is not *access.*",*A(10,38.25,39.80))]
ts=lambda t:f"0:00:{t:05.2f}"
ass(R,'c.ass',title('PRESENCE',R[-1][2]+.4,END));_=open('c.ass').read().replace('pos(360,912)','pos(360,992)').replace('Outline, Shadow','Outline, Shadow').replace(',1,4,2,2,48',',1,2.6,2,2,48');open('c.ass','w').write(_)
if len(sys.argv)>1:master(mix,vo,'plate.mp4','c.ass',sys.argv[1],END)
