"""Original score and sound for the film, all synthesised here. Reads cut.json. -> music.wav (no voice), mix.wav, novoice.wav"""
import json,numpy as np,subprocess,sys
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000; J=json.load(open('cut.json')); S=J['lines']; END=J['end']/24; N=int((END+1.)*SR); t=np.arange(N)/SR; rg=np.random.default_rng(7); pi=np.pi
B={c['id']:c for c in J['cut']}; at=lambda i:B[i]['f0']/24; to=lambda i:B[i]['f1']/24
def bp(x,lo=None,hi=None,o=2): return sosfilt(butter(o,[lo,hi] if lo and hi else (lo or hi),'band' if lo and hi else 'high' if lo else 'low',fs=SR,output='sos'),x)
dry=np.zeros((N,2)); wet=np.zeros((N,2)); mus=np.zeros((N,2))
def put(x,s,g=1.,pan=0.,w=.35,bus=None):
    i=int(s*SR); 
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i); 
    if n<=0: return
    a=(np.clip(pan,-1,1)+1)*pi/4
    for c,k in((0,np.cos(a)*1.414),(1,np.sin(a)*1.414)): (dry if bus is None else bus)[i:i+n,c]+=x[:n]*g*k*(1-w*.5); wet[i:i+n,c]+=x[:n]*g*k*w
