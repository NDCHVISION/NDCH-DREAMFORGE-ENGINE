"""v2 mix: recorded effects laid to the poses, the house voice, a room that goes quiet when he drinks"""
exec(open('aud1.py').read().split("for n,(v,st)")[0]); import json,film2times as FT
DROP=[4,5,6,45,46,126,127,128]
def ed(x): return x-sum(1 for d in DROP if d/12<x-1e-6)/12     # film time -> cut time
C=FT.CUT; END=FT.END-len(DROP)/12; N=int(END*SR); t=np.arange(N)/SR; rng=np.random.default_rng(5); dry=np.zeros((N,2)); wet=np.zeros(N); A=json.load(open('vo/v2.json'))
def fl(x,f,k,o=3): return ss.sosfilt(ss.butter(o,f,k,fs=SR,output='sos'),x)
def fx(n,a=0,b=None,st=0,g=None):
    x=load(f'el1/sfx_{n}.mp3'); x=x/np.abs(x).max(); x=x[int(a*SR):int(b*SR) if b else None]; x=deep(x,st) if st else x; m=min(400,len(x)//4); x=x.copy(); x[:m]*=np.linspace(0,1,m); k=min(2400,len(x)//3); x[-k:]*=np.linspace(1,0,k); return x
def put(x,s,g,pan=0,w=.18):
    i=int(ed(s)*SR); 
    if i<0: x=x[-i:]; i=0
    m=min(len(x),N-i); dry[i:i+m,0]+=x[:m]*g*min(1,1-pan); dry[i:i+m,1]+=x[:m]*g*min(1,1+pan); wet[i:i+m]+=x[:m]*g*w
S,T,P,D1,D2,F=[C[k] for k in('haul','tab','sip','first','last','next')]
# room: a truck idling outside; it leaves him alone while he drinks, and is shut out by the door
idle=load('el1/sfx_idle.mp3'); idle/=np.abs(idle).max(); idle=idle[int(.3*SR):int(9.3*SR)]; X=SR; loop=np.concatenate([idle[X:-X],idle[-X:]*np.linspace(1,0,X)+idle[:X]*np.linspace(0,1,X)]); R=np.tile(loop,4)[:N]
rm=np.interp(t,[ed(q) for q in [0,P,P+1.1,P+1.6,P+2.28,P+2.32,P+3.2,D1-.02,D1,D2,D2+.55,D2+.80,D2+.95,F-.05,F+.5,F+.9,F+2.7,F+3.2,END+1]],[.20,.20,.15,.012,.010,.13,.12,.12,.26,.24,.18,.05,.012,.012,.10,.12,.12,.22,.20])
put(fl(R,45,'high')*rm*1.25,0,1,0,.10); put(fl(rng.standard_normal(N),[200,2400],'band')*.004*np.minimum(1,rm*8),0,1,.1,.1)
# A: the work
put(fx('crate'),S+.11,1.0,-.05,.3); put(fl(fx('crate',st=5),140,'low'),S+.12,.9)
put(fx('strain',.1),S+.62,.55,-.1); put(fx('strain',.9,1.9),S+2.05,.45,-.1)
g=load('el3/g1.mp3'); g=deep(g[int(.05*SR):int(.8*SR)],2); g/=np.abs(g).max(); put(g,S+3.08,.42)
put(fx('jolt'),S+3.14,1.0,0,.3); put(fl(fx('crate',st=6),120,'low'),S+3.36,.7)
w=fx('wobble'); put(w,S+3.38,.75,.25); put(fx('wobble',0,.2),S+3.86,.35,.25); put(fx('candown'),S+4.33,.28,.25)
sn=fx('snort'); br=fl(rng.standard_normal(int(.34*SR)),[260,2600],'band')*np.sin(np.pi*np.linspace(0,1,int(.34*SR))**.45)**2; put(sn,S+5.70,.40); put(br/np.abs(br).max(),S+5.82,.42)
# B: the can. C: the sip
put(fx('crack'),T+.335-.56,1.0,.05,.2); put(fx('crack',.85,1.35),T+.62,.55,.05); put(fl(rng.standard_normal(int(.12*SR)),[500,3000],'band')*np.hanning(int(.12*SR))*.12,T+.98,1)
sw=fx('swallow',0,.6); put(sw,P+.42,.62,.05,.06); put(fx('exhale'),P+1.16,.30,0,.06); put(fx('horn',0,.52),P+2.29,.62,-.25,.7); put(sw[::1],P+3.70,.70,.05,.06); put(fx('candown',0,.3),P+4.42,.10,.2)
# D: the shift: a clack per truck, boots, crates landing in the box
clk=lambda s,g: put(fx('counter',.64,1.0),s-.08,g,0,.35)
last=0
for n in range(24):
    q=n%3; c=n//3; s=D1+n/12; num=min(12,1+int(round(n/23*11)))
    if num!=last: clk(s,.50+.02*n); last=num
    if q==0: put(fx('candown',st=9),s,.25,-.3 if c%2==0 else .3)
    if q==1: put(fl(fx('crate',0,.12,st=6),160,'low'),s,.40)
    if q==2: put(fx('crate',0,.35,st=1+(c%3)),s+.05,.42+.02*c,0,.5)
clk(D1+23/12,.95)
put(fx('door',0,.95),D2+.36,.62,0,.4); put(fx('crate',st=4),D2+.74,.95,0,.6); put(fl(fx('crate',st=9),90,'low'),D2+.75,1.0)
# F: the thirteenth
put(fx('brake'),F+.28,.50,-.3,.5); put(fl(fx('crate',st=8),100,'low'),F+.25,.25); put(fx('counter',.64,.95,st=3),F+.65,.70,0,.4); put(fl(fx('crate',0,.2,st=5),220,'low'),F+.72,.55); put(fx('candown'),F+1.40,.75,.25,.2); put(fx('candown',0,.25),F+1.80,.22,.2)
put(fx('door',0,.9)*np.linspace(.3,1,int(.9*SR))[:len(fx('door',0,.9))],F+2.60,.30,0,.4)
bz=np.arange(int(1.1*SR))/SR; put(np.tanh(3*np.sin(2*np.pi*120*bz))*(.5+.5*np.sign(np.sin(2*np.pi*13*bz)))*np.exp(-bz*3.2)*.10,F+.74,.8,0,.2)
def note(f,d): q=np.arange(int(d*SR))/SR; return (np.sin(2*np.pi*f*q)+.6*np.sin(4*np.pi*f*q)+.32*np.sin(6*np.pi*f*q+.4)+.12*np.sin(10*np.pi*f*q))*np.exp(-q*2.3)*np.minimum(1,q/.006)*.45
stomp=fl(fx('crate',0,.35,st=3),1800,'low')
for b,f in((0,41.2),(.56,41.2),(.84,49.0),(1.12,36.7)): s=F+3.12+b; put(note(f,1.0),s,.80,0,.05); put(stomp,s,.45,0,.3)
# voice on top
V=np.zeros(N)
for k,s in A['at'].items():
    x,_=sf.read(f'vo/V2_{k}.wav'); p=fl(x,2600,'high',2); x=fl(x,70,'high')+p*.55; x=x/np.sqrt((x[np.abs(x)>.02]**2).mean())*.17; i=int(ed(s)*SR); V[i:i+len(x)]+=x[:N-i]
e=np.abs(V); e=fl(e,6,'low',1); dk=1-.62*np.clip(e*14,0,1); dry*=dk[:,None]; wet=wet*dk+V*.10
def ir(d,s,sd): r=np.random.default_rng(sd); n=int(d*SR); return fl(r.standard_normal(n)*np.exp(-np.arange(n)/SR*s),[180,5200],'band')
W=np.stack([ss.fftconvolve(wet,ir(1.1,5.5,q))[:N] for q in(1,2)],1); W*=.055; M=dry*.62+W+V[:,None]*1.35
f=int(.03*SR); M[-f:]*=np.linspace(1,0,f)[:,None]; print('peak',np.abs(M).max()); sf.write('work/v2.wav',M*.5,SR,subtype='FLOAT')
