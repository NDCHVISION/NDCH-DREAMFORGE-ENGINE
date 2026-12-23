# 036 SOUNDING: score and sound built in code, locked to the footfalls and clicks in marks.json (C sharp minor)
import numpy as np,json,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
import voice
SR=48000;END=31.4;TAIL=6;N=int((END+TAIL)*SR);rng=np.random.default_rng(3);mk=json.load(open('marks.json'));T=np.arange(N)/SR
def bp(x,lo,hi,o=2):return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2):return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2):return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
nt={n:440*2**((k-69)/12) for n,k in dict(C1=25,C2=37,G2=44,B2=47,C3=49,D3=51,E3=52,G3=56,A3=57,B3=59,C4=61,D4=63,E4=64,G4=68,B4=71,C5=73).items()}   # sharps implied: C=C#, D=D#, G=G#
dry=np.zeros((N,2));wet=np.zeros((N,2))
def put(x,t,g,pan=0.,send=.5,d=1.):
    i=int(t*SR);
    if i<0:x=x[-i:];i=0
    n=min(len(x),N-i);l,r=np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4);s=np.stack([x[:n]*l,x[:n]*r],1)*g;dry[i:i+n]+=s*d;wet[i:i+n]+=s*send
def pan_note(f,v=1.,L=4.5):   # handpan: tuned octave and twelfth over the fundamental, soft finger attack
    t=np.arange(int(L*SR))/SR;o=0
    for r,a,d in ((1,1,.9),(2.003,.62,1.25),(2.996,.34,1.9),(4.02,.10,3.2),(5.41,.05,5.5),(.5,.10,1.4)):o=o+a*np.sin(2*np.pi*f*r*t+rng.uniform(0,.4))*np.exp(-t*d*(f/200)**.35)*(1+.10*np.sin(2*np.pi*(3.1+r*.3)*t)*np.exp(-t))
    a=np.minimum(1,t/.004);th=bp(rng.normal(0,1,len(t)),250,1500)*np.exp(-t/.012)*.5;return (o*a+th)*v*.16
def hand(n,t,v,pan=0.):
    x=pan_note(nt[n],v);put(x,t,1,pan,.55)
    e=lp(x,1500);put(e,t+.43,.30,-pan*.8-.35,.6);put(lp(x,900),t+.79,.17,pan*.8+.4,.7)      # the walls answer
def step(t,v=1,water=.0,pan=0):
    L=int(.5*SR);u=np.arange(L)/SR;b=np.sin(2*np.pi*(52*u+18*.03*(1-np.exp(-u/.03))))*np.exp(-u/.075)*.55
    h=lp(rng.normal(0,1,L),900)*np.exp(-u/.018)*.55+bp(rng.normal(0,1,L),1500,5200)*np.exp(-((u-.045)/.03)**2)*.10;x=b+h
    if water:x=x+bp(rng.normal(0,1,L),700,6000)*np.exp(-np.abs(u-.05)/.07)*.24*water*(1+.6*np.sin(2*np.pi*23*u))
    put(x*v*.55,t,1,pan,.75)
def click(t,v=1.):
    L=int(.03*SR);u=np.arange(L)/SR;x=(np.sin(2*np.pi*2300*u)*np.exp(-u/.0022)+.7*np.sin(2*np.pi*1150*u)*np.exp(-u/.004)+.5*rng.normal(0,1,L)*np.exp(-u/.0012));put(x*v*.55,t,1,0,2.2)
    for d,g,p in ((.19,.30,-.8),(.31,.24,.8),(.52,.17,-.5),(.86,.12,.6),(1.3,.07,-.3)):put(lp(x,3800-1500*d)*v,t+d,g,p,1.6)
