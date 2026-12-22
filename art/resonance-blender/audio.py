"""The score: the CC0 fork recording retuned to D minor, synthesised drums, drone and pad, 293.7/302.7 Hz binaural bed. Writes mix_raw.wav.
"""
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
from timeline import STR
SR=48000; T=30; N=SR*T; r=np.random.default_rng(2); t=np.arange(N)/SR
sr,fk=wavfile.read('fork.wav'); fk=fk.astype(float); fk/=abs(fk).max()
e=np.convolve(abs(fk),np.ones(240)/240,'same'); on=np.argmax(e>.25*e.max()); on=max(0,on-600); fk=fk[on:]; print('onset',on/SR,'len',len(fk)/SR)
def bp(x,lo,hi,o=2): 
    if lo and hi: s=butter(o,[lo,hi],'band',fs=SR,output='sos')
    elif lo: s=butter(o,lo,'high',fs=SR,output='sos')
    else: s=butter(o,hi,'low',fs=SR,output='sos')
    return sosfilt(s,x)
dry=np.zeros((N,2)); wet=np.zeros((N,2))
def put(x,at,g=1,pan=0,w=.4):
    i=int(at*SR); ix=(i+np.arange(len(x)))%N   # circular, so tails cross the loop
    a=(pan+1)*np.pi/4; L,R=np.cos(a)*1.414,np.sin(a)*1.414
    for c,k in ((0,L),(1,R)):
        np.add.at(dry[:,c],ix,x*g*k*(1-w*.5)); np.add.at(wet[:,c],ix,x*g*k*w)
def fork(hz,dur=7,dec=2.4):
    q=hz/440.; n=min(int(dur*SR),int(len(fk)/q)-2); x=np.interp(np.arange(n)*q,np.arange(len(fk)),fk)
    x*=np.exp(-np.arange(n)/SR/dec); x[-2000:]*=np.linspace(1,0,2000); return x
def bell(hz,dur=6,dec=1.8):
    tt=np.arange(int(dur*SR))/SR; x=0
    for k,a,d in ((1,1,1),(2.0,.35,.8),(2.76,.30,.5),(5.40,.22,.28),(6.27,.16,.2),(8.93,.10,.12),(11.3,.07,.08)): x=x+a*np.sin(2*np.pi*hz*k*tt+k)*np.exp(-tt/(dec*d))
    x[:60]*=np.linspace(0,1,60); x[-2000:]*=np.linspace(1,0,2000); return x*.5
def boom(f0=95,f1=36.7,dur=2.6,dec=.75):
    tt=np.arange(int(dur*SR))/SR; f=f1+(f0-f1)*np.exp(-tt/.055); x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt/dec); x=np.tanh(x*2.0)
    n=bp(r.normal(size=len(tt)),None,900)*np.exp(-tt/.07)*1.1; x=x+n; x[:40]*=np.linspace(0,1,40); x[-2000:]*=np.linspace(1,0,2000); return x
def crack(): 
    tt=np.arange(int(.35*SR))/SR; return bp(r.normal(size=len(tt)),1800,9000)*np.exp(-tt/.035)
def F(f): return f/30.
D=36.708  # D1
notes={36:(293.66,146.83),150:(220.,110.),285:(293.66,146.83),355:(349.23,174.61),425:(440.,220.),510:(293.66,146.83,440.),702:(146.83,293.66,440.,587.33,220.)}
for (k,a) in STR:
    big=1.25 if k==702 else 1.
    for j,h in enumerate(notes[k]):
        put(fork(h,9,3.2 if k==702 else 2.3),F(k),.44*a/(1+.45*j),(-.35,.35,0,.5,-.5)[j],.55); put(bell(h,6,1.6 if k!=702 else 2.6),F(k),.15*a/(1+.5*j),(.3,-.3,.1,-.4,.4)[j],.65)
    put(boom(120 if k in(36,702) else 95,36.7,3.4,1.15 if k==702 else .75),F(k),.52*a*big,0,.22); put(crack(),F(k),.30*a,0,.6)
# low drum pulse, gathering toward the last strike
k=702-35
while k>290:
    if k not in (355,425) and abs(k-510)>9: put(boom(70,41,1.0,.22),F(k),.26+.20*max(0,(k-510)/192),0,.35)
    k-=35 
for i,k in enumerate(np.arange(702-17.5,560,-35)): put(boom(82,49,.7,.15),F(k),.25,(-.3,.3)[i%2],.4)
for i,k in enumerate(np.arange(702-8.75,628,-8.75)): put(boom(110,60,.4,.08),F(k),.10+.16*(k-628)/74,(-.5,.5)[i%2],.4)
def env(pts):
    x,y=zip(*pts); return np.interp(t*30,x,y)
# drone in D, harmonics opening with the picture; whole-number cycles in 30 s so it loops
def cyc(h): return round(h*T)/T
dr=np.zeros((N,2))
br=env([(0,.35),(36,.8),(120,.4),(285,.55),(510,.6),(690,1.),(700,.0),(702,1.),(780,.75),(870,.4),(900,.35)])
for c in (0,1):
    for m in range(1,15):
        for d in (-.10,.07,.13):
            h=cyc(D*2*m*(1+d*.01)+ (c*2-1)*.05*m); a=(1/m**1.15)*np.clip(br*15-m+1.5,0,1); dr[:,c]+=a*np.sin(2*np.pi*h*t+r.uniform(0,6.28))
    dr[:,c]+=1.6*np.sin(2*np.pi*cyc(D)*t)
