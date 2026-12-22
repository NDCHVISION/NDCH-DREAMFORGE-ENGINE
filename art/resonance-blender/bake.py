"""Bakes tex.png (marble veins, velvet nap, stone) once, so the scene shader stays cheap.
"""
import numpy as np,cv2
from scipy.ndimage import map_coordinates
n=2048
def fbm(seed,beta,lo,hi=400):
    g=np.random.default_rng(seed); F=np.fft.fftfreq(n)*n; k=np.hypot(*np.meshgrid(F,F)); k[0,0]=1
    a=k**(-beta)*(k>=lo)*np.exp(-(k/hi)**2); x=np.fft.ifft2(np.fft.fft2(g.normal(size=(n,n)))*a).real; return x/x.std()
yy,xx=np.mgrid[0:n,0:n].astype(float)
def warp(a,dx,dy,s): return map_coordinates(a,[(yy+dy*s)%n,(xx+dx*s)%n],order=1,mode='grid-wrap')
w1,w2=fbm(1,2.0,3),fbm(2,2.0,3)
v=warp(fbm(3,1.75,5),w1,w2,38); v2=warp(fbm(4,1.6,12),w1,w2,20)
a=np.clip(1-np.abs(v)/.035,0,1)**1.3*np.clip(.55+.5*fbm(7,2,3),0,1); b=np.clip(1-np.abs(v2)/.022,0,1)*.45*np.clip(.2+.6*fbm(8,2,4),0,1)
vein=np.clip(np.maximum(a,b),0,1)
# velvet nap: directional crushed pile
fz=fbm(5,1.15,10,700)*.6+warp(fbm(6,1.6,6),w2,w1,30)*.55; fz=np.clip(.5+fz*.22,0,1)
stone=np.clip(.5+.2*fbm(9,1.4,4,600),0,1)
cv2.imwrite('tex.png',(np.dstack([stone,fz,vein])*255).astype('u1'))   # BGR -> R=vein G=fuzz B=stone
