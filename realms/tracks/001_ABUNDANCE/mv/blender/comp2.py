"""finishing: haze from depth, light shafts, rain, bloom, AgX, grain. python3 comp2.py names W out.jpg"""
import numpy as np,cv2,OpenEXR,json,os,math,sys,glob
import PyOpenColorIO as OCIO
R=os.path.dirname(os.path.abspath(__file__)); _p=glob.glob('/usr/local/lib/python3*/dist-packages/bpy/*/datafiles/colormanagement/config.ocio')[0]; CF=OCIO.Config.CreateFromFile(_p)
P=CF.getProcessor(OCIO.GroupTransform([OCIO.DisplayViewTransform(src='Linear Rec.709',display='sRGB',view='AgX')])).getDefaultCPUProcessor(); SK={}
def sky(n):
    if n not in SK: SK[n]=cv2.imread(f'{R}/sky/{n}.hdr',-1).astype(np.float32)
    return SK[n]
def exr(p):
    c={k:v for q in OpenEXR.File(p,separate_channels=True).parts for k,v in q.channels.items()}; f=lambda s:next((np.asarray(v.pixels,np.float32) for k,v in c.items() if k.endswith(s)),None)
    z=f('Depth.Z'); z=f('Depth.V') if z is None else z; return np.stack([f('Combined.B'),f('Combined.G'),f('Combined.R')],-1),z
def rays(M,lens,W,H):
    x=((np.arange(W)+.5)/W-.5)*36*W/H/lens; y=(.5-(np.arange(H)+.5)/H)*36/lens; X,Y=np.meshgrid(x.astype(np.float32),y.astype(np.float32)); d=np.stack([X,Y,-np.ones_like(X)],-1)@np.array(M,np.float32)[:3,:3].T; return d/np.linalg.norm(d,axis=-1,keepdims=True)
