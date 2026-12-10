"""Buck Mason v2.5 mix: Suno bed (beat-aligned splice), synthesized SFX, Eric narration +10 dB over a -11 dB duck.
Needs build_bm2.py helpers (/tmp/mix) and the Eric line WAVs. Writes pf_bm_raw.wav; loudnorm to -14 LUFS / -1.5 dBTP after."""
import numpy as np, soundfile as sf
src=open('/tmp/mix/build_bm2.py').read().split('import sys')[0]; exec(src)
from scipy.ndimage import uniform_filter1d
T=18.0
bm=music_edit('/mnt/user-data/uploads/6a46e22e-SPEC_BM_Toughknit.wav',9.52,21.04,T,0.7)
def whoosh(d=0.35):
    n=int(d*SR); x=rng.standard_normal(n); t=np.linspace(0,1,n); return norm(bp(x,400,2500)*np.sin(np.pi*t)**2)
def fadeio(x,a,b):
    n=len(x); e=np.ones(n); ia=int(a*SR); ib=int(b*SR); e[:ia]=np.linspace(0,1,ia); e[-ib:]=np.linspace(1,0,ib); return x*e
def knit_hum(d):
    n=int(d*SR); t=np.arange(n)/SR
    hum=sum(np.sin(2*np.pi*f*t)*a for f,a in [(98,1),(196,.5),(294,.25),(392,.12)])
    clat=bp(rng.standard_normal(n),2000,6000)*(0.5+0.5*np.sign(np.sin(2*np.pi*7.5*t)))*(0.6+0.4*np.sin(2*np.pi*0.9*t))
    return norm(fadeio(0.55*hum*(0.85+0.15*np.sin(2*np.pi*7.5*t))+0.18*clat+0.5*norm(lp(rng.standard_normal(n),120)),0.35,0.4))
def road(d):
    n=int(d*SR); b=np.cumsum(rng.standard_normal(n)); b=lp(hp(b,25),380)
    return norm(fadeio(norm(b)*(0.8+0.2*np.sin(2*np.pi*0.35*np.arange(n)/SR))+bp(rng.standard_normal(n),600,1800)*0.15,0.4,0.5))
place(bm,whoosh(0.5),2.62,-22,-0.3); place(bm,snap_sfx(),8.66,-14,0.1); place(bm,thud_sfx(),15.86,-9)
place(bm,whoosh(0.6),10.50,-21,0.2)
place(bm,knit_hum(2.4),5.80,-25); place(bm,road(2.9),0.0,-30); place(bm,road(5.3),8.5,-30)
lines=[('BM_F1_starts',0.30),('N2_Eric',3.25),('BM_F3_made',6.15),('N4_Eric',9.10),('N5_Eric_lived_in',12.00),('BM_F6_coast',13.82)]
vo=np.zeros_like(bm); mask=np.zeros(len(bm)); mrms=np.sqrt(np.mean(bm**2))
for n,t in lines:
    y,sr=sf.read(f'/tmp/mix/{n}.wav')
    if y.ndim>1: y=y.mean(1)
    g=(mrms*10**(-1/20))/np.sqrt(np.mean(y[np.abs(y)>0.01]**2))
    i=int(t*SR); y=y[:len(bm)-i]*g; vo[i:i+len(y),0]+=y; vo[i:i+len(y),1]+=y; mask[i:i+len(y)]=1
m=uniform_filter1d(mask,int(0.25*SR)); duck=10**(-11*np.clip(m*1.6,0,1)/20)
sf.write('/tmp/mix/pf_bm_raw.wav',bm*duck[:,None]+vo,SR,subtype='FLOAT'); print('ok')