u=lambda d:np.arange(int(d*SR))/SR
def edge(x,a=60,b=2400): x=x.copy(); a=min(a,len(x)//4); b=min(b,len(x)//3); x[:a]*=np.linspace(0,1,a); x[-b:]*=np.linspace(1,0,b); return x
nz=lambda n:rg.normal(size=n)
def env(*P): x,y=zip(*P); return np.interp(t,x,y)
def boom(f0=95,f1=38,d=2.4,dec=.7,cl=.7): q=u(d); return edge(np.tanh(1.9*np.sin(2*pi*np.cumsum(f1+(f0-f1)*np.exp(-q/.05))/SR)*np.exp(-q/dec))+cl*bp(nz(len(q)),None,800)*np.exp(-q/.06))
def knock(h,d=.05): q=u(d*10+.05); return edge(np.sin(2*pi*h*(1+.5*np.exp(-q/.004))*q)*np.exp(-q/d)+.5*bp(nz(len(q)),h*1.5,min(h*7,20000))*np.exp(-q/d*4),16,400)
def coin(h=4200,d=.22): q=u(d*6); return edge(sum(a*np.sin(2*pi*h*k*q+k)*np.exp(-q/(d*b)) for k,a,b in((1,1,1),(1.51,.7,.7),(2.32,.5,.5),(3.1,.3,.3)))*.4,10)
def string(h,d,at_=.5,rl=.9,vib=.15,br=8):
    q=u(d); o=np.zeros((len(q),2)); e=np.clip(q/at_,0,1)**1.5*np.clip((d-q)/rl,0,1)
    for c in(0,1):
        for v in range(4):
            f=h*(1+(v-1.5)*.0021+(c-.5)*.0008); ph=2*pi*np.cumsum(f*(1+.0035*vib*np.sin(2*pi*(4.7+.3*v)*q+v*1.7)))/SR+rg.uniform(0,6.28)
            for m in range(1,br+1):
                if h*m<9000: o[:,c]+=np.sin(m*ph)/m**1.25*(.6+.4*np.sin(q*.7+m+v))
    return o*e[:,None]*.05
def addst(x,s,g,w=.45): i=int(s*SR); n=min(len(x),N-i); mus[i:i+n]+=x[:n]*g; wet[i:i+n]+=x[:n]*g*w
D=36.71; nt=lambda s:D*2**(s/12)
def chord(sts,s,e,g=.6,**k): [addst(string(nt(x),e-s,**k),s,g*(1. if x>12 else 1.25)) for x in sts]
# --------------------------------------------------- places
T0,TB,TW,TF,TG,TL=at('h1'),at('coins'),at('wharf'),at('fort'),at('gun'),at('low'); WH=J['whistle']; TH=at('hold'); AR=S['09b']['t0']; DA=at('dawn'); HO=at('house'); GO=at('gold'); FR=at('free')
# water and hull, on every shot at sea; a dry room elsewhere
sea=np.stack([bp(nz(N),90,900),bp(nz(N),90,900)],1)*(.55+.45*np.sin(2*pi*.17*t+1)*np.sin(2*pi*.071*t))[:,None]+.35*np.stack([bp(nz(N),1200,5200),bp(nz(N),1200,5200)],1)*(.4+.6*np.clip(np.sin(2*pi*.23*t),0,1))[:,None]
lv=np.zeros(N)
def lev(i,a): lv[int(at(i)*SR):int(to(i)*SR)]=a
for i,a in(('h1',.5),('h2',1.),('wharf',.7),('kin',.75),('below',.45),('bow',1.),('fort',.9),('gun',.35),('low',.45),('whistle@2',.3),('hold',.5),('dawn',.95),('wide',1.),('gold',.8)): lev(i,a)
k=int(.05*SR); lv=np.convolve(lv,np.ones(k)/k,'same'); dry+=sea*lv[:,None]*.075
# the engine: paddles, two beats, slow; it stops being heard when the fort might hear it
def paddle(s,e,rate,g):
    x=s
    while x<e:
        q=u(.42); put(edge(bp(nz(len(q)),120,1500)*np.sin(np.clip(q/.42,0,1)*pi)**2),x,g*.40,-.25,.3); put(boom(70,44,.5,.12,.2),x+.03,g*.50,0,.15); q=u(.30); put(edge(bp(nz(len(q)),260,2600)*np.sin(np.clip(q/.3,0,1)*pi)**2.5),x+rate*.5,g*.25,.25,.3); x+=rate
paddle(at('h1')+.0,TB-.1,.92,.5); paddle(TW+.2,to('kin'),1.10,.42); paddle(at('bow'),TG,.92,.5); paddle(TG,to('low'),.92,.24); paddle(TH+.1,AR-.1,1.30,.20); paddle(DA,HO-.2,.84,.42); paddle(GO,FR,.92,.25)
# --------------------------------------------------- music
q=[(0,.55),(TB-.35,.8),(TB,.42),(TW,.55),(TF,.8),(TL,.9),(WH-.05,1.),(WH+.02,.0),(AR,.0),(AR+.1,.6),(DA,.7),(HO,.55),(FR,.45),(END-.4,.5),(END+1,.5)]
E=env(*q); dr=np.zeros((N,2))
for c in(0,1):
    for m in range(1,13):
        for d in(-.10,.05,.13): dr[:,c]+=np.clip(env((0,.35),(TB,.3),(TW,.42),(WH,1.),(AR,.25),(END+1,.3))*13-m+1.4,0,1)/m**1.2*np.sin(2*pi*nt(0)*2*m*(1+d*.01)*(1+(c-.5)*.0006)*t+rg.uniform(0,6.28))
    dr[:,c]+=1.5*np.sin(2*pi*nt(0)*t)
mus+=dr*E[:,None]*.040
chord((14,21,26),0.,TB+.2,.55,at_=.25); chord((12,17,24),TB-.1,at('tray'),.34); chord((10,17,22,26),at('tray')-.1,at('shadow'),.38)
chord((14,21),at('shadow'),TW,.36); 
# a low plucked figure under the study and the wharf: D minor, never settles
def pluck(h,dec=.9): q=u(dec*4); return edge(sum(np.sin(2*pi*h*k*(1+.0004*k*k)*q+k*1.3)*np.exp(-q/dec*(1+.55*(k-1)))/k**1.05 for k in range(1,14))*.5,30)
bt=.46; seq=(14,21,26,29,26,21,22,21); x=TB; i=0
while x<TF-.05:
    g=.20+.10*(x>at('shadow'))+.05*(x>TW); 
    if not(at('don')-.02<x<at('don')+.8): put(pluck(nt(seq[i%8])*(1 if i%16<8 else 1),.7),x,g*(1. if i%4==0 else .65),(-.3,.3)[i%2],.5)
    x+=bt; i+=1
chord((14,17,21),TW,at('kin'),.42); chord((10,17,22),at('kin'),at('bow'),.45); chord((9,16,21,25),at('bow'),TF,.5)
# Sumter: heartbeat, rising strings, then nothing
x=TF; j=0
while x<WH-.25: g=.55+.5*(x-TF)/(WH-TF); put(boom(64,41,.7,.16,.25),x,g,0,.12); put(boom(58,38,.6,.12,.15),x+.24,g*.62,0,.12); x+=.98-.20*(x-TF)/(WH-TF)
chord((14,20,26),TF,TL,.55,br=10); chord((15,21,27,33),TL-.05,WH-.02,.75,at_=1.6,rl=.03,br=12)
q_=t; rs=np.sin(2*pi*np.cumsum(np.exp(np.interp(t,[TG,WH],[np.log(110),np.log(466)])))/SR)*env((0,0),(TG,0),(WH-.1,1),(WH-.02,0),(END+1,0)); mus+=np.stack([rs,np.roll(rs,400)],1)*.022
# All right: the chord finally turns major, wide
put(boom(110,36.7,3.4,1.0,.4),AR,.95,0,.35); chord((2,14,21,26,30,33,38),AR-.02,DA+1.2,.85,at_=.5,rl=1.2); chord((7,19,23,26,31,35),DA+.4,at('wide')+.2,.8,at_=.7); chord((9,16,21,25,28,33),at('wide')-.1,HO+.2,.8,at_=.6); chord((2,14,21,26,30,33),HO,at('dome')+.2,.62); chord((7,19,23,26,31),at('dome'),GO+.2,.6); chord((11,18,23,26,30),GO,FR+.2,.55); chord((2,14,21,26,30,33,42),FR,END+.9,.72,at_=.9,rl=1.4)
for s,h,g in((DA+.2,38,.22),(DA+.95,42,.2),(at('wide'),45,.22),(at('wide')+.9,42,.18),(HO+.1,38,.18),(GO+.1,35,.18),(FR+.1,38,.2),(FR+1.2,42,.16),(S['12b']['t1']+.25,50,.16)): put(pluck(nt(h),1.6),s,g,rg.uniform(-.4,.4),.7)
# --------------------------------------------------- things that happen on screen
# the slam into the box, on "himself"
sl=J['slam']; put(boom(120,34,2.2,.55,1.),sl,.9,0,.25); put(knock(210,.08),sl,.5,0,.3); put(edge(bp(nz(int(.4*SR)),1200,7000)*np.exp(-u(.4)/.05)),sl,.28,0,.4)
# tape: transport clunk at the top, hiss until the fort lets go
put(knock(320,.03),.02,.28,.2,.1); put(knock(170,.05),.07,.30,.2,.1); hs=bp(nz(N),3000,11000)*env((0,.5),(sl,.5),(sl+.02,1.),(AR-.02,.9),(AR+.06,.0),(END+1,.0)); dry+=np.stack([hs,np.roll(hs,911)],1)*.0065
# coins: rule set down, scrape, fifteen away
c0=at('coins')+J['tm']['coins']['t0']; put(knock(900,.02),c0-.10,.22,0,.3); q=u(1.25); put(edge(bp(nz(len(q)),1800,8000)*np.sin(np.clip(q/1.25,0,1)*pi)**.7),c0,.10,.1,.3)
for i in range(26): put(coin(rg.uniform(3300,5600),.10),c0+.03+1.05*rg.random()**.9,.07*rg.uniform(.5,1.2),rg.uniform(-.5,.6),.4)
# one stack of ten drops into a well
c1=at('tray')+J['tm']['tray']['t0']+.247
for i in range(10): put(coin(rg.uniform(3000,4300),.09),c1+i*.05,.16,-.2,.35)
put(knock(140,.09),c1+.46,.4,-.1,.3)
# whistle: a three note chime, breathy. first a memory of it, then the real one
def whistle(d,g=1.):
    q=u(d+.5); e=np.clip(q/.05,0,1)*np.where(q<d,1,np.exp(-(q-d)/.11)); w=1+.004*np.sin(2*pi*5.6*q)-.05*np.exp(-q/.035); o=np.zeros(len(q))
    for f,a in((466.2,1.),(587.3,.85),(698.5,.7),(932.4,.25),(1174.7,.18),(1396.9,.12)): o+=a*np.sin(2*pi*np.cumsum(f*w)/SR+rg.uniform(0,6.28))
    return edge((np.tanh(o*.55)*.8+.55*bp(nz(len(q)),900,6500))*e*g)
w0=at('whistle')+.35; put(whistle(.62),w0,.10,.35,.9); st_=lambda d:edge(bp(nz(int(d*SR)),500,9000)*np.exp(-u(d)/(d*.3))); put(st_(1.0),w0,.10,.3,.6)
put(whistle(1.0),WH,.40,0,.75); put(st_(1.5),WH,.16,0,.4)
# the echo off the brick, then the dark
put(whistle(.7),WH+1.02,.045,.7,1.); put(whistle(.5),WH+1.75,.018,-.7,1.)
# lantern handle as he lifts it
put(knock(1700,.03),AR-.22,.12,.4,.4); put(knock(1250,.04),AR-.12,.14,.4,.4)
# lantern chain on the wall shots, hat off the peg
for i in('hat','hat@2'): put(knock(2100,.015),at(i)+.25,.05,-.5,.4)
q=u(.35); put(edge(bp(nz(len(q)),700,5000)*np.sin(np.clip(q/.35,0,1)*pi)**2),at('don')-.18,.20,.1,.3)
# halyard and cloth
for i in range(9): put(knock(rg.uniform(900,1500),.012),DA+.25+i*.27,.07,.2,.4)
for i in range(12): q=u(.18); put(edge(bp(nz(len(q)),200,1800)*np.exp(-q/.04)),DA+1.1+i*.23+rg.uniform(0,.08),.22*rg.uniform(.4,1.),rg.uniform(-.3,.3),.3)
# the door
d0=HO+J['tm']['house']['t0']; put(knock(420,.03),d0-.12,.25,0,.4); q=u(1.1); f=170+70*np.sin(q*5)+40*q; put(edge(np.sign(np.sin(2*pi*np.cumsum(f)/SR))*.2*bp(nz(len(q)),300,2500)*np.sin(np.clip(q/1.1,0,1)*pi)**2),d0+.1,.30,0,.5)
# gulls far off at sunrise, birds at the house
for s,p,g in((DA+1.5,.6,.035),(at('wide')+.7,-.5,.04),(GO+.6,.4,.03)):
    for k_ in range(3): q=u(.26); put(edge(np.sin(2*pi*np.cumsum(1650-900*q+260*np.sin(q*24))/SR)*np.sin(np.clip(q/.26,0,1)*pi)),s+k_*.34,g,p,.8)
# --------------------------------------------------- room
q=u(2.8); ir=np.stack([bp(nz(len(q)),160,6500)*np.exp(-q/.62) for _ in(0,1)],1); ir[:int(.012*SR)]=0; ir/=np.sqrt((ir**2).sum(0)); rv=np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in(0,1)],1)
bed=dry+mus+rv*.42
# loop: the tail rolls into the first second
n1=int(END*SR); tail=bed[n1:N].copy(); bed=bed[:n1]; m=len(tail); bed[:m]+=tail*np.linspace(1,0,m)[:,None]**1.2*.8
def load(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float)
V=np.zeros(n1); FV=np.zeros((n1,2))
for n,l in S.items():
    a=load(f"vo/{l['take']}.wav")[int(l['a']*SR):int(l['b']*SR)]; a=a/np.sqrt((a[abs(a)>.02*abs(a).max()]**2).mean())*.115; fa,fb=int(.012*SR),int(.09*SR); a[:fa]*=np.linspace(0,1,fa); a[-fb:]*=np.linspace(1,0,fb); i=int(l['t0']*SR)
    if n=='09b':      # the fort calls back: another man, lower, hailing across dark water from the wall, with the brick and the harbor answering
        k=.945; b=np.interp(np.arange(0,len(a)-1,k),np.arange(len(a)),a); b=.92*bp(b,140,4600)+.22*bp(b,700,2400); b=np.tanh(b*2.2)/2.2; b=np.pad(b,(0,int(1.6*SR)))
        wide_=np.stack([fftconvolve(b,ir[:,c])[:len(b)] for c in(0,1)],1); wide_/=np.sqrt((wide_**2).max()); pk_=abs(b).max(); e=b[:,None]*np.array([.80,1.0])+wide_*pk_*.42
        for d_,g_,p_ in((.115,.22,(1.,.45)),(.31,.15,(.4,1.)),(.62,.08,(1.,.7))): q_=int(d_*SR); e[q_:]+=bp(b,260,2000)[:len(b)-q_,None]*g_*np.array(p_)
        m_=min(len(e),n1-i); FV[i:i+m_]+=e[:m_]; continue
    V[i:i+len(a)]+=a
