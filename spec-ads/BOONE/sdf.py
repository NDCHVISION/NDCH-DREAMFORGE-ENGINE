import numpy as np, os, hashlib, inspect
from skimage.measure import marching_cubes
from scipy.ndimage import map_coordinates, gaussian_filter
V=np.array
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def ell(p,c,r):
    q=(p-V(c)); r=V(r); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1); return k0*(k0-1)/np.maximum(k1,1e-6)
def sph(p,c,r): return np.linalg.norm(p-V(c),axis=-1)-r
def cap(p,a,b,ra,rb=None):
    rb=ra if rb is None else rb; a=V(a,float);b=V(b,float); ba=b-a; h=np.clip(((p-a)@ba)/(ba@ba),0,1); return np.linalg.norm(p-a-h[...,None]*ba,axis=-1)-(ra+(rb-ra)*h)
def box(p,c,s,r=.02):
    q=np.abs(p-V(c))-V(s)+r; return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
def cylz(p,c,r,h,rd=.01):
    q=p-V(c); d=np.stack([np.hypot(q[...,0],q[...,1])-r+rd,np.abs(q[...,2])-h+rd],-1); return np.minimum(d.max(-1),0)+np.linalg.norm(np.maximum(d,0),axis=-1)-rd
_r=np.random.default_rng(7); _n=[gaussian_filter(_r.standard_normal((48,)*3),1.0,mode='wrap') for _ in range(3)]
_n=[x/x.std() for x in _n]
def noise(p,s,i=0): return map_coordinates(_n[i%3],np.moveaxis((p*s+11.3*i)%48,-1,0),order=1,mode='wrap')
def clay(p,d,seed,amt=1.0,dents=26,span=1.0):
    """hand-worked clay: slow lumps, thumb presses with a raised rim"""
    d=d+amt*(.010*noise(p,7,seed)+.0045*noise(p,17,seed+1))
    rg=np.random.default_rng(seed); m=np.abs(d)<.03; pts=p[m]
    if len(pts):
        for _ in range(dents):
            c=pts[rg.integers(len(pts))]; r=rg.uniform(.045,.085)*span; q=np.linalg.norm(p-c,axis=-1)/r
            d=d+amt*(.017*np.exp(-q**2*1.6)-.008*np.exp(-((q-1.15)/.28)**2))
    return d
def mesh(name,fn,lo,hi,step,force=False):
    key=hashlib.md5((inspect.getsource(fn)+inspect.getsource(clay)+repr((lo,hi,step))).encode()).hexdigest()[:10]; f=f'cache/{name}_{key}.npz'
    if os.path.exists(f) and not force: z=np.load(f); return z['v'],z['f']
    ax=[np.arange(l,h,step) for l,h in zip(lo,hi)]; P=np.stack(np.meshgrid(*ax,indexing='ij'),-1).astype(np.float32)
    D=fn(P); v,fa,_,_=marching_cubes(D.astype(np.float32),0,spacing=(step,)*3); v=v+V(lo); fa=fa[:,::-1]
    np.savez_compressed(f,v=v.astype(np.float32),f=fa.astype(np.int32)); return v,fa
