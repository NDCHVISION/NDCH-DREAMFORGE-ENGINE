import numpy as np,subprocess
from scipy.signal import butter,sosfiltfilt,resample_poly
from scipy.io import wavfile
from tl import L,END
from cut33 import HITS,LAST,KN
SR=48000;N=int(END*SR);T=np.arange(N)/SR;HB='/home/claude/hub/reels/express/'
def ld(p,af=None):
    r=subprocess.run(['ffmpeg','-v','error','-i',p]+(['-af',af] if af else [])+['-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout;return np.frombuffer(r,np.float32).reshape(-1,2).astype(np.float64)
V=ld('NDCH_039_HEARTWOOD_narration.mp3','highpass=f=70,acompressor=threshold=0.09:ratio=2.4:attack=8:release=120:makeup=1.4');M=ld(HB+'music/NDCH_039_HEARTWOOD/chosen.mp3');rng=np.random.default_rng(5)
bp=lambda x,a,b,o=2:sosfiltfilt(butter(o,[a,b],'bp',fs=SR,output='sos'),x,axis=0)
env=lambda *p:np.interp(T,[q[0] for q in p],[q[1] for q in p])[:,None]
def add(b,x,at,g=1.):
    i=int(at*SR);j=max(0,-i);x=x[j:];i=max(0,i);n=min(len(x),N-i)
    if n>0:b[i:i+n]+=x[:n]*g
vo=np.zeros((N,2));SEG={}
for a,b,c,w in L:
    x=V[int(b*SR):int(c*SR)].copy();f=int(.012*SR);x[:f]*=np.linspace(0,1,f)[:,None];g=int(.09*SR);x[-g:]*=np.linspace(1,0,g)[:,None];SEG[w]=x;add(vo,x,a)
act=np.abs(vo).mean(1)>.02;G=.115/np.sqrt((vo[act]**2).mean());vo*=G
# ---- the crowd: his own voice, thrown left and right at other pitches, thin and far
def ghost(w,r,pan,lo=330,hi=2300):
    x=SEG[w].mean(1);d=int(100*r);x=resample_poly(x,100,d);x=bp(x,lo,hi);n=len(x)+int(.5*SR);y=np.zeros(n);y[:len(x)]+=x
    for dl,g in((.031,.5),(.067,.38),(.113,.28),(.181,.2),(.27,.13)):y[int(dl*SR):int(dl*SR)+len(x)]+=x*g
    return np.stack([y*np.cos((pan+1)*np.pi/4),y*np.sin((pan+1)*np.pi/4)],1)*G
gh=np.zeros((N,2))
for w,r,p,at,g in(('youve',.86,-.9,.0,.30),('youve',1.14,.9,.22,.26),('and',.93,.5,.55,.18),('same',.84,-1,1.72,.62),('same',1.17,1,1.95,.5),('different',.82,-1,2.72,.8),('different',1.2,1,2.86,.8),('youve',1.1,.6,3.1,.4)):add(gh,ghost(w,r,p),at,g)
nm=['youve','same','repeat','and','different'];t=3.75;gap=.55;i=0
while t<6.7:
    add(gh,ghost(nm[i%5],[.80,1.18,.90,1.27,.98,1.08,.85][i%7],[-1,.8,-.5,1,-.8,.35,0][i%7]),t,.28+.60*((t-3.75)/3)**1.5);t+=gap;gap=max(.13,gap*.86);i+=1
gh*=((T<6.82)*np.interp(T,[3.4,3.7],[1,.66])*np.clip((6.835-T)/.015,0,1))[:,None]
for w,r,p,at,g in(('youve',.86,-.9,32.65,.30),('same',1.16,.9,33.0,.34),('different',.84,-.6,33.4,.42),('youve',1.14,.8,33.65,.46),('and',.92,-1,33.75,.5),('same',.82,.3,34.05,.5)):add(gh,ghost(w,r,p),at,g)
gh*=np.where(T>34.0,np.clip((34.4-T)/.10,0,1),1)[:,None]
talk=np.clip(sosfiltfilt(butter(1,2.5,'lp',fs=SR,output='sos'),np.convolve(np.abs(vo).max(1),np.ones(4800)/4800,'same')>.012).astype(float),0,1)
mu=np.zeros((N,2))
def lay(src,a,b,fi,fo,g):
    i,j=int(a*SR),min(N,int(b*SR));x=M[int(src*SR):int(src*SR)+j-i].copy();n=len(x);t=np.arange(n)/SR;mu[i:i+n]+=x*(g*np.clip(t/fi,0,1)*np.clip((n/SR-t)/fo,0,1))[:,None]
MU0=12.0
lay(MU0,0,6.835,.01,.012,.50);lay(MU0+8,15.2,26.3,.02,.25,.46);lay(MU0+22,28.55,34.4,.30,.12,.62)
mu*=(1-.45*talk)[:,None]
fx=np.zeros((N,2));nz=rng.normal(0,1,(N,2))
# rain: near drops over a soft bed; gone when the film goes silent
rn=bp(nz,1200,7800);rn/=rn.std();lo=bp(nz,160,900);lo/=lo.std()
we=env((0,.8),(1.4,.8),(1.45,.35),(3.7,.35),(6.8,.9),(6.83,0),(13.7,0),(13.75,0),(14.86,0),(15.2,.12),(17.3,.1),(20.45,.12),(20.55,.85),(26.1,.8),(26.6,.30),(28.6,.35),(30.05,.35),(30.1,.75),(33.6,.8),(34.35,0),(36,0))
fx+=(rn*.0105+lo*.0075)*we+lo*.0007
def drop(p=1.,g=1.):
    n=int(.55*SR);t=np.arange(n)/SR;f=(620+780*np.clip((t-.012)/.05,0,1))*p;x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.045)*np.clip(t/.002,0,1);x+=.35*bp(rng.normal(0,1,n),1800,7000)*np.exp(-t/.007);y=x.copy()
    for d,a in((.061,.30),(.127,.20),(.21,.13),(.32,.07)):k=int(d*SR);y[k:]+=x[:-k]*a
    return np.stack([y,y],1)*g
low=lambda f0,f1,d,g=1.:(lambda t:np.repeat((np.tanh(np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t/.05))/SR)*1.5)*np.exp(-t/d)*g)[:,None],2,1))(np.arange(int(d*6*SR))/SR)
for k,(h,x,y,a) in enumerate(HITS):
    big=k<3;p=[1.,.84,1.13][k%3]*(1+.04*(k%4));pan=(x-540)/540;add(fx,drop(p)*np.array([1-.4*max(0,pan),1-.4*max(0,-pan)]),h,.17 if big else .07)
    if big:add(fx,low(96,46,.13),h,.26)
    else:add(fx,low(110,54,.07),h,.08)
