"""Scores for the seven films, synthesised in code around the hub's CC0 tuning fork recording. Every hit reads its frame from the film.
  python3 snd.py <film>   -> <film>_raw.wav (30 s, or SCORE_T seconds; loops)"""
import sys,os,importlib,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,HERE+'/films']
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
from clock import *
SR=48000; T=int(os.environ.get('SCORE_T',30)); NS=SR*T; t=np.arange(NS)/SR; F_=t*30; r=np.random.default_rng(2)
sr,fk=wavfile.read('fork.wav'); fk=fk.astype(float); fk=fk if fk.ndim==1 else fk.mean(1); fk/=abs(fk).max(); e=np.convolve(abs(fk),np.ones(240)/240,'same'); fk=fk[max(0,np.argmax(e>.25*e.max())-600):]
def bp(x,lo=None,hi=None,o=2): return sosfilt(butter(o,[lo,hi] if lo and hi else (lo or hi),'band' if lo and hi else 'high' if lo else 'low',fs=SR,output='sos'),x)
dry=np.zeros((NS,2)); wet=np.zeros((NS,2))
def put(x,f,g=1,pan=0,w=.4):
    """place a mono sound at frame f; tails wrap around the loop"""
    i=int(round(f/30*SR)); ix=(i+np.arange(len(x)))%NS; a=(np.clip(pan,-1,1)+1)*pi/4
    for c,k in ((0,cos(a)*1.414),(1,sin(a)*1.414)): dry[ix,c]+=x*g*k*(1-w*.5); wet[ix,c]+=x*g*k*w
