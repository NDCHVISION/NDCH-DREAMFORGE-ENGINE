"""patch.py <piece> <view> <W> <H> <joined.png> <patch.png.exr> xmin xmax ymin ymax : blend a re-rendered area into a joined picture, before the grade, with a soft edge."""
import sys,os; sys.argv_=sys.argv[:]
from still import *
p,v,W,H,j,e=sys.argv[1:7]; W,H=int(W),int(H); x0,x1,y0,y1=map(float,sys.argv[7:11]); F=np.load(j+'.npy').astype('f4'); s,_=load(e); s=s[...,:3]; h,w=s.shape[:2]; X,Y=int(round(x0*W)),H-int(round(y1*H)); o=48
wy=np.clip(np.minimum(np.arange(h),np.arange(h)[::-1])/o,0,1); wx=np.clip(np.minimum(np.arange(w),np.arange(w)[::-1])/o,0,1); m=(wy[:,None]*wx[None])[...,None]; q=F[Y:Y+h,X:X+w]; print('edge difference',float(np.abs((q-s)[:8]).mean()),'inside',float(np.abs(q-s).mean())); F[Y:Y+h,X:X+w]=q*(1-m)+s*m
np.save(j+'.npy',F.astype('f2')); P=importlib.import_module(p); save(j,grade(F,None,dict(P.look(v)),full=H))