add(fx,drop(.72),8.98,.20);add(fx,drop(.72),14.58,.15);add(fx,drop(.8),34.34,.14)
# the pile-up rises to the cut
n=int(1.9*SR);t=np.arange(n)/n;rs=bp(rng.normal(0,1,(n,2)),240,3400)*(t**3)[:,None];add(fx,rs/rs.std(),4.93,.045)
def knock(p=1.,g=1.):
    n=int(.5*SR);t=np.arange(n)/SR;x=sum(a*np.sin(2*np.pi*f*p*t)*np.exp(-t/d) for f,a,d in((148,1.,.085),(311,.6,.045),(622,.34,.026),(1180,.16,.012)));x+=.3*bp(rng.normal(0,1,n),500,3000)*np.exp(-t/.004);x*=np.clip(t/.0008,0,1);y=x.copy()
    for d,a in((.043,.22),(.091,.14),(.16,.08)):k=int(d*SR);y[k:]+=x[:-k]*a
    return np.stack([y,y],1)*g
add(fx,knock(.72),15.2,.44);add(fx,knock(.5),15.215,.20);add(fx,low(96,36,.30),15.2,.36)
for k,h in enumerate(KN):add(fx,knock(1.12-.055*k),h,.17+.012*k)
for k,h in enumerate((20.62,21.28,21.94,22.6)):   # boots in wet leaves
    n=int(.26*SR);t=np.arange(n)/SR;x=bp(rng.normal(0,1,(n,2)),300,3600)*(np.exp(-((t-.03)/.02)**2)+.55*np.exp(-((t-.12)/.035)**2))[:,None];add(fx,x,h,.075);add(fx,low(80,52,.05),h+.02,.12)
# iron: a single dull ring as the rail comes in
n=int(1.6*SR);t=np.arange(n)/SR;ir=sum(a*np.sin(2*np.pi*f*t)*np.exp(-t/d) for f,a,d in((212,.8,.5),(537,.5,.42),(1013,.3,.3),(1688,.16,.2)));add(fx,np.stack([ir,ir],1),23.25,.05)
# creak: wood under load, slipping and catching, through a trunk
n=int(2.75*SR);t=np.arange(n)/SR;rate=11+34*np.interp(t,[0,.5,1.1,1.6,2.2,2.75],[.05,.45,.25,.9,.55,.12])*(1+.18*np.sin(t*9)+.1*np.sin(t*23));ph=np.cumsum(rate)/SR;im=np.zeros(n);ix=np.flatnonzero(np.diff(np.floor(ph))>0);im[ix]=rng.uniform(.5,1.,len(ix))
cr=np.zeros(n)
for f,a,d in((92,1.1,.060),(187,1.,.034),(338,.8,.020),(560,.55,.013),(905,.32,.009),(1420,.18,.006)):
    k=np.arange(int(.2*SR))/SR;cr+=a*np.convolve(im,np.sin(2*np.pi*f*k)*np.exp(-k/d))[:n]
cr*=np.interp(t,[0,.12,.6,1.5,2.2,2.75],[0,.5,.75,1.,.8,0]);cr/=np.abs(cr).max();add(fx,np.stack([cr,np.roll(cr,240)*.94],1),26.4,.36)
gr=np.sin(2*np.pi*np.cumsum(38+9*np.interp(t,[0,2.3,2.75],[0,1,1]))/SR)*np.interp(t,[0,.8,2.2,2.75],[0,.6,1,0]);add(fx,np.stack([gr,gr],1),26.4,.15)
add(fx,knock(.55),28.66,.42);add(fx,low(80,36,.3),28.66,.40)                      # it closes
add(fx,knock(.72),31.45,.20);add(fx,low(76,42,.2),31.45,.16)                        # the ring at his feet
mix=vo+gh+mu+fx;r=lambda q,a,b:round(20*np.log10(q[int(a*SR):int(b*SR)].std()+1e-9),1)
for a,b in((0,1.3),(1.5,2.5),(2.6,3.6),(3.8,5.2),(5.4,6.7),(6.85,7.3),(7.4,8.7),(10.3,13),(13.6,14.8),(15.2,17),(17.5,20),(20.7,23),(23.5,25.9),(26.5,28),(28.7,29.4),(30.4,32.8),(32.95,34.2)):print(f'{a}-{b} voice {r(vo,a,b)} crowd {r(gh,a,b)} music {r(mu,a,b)} fx {r(fx,a,b)}')
wavfile.write('mix33_raw.wav',SR,mix.astype(np.float32));wavfile.write('vo33.wav',SR,vo.astype(np.float32))