def tt(d): return np.arange(int(d*SR))/SR
def edge(x,a=40,b=2000): x[:a]*=np.linspace(0,1,a); b=min(b,len(x)//3); x[-b:]*=np.linspace(1,0,b); return x
def fork(hz,dur=7,dec=2.4): q=hz/440; n=min(int(dur*SR),int(len(fk)/q)-2); return edge(np.interp(np.arange(n)*q,np.arange(len(fk)),fk)*np.exp(-np.arange(n)/SR/dec))
def bell(hz,dur=5,dec=1.6): u=tt(dur); return edge(sum(a*np.sin(2*pi*hz*k*u+k)*np.exp(-u/(dec*d)) for k,a,d in ((1,1,1),(2,.35,.8),(2.76,.3,.5),(5.4,.22,.28),(6.27,.16,.2),(8.93,.1,.12)))*.5,60)
def boom(f0=95,f1=36.7,dur=2.6,dec=.75,click=1.): u=tt(dur); x=np.tanh(np.sin(2*pi*np.cumsum(f1+(f0-f1)*np.exp(-u/.055))/SR)*np.exp(-u/dec)*2); return edge(x+click*bp(r.normal(size=len(u)),None,900)*np.exp(-u/.07))
def crack(d=.035,lo=1800,hi=9000): u=tt(d*9); return edge(bp(r.normal(size=len(u)),lo,hi)*np.exp(-u/d),20,400)
def mallet(hz,dec=.55): u=tt(dec*5); return edge((np.sin(2*pi*hz*u)*np.exp(-u/dec)+.35*np.sin(2*pi*hz*3.93*u)*np.exp(-u/dec*4.5)+.12*np.sin(2*pi*hz*9.2*u)*np.exp(-u/dec*11)),50)
def pluck(hz,dec=1.1,br=1.): u=tt(dec*4); return edge(sum(np.sin(2*pi*hz*k*(1+.0004*k*k)*u+k*1.3)*np.exp(-u/dec*(1+.55*(k-1)))*br**(k-1)/k**1.05 for k in range(1,14))*.6,30)
def knock(hz,dec=.05): u=tt(dec*10+.05); return edge(np.sin(2*pi*hz*(1+.5*np.exp(-u/.004))*u)*np.exp(-u/dec)+.5*np.sin(2*pi*hz*2.31*u)*np.exp(-u/dec*2)+.5*bp(r.normal(size=len(u)),hz*1.5,min(hz*7,20000))*np.exp(-u/dec*4),16,400)
def env(P): x,y=zip(*P); return np.interp(F_,x,y)
def nz(lo,hi): return np.stack([bp(r.normal(size=NS),lo,hi) for _ in (0,1)],1)
def cyc(h): return round(h*T)/T
def drone(root,lv,br,n=14,det=.10):
    o=np.zeros((NS,2)); L=env(lv); B=env(br)
    for c in (0,1):
        for m in range(1,n+1):
            for d in (-det,.07,.13): o[:,c]+=np.clip(B*15-m+1.5,0,1)/m**1.15*np.sin(2*pi*cyc(root*2*m*(1+d*.01)+(c*2-1)*.05*m)*t+r.uniform(0,6.28))
        o[:,c]+=1.6*np.sin(2*pi*cyc(root)*t)
    return o*L[:,None]*.075
PAD=np.zeros((NS,2))
def chord(hs,a,b,g=1.,at=40,rl=45,trem=0.):
    """bowed-voice pad between frames a and b"""
    e=np.clip((F_-a)/at,0,1)*np.clip((b-F_)/rl,0,1); e=e*e*(3-2*e); i=np.where(e>0)[0]
    if not len(i): return
    s=slice(i[0],i[-1]+1); u=t[s]
    for c in (0,1):
        for h in hs:
            for d in (-.0035,0,.0032):
                ph=2*pi*h*(1+d)*u+.22*np.sin(2*pi*(4.6+d*90)*u+c)+r.uniform(0,6.28); PAD[s,c]+=.036*g*e[s]*(1-trem*(.5+.5*np.sin(2*pi*trem*8*u)))*(np.sin(ph)+.35*np.sin(2*ph)+.18*np.sin(3*ph)+.08*np.sin(5*ph))
def riser(a,b,f0,f1,g=.035): x=np.sin(2*pi*np.cumsum(np.exp(np.interp(F_,[a,b],[np.log(f0),np.log(f1)])))/SR)*env([(0,0),(a,0),(b-3,1),(b,0),(900,0)]); return np.stack([x,np.roll(x,300)],1)*g
def whoosh(f,dur=.9,lo=250,hi=3200,g=.3,pan=0,pk=.55): u=tt(dur); q=u/dur; put(edge(bp(r.normal(size=len(u)),lo,hi)*np.where(q<pk,(q/pk)**2.2,((1-q)/(1-pk))**1.6)),f-pk*dur*30,g,pan,.4)
D1=36.708; NOTE=lambda s:D1*2**(s/12)   # semitones above D1
extra=np.zeros((NS,2)); duck=np.ones(NS)
def hush(a,b,d=.9,rl=.2):
    global duck; duck=duck*(1-d*np.clip((F_-a)/3,0,1)*np.clip((b-F_)/rl,0,1))
def pulse(a,b,st,g0,g1,f0=70,f1=41,dec=.22):
    k=a
    while k<b: put(boom(f0,f1,1.,dec,.6),k,g0+(g1-g0)*(k-a)/(b-a),0,.3); k+=st
# ---------------------------------------------------------------- films
def first_one(F):
    global extra; H=F.HIT; L=F.LAND
    for k in range(1,F.ND):
        hz=2600/1.5**(k*.92); a=.14+.042*k; put(knock(max(hz,42),.018*1.22**k),H[k],a*1.6,(-.25,.25)[k%2],.3+.02*k); put(mallet(NOTE(60-[0,3,5,7,10,12,15,17,19,22,24,27,29,31][k-1]+ (0)),.25+.05*k),H[k],.10+.008*k,(.2,-.2)[k%2],.6)
        if k>7: put(boom(90,NOTE(0)*(1 if k<12 else .9),1.6+.1*k,.3+.05*k),H[k],.10*(k-7)+.08,0,.3); put(crack(.05),H[k],.10*(k-6),0,.5)
    u=tt(3.4); cr=edge(bp(r.normal(size=len(u)),60,420)*np.interp(u,[0,2.9,3.4],[0,1,.2])*(1+.8*np.sin(2*pi*np.cumsum(9+10*u)/SR)),2000); put(cr,L-104,.55,0,.4)
    put(boom(120,30,5.5,1.7),L,1.15,0,.35); put(boom(70,36.7,4,1.0),L+3,.6,0,.5); put(crack(.12,300,7000),L,.6,0,.7)
    for j,s in enumerate((0,12,19,24,31)): put(fork(NOTE(s+12),9,3.2),L+2,.20/(1+.3*j),(-.4,.4,0,.5,-.5)[j],.6)
    deb=nz(400,5000)*env([(0,0),(L-1,0),(L+1,.5),(L+60,.10),(L+140,0),(900,0)])[:,None]*.10
    extra=drone(D1,[(0,.35),(200,.5),(420,.8),(L-14,1.1),(L-8,.05),(L-1,.03),(L,1.),(L+90,.7),(900,.35)],[(0,.3),(300,.55),(L-14,1),(L-1,.1),(L,1),(900,.3)])+deb+riser(L-190,L-10,110,440,.03)
    chord([NOTE(s) for s in (24,31,36,39)],60,300,.30); chord([NOTE(s) for s in (20,27,32,39)],270,440,.5); chord([NOTE(s) for s in (19,26,34,38,43)],410,L-8,.75); chord([NOTE(s) for s in (12,24,31,36,40,43,48)],L+2,870,1.0,30,60); hush(L-11,L-.3)
    pulse(L-190,L-14,24,.10,.34)
    put(knock(2400,.02),F.LAND+205,.18,0,.5)
    for k in range(1,F.ND): put(knock(max(2600/1.5**(k*.8),60),.016*1.18**k),853+k*2.6,.10+.012*k,(-.3,.3)[k%2],.4)   # the line stands back up
    put(knock(3400,.009),884,.30,0,.25); put(crack(.006,2500,11000),884,.20,0,.2)   # a dry fingernail: the tap
def cut_to_fit(F):
    global extra
    g=np.zeros(NS)
    for a,b in ((-14,F.CUT0+4),(85,F.CUT1+3)): g=np.maximum(g,np.clip((F_-a)/5,0,1)*np.clip((b-F_)/4,0,1)); g=np.maximum(g,np.clip((F_-900+28)/16,0,1)) if a<0 else g   # the grind leads the picture into the restart
    am=.72+.28*np.sin(2*pi*28.5*t); gr=nz(2200,11000)*.20+nz(700,1500)*.10; ton=sum(np.sin(2*pi*h*t*(1)+.8*np.sin(2*pi*28.5*t))*a for h,a in ((742,.05),(1484,.035),(2226,.03),(3710,.016))); extra=(gr+ton[:,None])*(g*am)[:,None]*.42
    for f,a in F.JAM: put(knock(150,.09),f,.55*a,0,.35); put(crack(.02,900,4000),f,.22*a,0,.4); put(boom(80,49,.8,.18),f,.35*a,0,.3)
    for j,f in enumerate(F.CLICK[:-1]): put(knock(3100-180*j,.010),f,.40,.4-.2*j,.35); put(knock(900,.03),f+1,.25,.4-.2*j,.3); put(bell(NOTE([36,39,43,46,48][j]),4,1.2),f,.20,.4-.2*j,.6); put(mallet(NOTE([24,27,31,34,36][j]),.6),f,.30,.3-.15*j,.5)
    sl=nz(1500,6000)*env([(0,0),(F.S0,0),(F.S0+20,.6),(F.S1-6,.5),(F.S1,0),(900,0)])[:,None]*.05*(1+.6*np.sin(2*pi*11*t))[:,None]; extra=extra+sl
    h=F.HOME; put(knock(420,.09),h,.6,0,.3); put(boom(90,36.7,2.4,.6),h,.5,0,.3)
    for j,s in enumerate((24,31,36,43)): put(fork(NOTE(s+12),6,2.),h,.22/(1+.3*j),(-.4,.4,0,.3)[j],.6)
    a,b=F.TURN
    for k in np.linspace(a,b-6,11): put(knock(1500,.012),k,.20,0,.3)
    put(knock(190,.2),b,.8,0,.4); put(boom(110,36.7,3.4,.9),b,.9,0,.3); put(crack(.05),b,.35,0,.5)
    for j in range(8): put(knock(260-9*j,.12),b+10+j*2.0,.32,(-.6,.6)[j%2],.45)
    put(boom(80,30,4,1.3),b+27,.9,0,.4)
    rum=nz(30,160)*env([(0,0),(F.OPEN[0]-6,0),(F.OPEN[0]+20,1),(F.OPEN[1]-20,.8),(F.OPEN[1],0),(900,0)])[:,None]*.45; extra=extra+rum+riser(F.HOME+20,F.TURN[0]+30,147,294,.018)
    extra=extra+drone(D1,[(0,.45),(168,.5),(262,.55),(448,.7),(540,.55),(604,.9),(700,1.),(850,.9),(900,.45)],[(0,.5),(260,.35),(448,.7),(560,.5),(650,.8),(860,1.),(900,.5)])
    chord([NOTE(s) for s in (24,27,31)],170,300,.35); chord([NOTE(s) for s in (20,27,32,36)],280,450,.5); chord([NOTE(s) for s in (22,29,34,38)],440,600,.55); chord([NOTE(s) for s in (12,24,31,36,40,43,48,52)],F.OPEN[0]-8,896,1.15,90,34)
    pulse(262,F.HOME-10,22,.10,.30); extra=extra+nz(5000,14000)*env([(0,0),(F.OPEN[0],0),(860,.6),(893,1),(900,.4)])[:,None]*.03
def out_of_step(F):
    global extra; arc=lambda f:float(np.interp(f,[0,365,385,520,620,720,826,880,900],[1,1,.42,.42,.55,.85,1.5,1.15,1])); S=[12,15,17,19,22,24,27,29,31,34,36,39,41,43,46]; q=np.random.default_rng(11)
    for n in range(F.NB):
        for k,(f,d) in enumerate(F.CR[n]):
            near=232<=f<372; hz=NOTE(S[n]+12)*(2**((1 if n%2 else -.6)/12) if near and n%3 else 1.)   # up close the notes rub; they come true again when the camera lets go
            put(mallet(hz,.75-.025*n),f,(.17 if d>0 else .12)*(1-.012*n)*(1.25 if near else 1)*arc(f),d*.12+(n/14-.5)*.9,.35 if near else .55)
            if n<6: put(boom(hz*1.0,hz*.5,.5,.10,.2),f,.10,0,.2)
            if d>0: put(crack(.012,2500,9000),f,.022,(n/14-.5),.6)
            if near and n in(2,3,4): put(crack(.22,140,1500),f-3,.62 if n==3 else .30,d*.7,.15); put(crack(.10,1800,7000),f-1,.16 if n==3 else .07,-d*.7,.2); put(boom(95,48,.35,.12,.3),f,.30 if n==3 else .12,d*.4,.1)
    for f,a in ((0,.55),(232,.7),(372,.62)): put(boom(80,36.7,3,.9,.3),f,a,0,.4)
    chord([NOTE(s) for s in (24,31,36)],-60,150,.35); chord([NOTE(s) for s in (22,29,34,38)],60,232,.45); chord([NOTE(s) for s in (20,21,27,33)],228,372,.42)
    chord([NOTE(s) for s in (24,31)],395,560,.26); chord([NOTE(s) for s in (17,24,32)],545,665,.42); chord([NOTE(s) for s in (22,29,34,39)],645,745,.62); chord([NOTE(s) for s in (19,26,31,35,43)],725,830,.85,60,14); chord([NOTE(s) for s in (12,24,31,36,40,43,48)],822,965,1.25,6,60)   # stripped back, then a slow climb that only resolves when they line up
    put(boom(95,36.7,3.6,1.1,.3),825,.85,0,.45); put(fork(NOTE(24),6,.9),825,.34,0,.7); put(fork(NOTE(36),5,.9),825,.20,.2,.7); put(crack(.05,300,4000),825,.10,0,.8)
    extra=drone(D1,[(0,.6),(225,.5),(240,.95),(365,.95),(385,.28),(560,.32),(700,.62),(820,1.05),(870,.9),(900,.6)],[(0,.35),(300,.6),(385,.2),(560,.3),(700,.55),(826,.95),(900,.35)])+nz(300,1400)*(.02+.01*np.sin(2*pi*t/7.5))[:,None]
def by_morning(F):
    global extra; g=np.array([F.gust(f) for f in range(901)]); G=np.interp(F_,np.arange(901),g)
    lfo=1+.45*np.sin(2*pi*cyc(.43)*t)+.3*np.sin(2*pi*cyc(1.1)*t+1); wind=(nz(180,700)*.55+nz(700,2400)*.22)*(G*lfo)[:,None]*.62; rain=nz(3500,12000)*G[:,None]*.055
    for f,a in F.FL: put(crack(.10,200,6000),f+3,.55*a,.3,.7); put(boom(70,28,5,1.6),f+5,.75*a,-.2,.6)
    q=np.random.default_rng(4)
    for i in range(46): f=16+44*q.random()**.8; put(pluck(NOTE(36+q.integers(0,30))*(1+.03*q.normal()),.14,.9),f,.15,q.uniform(-.8,.8),.4); put(crack(.006,2500,12000),f,.16,q.uniform(-.8,.8),.3)
    put(pluck(NOTE(12),2.4,.8),66,.55,0,.5)
    for f in np.arange(166,250,3.75): put(knock(1900+300*q.normal(),.006),f,.075,q.uniform(-.3,.3),.4)
    put(pluck(NOTE(24),1.8),200,.30,0,.6); put(pluck(NOTE(31),1.8),232,.28,0,.6)
    sc=[24,31,36,38,39,43,46,48,50,51,55,58,60,58,55,51,50,48,46,43,48,51,55,58,60,63]
    for k in range(F.NR): put(pluck(NOTE(sc[k]),1.1,.92),256+k*76/26,.26,(-.5,.5)[k%2]*.8,.55)
    arp=[36,43,48,51,55,60,55,51]; ch=[0,-4,-2,3]
    for k in range(64): f=344+k*118/64; put(pluck(NOTE(arp[k%8]+ch[(k//16)%4]),.55,.90),f,.17+.05*(k%8==0),sin(k*.8)*.7,.5)
    pulse(344,462,14.75,.24,.40); 
    for k in range(5): put(pluck(NOTE([48,51,55,51,48][k]),1.4,.8),470+k*17,.22,(-.3,.3)[k%2],.6); put(knock(2300,.006),470+k*17,.10,0,.4)
    chord([NOTE(s) for s in (24,27,31,36)],96,270,.28); chord([NOTE(s) for s in (24,31,36,39)],250,360,.4); chord([NOTE(s) for s in (20,27,32,36,39)],340,470,.55); chord([NOTE(s) for s in (22,29,34,38)],450,570,.5); chord([NOTE(s) for s in (12,24,31,36,40,43,48,52,55)],548,830,1.2,60,70); chord([NOTE(s) for s in (24,31,36,39)],790,905,.5)
    for j,s in enumerate((24,31,36,40,48)): put(fork(NOTE(s+12),9,3.),590,.22/(1+.25*j),(-.4,.4,0,.5,-.5)[j],.6)
    put(boom(80,36.7,3.5,1.),590,.5,0,.4)
    for k in range(26): put(bell(NOTE(q.choice([60,64,67,72,76,79])),2,.5),664+q.uniform(0,150),.028,q.uniform(-.9,.9),.7)
    extra=wind+rain+drone(D1,[(0,.8),(90,.45),(250,.4),(344,.7),(462,.55),(590,.95),(780,.7),(900,.8)],[(0,.6),(90,.3),(340,.55),(590,1.),(780,.7),(900,.6)])
def where_it_landed(F):
    global extra; T0,T1=F.T0,F.T1
    run=env([(0,1),(598,1),(618,0),(T1,0),(T1+20,1),(900,1)]); close=env([(0,1.),(78,1),(84,.95),(166,.95),(172,.18),(262,.18),(300,.9),(352,1.1),(440,1),(552,.8),(655,.3),(764,.2),(T1+10,.4),(900,1)])
    sand=(nz(4200,14000)*.16+nz(1200,3000)*.05)*(run*close*(.75+.25*np.abs(np.sin(2*pi*3.7*t))))[:,None]
    for k in range(30):
        f=k*30
        if 300<f<360 or T0<f<T1: continue
        a=.30 if f<262 else .16 if f<660 else .30; put(knock((1250,980)[k%2],.018),f,a,(-.2,.2)[k%2],.5); put(knock(190,.05),f,a*.6,0,.4)
    whoosh(330,2.2,120,2600,.55,0,.72); put(boom(100,36.7,3,.8),346,.7,0,.4)
    sc=[24,27,31,36,39,43,46,48,51,55,58,60,63,67]
    for k in range(28): f=446+k*6.9; put(mallet(NOTE(sc[k%14]+(0 if k<14 else 0)),.5),f,.12+.006*k,sin(k*1.1)*.6,.6); put(boom(75,45,.6,.12,.4),f,.08+.006*k,0,.3) if k%2==0 else None
    gr=np.zeros((NS,2)); q=np.random.default_rng(7)
    for _ in range(5200): i=int((446+q.random()**.6*190)/30*SR); L=q.integers(30,150); gr[(i+np.arange(L))%NS,q.integers(0,2)]+=q.normal(size=L)*np.exp(-np.arange(L)/(L/4))*q.uniform(.01,.05)
    for j,s in enumerate((12,24,31,36,40,48)): put(fork(NOTE(s+12),9,3.2),646,.26/(1+.25*j),(-.4,.4,0,.5,-.5,.2)[j],.6)
    put(boom(120,36.7,4,1.2),646,.9,0,.4); hush(637,645.6,.85)
    whoosh((T0+T1)/2+4,2.4,60,900,.9,0,.6); put(boom(90,30,4,1.2),T1,1.,0,.4); put(knock(140,.2),T1,.6,0,.4); u=tt(2.); put(edge(bp(r.normal(size=len(u)),80,360)*(1+.9*np.sin(2*pi*np.cumsum(14-3*u)/SR))*np.sin(pi*u/2)**2),T0,.35,0,.4)
    chord([NOTE(s) for s in (24,31,34)],-40,110,.32); chord([NOTE(s) for s in (22,29,34)],90,200,.34); chord([NOTE(s) for s in (20,27,32,36)],180,320,.42); chord([NOTE(s) for s in (24,27,31,36)],350,470,.45); chord([NOTE(s) for s in (20,27,32,39,43)],450,560,.6); chord([NOTE(s) for s in (22,29,34,38,46)],545,640,.8); chord([NOTE(s) for s in (12,24,31,36,40,43,48,52)],645,800,1.2,20,40); chord([NOTE(s) for s in (24,31,34)],800,940,.3)
    extra=sand+gr*.5+drone(D1,[(0,.5),(262,.5),(340,.9),(446,.6),(636,1.),(646,1.),(780,.7),(900,.5)],[(0,.3),(262,.35),(340,.6),(640,.9),(780,.7),(900,.3)])+riser(560,637,147,587,.028)
def hold_the_center(F):
    global extra; st=np.interp(F_,np.arange(901),[F.storm(f) for f in range(901)]); mu=env([(0,1),(322,1),(336,.16),(420,.16),(436,1),(900,1)])
    wind=(nz(120,520)*.75+nz(520,1900)*.26)*(st*mu*(1+.4*np.sin(2*pi*cyc(.37)*t)+.25*np.sin(2*pi*cyc(.9)*t)))[:,None]*.50
    whir=np.zeros((NS,2)); fr=np.arange(-1,902)
    for i,R in enumerate(F.RR):
        w=np.gradient([F.th(i,f) for f in fr])*30; W=np.abs(np.interp(F_,fr,w)); ph=np.cumsum(W)/SR; am=np.abs(np.sin(np.interp(F_,fr,[F.th(i,f) for f in fr])))**6
        hz=NOTE([12,19,24,31,36][i]); x=np.sin(2*pi*hz*t+1.2*np.sin(ph*2))*(.25+am)*np.clip(W/2,0,1.2); n=bp(r.normal(size=NS),hz*3,hz*9)*am*np.clip(W/2,0,1.2); pn=.5+.4*np.sin(ph); whir[:,0]+=(x*.05+n*.10)*pn; whir[:,1]+=(x*.05+n*.10)*(1-pn)
    for f,n in F.BOLT:
        a=.8 if f==1 else 1. if f in F.STRIKE else .45; put(crack(.09,300,9000),f,.75*a,(-.4,.4)[n%2],.6); put(boom(90,28,5,1.6),f+1,1.0*a,0,.5)
        if f in F.STRIKE: put(bell(NOTE(43 if n else 36),5,1.8),f,.30,(-.3,.3)[n%2],.6); put(knock(520,.2),f,.4,0,.5)
    put(fork(NOTE(36),8,3.),334,.45,0,.6); put(fork(NOTE(43),8,3.),376,.25,.3,.6)
    for j,f in enumerate(F.LOCK): put(knock(230+40*j,.12),f,.60,(-.4,.4,-.2,.2,0)[j],.35); put(bell(NOTE([24,31,36,40,43][j]),6,2.),f,.34,(-.4,.4,-.2,.2,0)[j],.6); put(boom(85,41,1.4,.35),f,.45,0,.3); put(knock(2600,.012),f,.25,0,.4)
    b=F.BREAK; hush(b-8,b-.4,.85); put(boom(130,30,6,1.9),b,1.2,0,.4); put(crack(.15,200,7000),b,.5,0,.7)
    for j,s in enumerate((12,24,31,36,40,48)): put(fork(NOTE(s+12),10,3.6),b,.30/(1+.22*j),(-.4,.4,0,.5,-.5,.2)[j],.6)
    pulse(68,322,18,.18,.42); pulse(436,540,18,.30,.42)
    chord([NOTE(s) for s in (24,27,31)],-40,170,.4); chord([NOTE(s) for s in (20,27,32)],150,330,.5); chord([NOTE(s) for s in (36,43)],330,440,.45); chord([NOTE(s) for s in (22,29,34,38)],425,560,.6); chord([NOTE(s) for s in (24,31,36,43)],545,b-6,.7); chord([NOTE(s) for s in (12,24,31,36,40,43,48,52)],b,880,1.25,16,70)
    whoosh(24,.7,200,2600,.35,-.6); whoosh(50,.7,200,2600,.35,.6); whoosh(860,1.2,150,2200,.4)
    extra=wind+whir*mu[:,None]+drone(D1,[(0,.8),(322,.9),(336,.3),(430,.3),(440,.9),(b-9,1.),(b,1.),(800,.7),(900,.8)],[(0,.5),(322,.7),(336,.15),(436,.6),(b,1),(800,.7),(900,.5)])
def dead_ends(F):
    global extra; st=30/(2.9*2)*2*.5
    def steps(a,b,g=.34):
        k=ceil(a/(30/5.8))
        while k*30/5.8<b: f=k*30/5.8; put(boom(105,58,.5,.07,1.2),f,g*(1.1 if k%2 else .9),(-.18,.18)[k%2],.25); put(crack(.018,900,5200),f,g*.30,(-.2,.2)[k%2],.35); k+=1
    steps(34,61); whoosh(20,1.7,120,3000,.55,0,.8); steps(69,135,.38); steps(143,209,.42);
    q=np.random.default_rng(3)
    for f,a in F.HITS: put(boom(120,36.7,2.6,.6),f,.95*a,0,.35); put(knock(95,.16),f,.7*a,0,.4); put(crack(.05,400,5000),f,.35*a,0,.6); whoosh(f-2,.6,200,2500,.30,0,.9)
    for k in range(4): put(boom(62,44,.6,.10,.2),222+k*21,.42-.05*k,0,.3); put(boom(62,44,.6,.10,.2),228+k*21,.28-.04*k,0,.3)
    u=tt(1.1)
    for k,f in enumerate((219,254)): put(edge(bp(r.normal(size=len(u)),500,2600)*np.sin(pi*u/1.1)**2,2000),f,.13,0,.35)
    for f in (240,268,289): put(mallet(NOTE(60)*(1+.02*q.normal()),.12),f,.09,.5,.8)
    fire=np.zeros((NS,2)); 
    for _ in range(1500): i=int(q.random()*NS); L=q.integers(20,220); fire[(i+np.arange(L))%NS,q.integers(0,2)]+=q.normal(size=L)*np.exp(-np.arange(L)/(L/5))*q.uniform(.01,.07)
    fire*=env([(0,.8),(304,1),(350,0),(840,0),(900,.8)])[:,None]
    I=F.IGN; extra=fire+nz(150,900)*env([(0,.05),(304,.04),(330,.35),(404,.12),(548,.12),(616,.1),(660,.3),(716,.08),(800,.5),(880,.5),(900,.05)])[:,None]*.35+riser(306,404,110,440,.03)+riser(430,I-4,147,587,.028)
    whoosh(306,1.1,150,2400,.5); whoosh(896,1.6,110,1400,.35,0,.8)
    hush(I-7,I-.4,.85); put(boom(130,36.7,5,1.5),I,1.1,0,.4); put(crack(.10,300,8000),I,.35,0,.7)
    for j,s in enumerate((12,24,31,36,40,48)): put(fork(NOTE(s+12),10,3.4),I,.30/(1+.22*j),(-.4,.4,0,.5,-.5,.2)[j],.6)
    pulse(404,I-8,18,.22,.44); pulse(I+18,720,18,.36,.26)
    chord([NOTE(s) for s in (24,30,31)],-30,215,.30); chord([NOTE(s) for s in (24,27,31)],225,330,.22); chord([NOTE(s) for s in (20,27,32,36)],312,440,.6); chord([NOTE(s) for s in (22,29,34,38,41)],425,I-6,.8); chord([NOTE(s) for s in (12,24,31,36,40,43,48,52)],I,800,1.25,14,60); chord([NOTE(s) for s in (24,31,36)],770,905,.4)
    extra=extra+drone(D1,[(0,.8),(210,.9),(216,.25),(304,.3),(404,.85),(I-7,1.),(I,1.),(760,.7),(900,.8)],[(0,.55),(210,.7),(218,.12),(304,.25),(I,1),(760,.6),(900,.55)])
# ---------------------------------------------------------------- Living Line stories (art/living-line, SCORE_T=28, 840 frames). Times in seconds, as in the drawings.
def eight_pedals(F):
    global extra; q=np.random.default_rng(5); S=30.; b=420/18
    A=[24,31,36,34,31,36,39,36, 20,27,32,36,32,39,36,32, 22,29,34,38,34,41,38,34, 24,31,36,39,43,39,36,31]
    # a two-legged tune: it limps
    k=0; f=0.
    while f<6.6*S:
        lim=(0,.62)[k%2]; put(boom(98,50,.8,.18,.9),f,.50 if k%2==0 else .26,0,.25); n=A[k%8]; put(mallet(NOTE(n+12),.30),f,.26,sin(k)*.5,.45); put(mallet(NOTE(n+15),.2),f+b*.33,.12,-sin(k)*.5,.45); put(knock(1500+200*(k%2),.012),f+b*.5,.24,.3,.4)
        f+=b*(1.18 if k%2 else .82); k+=1
    for k in range(60): put(knock(3600+500*(k%2),.005),k*3.3,.05,.5*sin(k*.35),.3)
    for k in range(6): put(pluck(NOTE(48-k*2),.25,.8),(3.3+k*.17)*S,.16,.2,.4)          # six legs fold
    u=tt(1.2); put(edge(bp(r.normal(size=len(u)),180,900)*(1+.9*np.sin(2*pi*np.cumsum(20-8*u)/SR))*np.sin(pi*u/1.2)**2,1500),5.4*S,.30,0,.4)
    for k in range(9): z=tt(.34); put(edge(bp(r.normal(size=len(z)),220+60*k,1500)*(1+.9*np.sign(np.sin(2*pi*(26+5*k)*z)))*np.sin(pi*z/.34)**2,1500),(4.75+k*.22)*S,.08+.03*k,(-.4,.4)[k%2],.3)   # the frame strains, louder each time
    for k,d in enumerate((6.62,7.02,7.38)): put(pluck(NOTE(19-2*k),1.2,.95),d*S,.75,(-.2,.2,0)[k],.4); put(crack(.05,300,6000),d*S,.62,0,.5); put(boom(100,44,.7,.2,.7),(d+.02)*S,.5,0,.25)                       # the wire snaps
    whoosh(7.45*S,.9,160,4200,1.15,0,.35); z=tt(1.2); put(edge(bp(r.normal(size=len(z)),90,700)*(z/1.2)**2.2,900),7.02*S,.95,0,.2); hush(8.12*S,8.27*S,.9)
    # nothing at all, then his own thread takes the whole weight
    put(crack(.03,400,9000),8.28*S,.8,0,.4); put(boom(120,36.7,2.4,.7,.5),8.28*S,1.05,0,.3); put(pluck(NOTE(12),3.0,.7),8.28*S,1.0,0,.5); put(pluck(NOTE(24),2.0,.8),8.29*S,.4,.2,.5)
    for k,d in enumerate((11.5,12.05,12.72,13.2,13.6,13.95,14.35)): put(knock(1900-120*k,.03),d*S,.34,(-.3,.3)[k%2],.3); put(bell(NOTE(36+[0,3,7,10,12,15,19][k]),1.6,.4),d*S,.17,(.3,-.3)[k%2],.5); put(boom(90,46,.6,.16,.6),d*S,.30+.04*k,0,.2)   # each hit is a piece locking in under his hands
    for k,s in ((8.9,24),(9.55,31),(10.2,27)): put(fork(NOTE(s+12),6,2.4),k*S,.18,.2*(-1)**int(k*10),.7)
    # the spinning: every thread a note, faster and higher as the plan fills in
    f=10.9; k=0
    while f<14.55: put(pluck(NOTE(36+[0,3,7,10,12,15,19,22][k%8]+(k//16)*[0,0,2,3,5,7][min(k//16,5)]//1),.45,.93),f*S,.13+.05*(k%8==0),.8*sin(k*.7),.55); f+=.16-.085*(f-10.9)/3.65; k+=1
    put(boom(70,36.7,2.4,.6,.4),10.9*S,.45,0,.4)
    for k in range(9): put(knock(2400-120*k,.014),(14.5+k*.15)*S,.18,-.8+k*.2,.4); put(bell(NOTE(36+[0,3,7,12,15,19,24,27,31][k]),3,.8),(14.5+k*.15)*S,.10,-.8+k*.2,.6)
    # eight pedals: now the groove is even
    g0=16.4*S
    for k in range(18):
        f=g0+k*b; air=20.3*S<f<22.2*S
        if f>27.0*S: break
        if not air: put(boom(98,46,.9,.2,.9),f,.66 if k%2==0 else .36,0,.25)
        put(knock(1700,.012),f+b*.5,.22,.3,.4); put(crack(.02,3500,11000),f+b*.5,.10,-.3,.4)
        for m in range(4):
            n=A[(k*4+m)%32]; put(mallet(NOTE(n+12),.34),f+b*m/4,.25+.10*(m==0),sin((k*4+m)*.9)*.55,.45)
        put(pluck(NOTE(A[(k*4)%32]-(0 if A[(k*4)%32]<27 else 12)),.8,.85),f,.36,0,.3)
        for m in range(7): put(knock(3600+500*(m%2),.005),f+m*b/7,.05,.5*sin(m+k),.3)
    for k in range(46):   # the ratchet winds up as he does
        f=(16.4+3.7*(k/46)**.86)*S; put(knock(2600+18*k,.006),f,.10+.0025*k,.5*sin(k*.5),.25)
    whoosh(16.35*S,1.0,200,3600,.6,0,.3); whoosh(18.15*S,.7,300,5000,.45,0,.3); whoosh(22.5*S,.9,300,4200,.4,0,.3)
    whoosh(20.45*S,1.3,220,3800,.6,0,.35); put(fork(NOTE(48),6,2.2),20.35*S,.24,.2,.6); put(boom(110,36.7,3,.8),22.33*S,.95,0,.35); put(crack(.05,300,6000),22.33*S,.30,0,.5); put(pluck(NOTE(12),2.,.8),22.33*S,.5,0,.4)
    for j,s in enumerate((24,31,36,40,48)): put(fork(NOTE(s+12),7,3.),24.1*S,.20/(1+.25*j),(-.4,.4,0,.5,-.5)[j],.6)
    whoosh(27.0*S,1.6,120,1800,.5,0,.5)
    chord([NOTE(s) for s in (24,27,31)],-20,200,.28); chord([NOTE(s) for s in (24,31)],8.4*S,11*S,.3); chord([NOTE(s) for s in (20,27,32,36)],10.8*S,13*S,.45); chord([NOTE(s) for s in (22,29,34,38)],12.8*S,16.3*S,.65); chord([NOTE(s) for s in (24,31,36,39)],16.3*S,20.4*S,.5); chord([NOTE(s) for s in (20,27,32,36,43)],20.2*S,22.4*S,.6); chord([NOTE(s) for s in (12,24,31,36,40,43,48)],23.4*S,27.2*S,1.0,40,30); chord([NOTE(s) for s in (24,27,31)],27*S,845,.25)
    extra=nz(300,1500)*(.05+.03*np.sin(2*pi*t/T*3))[:,None]+riser(14.4*S,16.3*S,147,587,.030)
def keel(F):
    global extra; S=30.; P=lambda *a:env([(x*S,y) for x,y in a]); w=1+.45*np.sin(2*pi*cyc(.21)*t)+.3*np.sin(2*pi*cyc(.47)*t+1)
    top=P((0,1),(7,1),(10,1.7),(11.2,1.2),(11.8,.03),(16.6,.03),(17.6,1),(18.6,1.),(21,.10),(25.5,.10),(28,1)); und=P((0,0),(11.4,0),(12,1),(16.8,1),(17.9,0),(30,0))
    extra=nz(140,900)*(.24*w*top)[:,None]+nz(900,5200)*(.055*w*top)[:,None]+nz(4000,12000)*(.026*top)[:,None]+nz(35,170)*(.62*und*(1+.3*np.sin(2*pi*.4*t)))[:,None]
    for f,a in ((.5,.9),(1.2,.45),(7.9,.6),(9.6,.8),(10.1,1.),(11.3,.8),(26.9,.7)): put(crack(.10,200,7000),f*S+2,.50*a,.3,.7); put(boom(75,28,5,1.6),f*S+5,.95*a,-.2,.6)
    k=0
    while k*.875<9.8: put(boom(72,36.7,1.8,.45,.5),k*.875*S,.75 if k%2==0 else .42,0,.4); k+=1
    whoosh(9.6*S,4.2,80,2600,1.0,.2,.78); put(boom(110,28,6,2.),10.15*S,1.35,0,.5); put(crack(.35,150,6000),10.15*S,.9,0,.6)
    u=tt(1.5)
    for k in (1.8,4.4,6.2,9.0,11.0,15.4,16.7,17.3): put(edge(bp(r.normal(size=len(u)),180,700)*(1+.95*np.sin(2*pi*np.cumsum(17-5*u)/SR))*np.sin(pi*u/1.5)**2,1500),k*S,.28,.4*(-1)**int(k),.4)
    for k in (12.5,13.6,14.7,15.8): put(boom(58,34,1.6,.35,.05),k*S,.75,0,.5); put(boom(54,33,1.2,.25,.05),(k+.28)*S,.45,0,.5)
    q=np.random.default_rng(3)
    for _ in range(46): f=11.8+q.random()*5; v=tt(.12); h=300+900*q.random(); put(edge(np.sin(2*pi*np.cumsum(h*(1+4*v))/SR)*np.exp(-v/.03),60),f*S,.05*q.random()+.02,q.uniform(-.7,.7),.6)
    put(fork(NOTE(36),9,3.4),13.3*S,.34,0,.7); put(fork(NOTE(43),8,3.),15.0*S,.20,.3,.7)
    put(boom(120,32,5,1.6),17.75*S,1.1,0,.4); put(crack(.25,300,8000),17.75*S,.7,0,.6); whoosh(17.6*S,2.0,160,4200,.8,-.2,.55)
    for j,s in enumerate((12,24,31,36,40,48)): put(fork(NOTE(s+12),10,3.8),18.85*S,.28/(1+.22*j),(-.4,.4,0,.5,-.5,.2)[j],.6)
    for k,s in ((0,24),(1.75,27),(3.5,31),(5.25,24),(7,20)): put(pluck(NOTE(s),2.2,.8),k*S,.32,sin(k)*.4,.55)
    for k in range(20): put(bell(NOTE([48,55,60,64,67,60,55,52][k%8]),3,.9),(20.2+k*.29)*S,.055,.7*sin(k*1.3),.7)
    chord([NOTE(s) for s in (24,27,31)],-20,5.4*S,.5); chord([NOTE(s) for s in (20,27,32)],5.2*S,8.6*S,.6); chord([NOTE(s) for s in (23,29,32)],8.3*S,10.3*S,.8); chord([NOTE(s) for s in (24,31)],13*S,17*S,.22); chord([NOTE(s) for s in (12,24,31,36,40,43,48,52)],18.4*S,26.6*S,1.15,30,50); chord([NOTE(s) for s in (24,27,31)],26.2*S,845,.45)
    extra=extra+drone(D1,[(0,.9),(300,1.1),(345,.25),(490,.35),(530,1.),(780,.7),(840,.9),(900,.9)],[(0,.5),(300,.9),(345,.08),(490,.12),(530,.9),(780,.5),(900,.5)])+riser(7.2*S,10.1*S,73,220,.04)
def haul_the_sun(F):
    global extra; S=30.; q=np.random.default_rng(9)
    def tr(T,P):
        x=P[0][1]
        for (a,b),(c,d) in zip(P,P[1:]):
            if T>=a: x=b+(d-b)*sm(a,c,min(T,c))
        return x
    W=np.array([tr(f/S,[(4.9,0),(8.7,2.5)]) if f<8.8*S else 2.5+(tr(f/S,[(14.4,0),(24.2,9.6)]) if f>14.4*S else 0) for f in range(841)])
    for k in range(1,48):
        f=np.searchsorted(W,k*.25); 
        if 0<f<840 and W[f]>0:
            j=k%4; put(boom(118-10*(j%2),50,.7,.13,1.3),f,.62 if j%2==0 else .44,(-.2,.2)[j%2],.25); put(crack(.03,250,2600),f,.20,(-.2,.2)[j%2],.3)
            if j%2==0: put(bell(1900*(1+.12*q.normal()),.6,.10),f+3,.07,-.4,.4); put(bell(1700*(1+.12*q.normal()),.6,.10),f+5,.05,-.4,.4)
    u=tt(1.3)
    for k in (1.6,2.9,5.7,7.4,12.2,13.6,16.2,18.6): put(edge(bp(r.normal(size=len(u)),300,1500)*np.sin(pi*u/1.3)**2,2000),k*S,.20,.4,.35)      # breath
    put(knock(150,.25),4.33*S,.9,0,.4); put(bell(NOTE(24),5,1.6),4.33*S,.40,0,.6); put(boom(100,36.7,3,.8),4.33*S,.8,0,.35); 
    for k in range(9): put(bell(1500+500*q.random(),.7,.12),(4.6+k*.10)*S,.10,-.5+k*.05,.5)
    v=tt(2.0); put(edge(bp(r.normal(size=len(v)),120,1400)*(1+.8*np.sin(2*pi*np.cumsum(26-9*v)/SR))*np.interp(v,[0,.12,1.5,2.],[0,1,.8,0]),800),8.75*S,.85,-.1,.4); put(boom(95,33,3,.9),10.6*S,.8,0,.4)
    put(boom(130,34,4,1.2),11.35*S,1.25,0,.35); put(crack(.10,200,7000),11.35*S,.55,.2,.6); hush(10.95*S,11.33*S,.75)
    f=11.9; g=.62
    while f<14.5: put(boom(60,38,.7,.16,.1),f*S,.42,0,.3); put(boom(58,37,.6,.14,.1),(f+.2)*S,.28,0,.3); f+=g; g*=.90
    M=[24,24,27,24,31,29,27,31,34,36]
    for k in range(10):
        f=np.searchsorted(W,2.5+k*.96+.02); put(pluck(NOTE(M[k]),1.5,.82),f,.42,-.1,.45); put(mallet(NOTE(M[k]+12),.6),f+8,.20,.3,.55)
    for f in (0.,2.2): put(pluck(NOTE(12),2.6,.7),f*S,.4,0,.5)
    put(crack(.06,600,9000),22.75*S,.6,-.3,.6); put(bell(2100,2,.4),22.75*S,.25,-.3,.6)
    for j,s in enumerate((12,24,31,36,40,48,52)): put(fork(NOTE(s+12),9,3.4),22.8*S,.28/(1+.22*j),(-.4,.4,0,.5,-.5,.2,-.2)[j],.6)
    put(boom(120,36.7,5,1.5),22.8*S,1.,0,.4)
    for i in range(30): put(bell(NOTE(q.choice([60,64,67,72,76])),2,.5),(22.3+i*.09)*S,.032,.2+.7*i/30,.7)
    whoosh(26.7*S,1.7,90,1500,.7,0,.5)
    chord([NOTE(s) for s in (24,31)],-30,4.4*S,.25); chord([NOTE(s) for s in (24,27,31)],4.3*S,8.9*S,.5); chord([NOTE(s) for s in (23,26,32)],8.7*S,10.9*S,.7); chord([NOTE(s) for s in (20,27,32)],11.3*S,14.6*S,.4); chord([NOTE(s) for s in (24,31,36)],14.4*S,17*S,.55); chord([NOTE(s) for s in (20,27,32,36)],16.8*S,19.6*S,.75); chord([NOTE(s) for s in (22,29,34,38,41)],19.4*S,22.7*S,.95); chord([NOTE(s) for s in (12,24,31,36,40,43,48,52)],22.75*S,27*S,1.25,16,40)
    extra=nz(60,420)*(env([(0,.14),(4.8*S,.14),(6*S,.20),(14.5*S,.12),(16*S,.22),(23*S,.2),(25*S,.1),(840,.14),(900,.14)]))[:,None]+drone(D1,[(0,.55),(130,.6),(260,.9),(330,.5),(430,.8),(680,1.1),(800,.7),(840,.55),(900,.55)],[(0,.2),(260,.6),(330,.2),(430,.45),(684,1.),(800,.6),(840,.2),(900,.2)])+riser(16*S,22.7*S,73,294,.028)
if __name__=='__main__':
    n=sys.argv[1]; F=importlib.import_module(n) if T==30 else None; globals()[n](F); k=int(4.2*SR); u=np.arange(k)/SR; ir=np.stack([bp(r.normal(size=k),120,6500)*np.exp(-u/.9) for _ in (0,1)],1); ir/=np.sqrt((ir**2).sum(0)); W=wet+PAD*.9
    Wr=np.stack([np.fft.irfft(np.fft.rfft(W[:,c])*np.fft.rfft(np.r_[ir[:,c],np.zeros(NS-k)]),NS) for c in (0,1)],1); m=(dry+PAD+extra+.55*Wr)*duck[:,None]; m-=m.mean(0)
    w=np.sqrt(np.convolve((m**2).mean(1),np.ones(SR//4)/(SR//4),'same')); q=np.quantile(w,.9); w2=np.sqrt(np.convolve(np.tile((m**2).mean(1)[::40],3),np.hanning(2*SR//40)/np.hanning(2*SR//40).sum(),'same'))[NS//40:2*NS//40]; g=np.interp(np.arange(NS),np.arange(NS//40)*40,np.clip((np.quantile(w2,.8)/np.maximum(w2,1e-6))**.38,.8,2.)); m=np.tanh(m*g[:,None]/q*.42); wavfile.write(n+'_raw.wav',SR,(m/np.abs(m).max()*.9).astype('f4')); print(n,'peak/rms',round(float(np.abs(m).max()),2),[round(float(x),2) for x in np.sqrt((m**2).mean(1)).reshape(T,-1).mean(1)])
