"""v3 mix: the room empties, so does the sound. The groove stops dead when he reads the clock."""
exec(open('aud1.py').read().split("for n,(v,st)")[0]); import json
C=dict(slump=0,tab=2.5,sip=4.0,load=6.5,slam=13.0,end=14.5); END=19.25; N=int(END*SR); t=np.arange(N)/SR; rng=np.random.default_rng(5); dry=np.zeros((N,2)); wet=np.zeros(N); A=json.load(open('vo/v3.json'))
def fl(x,f,k,o=3): return ss.sosfilt(ss.butter(o,f,k,fs=SR,output='sos'),x)
def fx(n,a=0,b=None,st=0):
    x=load(f'el1/sfx_{n}.mp3'); x=x/np.abs(x).max(); x=x[int(a*SR):int(b*SR) if b else None]; x=deep(x,st) if st else x; m=min(400,len(x)//4); x=x.copy(); x[:m]*=np.linspace(0,1,m); k=min(2400,len(x)//3); x[-k:]*=np.linspace(1,0,k); return x
def put(x,s,g,pan=0,w=.18):
    i=int(s*SR); 
    if i<0: x=x[-i:]; i=0
    m=min(len(x),N-i); dry[i:i+m,0]+=x[:m]*g*min(1,1-pan); dry[i:i+m,1]+=x[:m]*g*min(1,1+pan); wet[i:i+m]+=x[:m]*g*w
T_=lambda d:np.arange(int(d*SR))/SR
def bell(f,d=1.1): q=T_(d); return sum(a*np.sin(2*np.pi*f*r*q)*np.exp(-q*k) for r,a,k in((1,1,3.5),(2.0,.45,5),(2.76,.40,7),(5.4,.22,12)))*np.minimum(1,q/.001)*.5
def metal(f,d,k=6,sd=1): q=T_(d); r=np.random.default_rng(sd); return sum(np.sin(2*np.pi*f*m*q+r.uniform(0,6))*np.exp(-q*k*(1+.25*j))/(1+.3*j) for j,m in enumerate((1,1.47,2.09,2.56,3.39,4.08,5.2)))*.3
nz=lambda d,a,b:fl(rng.standard_normal(int(d*SR)),[a,b],'band'); env=lambda d,a,k:np.minimum(1,T_(d)/a)*np.exp(-T_(d)*k)
S,T,P,L,D,F=[C[k] for k in('slump','tab','sip','load','slam','end')]; n=lambda k:L+k/12
idle=load('el1/sfx_idle.mp3'); idle/=np.abs(idle).max(); idle=idle[int(.3*SR):int(9.3*SR)]; X=SR; loop=np.concatenate([idle[X:-X],idle[-X:]*np.linspace(1,0,X)+idle[:X]*np.linspace(0,1,X)]); R=np.tile(loop,4)[:N]
rm=np.interp(t,[0,P,P+1.0,P+1.2,P+1.60,P+1.64,L,n(56),n(58),n(70),n(72),D+.4,D+.6,D+.75,D+1.1,D+1.9,F+.2,END+1],[.17,.17,.12,.006,.006,.14,.18,.18,.05,.05,.18,.20,.07,.12,.16,.02,0,0]); put(fl(R,45,'high')*rm*1.2,0,1,0,.1)
bz=(np.tanh(3*np.sin(2*np.pi*120*t))*.5+np.sin(2*np.pi*240*t)*.3)*np.interp(t,[0,F-.4,F+.1,END-1.4,END-1.2,END],[.0,.0,.012,.012,.006,.006]); put(bz,0,1,.1,.1)
# slumped: three finger steps, a grab, a drag
put(fx('crate',0,.6),.10,1.3,0,.4); put(fl(fx('crate',st=8),110,'low'),.12,1.3); put(fx('wobble',0,.35),.24,.30,.3); put(fx('exhale',st=3),.02,.30,0,.1)
for q in range(3): put(fl(fx('candown',0,.14,st=4),2400,'low'),.80+.24*q,.42,.3)
put(fx('candown',0,.2),1.48,.35,.3)
# the can, the pull
put(fx('crack'),T+.335-.56,3.2,.05,.2); put(fx('crack',.85,1.35),T+.62,1.5,.05); sw=fx('swallow',0,.6); put(sw,P+.36,2.0,.05,.06)
# switched on
H=P+1.62; put(metal(1500,.7,7,3),H,.45,0,.5); put(fl(fx('crate',st=8),110,'low'),H,.55); 
for q,(a,g) in enumerate(((1.84,.55),(2.12,.62))): j=nz(.55,1800,9000)*env(.55,.012,5.5); put(j/np.abs(j).max(),P+a,g,[-.35,.35][q],.25)
w=T_(.75); wh=np.sin(2*np.pi*np.cumsum(1150+900*w/.75)/SR)*np.hanning(len(w))*.5; put(wh,P+1.80,.16,0,.4)
# the shift: groove runs until he looks at the clock
bpm=.25; st=fl(fx('crate',0,.30,st=3),1500,'low'); hat=nz(.05,5000,12000)*env(.05,.001,70); hat/=np.abs(hat).max()
def note(f,d=.24): q=T_(d); return (np.sin(2*np.pi*f*q)+.6*np.sin(4*np.pi*f*q)+.35*np.sin(6*np.pi*f*q+.4))*np.exp(-q*7)*np.minimum(1,q/.005)*.45
walk=[41.2,41.2,49.0,41.2,55.0,41.2,58.3,61.7]
for b in range(int((n(57)-L)/bpm)):
    s=L+b*bpm; up=2**((b//8)/12); put(note(walk[b%8]*up*(1 if b%2 else 1)),s,.62,0,.03); put(hat,s+bpm/2,.07+.004*b,.2,.05)
    if b%2==0: put(st,s,.42,0,.15)
    else: put(nz(.10,900,5000)*env(.10,.001,32),s,.16,-.1,.2)
step=lambda s,g=.22,p=0:put(fl(fx('crate',0,.10,st=5),240,'low'),s,g,p)
ding=lambda s,k,g=.50:put(bell(1175*2**(k/12)),s,g,0,.5)
clk=lambda s:put(fx('counter',.64,1.0),s-.08,.42,0,.3)
rl=nz(.55,90,900)*np.linspace(.2,1,int(.55*SR))*(1+.5*np.sign(np.sin(2*np.pi*24*T_(.55)))); put(rl/np.abs(rl).max(),n(2),.34,0,.2)
put(fx('strain',.1,.6),n(0),.45); put(fx('jolt'),n(9)-.02,.85,0,.4); put(fx('crate',0,.5),n(9),.75,0,.4); clk(n(10)); ding(n(10),0)
for q in range(11,16): step(n(q),.20,.2)
put(fx('strain',.9,1.8),n(16),.70,.2)
for q in range(20,30,2): step(n(q),.75,.2-.03*(q-20)); put(metal(210,.25,14,q),n(q),.12)
put(metal(165,1.1,4.5,9),n(30.6),.85,.15,.5); put(fx('crate',0,.5,st=5),n(30.6),.80,.1,.5); clk(n(30)); ding(n(31),2)
for q in range(33,36): step(n(q))
wsh=lambda s,g,d=.28:put((lambda x:x/np.abs(x).max())(nz(d,500,4200)*np.hanning(int(d*SR))),s,g)
wsh(n(37.6),.20); cr=nz(.34,300,5200)*(rng.random(int(.34*SR))<.02)*1.0; cr=fl(np.convolve(cr,env(.02,.0005,200),'same'),300,'high'); cr/=np.abs(cr).max(); put(cr,n(39),.55,-.3,.4); put(metal(330,.6,7,4),n(40.6),.42,-.3,.4)
step(n(43),1.0,-.3); wsh(n(43.6),.28); put(metal(520,.9,6,6),n(45),.60,-.1,.5); clk(n(45)); ding(n(45.4),4)
for q in range(47,50): step(n(q),.2,.2)
wsh(n(51.6),.20); put(fx('counter',.64,1.0,st=-3),n(54),.6,.3,.3); step(n(57),1.0,.2); put(fl(fx('candown',st=2),400,'high'),n(57),.25,.2)
# five o'clock
tk=lambda s,g,h=1:put(nz(.03,2600*h,7000)*env(.03,.0005,160)*3,s,g,.25,.15)
for q in range(6): tk(n(58.5)+q*.25,.42,1 if q%2 else .8)
put(fx('counter',.64,.9,st=-5),n(61),.50,.25,.2)
wsh(n(70),.36,.34); put(metal(740,1.0,5,12),n(72),.55,.1,.5); put(fx('jolt',st=-4),n(72),.55,.1,.4); put(bell(2100,.5),n(72.5),.22,.1,.5); clk(n(72)); ding(n(72.8),7)
for q in range(74,78): step(n(q))
# shut, gone
put(fx('door',0,.75),D+.10,.62,0,.4); put(fx('crate',st=4),D+.54,1.0,0,.7); put(fl(fx('crate',st=9),90,'low'),D+.55,1.0)
rv=np.interp(np.cumsum(np.interp(T_(1.5),[0,.5,1.5],[1.1,1.7,1.45])),np.arange(len(loop)),loop); put(fl(rv,900,'low')*np.interp(T_(1.5),[0,.35,.7,1.5],[0,.8,.6,0]),D+.75,.60,-.1,.3); put(fx('brake',0,.5),D+.72,.18,-.2,.4)
for q in (14.4,16,18,20): c=nz(.07,700,5200)*env(.07,.001,60); put(c/np.abs(c).max(),D+q/12+.0,.55,0,.25)
CARD=17.65; put(bell(1175*2**(7/12),1.2),CARD,.42,0,.6); put(note(41.2,1.1)*1.0,CARD,.75,0,.05); put(st,CARD,.45,0,.3)
V=np.zeros(N)
for k,s in A['at'].items():
    x,_=sf.read(f'vo/V3_{k}.wav'); p=fl(x,2600,'high',2); x=fl(x,70,'high')+p*.55; x=x/np.sqrt((x[np.abs(x)>.02]**2).mean())*.17; i=int(s*SR); V[i:i+len(x)]+=x[:N-i]
e=np.abs(V); e=fl(e,6,'low',1); dk=1-.62*np.clip(e*14,0,1); dry*=dk[:,None]; wet=wet*dk+V*.10
def ir(d,s,sd): r=np.random.default_rng(sd); m=int(d*SR); return fl(r.standard_normal(m)*np.exp(-np.arange(m)/SR*s),[180,5200],'band')
W=np.stack([ss.fftconvolve(wet,ir(1.1,5.5,q))[:N] for q in(1,2)],1); W*=.055; M=dry*.62+W+V[:,None]*1.35
f=int(.05*SR); M[-f:]*=np.linspace(1,0,f)[:,None]; print('peak',np.abs(M).max()); sf.write('work/v3.wav',M*.45,SR,subtype='FLOAT')
