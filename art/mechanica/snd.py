"""Scores for the seven films, synthesised in code around the hub's CC0 tuning fork recording. Every hit reads its frame from the film.
  python3 snd.py <film>   -> <film>_raw.wav (30 s, loops)"""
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
        hz=2600/1.5**(k*.92); a=.16+.030*k; put(knock(max(hz,42),.018*1.22**k),H[k],a*1.6,(-.25,.25)[k%2],.3+.02*k); put(mallet(NOTE(60-[0,3,5,7,10,12,15,17,19,22,24,27,29,31][k-1]+ (0)),.25+.05*k),H[k],.10+.008*k,(.2,-.2)[k%2],.6)
        if k>7: put(boom(90,NOTE(0)*(1 if k<12 else .9),1.6+.1*k,.3+.05*k),H[k],.10*(k-7)+.08,0,.3); put(crack(.05),H[k],.10*(k-6),0,.5)
    u=tt(3.4); cr=edge(bp(r.normal(size=len(u)),60,420)*np.interp(u,[0,2.9,3.4],[0,1,.2])*(1+.8*np.sin(2*pi*np.cumsum(9+10*u)/SR)),2000); put(cr,L-104,.55,0,.4)
    put(boom(120,30,5.5,1.7),L,1.15,0,.35); put(boom(70,36.7,4,1.0),L+3,.6,0,.5); put(crack(.12,300,7000),L,.6,0,.7)
    for j,s in enumerate((0,12,19,24,31)): put(fork(NOTE(s+12),9,3.2),L+2,.20/(1+.3*j),(-.4,.4,0,.5,-.5)[j],.6)
    deb=nz(400,5000)*env([(0,0),(L-1,0),(L+1,.5),(L+60,.10),(L+140,0),(900,0)])[:,None]*.10
    extra=drone(D1,[(0,.35),(200,.5),(420,.8),(L-14,1.1),(L-8,.05),(L-1,.03),(L,1.),(L+90,.7),(900,.35)],[(0,.3),(300,.55),(L-14,1),(L-1,.1),(L,1),(900,.3)])+deb+riser(L-190,L-10,110,440,.03)
    chord([NOTE(s) for s in (24,31,36,39)],60,300,.30); chord([NOTE(s) for s in (20,27,32,39)],270,440,.5); chord([NOTE(s) for s in (19,26,34,38,43)],410,L-8,.75); chord([NOTE(s) for s in (12,24,31,36,40,43,48)],L+2,870,1.0,30,60); hush(L-11,L-.3)
    pulse(L-190,L-14,24,.10,.34)
    put(knock(2400,.02),F.LAND+205,.18,0,.5)
