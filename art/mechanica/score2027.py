"""python3 score2027.py <film> : runs the film's own score(q) on the snd.py toolbox and writes <film>_raw.wav plus three stems. Hits read their frames from the film."""
import sys,importlib,numpy as np
from scipy.io import wavfile
import snd as q
F=importlib.import_module(sys.argv[1]); n=sys.argv[1]; F.score(q); SR,NS=q.SR,q.NS
k=int(getattr(F,'ROOM',(3.6,.75))[0]*SR); u=np.arange(k)/SR; r=np.random.default_rng(11); ir=np.stack([q.bp(r.normal(size=k),120,getattr(F,'ROOMHI',6000))*np.exp(-u/getattr(F,'ROOM',(3.6,.75))[1]) for _ in (0,1)],1); ir/=np.sqrt((ir**2).sum(0))
rev=lambda W:np.stack([np.fft.irfft(np.fft.rfft(W[:,c])*np.fft.rfft(np.r_[ir[:,c],np.zeros(NS-k)]),NS) for c in (0,1)],1)
d=q.duck[:,None]; S=dict(hits=(q.dry+.55*rev(q.wet))*d,music=(q.PAD+.5*rev(q.PAD))*d,bed=np.array(q.extra)*d); m=sum(S.values()); m0=m.mean(0); m=m-m0
e=np.sqrt(np.convolve((m**2).mean(1),np.ones(SR//4)/(SR//4),'same')); ref=np.quantile(e,.93); G=.40/ref; sat=np.tanh(m*G); pk=np.abs(sat).max(); wavfile.write(n+'_raw.wav',SR,(sat/pk*.9).astype('f4'))
for a,b in S.items(): wavfile.write(f'{n}_stem_{a}.wav',SR,(b*G/pk*.9).clip(-1,1).astype('f4'))
print(n,'rms by second',[round(float(x),2) for x in np.sqrt((sat**2).mean(1)).reshape(q.T,-1).mean(1)])
