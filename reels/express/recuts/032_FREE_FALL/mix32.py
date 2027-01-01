import numpy as np,subprocess,json
from scipy.signal import butter,sosfiltfilt,sosfilt
from scipy.io import wavfile
from tl import L,END
SR=48000;N=int(END*SR);T=np.arange(N)/SR;H='/home/claude/hub/reels/express/'
def ld(p,af=None):
    r=subprocess.run(['ffmpeg','-v','error','-i',p]+(['-af',af] if af else [])+['-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout;return np.frombuffer(r,np.float32).reshape(-1,2).astype(np.float64)
V=ld('NDCH_038_FREE_FALL_narration.mp3','highpass=f=70,acompressor=threshold=0.09:ratio=2.4:attack=8:release=120:makeup=1.4');M=ld(H+'music/NDCH_038_FREE_FALL/chosen.mp3');rng=np.random.default_rng(5)
bp=lambda x,a,b,o=2:sosfiltfilt(butter(o,[a,b],'bp',fs=SR,output='sos'),x,axis=0)
env=lambda *p:np.interp(T,[q[0] for q in p],[q[1] for q in p])[:,None]
vo=np.zeros((N,2))
for a,b,c,w in L:
    x=V[int(b*SR):int(c*SR)].copy();f=int(.02*SR) if b>0 else 48;x[:f]*=np.linspace(0,1,f)[:,None];g=int(.09*SR);x[-g:]*=np.linspace(1,0,g)[:,None];i=int(a*SR);n=min(len(x),N-i);vo[i:i+n]+=x[:n]
act=np.abs(vo).mean(1)>.02;vo*=.115/np.sqrt((vo[act]**2).mean())
talk=np.clip(sosfiltfilt(butter(1,2.5,'lp',fs=SR,output='sos'),np.convolve(np.abs(vo).max(1),np.ones(4800)/4800,'same')>.012).astype(float),0,1)
# find the music's own hit near 35 s and land the canopy on it
m1=np.abs(M[int(34*SR):int(36.4*SR)]).mean(1);k=np.convolve(m1,np.ones(960)/960,'valid')[::480];hit=34+(np.argmax(np.diff(k))*480+960)/SR;print('music hit',hit)
CT=35.95;mu=np.zeros((N,2))
def lay(src,a,b,fi,fo,g):
    i,j=int(a*SR),min(N,int(b*SR));x=M[int(src*SR):int(src*SR)+j-i].copy();n=len(x);t=np.arange(n)/SR;mu[i:i+n]+=x*(g*np.clip(t/fi,0,1)*np.clip((n/SR-t)/fo,0,1))[:,None]
lay(0,0,10.2,.01,.03,.55);lay(12.95,12.95,29.9,.8,1.3,.44);lay(2.6,30.7,35.6,.25,.12,1.5);lay(hit-.02,CT-.02,END,.01,.05,.70)
mu*=(1-.50*talk)[:,None]
def add(b,x,at,g):i=int(at*SR);n=min(len(x),N-i);b[i:i+n]+=x[:n]*g
fx=np.zeros((N,2))
nz=rng.normal(0,1,(N,2));lo=bp(nz,70,420);hi=bp(nz,700,3200);lo/=lo.std();hi/=hi.std()
gust=1+.35*np.sin(T*2.1)+.25*np.sin(T*5.3+1)+.15*np.sin(T*11.7);gust=gust[:,None]
we=env((0,.9),(2.05,.9),(2.2,1.25),(3.9,.9),(4.05,1.2),(5.6,1.1),(7.5,1.3),(8.7,1.1),(10.17,1.5),(10.2,0),(17.7,0),(18.3,.22),(24.5,.28),(26.4,.3),(26.5,.62),(27.9,.5),(28.1,.12),(29.8,0),(30.7,0),(31.2,.12),(31.9,.35),(34.15,.30),(34.25,0),(35.93,0),(36.0,.55),(37.6,.38),(38.3,.8),(38.6,.9))
fx+=(lo*.066+hi*.023)*we*gust*(1-.42*talk)[:,None]
def whoosh(d,pk,f0,f1):
    n=int(d*SR);t=np.arange(n)/n;x=rng.normal(0,1,(n,2));e=np.where(t<pk,(t/pk)**2,((1-t)/(1-pk))**2);return bp(x,f0,f1)*e[:,None]/.5
for c in(2.1,4.0,5.62,8.75):add(fx,whoosh(.42,.6,180,1500),c-.25,.075)
def click(f=2600,d=.03,g=1.):n=int(.16*SR);t=np.arange(n)/SR;x=(rng.normal(0,1,n)*np.exp(-t/.0025)+.7*np.sin(2*np.pi*f*t)*np.exp(-t/d)+.4*np.sin(2*np.pi*f*1.52*t)*np.exp(-t/(d*.6)))*g;return np.stack([x,x],1)
add(fx,click(1100,.010),10.50,.11);add(fx,click(1500,.008),10.545,.07);                         # lamp switch
n=int(7.6*SR);t=np.arange(n)/SR;hum=(np.sin(2*np.pi*120*t)+.5*np.sin(2*np.pi*240*t)+.25*np.sin(2*np.pi*360*t))*np.clip(t/.05,0,1)*np.clip((7.6-t)/.3,0,1);add(fx,np.stack([hum,hum],1),10.52,.0045)
for a in(14.0,14.17,14.36):add(fx,click(900,.006),a,.035)
for a,f in((14.95,3100),(15.95,2600),(16.85,2200)):add(fx,click(f,.045),a,.06);add(fx,click(f*.6,.02),a+.05,.03)
def thud(g=1.):
    n=int(.62*SR);t=np.arange(n)/SR;o=np.zeros(n)
    for a0,f0,k in((0,62,1.),(.235,78,.72)):q=np.clip(t-a0,0,None);o+=(t>=a0)*k*(np.sin(2*np.pi*(f0*q-22*q*q))*np.exp(-q*20)+.42*np.sin(2*np.pi*190*q)*np.exp(-q*46)+.2*np.sin(2*np.pi*410*q)*np.exp(-q*80))
    o=np.tanh(o*1.8);return np.stack([o,o],1)*g
for a,g in((17.70,.16),(25.0,.30),(25.84,.30),(29.35,.16),(30.03,.30)):add(fx,thud(),a,g)
# canopy: a rush, a crack of cloth, a heavy pull
add(fx,whoosh(.45,.85,120,900),35.55,.10)
n=int(.9*SR);t=np.arange(n)/SR;x=rng.normal(0,1,(n,2));cr=bp(x,300,5200)*(np.exp(-t/.030)+.55*np.exp(-np.clip(t-.07,0,9)/.045)*(t>.07)+.35*np.exp(-np.clip(t-.15,0,9)/.07)*(t>.15))[:,None];sub=np.sin(2*np.pi*(74*t-26*t*t))*np.exp(-t/.22);add(fx,cr,CT-.01,.16);add(fx,np.stack([sub,sub],1),CT-.01,.34)
fl=bp(rng.normal(0,1,(N,2)),200,1400)*(np.clip(np.sin(T*2*np.pi*9.5),0,1)**3*np.exp(-np.clip(T-36.1,0,99)/.7)*(T>36.1))[:,None];fx+=fl*.05
fx+=bp(rng.normal(0,1,(N,2)),60,420)*.0016/.13
add(fx,whoosh(.3,.9,180,1500),38.3,.08)
mix=vo+mu+fx;r=lambda q,a,b:round(20*np.log10(q[int(a*SR):int(b*SR)].std()+1e-9),1)
for a,b in((0,2),(2.4,3.4),(5.8,7.2),(8,10),(10.25,10.48),(11,12.8),(15,17.5),(18.7,20.2),(21,24),(28,29.4),(30.2,30.6),(32,33.8),(35.95,36.6),(37,38.3)):print(f'{a}-{b} voice {r(vo,a,b)} music {r(mu,a,b)} fx {r(fx,a,b)}')
wavfile.write('mix32_raw.wav',SR,mix.astype(np.float32));wavfile.write('vo32.wav',SR,vo.astype(np.float32))
