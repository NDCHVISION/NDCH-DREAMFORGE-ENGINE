import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR=48000
rng=np.random.default_rng(7)
def bp(x,lo,hi): return sosfilt(butter(4,[lo,hi],btype='band',fs=SR,output='sos'),x)
def hp(x,f): return sosfilt(butter(4,f,btype='high',fs=SR,output='sos'),x)
def lp(x,f): return sosfilt(butter(4,f,btype='low',fs=SR,output='sos'),x)
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(1,t/max(a,1e-4))*np.exp(-t/d)
def music_edit(path,X,Y,total,fade):
    y,sr=sf.read(path); assert sr==SR
    x=int(X*SR); yy=int(Y*SR); xf=int(0.03*SR)
    a=y[:x+xf].copy(); b=y[yy:].copy()
    ramp=np.linspace(0,1,xf)[:,None]
    a[-xf:]=a[-xf:]*(1-ramp)+b[:xf]*ramp
    out=np.concatenate([a,b[xf:]])[:int(total*SR)]
    if len(out)<int(total*SR): out=np.pad(out,((0,int(total*SR)-len(out)),(0,0)))
    nf=int(fade*SR); out[-nf:]*=np.linspace(1,0,nf)[:,None]**2
    return out
def place(buf,sig,t,gain_db,pan=0.0):
    g=10**(gain_db/20); i=int(t*SR); s=sig[:len(buf)-i]
    buf[i:i+len(s),0]+=s*g*(1-pan); buf[i:i+len(s),1]+=s*g*(1+pan)
def norm(x): return x/np.max(np.abs(x))
def zip_sfx():
    n=int(0.42*SR); out=np.zeros(n); t=0.0; gap=0.034
    while t<0.38:
        i=int(t*SR); c=hp(rng.standard_normal(int(0.004*SR)),2500)*env(int(0.004*SR),0.0003,0.0012); out[i:i+len(c)]+=c; t+=gap; gap=max(0.012,gap*0.9)
    out+=bp(rng.standard_normal(n),3000,9000)*0.08*np.sin(np.linspace(0,np.pi,n))
    return norm(out)
def chalk_sfx(d=0.55):
    n=int(d*SR); noise=bp(rng.standard_normal(n),1800,7000)
    grain=lp(np.abs(rng.standard_normal(n)),35); grain=grain/grain.max()
    shape=np.sin(np.linspace(0,np.pi,n))**0.6
    return norm(noise*(0.35+0.65*grain)*shape)
def snap_sfx():
    n=int(0.12*SR); t=np.arange(n)/SR
    burst=hp(rng.standard_normal(n),3000)*env(n,0.0002,0.006)
    twang=np.sin(2*np.pi*(1900-4000*t)*t)*env(n,0.0005,0.03)
    return norm(burst+0.5*twang)
def thud_sfx():
    n=int(0.5*SR); t=np.arange(n)/SR
    f=45+50*np.exp(-t/0.05); body=np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,0.002,0.14)
    paper=bp(rng.standard_normal(n),300,1400)*env(n,0.0005,0.025)
    click=hp(rng.standard_normal(n),4000)*env(n,0.0001,0.002)
    return norm(body+0.45*paper+0.25*click)
import sys
bm=music_edit('/mnt/user-data/uploads/6a46e22e-SPEC_BM_Toughknit.wav',9.52,21.04,17.5,0.9)
def whoosh(d=0.35):
    n=int(d*SR); x=rng.standard_normal(n); t=np.linspace(0,1,n)
    lo=bp(x,400,2500)*np.sin(np.pi*t)**2
    return norm(lo)
place(bm,whoosh(),2.72,-20,-0.4); place(bm,snap_sfx(),8.66,-14,0.1); place(bm,thud_sfx(),14.62,-9)
sf.write('/tmp/mix/bm_premix.wav',bm,SR,subtype='FLOAT')
pc=music_edit('/mnt/user-data/uploads/977012ae-SPEC_PC_Custom_Fit.wav',10.03,26.96,13.65,0.7)
place(pc,zip_sfx(),0.45,-17,-0.2); place(pc,chalk_sfx(),6.22,-16,0.15)
pass
print('ok')