def cut_to_fit(F):
    global extra
    g=np.zeros(NS)
    for a,b in ((-14,F.CUT0+4),(85,F.CUT1+3)): g=np.maximum(g,np.clip((F_-a)/5,0,1)*np.clip((b-F_)/4,0,1)); g=np.maximum(g,np.clip((F_-900-a)/12,0,1)) if a<0 else g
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
    global extra; S=[12,15,17,19,22,24,27,29,31,34,36,39,41,43,46]
    for n in range(F.NB):
        hz=NOTE(S[n]+12)
        for k,(f,d) in enumerate(F.CR[n]):
            big=1.25 if n==F.EM else 1.; put(mallet(hz,.75-.025*n),f,(.17 if d>0 else .12)*big*(1-.012*n),d*.12+(n/14-.5)*.9,.55)
            if n<6: put(boom(hz*1.0,hz*.5,.5,.10,.2),f,.10,0,.2)
            if d>0: put(crack(.012,2500,9000),f,.022,(n/14-.5),.6)
            if n==F.EM and d>0: put(fork(hz*2,3,.9),f,.07,0,.6)
    for f in (0,300,450,600): put(boom(80,36.7,3,.9,.3),f,.55,0,.4)
    chord([NOTE(s) for s in (24,31,36)],-60,150,.35); chord([NOTE(s) for s in (22,29,34,38)],120,320,.45); chord([NOTE(s) for s in (20,27,32,39)],290,470,.5); chord([NOTE(s) for s in (17,24,29,36)],440,620,.55); chord([NOTE(s) for s in (22,29,34,41)],590,760,.6); chord([NOTE(s) for s in (24,31,36,43)],730,960,.7)
    extra=drone(D1,[(0,.6),(300,.55),(450,.8),(700,.75),(900,.6)],[(0,.35),(300,.45),(450,.6),(700,.6),(900,.35)])+nz(300,1400)*(.02+.01*np.sin(2*pi*t/7.5))[:,None]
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
        a=1. if f in (262,299) else .45; put(crack(.09,300,9000),f,.75*a,(-.4,.4)[n%2],.6); put(boom(90,28,5,1.6),f+1,1.0*a,0,.5)
        if a==1.: put(bell(NOTE(43 if n else 36),5,1.8),f,.30,(-.3,.3)[n%2],.6); put(knock(520,.2),f,.4,0,.5)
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
# ---------------------------------------------------------------- Living Line loops (art/living-line, SCORE_T=14, 420 frames)
def eight_pedals(F):
    global extra; E=420; q=np.random.default_rng(5); b=E/18
    whoosh(292,1.3,220,3800,.6,0,.35); put(boom(110,36.7,3,.8),336,.95,0,.35); put(crack(.05,300,6000),336,.30,0,.5); put(pluck(NOTE(12),2.,.8),336,.5,0,.4); put(fork(NOTE(48),6,2.2),288,.22,.2,.6)
    for k in range(18): put(boom(98,46,.9,.2,.9),k*b,.0 if k in (12,13,14) else .62 if k%2==0 else .34,0,.25) if 0 else put(boom(98,46,.9,.2,.9) if k not in (12,13,14) else tt(.1)*0,k*b,.62 if k%2==0 else .34,0,.25); put(knock(1700,.012),(k+.5)*b,.22,.3,.4); put(crack(.02,3500,11000),(k+.5)*b,.10,-.3,.4)
    for k in range(126): put(knock(3600+500*(k%2),.005),k*E/126,.055,.5*sin(k*.35),.3)
    A=[24,31,36,34,31,36,39,36, 20,27,32,36,32,39,36,32, 22,29,34,38,34,41,38,34, 24,31,36,39,43,39,36,31]; 
    for k in range(72):
        n=A[(k//1)%32 if k<64 else 24+k%8]; 
        if k%4!=3 or k%8==7: put(mallet(NOTE(n+12),.34),k*b/4,.24+.10*(k%4==0),sin(k*.9)*.55,.45)
        if k%4==0: put(pluck(NOTE(n if n<27 else n-12),.8,.85),k*b/4,.34,0,.3)
    for k in (0,140,285): put(fork(NOTE((36,32,43)[k//140]),5,1.8),k,.22,0,.6)
    chord([NOTE(s) for s in (24,31,36,39)],-30,150,.35); chord([NOTE(s) for s in (20,27,32,36)],110,240,.4); chord([NOTE(s) for s in (22,29,34,38)],200,320,.45); chord([NOTE(s) for s in (24,31,36,43)],285,450,.6)
    extra=nz(300,1500)*(.05+.03*np.sin(2*pi*t/T*3))[:,None]
def keel(F):
    global extra; E=420; w=sum(np.sin(2*pi*k*t/T+p)*a for k,a,p in ((2,.5,.3),(3,.35,1.7),(5,.2,.4))); extra=nz(140,900)*(.22+.14*w)[:,None]+nz(900,5200)*(.05+.045*np.clip(w,0,1))[:,None]+nz(4000,12000)*.022
    for f,a in ((.03,1.),(.47,.9),(.86,.7)): put(crack(.10,200,7000),f*E+2,.50*a,.3,.7); put(boom(75,28,5,1.6),f*E+5,.95*a,-.2,.6)
    for k in range(8): put(boom(72,36.7,1.8,.45,.5),k*E/8,.75 if k%2==0 else .42,0,.4)
    whoosh(212,3.,110,2600,.9,0,.5); put(boom(85,30,4,1.3),214,1.,0,.4)
    u=tt(1.5)
    for k in (60,170,275,372): put(edge(bp(r.normal(size=len(u)),180,700)*(1+.95*np.sin(2*pi*np.cumsum(17-5*u)/SR))*np.sin(pi*u/1.5)**2,1500),k,.24,.4,.4)
    for k,s in ((0,24),(52,27),(105,31),(140,24),(192,20),(245,27),(292,22),(330,29),(372,31)): put(pluck(NOTE(s),2.2,.8),k,.32,sin(k)*.4,.55)
    for j,s in enumerate((24,31,36,43)): put(fork(NOTE(s+12),7,2.6),294,.24/(1+.3*j),(-.4,.4,0,.3)[j],.6)
    chord([NOTE(s) for s in (24,27,31)],-30,150,.5); chord([NOTE(s) for s in (20,27,32)],120,300,.55); chord([NOTE(s) for s in (12,24,31,36,40)],290,455,.8); extra=extra+drone(D1,[(0,.9),(420,.9),(900,.9)],[(0,.5),(290,.6),(330,.9),(420,.5),(900,.5)])
def haul_the_sun(F):
    global extra; E=420; whoosh(404,1.5,90,1500,.6,0,.55); c=E/9; q=np.random.default_rng(9)
    for k in range(9):
        for j,o in enumerate((0.,.25,.5,.75)): put(boom(118-10*(j%2),50,.7,.13,1.3),(k+o)*c,.58 if j%2==0 else .40,(-.2,.2)[j%2],.25); put(crack(.03,250,2600),(k+o)*c,.18,(-.2,.2)[j%2],.3)
        for m in range(3): put(bell(1900*(1+.12*q.normal()),.6,.10),(k+.08+.5*(m%2))*c+m*1.7,.07,-.4,.4)
        u=tt(.8); put(edge(bp(r.normal(size=len(u)),350,1800)*np.sin(pi*u/.8)**2,1500),(k+.4)*c,.16,.5,.35)
    M=[24,24,27,24,31,29,27,24,22]
    for k in range(9): put(pluck(NOTE(M[k]-0),1.5,.82),k*c,.42,-.1,.45); put(mallet(NOTE(M[k]+12),.6),(k+.5)*c,.18,.3,.55)
    for j,s in enumerate((12,24,31,36,40,48)): put(fork(NOTE(s+12),7,2.6),286,.26/(1+.25*j),(-.4,.4,0,.5,-.5,.2)[j],.6)
    put(boom(120,36.7,4,1.1),286,.8,0,.4); chord([NOTE(s) for s in (24,27,31)],-40,150,.45); chord([NOTE(s) for s in (20,27,32,36)],125,215,.6); chord([NOTE(s) for s in (22,29,34,38)],195,286,.75); chord([NOTE(s) for s in (12,24,31,36,40,43,48)],284,455,1.1,14,50)
    extra=nz(60,420)*(.16+.05*np.sin(2*pi*t/T*9))[:,None]+drone(D1,[(0,.8),(280,1.),(420,.8),(900,.8)],[(0,.5),(286,1.),(420,.5),(900,.5)])+riser(200,286,147,294,.02)
if __name__=='__main__':
    n=sys.argv[1]; F=importlib.import_module(n) if T==30 else None; globals()[n](F); k=int(4.2*SR); u=np.arange(k)/SR; ir=np.stack([bp(r.normal(size=k),120,6500)*np.exp(-u/.9) for _ in (0,1)],1); ir/=np.sqrt((ir**2).sum(0)); W=wet+PAD*.9
    Wr=np.stack([np.fft.irfft(np.fft.rfft(W[:,c])*np.fft.rfft(np.r_[ir[:,c],np.zeros(NS-k)]),NS) for c in (0,1)],1); m=(dry+PAD+extra+.55*Wr)*duck[:,None]; m-=m.mean(0)
    w=np.sqrt(np.convolve((m**2).mean(1),np.ones(SR//4)/(SR//4),'same')); q=np.quantile(w,.9); w2=np.sqrt(np.convolve(np.tile((m**2).mean(1)[::40],3),np.hanning(2*SR//40)/np.hanning(2*SR//40).sum(),'same'))[NS//40:2*NS//40]; g=np.interp(np.arange(NS),np.arange(NS//40)*40,np.clip((np.quantile(w2,.8)/np.maximum(w2,1e-6))**.38,.8,2.)); m=np.tanh(m*g[:,None]/q*.42); wavfile.write(n+'_raw.wav',SR,(m/np.abs(m).max()*.9).astype('f4')); print(n,'peak/rms',round(float(np.abs(m).max()),2),[round(float(x),2) for x in np.sqrt((m**2).mean(1)).reshape(T,-1).mean(1)])
