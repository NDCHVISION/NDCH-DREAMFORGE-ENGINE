"""American Giant 'Worn in, not out.' mix: Suno bed "SPEC AG Classic Full Zip" (beat-aligned splice 6.548 -> 176.657 s, 17.9 s),
year ticks, whoosh, stamp thud, cold wind; Eric narration about 10 dB over a -11 dB duck. Writes /tmp/mix/ag_raw.wav."""
import numpy as np, soundfile as sf
src=open('/tmp/mix/build_bm2.py').read().split('import sys')[0]; exec(src)
from scipy.ndimage import uniform_filter1d
T=17.90
bed=music_edit('/tmp/mix/AG_suno.wav',6.548,176.657,T,0.5)  # Suno 'SPEC AG Classic Full Zip', beat-aligned into its own outro
def whoosh(d=0.35):
    n=int(d*SR); x=rng.standard_normal(n); t=np.linspace(0,1,n); return norm(bp(x,400,2500)*np.sin(np.pi*t)**2)
def tick():
    n=int(0.04*SR); t=np.arange(n)/SR
    return norm(np.sin(2*np.pi*1800*t)*env(n,0.0005,0.006)+0.25*hp(rng.standard_normal(n),5000)*env(n,0.0002,0.003))
def fadeio(x,a,b):
    n=len(x); e=np.ones(n); ia=int(a*SR); ib=int(b*SR); e[:ia]=np.linspace(0,1,ia); e[-ib:]=np.linspace(1,0,ib); return x*e
def wind(d):
    n=int(d*SR); w=bp(rng.standard_normal(n),200,1200); m=0.6+0.4*np.sin(2*np.pi*0.3*np.arange(n)/SR)
    return norm(fadeio(w*m,0.5,0.5))
def zipper(d=0.42):
    n=int(d*SR); t=np.arange(n)/SR; out=np.zeros(n)
    rate=np.linspace(35,110,n); ph=np.cumsum(rate)/SR
    clicks=(np.diff(np.floor(ph),prepend=0)>0).astype(float)
    k=hp(rng.standard_normal(int(0.004*SR)),3000)*np.exp(-np.linspace(0,6,int(0.004*SR)))
    out=np.convolve(clicks,k)[:n]+0.35*bp(rng.standard_normal(n),2500,7000)*np.sin(np.pi*t/d)
    return norm(out)
def birds(d):
    n=int(d*SR); out=np.zeros(n)
    for c in rng.uniform(0.2,d-0.4,int(d*1.4)):
        m=int(0.12*SR); tt=np.arange(m)/SR; f0=rng.uniform(2600,4200)
        ch=np.sin(2*np.pi*(f0*tt+rng.uniform(-6000,6000)*tt**2))*np.sin(np.pi*tt/0.12)**2
        i=int(c*SR); out[i:i+m]+=ch[:n-i]
    return norm(fadeio(out+0.15*lp(rng.standard_normal(n),300),0.3,0.4))
place(bed,birds(0.62),0.0,-30); place(bed,zipper(),0.50,-14,0.1); place(bed,birds(3.9),10.25,-32)
for i in range(15): place(bed,tick(),0.62+i*0.17,-26+(i%2),(0.2 if i%2 else -0.2))
place(bed,whoosh(0.5),3.55,-23); place(bed,wind(3.6),6.9,-31); place(bed,whoosh(0.6),10.2,-21,0.2); place(bed,thud_sfx(),16.38,-10)
lines=[('AG_A1_once',0.75),('AG_A2_cotton',4.15),('AG_A3_worn',7.55),('AG_A4_down',11.0),('AG_A5_greatest',14.3)]
vo=np.zeros_like(bed); mask=np.zeros(len(bed)); mrms=np.sqrt(np.mean(bed**2))
for n,t in lines:
    y,sr=sf.read(f'/tmp/mix/{n}.wav')
    if y.ndim>1: y=y.mean(1)
    g=(mrms*10**(-1/20))/np.sqrt(np.mean(y[np.abs(y)>0.01]**2))
    i=int(t*SR); y=y[:len(bed)-i]*g; vo[i:i+len(y),0]+=y; vo[i:i+len(y),1]+=y; mask[i:i+len(y)]=1
m=uniform_filter1d(mask,int(0.25*SR)); duck=10**(-11*np.clip(m*1.6,0,1)/20)
sf.write('/tmp/mix/ag_raw.wav',bed*duck[:,None]+vo,SR,subtype='FLOAT'); print('ok')