def strike(t,v,water):   # one deliberate boot: heel, stone, then the far walls
    step(t,1.5*v,water)
    L=int(.16*SR);u=np.arange(L)/SR;x=(np.sin(2*np.pi*410*u)*np.exp(-u/.012)+.6*np.sin(2*np.pi*930*u)*np.exp(-u/.006)+.35*rng.normal(0,1,L)*np.exp(-u/.004))*v*.42;put(x,t,1,0,1.8)
    M=int(.09*SR);w=np.arange(M)/SR;s=(bp(rng.normal(0,1,M),1300,7500)*np.exp(-w/.0065)*1.25+np.sin(2*np.pi*1720*w)*np.exp(-w/.005)*.55+np.sin(2*np.pi*2650*w)*np.exp(-w/.003)*.35)*v;put(s*.85,t,1,0,1.1)
    for d,g,p in ((.235,.46,-.85),(.47,.25,.85),(.72,.14,-.6),(1.05,.08,.6)):put(lp(s,6500-4000*d)*1.0+0,t+d,g,p,1.2)
    for d,g,p in ((.235,.30,-.8),(.47,.2,.8)):put(lp(x,2200),t+d,g,p,1.4)
def drip(t,f,v,p):L=int(.09*SR);u=np.arange(L)/SR;put(np.sin(2*np.pi*(f*u+f*1.6*u*u))*np.exp(-u/.02)*v*.10,t,1,p,2.4)
def boom(t,v):L=int(2.6*SR);u=np.arange(L)/SR;put((np.sin(2*np.pi*(34.6*u+30*.09*(1-np.exp(-u/.09))))*np.exp(-u/.8)+.35*np.sin(2*np.pi*69.3*u)*np.exp(-u/.6))*v*.6,t,1,0,.5)
S=mk['steps'];K=mk['clicks']
notes=['C3','B3',None,'D4','C3','E3','C3','G3',None,'C3','G3','E3','B3','G3','C4','E3','C3','E3']
for i,t in enumerate(S):
    if t<0:t+=END                                # the loop step: lands just before the replay
    if 19.5<t<19.6:pass
    w=1. if 17.25<=t<19.4 else 0;step(t,1.0 if t>9 else .9,w,(-.12 if i%2 else .12))
    if i<len(notes) and notes[i]:hand(notes[i],t,.85,(-.25 if i%2 else .25))
strike(-.182+END,1.0,1.);boom(0,.5);boom(2.205,.95);hand('C3',2.205,1.05);hand('E4',2.26,.55,.3)
for n,t,v in (('A3',4.72,.42),('G3',5.95,.40),('C4',6.75,.36),('E4',7.2,.46),('G3',10.9,.38),('B2',12.35,.42),('E4',18.45,.36),('D4',20.15,.34),('E4',21.15,.36),('G4',22.0,.34),('E4',22.75,.30)):hand(n,t,v,rng.uniform(-.4,.4))
strike(K[0],1.25,1.);boom(14.28,.75);hand('C3',14.30,.9)
for n,t,v in (('C4',14.55,.50),('E4',14.95,.48),('G4',15.4,.44),('B4',15.95,.36),('G4',16.6,.30),('C4',17.05,.34)):hand(n,t,v,rng.uniform(-.7,.7))
strike(K[1],1.2,0.);boom(24.43,.85);boom(29.2,.8);hand('C3',24.45,.9)
for n,t,v in (('C4',24.75,.5),('E4',25.05,.5),('G4',25.4,.5),('B4',25.8,.42),('G3',26.35,.5),('E4',27.1,.42),('G4',27.55,.42),('B4',27.95,.42),('C5',28.35,.42),('E4',28.75,.40),('C3',29.2,1.0),('C2',29.2,.8),('G3',30.1,.34),('C4',30.6,.24)):hand(n,t,v,rng.uniform(-.5,.5))
for t,f,v,p in ((4.2,1500,1,.7),(5.6,1150,.8,-.8),(7.0,1700,.6,.4),(8.75,1300,1.2,-.6),(9.5,1600,.7,.8),(11.1,1250,.6,.7),(13.3,1450,.9,-.7),(16.9,1350,.6,.6),(23.6,1500,.8,.7)):drip(t,f,v,p)
# drone, breath of the cave, bowed bass
env=lambda p:np.interp(T%END if False else T,*zip(*p))
dr=sum(a*np.sin(2*np.pi*f*T+p+.6*np.sin(2*np.pi*w*T)) for f,a,p,w in ((34.65,.55,0,.07),(69.3,.5,1,.05),(69.55,.35,2,.06),(103.95,.20,.5,.09),(138.6,.09,2.2,.11)))
de=env([(0,.8),(3.5,.75),(4.2,.5),(7.1,.75),(7.9,.35),(9.9,.28),(12.6,.6),(13.9,.75),(14.05,.05),(14.2,1.05),(17.5,.75),(19.4,.8),(22.8,1.0),(23.1,.45),(23.9,.45),(24.18,.08),(24.4,.9),(28.5,1.0),(END,.8),(END+.02,0),(END+TAIL,0)])
wind=np.stack([lp(bp(rng.normal(0,1,N),90,700,1),420)*(1+.4*np.sin(2*np.pi*.13*T+k)) for k in (0,1.7)],1)*.020*np.where(T<END,1,0)[:,None]
bow=sum(np.sin(2*np.pi*nt[n]*k*T+.35*np.sin(2*np.pi*4.6*T)*(k**.5)+k)/k**1.35*a for n,a in (('C2',1),('G2',.55),('E3',.28)) for k in range(1,9));bow=lp(bow,900)*(1+.12*lp(rng.normal(0,1,N),9)*30)
be=env([(0,0),(19.4,0),(22.8,.35),(23.2,.05),(24.3,.10),(26.3,.7),(28.8,1.2),(29.3,.5),(END-.05,.40),(END,0),(END+TAIL,0)])
bed=(dr*de*.115+bow*be*.045)[:,None]*np.ones(2)+wind;dry+=bed;wet+=bed*np.float32([.12,.12])
# the cave: dense, dark, 5 s, with a clear first wall
L=int(5.2*SR);u=np.arange(L)/SR
def ir(seed):
    r=np.random.default_rng(seed);x=r.normal(0,1,L);o=0
    for lo,hi,rt,g in ((60,350,4.6,.9),(350,1400,3.7,1.),(1400,4500,2.0,.75),(4500,11000,.9,.35)):o=o+bp(x,lo,hi)*10**(-3*u/rt)*g
    o*=np.minimum(1,u/.05)**1.5;o=np.concatenate([np.zeros(int(.028*SR)),o])[:L]
    for d in r.uniform(.03,.22,9):o[int(d*SR)]+=r.choice([-1,1])*7*np.exp(-d*6)
    return o/np.sqrt((o**2).sum())
