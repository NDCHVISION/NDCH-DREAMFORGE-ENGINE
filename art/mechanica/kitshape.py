"""The NDCH mark as two outlines, centred, 8 units tall."""
import numpy as np
from math import *
def _emb():
    zc,RO,RI=3.67,4.33,3.53
    arc=lambda r,a,b,n:np.c_[r*np.cos(np.linspace(a,b,n)),zc+r*np.sin(np.linspace(a,b,n))]
    ai,aj=asin((4.86-zc)/RI),asin((5.545-zc)/RI); R=np.vstack([[(.65,0),(.65,2.29),(2.15,4.86)],arc(RI,ai,-.015,16)])
    return np.vstack([R,arc(RO,-.015,pi+.015,160),(R*[-1,1])[::-1]]),np.vstack([[(0,3.26),(1.29,5.545)],arc(RI,aj,pi-aj,110),[(-1.29,5.545)]])
EMB=[p-[0,4.0] for p in _emb()]   # centred, 8 units tall