V=bp(V,70); V=V+.35*(bp(V,70,150)); V=V+.30*bp(V,2600,5200); 
g=np.sqrt(np.convolve(V**2,np.ones(1200)/1200,'same')); V*=np.where(g>.08,(np.maximum(g,1e-6)/.08)**-.38,1.); vr=np.stack([fftconvolve(V,ir[:,c])[:n1] for c in(0,1)],1)*.035
FG=2.0; act=np.convolve(((abs(V)+abs(FV).max(1)*1.3)>.01).astype(float),np.ones(9600)/9600,'same')>.02; dk=np.convolve(np.where(act,.46,1.),np.ones(7200)/7200,'same')
wavfile.write('raw_mix.wav',SR,(np.clip((bed*dk[:,None]*.95+V[:,None]*1.55+vr+FV*FG)*.7,-1,1)*2**31*.999).astype(np.int32) if False else ((bed*dk[:,None]*.95+V[:,None]*1.55+vr+FV*FG)*.6).astype(np.float32)); wavfile.write('raw_novoice.wav',SR,(bed*.6).astype(np.float32)); wavfile.write('raw_voice.wav',SR,((V[:,None]*1.55+vr+FV*FG)*.6).astype(np.float32))
def master(i,o,I=-14.):
    G=0
    for _ in range(4):
        subprocess.run(['ffmpeg','-y','-v','error','-i',i,'-af',f'acompressor=threshold=-18dB:ratio=1.8:attack=20:release=240,volume={G}dB,aresample=192000,alimiter=limit=0.80:attack=3:release=80:level=false,aresample=48000','-c:a','pcm_s24le',o],check=True)
        r=subprocess.run(['ffmpeg','-hide_banner','-i',o,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; v=float([l for l in r.split('\n') if l.strip().startswith('I:')][-1].split()[1]); pk=[l for l in r.split('\n') if 'Peak:' in l][-1].split()[1]; G+=I-v
    print(o,v,'LUFS',pk,'dBTP')
master('raw_mix.wav','mix.wav'); master('raw_novoice.wav','novoice.wav',-18.)
