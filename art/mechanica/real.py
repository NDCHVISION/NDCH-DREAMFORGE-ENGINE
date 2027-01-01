"""Recorded instruments for the MECHANICA scores (owner, Dec 31 2026: the synthesised sounds were the same in every film).
Source: Versilian Community Sample Library, CC0 1.0, github.com/sgossner/VCSL. Set VCSL to the checkout.
Each film keeps its own small ensemble, listed in SOUND.md; no lead instrument is used by two films."""
import os,re,glob,functools,numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
import snd as M
ROOT=os.environ.get('VCSL','/home/claude/sgossner/vcsl')
N_={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def midi(n): m=re.match(r'([A-G])(#|b)?(-?\d)',n); return 12*(int(m[3])+1)+N_[m[1]]+{'#':1,'b':-1,None:0}[m[2]]
@functools.lru_cache(None)
def files(inst): 
    f=sorted(glob.glob(f'{ROOT}/**/{inst}/**/*.wav',recursive=True)); assert f,'no recordings for '+inst; return f
@functools.lru_cache(64)
def load(p):
    sr,x=wavfile.read(p); x=x.astype(float); x=x if x.ndim==1 else x.mean(1); x/=abs(x).max()+1e-9; e=abs(x); i=max(0,int(np.argmax(e>.03))-int(.004*sr)); return resample_poly(x[i:],M.SR//100,sr//100)
def shift(x,semi):
    k=2**(semi/12); n=int(len(x)/k)-2; return np.interp(np.arange(n)*k,np.arange(len(x)),x)
def hit(inst,pat='',semi=0.,n=0,d=None,lo=None,hi=None,fade=.25):
    """one recorded strike. pat picks the take, n cycles through the round robins, semi slows or speeds the tape"""
    f=[q for q in files(inst) if re.search(pat,os.path.basename(q))]; assert f,(inst,pat); x=shift(load(f[n%len(f)]),semi).copy()
    if d: x=x[:int(d*M.SR)]
    if lo or hi: x=M.bp(x,lo,hi)
    m=min(len(x)//2,int(fade*M.SR)); x[-m:]*=np.linspace(1,0,m)**1.5; return x
def note(inst,name,pat='',n=0,d=None,att=0.,rel=.3,bend=0.):
    """the nearest recorded note, moved by as little as possible"""
    t=midi(name) if isinstance(name,str) else name; c=[]
    for q in files(inst):
        b=os.path.basename(q); m=re.search(r'_([A-G]#?-?\d)(?=[_.])',b)
        if m and re.search(pat,b): c.append((abs(midi(m[1])-t),b,q,midi(m[1])))
    c.sort(); best=[z for z in c if z[0]==c[0][0]]; _,_,q,m=best[n%len(best)]; x=shift(load(q),t-m+bend).copy()
    if d: x=x[:int(d*M.SR)]
    if att: a=int(att*M.SR); x[:a]*=np.linspace(0,1,a)**2
    a=min(len(x)//2,int(rel*M.SR)); x[-a:]*=np.linspace(1,0,a)**1.5; return x
