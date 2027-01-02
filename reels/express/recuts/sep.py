import torch,numpy as np,sys
from snd import *
from demucs.pretrained import get_model
from demucs.apply import apply_model
import scipy.signal as ss
m=get_model('htdemucs');m.eval();x=ss.resample_poly(ld(sys.argv[1]),147,160).T.astype(np.float32);ref=x.mean(0);mu,sd=ref.mean(),ref.std()
with torch.no_grad():y=apply_model(m,torch.tensor((x-mu)/sd)[None],shifts=2,overlap=.25)[0][m.sources.index('vocals')].numpy()*sd+mu
v=ss.resample_poly(y.T,160,147);wavfile.write(sys.argv[2],SR,v.astype(np.float32))
e=np.sqrt(np.convolve(v.mean(1)**2,np.ones(960)/960,'same'))[::480];on=e>max(.004,e.max()*.045);st=None
for i,q in enumerate(on):
    if q and st is None: st=i
    if not q and st is not None and not on[i:i+10].any(): print((st/100,i/100),end=' ');st=None
