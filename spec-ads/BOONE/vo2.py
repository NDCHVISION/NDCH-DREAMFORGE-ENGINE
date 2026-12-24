# Boone's voice: free Kokoro 'onyx', pitched and formant-shifted down, a little drive and chest. Writes vo/B_*.wav + timing features
import numpy as np, soundfile as sf, subprocess, json, scipy.signal as ss
from kokoro_onnx import Kokoro
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin'); on=k.get_voice_style('am_onyx'); fe=k.get_voice_style('am_fenrir'); st=on*.85+fe*.15
L=dict(a1="Twelve trucks.",a2="One of me.",a3="I've done worse math.",b1="You want a speech?",b2="It's cold brew.",b3="Steeped eighteen hours.",b4="Nobody clapped.",c1="Next truck.",x1="You're early. Good.",x2="Alarms are for people who need one.")
SP=dict(a1=.92,a2=.86,a3=.90,b1=.98,b2=.88,b3=.94,b4=.84,c1=.82,x1=.88,x2=.92)
out={}
for n,t in L.items():
    x,sr=k.create(t,voice=st,speed=SP[n]*1.13,lang='en-us'); 
    r=2**(-2.3/12); y=ss.resample_poly(x,1000,int(1000*r))           # lower pitch and formants together: bigger throat
    y=ss.resample_poly(y,2,1); sr2=48000
    i=np.where(np.abs(y)>.012)[0]; y=y[max(0,i[0]-900):i[-1]+2400]; y=y/np.abs(y).max()
    b,a=ss.butter(2,[90,190],'band',fs=sr2); low=ss.lfilter(b,a,y); env=np.abs(ss.hilbert(y)); env=ss.lfilter(*ss.butter(2,18,fs=sr2),env)
    gr=ss.lfilter(*ss.butter(2,[300,2600],'band',fs=sr2),np.random.default_rng(3).standard_normal(len(y)))*env*.05*(1+.6*np.sin(2*np.pi*41*np.arange(len(y))/sr2))  # gravel
    z=np.tanh(1.7*(y+.45*low))/1.7+gr; z=z/np.abs(z).max()*.89; f=np.minimum(1,np.minimum(np.arange(len(z)),np.arange(len(z))[::-1])/600); z*=f
    sf.write(f'vo/B_{n}.wav',z,sr2); h=sr2//12; E=[];W=[]
    for j in range(0,len(z),h):
        w=z[j:j+h]; e=np.sqrt((w**2).mean()); S=np.abs(np.fft.rfft(w*np.hanning(len(w))))if len(w)>64 else np.ones(40); fr=np.fft.rfftfreq(len(w) if len(w)>64 else 78,1/sr2); lo=S[(fr>250)&(fr<900)].sum()+1e-6; hi=S[(fr>1600)&(fr<4000)].sum(); E.append(float(e)); W.append(float(hi/(lo+hi)))
    m=max(E); out[n]=dict(dur=len(z)/sr2,env=[round(v/m,3) for v in E],hi=[round(v,3) for v in W]); print(n,round(len(z)/sr2,2),[round(v/m,2) for v in E])
json.dump(out,open('vo/lips.json','w'))
