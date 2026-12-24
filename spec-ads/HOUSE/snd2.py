"""Sound for the two house ads: everything but the voice is synthesised here. python3 snd2.py mara|pip -> <ad>_raw.wav"""
import sys,numpy as np,soundfile as sf,math
from scipy.signal import butter,sosfilt,fftconvolve
ad=sys.argv[1]; T=__import__(ad+'_times'); SR=48000; NS=int(T.END*SR); r=np.random.default_rng(5)
def bp(x,lo=None,hi=None,o=2): return sosfilt(butter(o,[lo,hi] if lo and hi else (lo or hi),'band' if lo and hi else 'high' if lo else 'low',fs=SR,output='sos'),x)
def tt(d): return np.arange(int(d*SR))/SR
def edge(x,a=40,b=1500): x=x.copy(); x[:a]*=np.linspace(0,1,a); b=min(b,len(x)//3); x[-b:]*=np.linspace(1,0,b); return x
def N(d,lo,hi): return bp(r.normal(size=int(d*SR)),lo,hi)
def knock(hz,dec=.05): u=tt(dec*10+.05); return edge(np.sin(2*np.pi*hz*(1+.5*np.exp(-u/.004))*u)*np.exp(-u/dec)+.5*np.sin(2*np.pi*hz*2.31*u)*np.exp(-u/dec*2)+.5*bp(r.normal(size=len(u)),hz*1.5,min(hz*7,20000))*np.exp(-u/dec*4),16,400)
def pluck(hz,dec=1.1,br=1.,k0=14): u=tt(dec*3); return edge(sum(np.sin(2*np.pi*hz*k*(1+.0004*k*k)*u+k*1.3)*np.exp(-u/dec*(1+.55*(k-1)))*br**(k-1)/k**1.05 for k in range(1,k0) if hz*k<16000)*.6,30)
def mallet(hz,dec=.55): u=tt(dec*5); return edge((np.sin(2*np.pi*hz*u)*np.exp(-u/dec)+.35*np.sin(2*np.pi*hz*3.93*u)*np.exp(-u/dec*4.5)+.12*np.sin(2*np.pi*hz*9.2*u)*np.exp(-u/dec*11)),50)
def bell(hz,dur=2,dec=.8): u=tt(dur); return edge(sum(a*np.sin(2*np.pi*hz*k*u+k)*np.exp(-u/(dec*d)) for k,a,d in ((1,1,1),(2.76,.4,.5),(5.4,.22,.28),(8.93,.1,.12)) if hz*k<20000)*.5,40)
def boom(f0=95,f1=48,dur=1.2,dec=.25): u=tt(dur); return edge(np.tanh(np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-u/.04))/SR)*np.exp(-u/dec)*1.8))
def shaker(d=.05,g=1): u=tt(.16); return edge(bp(r.normal(size=len(u)),5200,14000)*np.minimum(1,u/.012)*np.exp(-np.maximum(u-.012,0)/d)*g,20,300)
def brush(d=.10): u=tt(.35); return edge(bp(r.normal(size=len(u)),1400,8000)*np.minimum(1,u/.004)*np.exp(-u/d),20,600)
mus=np.zeros((NS,2)); fx=np.zeros((NS,2)); wet=np.zeros((NS,2)); vo=np.zeros((NS,2))
def put(bus,x,s,g=1,pan=0,w=.2):
    i=int(round(s*SR)); ix=(i+np.arange(len(x)))%NS; a=(np.clip(pan,-1,1)+1)*np.pi/4
    for c,k in((0,math.cos(a)*1.414),(1,math.sin(a)*1.414)): np.add.at(bus[:,c],ix,x*g*k); np.add.at(wet[:,c],ix,x*g*k*w)
