import json,numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve,butter,sosfilt
C,S=json.load(open('beats4.json'));sr=48000;N=int(30.4*sr);r=np.random.default_rng(2);x=np.zeros((N,2));bp=lambda a,lo,hi:sosfilt(butter(2,[lo,hi],'band',fs=sr,output='sos'),a);t=np.arange(sr//2)/sr
click=bp(r.normal(0,1,len(t)),1400,4200)*np.exp(-t/.006)*3+np.sin(2*np.pi*1900*t)*np.exp(-t/.012)*.5
step=np.sin(2*np.pi*62*t*(1+.6*np.exp(-t/.03)))*np.exp(-t/.075)*1.3+bp(r.normal(0,1,len(t)),900,6000)*np.exp(-t/.05)*.55
for L,s,g in((C,click,.5),(S,step,.45)):
    for b in L:i=int(b*sr);n=min(len(t),N-i);x[i:i+n]+=s[:n,None]*g
T=np.arange(int(3.2*sr))/sr;ir=np.stack([sosfilt(butter(1,3200,fs=sr,output='sos'),r.normal(0,1,len(T)))*np.exp(-T/.75) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0));wet=np.stack([fftconvolve(x[:,c],ir[:,c])[:N] for c in(0,1)],1);tt=np.arange(N)/sr
y=x+wet*.9+((np.sin(2*np.pi*41.2*tt)+.5*np.sin(2*np.pi*61.8*tt+1))*(.05+.02*np.sin(2*np.pi*tt/9)))[:,None];wavfile.write('snd4.wav',sr,(y/np.abs(y).max()*.7).astype(np.float32))
