"""BOONE sound, all synthesised (no samples, no licences) + voice. -> out/mix.wav"""
import numpy as np, soundfile as sf, scipy.signal as ss
from film_times import VO,END
import os,json
if os.environ.get('SNDVO'): VO=json.loads(os.environ['SNDVO'])
SR=48000; N=int(END*SR); rg=np.random.default_rng(8)
def bp(x,a,b,o=2): return ss.sosfilt(ss.butter(o,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a,o=2): return ss.sosfilt(ss.butter(o,a,'low',fs=SR,output='sos'),x)
def hp(x,a,o=2): return ss.sosfilt(ss.butter(o,a,'high',fs=SR,output='sos'),x)
def T(d): return np.arange(int(d*SR))/SR
nz=lambda d: rg.standard_normal(int(d*SR))
Lb=np.zeros((N,2)); 
def add(x,t,g=1,pan=0,bus=None):
    b=Lb if bus is None else bus; i=int(t*SR)
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i); 
    if n>0: b[i:i+n,0]+=x[:n]*g*np.cos((pan+1)*np.pi/4)*1.414; b[i:i+n,1]+=x[:n]*g*np.sin((pan+1)*np.pi/4)*1.414
def modal(d,fs,dec,am): t=T(d); return sum(a*np.exp(-t*k)*np.sin(2*np.pi*f*t+rg.uniform(0,6)) for f,k,a in zip(fs,dec,am))
def drum_hit(s=1): # can on an empty steel drum
    x=modal(1.6,[62,93,141,212,287,391,523,688],[6,7,8,9,11,14,18,24],[1,.8,.6,.45,.35,.25,.16,.1]); c=bp(nz(.05),1800,7000)*np.exp(-T(.05)*110); x[:len(c)]+=c*1.2; k=modal(.3,[1710,2630,4120],[30,40,55],[.25,.18,.1]); x[:len(k)]+=k; return x*s
def step(): x=lp(nz(.22),170)*np.exp(-T(.22)*22)*3.4; c=bp(nz(.05),500,2400)*np.exp(-T(.05)*80)*.35; x[:len(c)]+=c; return x
def clack(f=900,d=.09): x=modal(d,[f,f*1.62,f*2.7],[45,60,80],[1,.6,.35]); c=bp(nz(d),f,f*5)*np.exp(-T(d)*90)*.6; return x*.5+c
def slam(): x=lp(nz(1.3),120)*np.exp(-T(1.3)*5)*4; y=modal(1.3,[48,71,109,173,241,333],[4,5,7,10,14,20],[1.2,1,.7,.5,.3,.2]); z=bp(nz(.7),700,5200)*np.exp(-T(.7)*10)*.8; x+=y; x[:len(z)]+=z; return x
# room, lamp hum, diesel outside
t=T(END); amb=lp(nz(END),420)*.020; add(amb,0,1); add(lp(nz(END),300)*.016,0,1,.6)
hum=sum(a*np.sin(2*np.pi*f*t+p) for f,a,p in((120,.5,0),(240,.28,1),(360,.12,2),(600,.05,.4)))*(1+.08*np.sin(2*np.pi*.7*t)); off=((t>16.70)&(t<17.0))|((t>17.08)&(t<17.17)); henv=lp(np.where(off,0.,1.),40); add(hum*henv,0,.017,.05)
def diesel(d,f=27.,g=1): 
    tt=T(d); ph=2*np.pi*np.cumsum(f*(1+.02*np.sin(2*np.pi*3.1*tt)) if np.isscalar(f) else f)/SR; p=np.clip(np.sin(ph),0,1)**6; x=lp(p*(1+.5*rg.standard_normal(len(tt))),260)+.35*np.sin(ph)+.2*np.sin(2*ph); return lp(x,220)*g
dg=np.interp(t,[0,6.4,8.6,10.7,14.8,15,16.5,16.6,17.2,18.0,22.5],[1,.8,.45,.7,.6,0,0,0,.05,1.25,1]); add(diesel(END)*dg,0,.14,-.1)
sweep=np.interp(T(2.2),[0,.35,2.2],[26,34,58]); dl=diesel(2.2,sweep)*np.interp(T(2.2),[0,.3,1.4,1.56,2.2],[.7,1.3,.5,.10,.0]); add(dl,15.0,.17,.05)
# shot 1
add(drum_hit(),.165,.60,.35); add(clack(1300),.30,.10,.4); add(clack(1500),.42,.05,.4)
def squeak(d,f0,f1,g=1): tt=T(d); f=np.interp(tt,[0,d/2,d],[f0,f1,f0*.96]); return np.sin(2*np.pi*np.cumsum(f)/SR+1.5*np.sin(2*np.pi*31*tt))*np.sin(np.pi*tt/d)**2*g
for k in range(4): add(squeak(.26,1180+40*k,1330,1),.75+.73*k,.010*np.exp(-k*.35),.0)
breath=lambda d: bp(nz(d),350,2100)*np.sin(np.pi*np.clip(T(d)/d,0,1))**1.4*np.exp(-T(d)*1.2)
add(breath(.95),5.62,.17); add(bp(nz(.5),200,900)*np.sin(np.pi*T(.5)/.5)**2,.62,.05)
# shot 2: wheels, steps, crate rattle
for a,b in((6.4,8.6),(10.7,14.95)):
    d=b-a; tt=T(d); r=lp(nz(d),190)*1.2+bp(nz(d),380,1300)*.22; r*=1+.35*np.sin(2*np.pi*2.9*tt)+.15*np.sin(2*np.pi*11*tt); e=np.minimum(1,np.minimum(tt/.03,(d-tt)/.02)); e=e*(1+np.clip((tt-3.7)/.4,0,1)*1.9 if a>9 else 1); add(r*e,a,.12)
    o=0 if a<9 else 2.0; u=0
    for m in range(1,40):
        ts=(m*.5-(o%.5))/.72
        if a+ts<b-.35: add(step(),a+ts,.40,.12*(-1)**m); add(clack(420+60*(m%3),.12),a+ts+.05,.05,-.2*(-1)**m)
    for m in range(int(d/ .173)): add(clack(700+rg.uniform(-150,200),.05),a+m*.173+rg.uniform(0,.05),.022,rg.uniform(-.5,.5))
