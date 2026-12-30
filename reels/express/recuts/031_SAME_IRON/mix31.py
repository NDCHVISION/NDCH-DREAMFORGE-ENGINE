import numpy as np,subprocess
from scipy.signal import butter,sosfiltfilt
from scipy.io import wavfile
from tl import L,END
SR=48000;N=int(END*SR);T=np.arange(N)/SR
def ld(p,af=None):
    r=subprocess.run(['ffmpeg','-v','error','-i',p]+(['-af',af] if af else [])+['-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout;return np.frombuffer(r,np.float32).reshape(-1,2).astype(np.float64)
V=ld('narration.mp3','highpass=f=70,acompressor=threshold=0.09:ratio=2.4:attack=8:release=120:makeup=1.4');M=ld('/home/claude/ndch-dreamforge-engine/reels/express/music/NDCH_037_SAME_IRON/chosen.mp3');print('music',len(M)/SR)
rng=np.random.default_rng(31);bp=lambda x,a,b,o=2:sosfiltfilt(butter(o,[a,b],'bp',fs=SR,output='sos'),x,axis=0);env=lambda *p:np.interp(T,[q[0] for q in p],[q[1] for q in p])[:,None]
vo=np.zeros((N,2))
for a,b,c in L:
    x=V[int(b*SR):int(c*SR)].copy();f=int(.02*SR);x[:f]*=np.linspace(0,1,f)[:,None];g=int(.09*SR);x[-g:]*=np.linspace(1,0,g)[:,None];i=int(a*SR);n=min(len(x),N-i);vo[i:i+n]+=x[:n]
act=np.abs(vo).mean(1)>.02;vo*=.115/np.sqrt((vo[act]**2).mean());talk=np.clip(sosfiltfilt(butter(1,2.5,'lp',fs=SR,output='sos'),np.convolve(np.abs(vo).max(1),np.ones(4800)/4800,'same')>.012).astype(float),0,1)
# music: the reel's own duduk. Three passages: the build, the turn, the lift; silence before the open hand
mu=np.zeros((N,2));rm=lambda a,b:np.sqrt((M[int(a*SR):int(b*SR)]**2).mean())
def lay(src,a,b,fi,fo,g):
    i,j=int(a*SR),min(N,int(b*SR));x=M[int(src*SR):int(src*SR)+j-i].copy();n=len(x);t=np.arange(n)/SR;mu[i:i+n]+=x*(g*.060/max(rm(src,src+j/SR-a),1e-4)*np.clip(t/fi,0,1)*np.clip((n/SR-t)/fo,0,1))[:,None]
o=37. if len(M)/SR>75 else 0.
lay(o,0,18.75,.01,.12,1.);lay(o+20.1,20.1,29.35,.25,.10,1.05);lay(o+31.0,29.5,END,.02,.35,1.35)
mu*=(1-.45*talk)[:,None]
fx=np.zeros((N,2))
def add(x,at,g,pan=0):
    i=int(at*SR);n=min(len(x),N-i);x=x if x.ndim==2 else np.stack([x,x],1);fx[i:i+n]+=x[:n]*g*np.array([1-pan,1+pan])
nz=rng.normal(0,1,(N,2));hiss=bp(nz,1400,7000);hiss/=hiss.std();rum=bp(rng.normal(0,1,(N,2)),45,190);rum/=rum.std()
cr=(rng.random((N,2))>.99955)*rng.normal(0,1,(N,2));k=np.exp(-np.arange(int(.02*SR))/(.0025*SR));cr=np.stack([np.convolve(cr[:,c],k)[:N] for c in(0,1)],1);cr=bp(cr,900,8000);cr/=cr.std()
f=lambda *w:sum(env((0,0),*[(max(.001,a-.03),0),(a+.02,g),(b-.03,g),(b,0)],(END,0)) for a,b,g in w)
pour=env((0,1),(1.7,1.1),(1.85,1.5),(2.58,1.5),(2.62,0),(4.98,0),(5.02,.75),(8.55,.55),(8.6,0),(20.08,0),(20.15,.6),(21.88,.5),(21.92,0),(30.96,0),(31.0,1.25),(32.0,1.1),(32.58,1.0),(32.64,.0),(33.95,0),(34.85,.6),(END,1))
wob=(1+.3*np.sin(T*13)+.2*np.sin(T*29))[:,None];fx+=(hiss*.0085*wob+rum*.020+cr*.010)*pour*(1-.35*talk)[:,None]
fx+=(rum*.0075+cr*.0028)*env((0,.4),(END,.4))   # the forge, always there
fire=env((0,0),(12.88,.3),(13.55,.6),(13.8,2.4),(14.9,2.2),(15.0,.4),(16.6,.2),(16.7,0),(30.9,0),(31.0,2.0),(31.4,1.5),(32.0,.9),(32.6,.2),(32.8,0),(END,0));fx+=(bp(nz,90,900)/bp(nz,90,900).std()*.030*wob+cr*.012)*fire*(1-.45*talk)[:,None]
heat=env((0,0),(9.1,0),(9.6,1),(10.2,1),(10.9,0),(END,0))+env((0,0),(32.6,0),(32.64,1.2),(33.5,0),(END,0));fx+=hiss*.0085*heat
def ring(fs,ds,gs,d=1.3,hit=.004):
    n=int(d*SR);t=np.arange(n)/SR;x=rng.normal(0,1,n)*np.exp(-t/hit)*.5
    for a,b,c in zip(fs,ds,gs):x+=c*np.sin(2*np.pi*a*t+rng.random()*6)*np.exp(-t/b)
    return x*np.clip(t/.0006,0,1)
def body(f0=64,d=.16):n=int(.6*SR);t=np.arange(n)/SR;return np.tanh(1.6*(np.sin(2*np.pi*(f0*t-30*t*t*(t<.3)))*np.exp(-t/d)+.35*np.sin(2*np.pi*178*t)*np.exp(-t/.03)))
shk=lambda:ring((412,873,1490,2310,3480),(.10,.08,.05,.035,.02),(.7,.6,.45,.3,.2));kyy=lambda:ring((1180,2015,3270,4720,6100),(.20,.26,.16,.09,.05),(.35,.5,.35,.2,.1));orr=lambda:ring((150,265,420),(.05,.035,.02),(1,.6,.4),.4,.012)
add(body(),2.62,.26);add(shk(),2.625,.085,-.1);add(shk(),2.72,.04,.1)
add(body(70,.10),5.0,.13);add(body(70,.10),6.0,.13)
add(kyy(),10.38,.030,.1);add(body(),16.6,.18);add(shk(),16.61,.06)
for a,g in((21.9,.20),(23.72,.24),(24.92,.27),(26.36,.36)):add(body(60,.18),a,g);add(orr(),a+.005,g*.45)
def rise(d,f0,f1):n=int(d*SR);t=np.arange(n)/n;x=bp(rng.normal(0,1,(n,2)),f0,f1);return x/x.std()*(t**2.2)[:,None]
add(rise(.55,150,1100),13.2,.035);add(rise(.8,120,900),28.72,.030)
n=int(1.6*SR);t=np.arange(n)/SR;add(np.sin(2*np.pi*46.2*t)*np.exp(-t/.5)+.4*np.sin(2*np.pi*92.5*t)*np.exp(-t/.3),29.53,.26);add(np.sin(2*np.pi*46.2*t)*np.exp(-t/.4),18.94,.17)
add(body(48,.22),30.99,.30);add(rise(.5,150,1100),30.50,.032);add(body(64,.12),32.01,.16);add(body(),32.62,.20);add(kyy(),32.63,.075,.05);add(rise(1.15,160,2200),33.97,.040)
mix=vo+mu+fx;r=lambda q,a,b:round(20*np.log10(q[int(a*SR):int(b*SR)].std()+1e-9),1)
for a,b in((0,2.3),(2.8,4.4),(5,8),(9,10.4),(13.2,14),(14.2,14.9),(17,18.2),(19,20),(22.2,23.2),(26.4,27.4),(28,29.2),(29.6,30.4),(30.5,31.2),(31.3,32.5),(32.7,33.8),(33.9,34.8)):print(f'{a}-{b} voice {r(vo,a,b)} music {r(mu,a,b)} fx {r(fx,a,b)}')
wavfile.write('mix_raw.wav',SR,mix.astype(np.float32));wavfile.write('vo_new.wav',SR,vo.astype(np.float32))