lv=env([(0,.55),(36,.9),(130,.6),(285,.62),(510,.65),(690,1.05),(697,.05),(701,.02),(702,1.0),(800,.8),(900,.55)])
dr*=lv[:,None]*.075
# choir-like pad: D minor to D open fifth on the mark
pad=np.zeros((N,2))
def chord(hs,a,b,g):
    e=np.clip((t*30-a)/40,0,1)*np.clip((b-t*30)/45,0,1); e=e*e*(3-2*e)
    for c in (0,1):
        for h in hs:
            for d in (-.0035,0,.0032): 
                ph=2*np.pi*h*(1+d)*t+.9*np.sin(2*np.pi*(4.6+d*90)*t+c)*.25+r.uniform(0,6.28)
                pad[:,c]+=g*e*(np.sin(ph)+.35*np.sin(2*ph)+.18*np.sin(3*ph)+.08*np.sin(5*ph))
chord((146.83,220,293.66),130,330,.5); chord((146.83,233.08,349.23),300,440,.55); chord((130.81,220,329.63,440),410,540,.6)
chord((146.83,220,349.23,440),500,640,.75); chord((116.54,233.08,349.23,587.33),600,702,1.0); 
e702=702; chord((73.42,146.83,220,293.66,440,587.33,739.99),672,896,1.05)
m=(t*30<702)&(t*30>694); 
pad*=.036; pad*=np.where((t*30>695)&(t*30<702),.04,1)[:,None]
# rush in, sand, vortex, riser
def nz(lo,hi): return np.stack([bp(r.normal(size=N),lo,hi) for _ in (0,1)],1)
def ex(k,a,d): x=(t*30-k)/30; return np.where(x>=0,a*np.exp(-x/d)*np.clip(x*60,0,1),0)
air=nz(180,1400)*(env([(0,.10),(10,.16),(34,.62),(36,.0),(37,.5),(58,.05),(120,.03),(500,.04),(880,.04),(900,.10)]))[:,None]*.32
sand=nz(3800,12000)*((ex(285,.5,.62)+ex(355,.5,.62)+ex(425,.6,.7)+ex(150,.12,.3)+ex(36,.15,.3))*(.6+.4*np.random.default_rng(4).random(N)))[:,None]*.17
gr=np.zeros((N,2)); 
for k,n in ((285,900),(355,900),(425,1200),(702,1500)):
    for _ in range(n):
        i=int((F(k)+r.exponential(.5 if k!=702 else 1.6))*SR)%N; L=r.integers(30,160); x=r.normal(size=L)*np.exp(-np.arange(L)/(L/4)); gr[(i+np.arange(L))%N,r.integers(0,2)]+=x*r.uniform(.01,.06)
sp=t*2*np.pi*(.55+.018*np.clip(t-17,0,8)); vx=nz(500,3800); ve=env([(508,0),(540,.5),(690,1.15),(697,.05),(702,0),(703,.9),(745,.08),(800,.0)])*(t*30>505)
vort=np.stack([vx[:,0]*(1+.8*np.sin(sp)),vx[:,1]*(1-.8*np.sin(sp))],1)*ve[:,None]*.085
rf=np.exp(np.interp(t*30,[560,697],[np.log(110),np.log(880)])); rise=np.sin(2*np.pi*np.cumsum(rf)/SR)*env([(560,0),(692,1),(697,0)])*.035; rise=np.stack([rise,np.roll(rise,300)],1)
# NDCH DreamForge binaural bed, key locked to D: 293.7 left, 302.7 right (9 Hz)
bi=np.stack([np.sin(2*np.pi*cyc(293.7)*t),np.sin(2*np.pi*cyc(302.7)*t)],1)*.018*np.clip(lv,.4,1)[:,None]
# hall, applied circularly so the tail wraps the loop
n=int(4.5*SR); tt=np.arange(n)/SR; ir=np.stack([bp(r.normal(size=n),120,6500)*np.exp(-tt/.95) for _ in (0,1)],1); ir/=np.sqrt((ir**2).sum(0))
W=wet+pad*.9+gr*.4+vort*.4+sand*.25+rise*.8; Wr=np.stack([np.fft.irfft(np.fft.rfft(W[:,c])*np.fft.rfft(np.r_[ir[:,c],np.zeros(N-n)]),N) for c in (0,1)],1)
duck=np.ones(N); 
x=(t*30); duck*=1-.75*np.clip((x-694)/3,0,1)*np.clip((702.0-x)/.2,0,1)
mix=(dry+dr+pad+air+sand+gr+vort+rise+.55*Wr)*duck[:,None]+bi
mix=mix-mix.mean(0); 
out=np.tanh(mix/np.abs(mix).max()*2.6)/np.tanh(2.6)*.9
wavfile.write('mix_raw.wav',SR,out.astype('f4'))