for m in range(4): add(squeak(.12,1900,2250),7.0+m*.69,.006,-.3); add(squeak(.12,1900,2250),11.1+m*.69,.006,-.3)
w=lp(nz(.5),700)*np.clip(T(.5)/.45,0,1)**2*2; add(w,14.50,.30)
# macro: tab, fizz-less hiss, the lift
add(clack(2900,.05),8.80,.30,.1); h=bp(nz(.55),2600,12000)*np.exp(-T(.55)*7.5); h[:240]*=np.linspace(0,1,240); add(h,8.85,.34,.1); add(clack(1900,.06),8.87,.42,.1); add(clack(2400,.05),9.11,.10,.1)
add(clack(330,.08),10.14,.12,.2); add(bp(nz(.2),900,4200)*np.sin(np.pi*T(.2)/.2),10.32,.05,.2)
# shot 3: door, slam, dark, door, headlights
def rattle(d,up): 
    x=np.zeros(int(d*SR)+SR//2); q=0; 
    while q<d: c=clack(rg.uniform(380,900),.07)*rg.uniform(.5,1); i=int(q*SR); x[i:i+len(c)]+=c; q+=np.interp(q/d,[0,1],[.062,.026] if not up else [.05,.045])*rg.uniform(.75,1.25)
    x[:int(d*SR)]+=lp(nz(d),240)[:int(d*SR)]*.9*np.linspace(.4,1,int(d*SR)); return x
add(rattle(.57,0),15.98,.20); add(slam(),16.545,.50); add(clack(2100,.05),16.70,.18,.05); add(clack(2300,.05),17.0,.16,.05); add(clack(2300,.05),17.17,.16,.05); add(rattle(.62,1),17.22,.19); add(slam()*.4,17.84,.30)
br=lp(nz(.7),900)*np.clip(1-T(.7)/.7,0,1)**2; add(bp(nz(.6),1500,7000)*np.exp(-T(.6)*6),17.90,.10,-.2) # air brake
add(breath(.6),17.55,.09); add(clack(350,.08),19.30,.12,.35); add(bp(nz(.35),300,1500)*np.sin(np.pi*T(.35)/.35)**2,19.5,.06,.3)
# end sting: two low notes on struck steel, then air; leaves room for the loop
def bell(f,d=2.6): return modal(d,[f,f*2.01,f*2.98,f*4.2,f*5.43],[1.3,2.0,3.1,5,8],[1,.5,.28,.14,.07])
add(bell(73.4),20.05,.20); add(bell(110),20.05,.10,.2); add(bell(146.8),20.42,.09,-.2); 
if os.environ.get('SNDSIP'):  # the sip: same room, trucks a little further off, can to lip, two swallows, breath out
    Lb*=0; add(amb,0,1); add(hum,0,.017,.05); add(diesel(END),0,.05,-.1)
    def gulp(d,f): tt=T(d); f0=np.interp(tt,[0,d*.35,d],[f,f*2.1,f*.8]); return np.sin(2*np.pi*np.cumsum(f0)/SR)*np.sin(np.pi*tt/d)**2+lp(nz(d),420)*np.sin(np.pi*tt/d)**3*1.6
    add(clack(1500,.05),.10,.07,.3); add(gulp(.17,150),.30,.30); add(gulp(.15,135),.68,.26); add(breath(.55),1.0,.13)
fx=Lb.copy()
# room: short concrete bay
ir=nz(1.1)*np.exp(-T(1.1)*6.5); ir=bp(ir,160,5200); ir2=np.roll(ir,311); wet=np.stack([ss.fftconvolve(fx.mean(1),ir)[:N],ss.fftconvolve(fx.mean(1),ir2)[:N]],1); wet/=np.abs(wet).max()+1e-9
def crisp(x):  # lift consonants so 'truck' never reads as anything else on a phone speaker
    p=hp(x,2300); e=np.abs(p); fa=lp(e,60); sl=lp(e,7); tr=np.clip(fa/(sl+1e-4)-1,0,2.5); y=x+p*(1.0+.9*tr)-lp(x,150)*.35; return y/np.abs(y).max()*np.abs(x).max()
vo=np.zeros((N,2))
for n,s in VO.items(): x,_=sf.read(f'vo/{PRE}_{n}.wav') if (PRE:='B') else 0; x=crisp(x); add(x,s,.80 if n!='c1' else .86,0,vo)
vw=np.stack([ss.fftconvolve(vo.mean(1),ir)[:N],ss.fftconvolve(vo.mean(1),ir2)[:N]],1); vw/=np.abs(vw).max()+1e-9
env=lp(np.abs(vo.mean(1)),9); duck=1-.72*np.clip(env*8,0,1)
mix=(fx+wet*.13)*duck[:,None]+vo+vw*.055
fd=int(.03*SR); mix[-fd:]*=np.linspace(1,.3,fd)[:,None]
print('peak',np.abs(mix).max()); sf.write(os.environ.get('SNDOUT','out/raw.wav'),mix*.5,SR,subtype='FLOAT')
