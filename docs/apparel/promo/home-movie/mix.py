import numpy as np,subprocess,sys
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
sr=48000;D=8.0;n=int(D*sr);rng=np.random.default_rng(91)
def rd(f):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-ar',str(sr),'-ac','2','-f','f32le','-'],capture_output=True).stdout;return np.frombuffer(r,np.float32).reshape(-1,2).astype(float)
a=rd('t2.wav');m=a.mean(1)
hop=240;e=np.sqrt((sosfilt(butter(2,1500,'hp',fs=sr,output='sos'),m)[:len(m)//hop*hop].reshape(-1,hop)**2).mean(1));o=np.maximum(np.diff(e,prepend=0),0)
ac=[(o[:-k]*o[k:]).sum() for k in range(280,340)];P=(280+int(np.argmax(ac)))*hop/sr
pk=[i for i in range(2,len(o)-2) if o[i]==o[max(0,i-60):i+60].max() and o[i]>o.max()*.15];print('period',P,'onsets',[round(i*hop/sr,2) for i in pk][:16])
st=[i*hop/sr for i in pk if 9<i*hop/sr<13][0]-.012
L=5*P; seg=a[int(st*sr):int((st+L)*sr)+4800].copy();f=4800
body=seg[:int(L*sr)].copy();w=np.linspace(0,1,f)[:,None];tail=seg[int(L*sr):int(L*sr)+f];k=len(tail);body[:k]=body[:k]*np.sqrt(w[:k])+tail*np.sqrt(1-w[:k])
wavfile.write('b.wav',sr,(np.clip(body,-1,1)*32767).astype(np.int16))
subprocess.run(['ffmpeg','-v','error','-y','-i','b.wav','-af',f'atempo={L/D:.6f}','b2.wav']);b=rd('b2.wav')[:n];b=np.pad(b,((0,n-len(b)),(0,0)))
t=np.arange(n)/sr
bp=lambda x,lo,hi:sosfilt(butter(2,[lo,hi],'bp',fs=sr,output='sos'),x)
# projector: 18 claw ticks a second + soft motor
pr=np.zeros(n);tick=bp(rng.normal(0,1,900),900,4200)*np.exp(-np.arange(900)/110)
for i in range(int(D*18)):
    s=int(i/18*sr+rng.integers(-60,60));s=max(s,0);q=min(900,n-s);pr[s:s+q]+=tick[:q]*(.75+.25*(i%2))
pr/=abs(pr).max();motor=bp(rng.normal(0,1,n),90,260);motor/=abs(motor).max()
env=np.interp(t,[0,8],[1,1])
sea=bp(rng.normal(0,1,n),250,2600);sea/=abs(sea).max();senv=np.interp(t,[0,3.0,3.25,3.8,4.4,5.4,6.2,6.8,7.2,8],[0,0,1,.6,.9,.5,.8,.4,0,0])
wh=bp(rng.normal(0,1,n),300,1800);wh/=abs(wh).max();wenv=np.interp(t,[0,.45,.95,1.35,1.6,8],[.15,.5,1.2,.7,0,0])
b=sosfilt(butter(2,95,'hp',fs=sr,output='sos'),b,axis=0)
x=b/np.sqrt((b**2).mean())*.075
fx=(pr*.34+motor*.05)*env+sea*.58*senv+wh*.34*wenv
ck=np.zeros(n)
for c in (0.0,1.6,3.2,4.4,6.8):
    for off,am in ((0,1),(.045,.6)):
        s0=int((c+off)*sr);q=1600;tk=bp(rng.normal(0,1,q),500,3000)*np.exp(-np.arange(q)/220);ck[s0:s0+q]+=tk/abs(tk).max()*am
fx=fx+ck*.55
x=x+np.stack([fx,np.roll(fx,17)],1)
wavfile.write('raw4.wav',sr,(np.clip(x,-1,1)*32767).astype(np.int16))
