"""Proper Cloth people-led mix: Suno Custom Fit bed (beat-aligned splice 13.885 -> 26.96 s, 18.33 s), SFX, Eric narration
about 10 dB over a -11 dB duck. Needs /tmp/mix/build_bm2.py helpers and /tmp/mix/PC_P*.wav. Writes /tmp/mix/pf_pc_raw.wav."""
import numpy as np, soundfile as sf
src=open('/tmp/mix/build_bm2.py').read().split('import sys')[0]; exec(src)
from scipy.ndimage import uniform_filter1d
T=18.30
pc=music_edit('/mnt/user-data/uploads/977012ae-SPEC_PC_Custom_Fit.wav',13.885,26.96,T,0.8)
def whoosh(d=0.35):
    n=int(d*SR); x=rng.standard_normal(n); t=np.linspace(0,1,n); return norm(bp(x,400,2500)*np.sin(np.pi*t)**2)
def tick():
    n=int(0.05*SR); t=np.arange(n)/SR
    return norm(np.sin(2*np.pi*2400*t)*env(n,0.0005,0.008)+0.3*hp(rng.standard_normal(n),5000)*env(n,0.0002,0.003))
def fadeio(x,a,b):
    n=len(x); e=np.ones(n); ia=int(a*SR); ib=int(b*SR); e[:ia]=np.linspace(0,1,ia); e[-ib:]=np.linspace(1,0,ib); return x*e
def city(d):
    n=int(d*SR); b=lp(hp(np.cumsum(rng.standard_normal(n)),30),500)
    return norm(fadeio(norm(b)+0.12*bp(rng.standard_normal(n),900,3000),0.4,0.4))
def swish(d=0.6):
    n=int(d*SR); t=np.linspace(0,1,n); return norm(bp(rng.standard_normal(n),1500,6000)*np.sin(np.pi*t)**1.5)
place(pc,whoosh(0.5),2.90,-22,-0.2)
for i in range(1,16): place(pc,tick(),0.03*i,-26+(i%3),(-0.3 if i%2 else 0.3))
place(pc,whoosh(0.35),0.72,-23,0.1)
for i in range(16): place(pc,tick(),4.35+i*0.11,-24+(i%2)*1.5,(-0.3 if i%2 else 0.3))
place(pc,swish(0.7),6.20,-22); place(pc,city(2.9),7.6,-30); place(pc,whoosh(0.6),11.95,-21,0.2); place(pc,thud_sfx(),16.68,-10)
lines=[('PC_P1_rack',1.08),('PC_F2_fit',3.45),('PC_P3_made',8.25),('PC_P4_door',10.55),('PC_P5_remake',12.70)]
vo=np.zeros_like(pc); mask=np.zeros(len(pc)); mrms=np.sqrt(np.mean(pc**2))
for n,t in lines:
    y,sr=sf.read(f'/tmp/mix/{n}.wav')
    if y.ndim>1: y=y.mean(1)
    g=(mrms*10**(-1/20))/np.sqrt(np.mean(y[np.abs(y)>0.01]**2))
    i=int(t*SR); y=y[:len(pc)-i]*g; vo[i:i+len(y),0]+=y; vo[i:i+len(y),1]+=y; mask[i:i+len(y)]=1
m=uniform_filter1d(mask,int(0.25*SR)); duck=10**(-11*np.clip(m*1.6,0,1)/20)
sf.write('/tmp/mix/pf_pc_raw.wav',pc*duck[:,None]+vo,SR,subtype='FLOAT'); print('ok')