rev=np.stack([fftconvolve(hp(wet[:,c],110),ir(20+c))[:N] for c in (0,1)],1)
mus=dry+rev*.85
# voice: close, with a trace of the same cave
vo=np.zeros(N)
for n,at,a in voice.lines():i=int(at*SR);vo[i:i+len(a)]+=a
vo=hp(vo,75);vo=vo+.35*(vo-hp(vo,170))*0+.18*bp(vo,2500,6000,1)
e=np.sqrt(np.maximum(lp(vo**2,30,1),1e-9));vo=vo*np.minimum(1,(.13/np.maximum(e,1e-4))**.45)*1.15
vr=np.stack([fftconvolve(hp(vo,250),ir(30+c))[:N] for c in (0,1)],1)
sp=np.convolve((e>.012).astype(float)[::480],np.hanning(41)/np.hanning(41).sum(),'same');duck=1-.40*np.interp(T,np.arange(len(sp))*.01,np.clip(sp*1.3,0,1))
mix=mus*duck[:,None]*1.35+vo[:,None]*2.35+vr*.17
E_=int(END*SR);out=mix[:E_].copy();out[:N-E_]+=mix[E_:]*np.linspace(1,0,N-E_)[:,None]**.5   # tail wraps into the opening: seamless loop
def rms(x):return 20*np.log10(np.sqrt((x**2).mean())+1e-9)
print('music under voice',round(rms((mus*duck[:,None])[int(4.4*SR):int(7.6*SR)]),1),'voice',round(rms(vo[int(4.4*SR):int(7.6*SR)]*2.35),1))
for i in range(0,30,3):print(i,round(rms(out[i*SR:(i+3)*SR]),1),end=' | ')
out=np.tanh(out*1.25/np.percentile(np.abs(out),99.97))/1.25
subprocess.run(f'ffmpeg -v error -y -f f32le -ar {SR} -ac 2 -i - -c:a pcm_s24le mix.wav'.split(),input=out.astype(np.float32).tobytes())