def skyat(name,d,rot):
    i=sky(name); h,w=i.shape[:2]; a=np.arctan2(d[...,1],d[...,0])+rot; el=np.arcsin(np.clip(d[...,2],-1,1)); u=((.5-a/(2*np.pi))%1)*w-.5; v=np.clip((.5-el/np.pi)*h-.5,0,h/2-4); return cv2.remap(i,u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
_rn=np.random.default_rng(5); RT=[]
def rain(H,W,t,k):
    if not RT:
        for s,n,l in((1.,2600,46),(1.8,900,95),(3.2,240,190)):
            q=np.zeros((2300,1400),np.float32)
            for _ in range(n): x,y=_rn.uniform(0,1400),_rn.uniform(0,2300); cv2.line(q,(int(x),int(y)),(int(x-l*.13),int(y+l*_rn.uniform(.6,1.2))),float(_rn.uniform(.3,1)),max(1,int(s*.8)),cv2.LINE_AA)
            RT.append(cv2.GaussianBlur(q,(0,0),(.6,1.3,3.6)[len(RT)]))
    o=np.zeros((1920,1080),np.float32)
    for i,(tx,v) in enumerate(zip(RT,(2300,3300,1500))): o+=np.roll(np.roll(tx,int(t*v+i*577)%2300,0),int(-t*v*.13+i*311)%1400,1)[:1920,:1080]*(.42,.55,.85)[i]
    return cv2.resize(o,(W,H),interpolation=cv2.INTER_AREA)*k
def bloom(x,s=1.):
    H,W=x.shape[:2]; q=cv2.resize(np.minimum(x,40.),(W//4,H//4),interpolation=cv2.INTER_AREA); o=np.zeros_like(q); g=W/1080
    for sg,w in((2,.035),(6,.024),(18,.016),(52,.012)): o+=w*cv2.GaussianBlur(q,(0,0),max(.6,sg*g))
    return x*(1-.08*s)+cv2.resize(o,(W,H),interpolation=cv2.INTER_CUBIC)*s
def shafts(x,z,m,k):
    """light scattered along the rays from the sun, blocked by iron and man (radial march from the sun's place in the frame)"""
    H,W=x.shape[:2]; M=np.array(m['M'],np.float32); d=np.array(m['sun'],np.float32); d/=np.linalg.norm(d); c=M[:3,:3].T@d
    if c[2]>-.05: return x
    sx=(-c[0]/c[2])*m['lens']/36*H+W/2; sy=H/2-(-c[1]/c[2])*m['lens']/36*H; h,w=H//3,W//3; sx/=3; sy/=3
    b=cv2.resize(np.where((z>5e3)[...,None],np.minimum(x,6.),0),(w,h),interpolation=cv2.INTER_AREA); Y,X=np.mgrid[0:h,0:w].astype(np.float32); r=np.hypot(X-sx,Y-sy)/h; b=b*np.exp(-(r/.34)**2)[...,None]; a=np.zeros_like(b); n=70
    for i in range(n): q=1-.92*i/n; a+=cv2.remap(b,sx+(X-sx)*q,sy+(Y-sy)*q,cv2.INTER_LINEAR)*(.965**i)
    a/=n*.34; return x+cv2.resize(cv2.GaussianBlur(a,(0,0),1.2),(W,H),interpolation=cv2.INTER_CUBIC).clip(0)*k*.55*np.array(m.get('raytint',(1,1,1)),np.float32)
def finish(x,z,m,W=1080,H=1920,grain=1.):
    t=m['n']/24.; h0,w0=x.shape[:2]; d=rays(m['M'],m['lens'],w0,h0)
    if m.get('haze'):
        e=np.stack([d[...,0],d[...,1],np.full((h0,w0),.05,np.float32)],-1); hz=np.minimum(cv2.GaussianBlur(skyat(m['sky'],e/np.linalg.norm(e,axis=-1,keepdims=True),m['rot']),(0,0),w0/18),1.2); f=(1-np.exp(-np.clip(z,0,3000)/m['haze']*(.35 if not m.get('rain') else 1.)))*.93; f[z>1e4]=0; f=cv2.GaussianBlur(f.astype(np.float32),(0,0),.7); x=x*(1-f[...,None])+hz*f[...,None]
    if m.get('fog'):      # low mist: density falls with height above z0 (analytic along each ray)
        z0,hs,dn=m['fog']; cz=m['M'][2][3]; q=np.clip(z,0,2500.); dz=d[...,2]*q; r_=np.where(np.abs(dz)>1e-3,(1-np.exp(-np.clip(dz/hs,-30,30)))/np.where(np.abs(dz)>1e-3,dz/hs,1),1.); od=dn*np.exp(-(cz-z0)/hs)*q*r_; fg=(1-np.exp(-np.clip(od,0,8)))*.82; fg[z>1e4]*=.35; fg=cv2.GaussianBlur(fg.astype(np.float32),(0,0),.7); x=x*(1-fg[...,None])+hz*np.array([.80,.92,1.06],np.float32)*fg[...,None]
    if m.get('rays'): x=shafts(x,z,m,m['rays'])
    if h0!=H: l=np.log1p(np.maximum(x,0)*40); x=np.expm1(np.maximum(cv2.resize(l,(W,H),interpolation=cv2.INTER_LANCZOS4 if H>h0 else cv2.INTER_AREA),0))/40
    if m.get('rain'): lum=cv2.GaussianBlur(x.mean(2),(0,0),W/14); x=x+(rain(H,W,t,m['rain'])*(.002+lum*.85))[...,None]*np.array([1.05,1.,.95],np.float32)
    if m.get('rain') and not m.get('inside'):      # drops hitting the ground: short crowns and rings, sized by distance
        zz=cv2.resize(z.astype(np.float32),(W,H),interpolation=cv2.INTER_NEAREST); r=np.random.default_rng(m['n']*7+1); s=np.zeros((H,W),np.float32)
        for a,b in zip(r.integers(0,W,1500),(H*(.60+.40*r.random(1500)**.8)).astype(int)):
            b=min(b,H-9); q=zz[b,a]
            if zz[b,a]-zz[b+8,a]<.0035*q*1920/H*8/8: continue      # upright things (him, grass) are not ground
            if .8<q<26: k=W*.030/q*r.uniform(.5,1.4); v=float(r.uniform(.4,1.)); cv2.ellipse(s,(int(a),int(b)),(max(1,int(k)),max(1,int(k*.30))),0,0,360,v*.55,1,cv2.LINE_AA); cv2.line(s,(int(a),int(b)),(int(a+r.normal(0,k*.4)),int(b-k*r.uniform(.6,1.8))),v,1,cv2.LINE_AA)
        s=cv2.GaussianBlur(s,(0,0),.7); x=x+(s*(.002+cv2.GaussianBlur(x.mean(2),(0,0),W/30)*.9))[...,None]*np.array([1.05,1.,.95],np.float32)
    x=bloom(x,1.25 if m.get('rain') else 1.)*2.**m['ex']; x=x+m.get('toe',.0)*np.array([1.25,1.,.85],np.float32); yy,xx=np.mgrid[-1:1:H*1j,-1:1:W*1j].astype(np.float32); x=x*(1-.30*np.clip(xx**2*.55+yy**2*.75,0,1.4)**1.3)[...,None]
    o=x[...,::-1].astype(np.float32).copy(order='C'); P.applyRGB(o); o=np.clip(o,0,1); g=o**1.12; o=g+(g*g*(3-2*g)-g)*.42; l=o@np.array([.2126,.7152,.0722],np.float32); o=l[...,None]+(o-l[...,None])*1.14; sh=(1-np.clip(l*2.4,0,1))[...,None]; o=o+sh*np.array([.0,.002,.007],np.float32)
    if grain: r=np.random.default_rng(m['n']); o=o+(cv2.GaussianBlur(r.normal(0,1,(H,W)).astype(np.float32),(0,0),.75)*(.0085+.010*np.sqrt(np.clip(l,0,1))*(1-l))*grain)[...,None]
    return (np.clip(o,0,1)*255+.5).astype(np.uint8)[...,::-1]
if __name__=='__main__':
    W=int(sys.argv[2]); I=[]
    for n in sys.argv[1].split(','): x,z=exr(f'{R}/st/{n}.exr'); m=json.load(open(f'{R}/st/{n}.json')); o=finish(x,z,m,W,W*16//9,grain=0 if W<700 else 1); print(n,'mean',round(float(o.mean()),1)); I.append(o); cv2.imwrite(f'{R}/out/{n}.jpg',o,[1,93])
    cv2.imwrite(sys.argv[3],np.hstack(I),[1,92])