def slide(f0,f1,d,curve=1): u=tt(d); q=(u/d)**curve; return np.sin(2*np.pi*np.cumsum(f0*(f1/f0)**q)/SR)
M=lambda n:440*2**((n-69)/12)
def swell(d,lo,hi,pk=.6,g=1): u=tt(d); q=u/d; return edge(bp(r.normal(size=len(u)),lo,hi)*np.where(q<pk,(q/pk)**1.8,((1-q)/(1-pk))**1.5)*g)
B=T.END/32
if ad=='mara':
    # upright bass and nylon plucks in D dorian, brushes; it drops out for the water and the punchline
    quiet=[(7.95,9.75),(13.45,14.7)]; q=lambda s:any(a<=s<b for a,b in quiet)
    prog=[(38,(62,65,69,72)),(38,(62,65,69,71)),(43,(59,65,67,71)),(45,(60,64,67,72))]
    for b in range(32):
        s=b*B; root,ch=prog[(b//8)%4] if b<24 else prog[(b//4)%2*3]; 
        if q(s): continue
        if b%4 in(0,2) : put(mus,pluck(M(root if b%4==0 else root+7),.55,.55,7),s,.34,0,.08)
        if b%4==3: put(mus,pluck(M(root+(10 if b%8==3 else 12)),.4,.5,7),s+B/2,.20,0,.08)
        for k,o in enumerate((.0,.5) if b%2 else (.5,)): put(mus,pluck(M(ch[(b+k)%4]),.75,.62),s+o*B+r.normal(0,.006),.105,(-.35,.35)[b%2],.35)
        put(mus,brush(.10 if b%2 else .05),s,.05 if b%2 else .028,.15,.2); put(mus,shaker(.03),s+B/2,.020,-.3,.1)
        if b%8==0: put(mus,mallet(M(ch[3]+12),.6),s,.05,.3,.6)
    put(fx,bp(r.normal(size=NS),90,900)*.004,0,1,0,0) # room
    def zipper(s,d,up,g=.5):
        n=46
        for k in range(n):
            e=k/n; z=s+d*(e+.05*math.sin(e*6)); hz=(1500+1500*e) if up else (3000-1500*e); u=tt(.016); put(fx,edge(bp(r.normal(size=len(u)),hz*.7,min(hz*3.2,18000))*np.exp(-u/.0035)+.25*np.sin(2*np.pi*hz*u)*np.exp(-u/.004),8,120),z,g*(.65+.35*math.sin(math.pi*min(1,e*1.1+.1))),-.45+.9*(e if up else 1-e),.25)
        put(fx,swell(d+.05,1200,5200,.7,.06),s,1,0,.2); put(fx,knock(2600,.012),s+d,.20,.45 if up else -.45,.3); put(fx,bell(3950,.7,.12),s+d+.02,.035,.45 if up else -.45,.4)
    zipper(T.ZIPO,.52,True); zipper(T.ZIPC,.48,False)
    for s,p in((T.ZIPO+.75,.4),(T.ZIPO+1.0,.4),(2.62,.4),(T.ZIPC+.72,-.4),(T.ZIPC+.98,-.4)): put(fx,bell(4300+r.uniform(-300,300),.4,.06),s,.022,p,.4)
    for s,p in((4.45,-.4),(7.2,.5),(7.24,-.5),(13.6,.4),(13.66,-.4),(15.1,.1)): put(fx,knock(1700+r.uniform(-300,300),.02),s,.10,p,.3); put(fx,swell(.28,500,3500,.4,.05),s-.18,1,p,.1) # buckle and webbing
    put(fx,boom(150,85,.35,.05),4.62,.22,-.2,.15); put(fx,knock(300,.03),4.62,.16,-.2,.2); put(fx,boom(150,85,.35,.05),6.05,.20,.1,.15); put(fx,knock(1500,.012),5.44,.16,.2,.3); put(fx,swell(.22,400,4200,.7,.12),5.24,1,.1,.2)
    for s in(9.70,14.78): put(fx,swell(.22,300,2500,.6,.06),s-.10,1,0,.2)
    # the water: enamel creak, stream, drops on canvas, drips after
    put(fx,bell(620,1.2,.35),7.36,.05,.4,.4); a,b=T.POUR; d=b-a+.25; u=tt(d); en=np.interp(u,[0,.16,.36,d-.45,d],[0,.0,1,.9,0]); st=(bp(r.normal(size=len(u)),350,2600)*.8+bp(r.normal(size=len(u)),2600,9000)*.35)*(1+.5*bp(r.normal(size=len(u)),None,14)*12)*en; put(fx,edge(st),a,.085,.05,.3)
    for k in range(120): s=a+.5+(b-a-.35)*r.random(); hz=r.uniform(500,1900); u=tt(.06); put(fx,edge(np.sin(2*np.pi*np.cumsum(hz*(1+.9*u/.06))/SR)*np.exp(-u/.014),20,200),s,.045*r.uniform(.3,1),r.uniform(-.7,.7),.3)
    for k in range(60): put(fx,knock(r.uniform(180,420),.012),a+.5+(b-a-.35)*r.random(),.06*r.uniform(.3,1),r.uniform(-.5,.5),.1)
    for s,h in((9.78,900),(9.98,1250),(11.05,1050),(11.52,1400),(13.2,980)): u=tt(.09); put(fx,edge(np.sin(2*np.pi*np.cumsum(h*(1+1.1*u/.09))/SR)*np.exp(-u/.022),20,300),s,.10,r.uniform(-.5,.5),.7)
    for k in range(5): put(fx,swell(.10,700,6000,.5,.16),T.SHAKE+k*.088,1,(-.6,.6)[k%2],.2)  # shaking off
    for k in range(26): put(fx,knock(r.uniform(900,2600),.006),T.SHAKE+.1+.5*r.random(),.05,r.uniform(-.9,.9),.3)
    c=T.CARDT; [put(mus,mallet(M(n),.9),c+.02+.05*j,.10,(-.3,0,.3,.1)[j],.6) for j,n in enumerate((62,69,74,77))]; put(fx,boom(90,55,1,.22),c,.22,0,.2)
    revd,revg=1.1,.16
else:
    q=lambda s:any(a<=s<b for a,b in((6.50,8.05),(11.75,12.5)))
    riff=[40,None,43,45,None,45,46,47, 40,None,43,45,None,50,47,45]; ch=[(52,56,59,62),(52,55,59,64)]
    for b in range(32):
        s=b*B
        if q(s): continue
        for h in(0,1):
            n=riff[(b*2+h)%16]; 
            if n and not q(s+h*B/2): put(mus,np.tanh(pluck(M(n),.34,.80,16)*1.6),s+h*B/2,.20,0,.12)
        put(mus,shaker(.025),s,.05,.3,.1); put(mus,shaker(.045),s+B/2,.075,.3,.1)
        if b%2: put(mus,brush(.07),s,.12,-.1,.25); put(mus,knock(330,.02),s,.10,-.1,.2)
        else: put(mus,boom(110,52,.6,.12),s,.26,0,.05)
        if b%4==3:
            for j,n in enumerate(ch[(b//8)%2]): put(mus,pluck(M(n+12),.22,.8),s+B/2+.008*j,.055,.45,.4)
    # landing, blinks, the long look
    put(fx,boom(150,60,.6,.10),.09,.40,0,.2); put(fx,knock(240,.05),.09,.35,0,.2); u=tt(.35); put(fx,edge(np.sin(2*np.pi*np.cumsum(190+120*np.sin(2*np.pi*9*u)*np.exp(-u/.10))/SR)*np.exp(-u/.12)),.12,.16,0,.2)
    for s in(.42,2.05,4.45,8.1): put(fx,knock(1250,.008),s,.07,0,.2)
    put(fx,swell(.45,250,3000,.62,.22),2.17,1,0,.3); [put(fx,mallet(M(n),.35),2.47+.055*j,.10,.2,.5) for j,n in enumerate((76,71,64))]   # the reveal
    put(fx,knock(560,.05),3.27,.25,.5,.4); put(fx,bell(1180,.8,.22),3.27,.09,.5,.4)
    # the bottle comes over; one drop; the egg disagrees
    put(fx,swell(.7,180,1500,.7,.16),5.72,1,.3,.2); put(fx,slide(300,900,.30)*np.hanning(int(.30*SR)),6.22,.05,-.2,.4)
    d=T.DROP; put(fx,edge(slide(1900,420,d[1]-d[0],.8)*np.linspace(.4,1,int((d[1]-d[0])*SR))),d[0],.10,-.3,.5)
    put(fx,edge(N(.16,300,4500)*np.exp(-tt(.16)/.03)),d[1],.45,-.3,.3); put(fx,boom(210,70,.5,.09),d[1],.45,-.3,.2)
    u=tt(1.5); put(fx,edge(bp(r.normal(size=len(u)),4200,15000)*np.interp(u,[0,.03,.5,1.5],[0,1,.55,0])*(1+.7*np.sign(bp(r.normal(size=len(u)),None,60)))),d[1],.075,-.35,.3)
    u=tt(.55); put(fx,edge(np.sin(2*np.pi*np.cumsum(170+260*np.abs(np.sin(2*np.pi*5.4*u)))/SR)*np.interp(u,[0,.02,.5,.55],[0,1,.6,0])),d[1]+.03,.10,-.3,.2)  # wobble
    put(fx,edge(slide(230,980,.24)*np.exp(-tt(.24)/.2)),d[1]+.55,.18,-.3,.3); put(fx,knock(420,.05),d[1]+.97,.28,-.4,.3); put(fx,edge(slide(1500,300,.45)*np.interp(tt(.45),[0,.45],[1,0])),d[1]+1.02,.09,-.8,.4); put(fx,swell(.5,500,5000,.3,.18),d[1]+.98,1,-.8,.2)
    for k in range(3): put(fx,bell(2300+300*k,.5,.10),d[1]+1.55+.07*k,.05,-.7,.5)
    m=T.MILK; put(fx,swell(m[1]-m[0]+.05,300,2600,.85,.20),m[0],1,.5,.2); put(fx,knock(480,.07),m[1],.40,.4,.3); put(fx,bell(1420,1.1,.35),m[1],.16,.4,.4); u=tt(.5); put(fx,edge(np.sin(2*np.pi*np.cumsum(260+90*np.sin(2*np.pi*3.4*u))/SR)*np.exp(-u/.16)),m[1]+.05,.09,.4,.3)
    for k in range(3): put(fx,bell(1420,.5,.16),12.03+.155*k,.12,.4,.4); put(fx,knock(900,.012),12.03+.155*k,.14,.4,.2)
    c=T.CARDT; put(fx,boom(130,46,1.4,.35),c,.42,0,.2); put(fx,knock(190,.07),c,.30,0,.3); [put(mus,np.tanh(pluck(M(n),.9,.8)*1.3),c+.012*j,.12,(-.4,-.1,.2,.4)[j],.5) for j,n in enumerate((40,52,56,59))]
    revd,revg=.7,.14
import soundfile as sf
for n,s in T.VO.items(): x,_=sf.read(f'vo/{n}.wav'); put(vo,x,s,1.0,0,.10)
u=tt(revd*2); ir=np.stack([bp(r.normal(size=len(u)),180,7000)*np.exp(-u/(revd/3.2)) for _ in(0,1)],1); ir/=np.sqrt((ir**2).sum(0)); W=np.stack([fftconvolve(np.tile(wet[:,c],2),ir[:,c])[NS:2*NS] for c in(0,1)],1)
e=np.abs(vo).max(1); from scipy.ndimage import maximum_filter1d,uniform_filter1d; e=uniform_filter1d(maximum_filter1d(np.clip(e/.06,0,1),int(.16*SR),mode='wrap'),int(.09*SR),mode='wrap'); dk=1-.55*e
mix=mus*dk[:,None]*float(sys.argv[2] if len(sys.argv)>2 else .8)+fx*(1-.25*e)[:,None]*1.0+vo*1.9+W*revg*4*(1-.3*e)[:,None]; mix=np.tanh(mix*1.1/ max(1e-6,1))
sf.write(ad+'_raw.wav',mix,SR,subtype='FLOAT'); print(ad,'peak',np.abs(mix).max(),'rms vo/mus/fx',*(round(float(np.sqrt((x**2).mean())),4) for x in(vo*1.9,mus,fx)))
