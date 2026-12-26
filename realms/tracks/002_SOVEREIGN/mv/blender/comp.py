"""finishing: sky at full size, haze, rain, bloom, AgX, grain"""
import numpy as np,cv2,OpenEXR,json,os,math,sys
import PyOpenColorIO as OCIO, bpy
R='/home/claude/sov'; _p='/usr/local/lib/python3.13/dist-packages/bpy/5.3/datafiles/colormanagement/config.ocio'
CF=OCIO.Config.CreateFromFile(_p); 
def _proc():
    d=OCIO.DisplayViewTransform(src='Linear Rec.709',display='sRGB',view='AgX'); g=OCIO.GroupTransform([d]); return CF.getProcessor(g).getDefaultCPUProcessor()
P=_proc(); SK={}
def sky(n):
    if n not in SK: SK[n]=cv2.imread(f'{R}/sky/{n}.hdr',-1).astype(np.float32)
    return SK[n]
EL=math.radians(12.85); MD=np.array([math.cos(EL),0,math.sin(EL)],np.float32)
def exr(p):
    c=OpenEXR.File(p,separate_channels=True).channels(); g={k.split('.',1)[-1] if '.' in k else k:v.pixels for k,v in c.items()}
    f=lambda s:np.asarray(next(v.pixels for k,v in c.items() if k.endswith(s)),np.float32)
    return np.stack([f('Combined.B'),f('Combined.G'),f('Combined.R'),f('Combined.A')],-1),f('Depth.Z') if any(k.endswith('Depth.Z') for k in c) else f('Depth.V') if any(k.endswith('Depth.V') for k in c) else None
def rays(M,lens,W,H):
    x=((np.arange(W)+.5)/W-.5)*36*W/H/lens; y=(.5-(np.arange(H)+.5)/H)*36/lens; X,Y=np.meshgrid(x.astype(np.float32),y.astype(np.float32)); d=np.stack([X,Y,-np.ones_like(X)],-1); M=np.array(M,np.float32)[:3,:3]; d=d@M.T; return d/np.linalg.norm(d,axis=-1,keepdims=True)
def skyat(name,d,t,drift=.045):
    i=sky(name); h,w=i.shape[:2]; a=np.arctan2(d[...,1],d[...,0])+math.radians(drift)*(t%60-0)*0; el=np.arcsin(np.clip(d[...,2],-1,1)); u=(.5-a/(2*np.pi))*w-.5; v=np.minimum((.5-el/np.pi)*h-.5,h/2-3.); o=cv2.remap(i,(u%w).astype(np.float32),v.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP); o=np.maximum(o,0)
    if name!='squall':
        an=np.degrees(np.arccos(np.clip(d@MD,-1,1))); o=np.minimum(o,.6)+(.45*np.exp(-an/1.2))[...,None]*np.array([1.,.97,.92],np.float32)
        disc=np.clip((.46-an)/.035,0,1); 
        if disc.max()>0:
            q=np.stack([d[...,1]*900,d[...,2]*900],-1); tx=.5+.5*np.sin(q[...,0]*1.1+np.sin(q[...,1]*.9)*1.7)*np.cos(q[...,1]*1.3+1.); o=o*(1-disc[...,None])+disc[...,None]*(4.2+3.2*tx[...,None])*np.array([1.,.97,.92],np.float32)
    return o
_rn=np.random.default_rng(5); RT=[]
def rain_tex():
    for s,n,l in((1.,2600,46),(1.8,900,95),(3.2,240,190)):
        t=np.zeros((2300,1400),np.float32)
        for _ in range(n): x,y=_rn.uniform(0,1400),_rn.uniform(0,2300); cv2.line(t,(int(x),int(y)),(int(x-l*.13),int(y+l*_rn.uniform(.6,1.2))),float(_rn.uniform(.3,1)),max(1,int(s*.8)),cv2.LINE_AA)
        RT.append(cv2.GaussianBlur(t,(0,0),.5+.35*s))
def rain(H,W,t,k):
    if not RT: rain_tex()
    o=np.zeros((H,W),np.float32)
    for i,(tx,v) in enumerate(zip(RT,(2300,3300,5200))):
        dy=int(t*v+i*577)%2300; dx=int(-t*v*.13+i*311)%1400; o+=np.roll(np.roll(tx,dy,0),dx,1)[:H,:W]*(.5,.42,.30)[i]
    return o*k
def bloom(x,s=1.):
    H,W=x.shape[:2]; b=np.minimum(x,60.); q=cv2.resize(b,(W//4,H//4),interpolation=cv2.INTER_AREA); o=np.zeros_like(q)
    for sg,w in((2,.035),(6,.022),(18,.014),(52,.009)): 
        r=max(1,sg//6); z=cv2.resize(q,(q.shape[1]//r,q.shape[0]//r),interpolation=cv2.INTER_AREA) if r>1 else q; z=cv2.GaussianBlur(z,(0,0),sg/r); o+=w*(cv2.resize(z,(q.shape[1],q.shape[0]),interpolation=cv2.INTER_LINEAR) if r>1 else z)
    return x*(1-.08*s)+cv2.resize(o,(W,H),interpolation=cv2.INTER_CUBIC)*s
_gr=None
def finish(rgb,al,z,m,sp,W=1080,H=1920,grain=1.,sharp=0.):
    """rgb premultiplied linear BGR"""
    global _gr
    t=m['n']/24.; ext=sp['set'] in('ext','extk','ship')
    h0,w0=rgb.shape[:2]
    if ext and z is not None:
        zz=z; v=(260. if sp.get('rain') else 1000.); f=(1-np.exp(-np.clip(zz,0,20000)/v)); f=np.where(zz>19000,0,f)*(.85 if sp.get('rain') else np.interp(zz,[0,1500,6000],[.72,.80,.965])); f=cv2.GaussianBlur(f.astype(np.float32),(0,0),.9)
        d0=rays(m['M'],m['lens'],w0,h0); e_=np.stack([d0[...,0],d0[...,1],np.full((h0,w0),.035,np.float32)],-1); hz=np.minimum(skyat(sp.get('sky','calm'),e_/np.linalg.norm(e_,axis=-1,keepdims=True),t),.05); rgb=rgb*(1-f[...,None])+hz*f[...,None]
        mk=(zz>1e6).astype(np.uint8); mk=cv2.erode(mk,np.ones((5,5),np.uint8)).astype(np.float32); mk=cv2.GaussianBlur(mk,(0,0),1.)
    if h0!=H:
        l_=np.log1p(np.maximum(rgb,0)*40); rgb=np.expm1(np.maximum(cv2.resize(l_,(W,H),interpolation=cv2.INTER_LANCZOS4),0))/40
    if sharp: 
        l_=np.log1p(rgb*40); l_=l_+sharp*(l_-cv2.GaussianBlur(l_,(0,0),1.3)); rgb=np.expm1(np.maximum(l_,0))/40
    x=rgb
    if ext and z is not None and h0!=H:
        s=np.minimum(skyat(sp.get('sky','calm'),rays(m['M'],m['lens'],W,H),t),.45); lo=cv2.resize(cv2.resize(s,(w0,h0),interpolation=cv2.INTER_AREA),(W,H),interpolation=cv2.INTER_CUBIC); x=np.maximum(x+(s-lo)*(1.5 if sp.get('sky')=='squall' else 1.)*cv2.resize(mk,(W,H))[...,None],0)
    if sp.get('rain'):
        lum=cv2.resize(cv2.GaussianBlur(cv2.resize(x.mean(2),(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),9),(W,H)); gust=.65+.55*math.sin(t*1.3)*math.sin(t*.53+1); x=x+(rain(H,W,t,sp['rain']*max(.35,gust))*(.0022+lum*.75))[...,None]*np.array([1.05,1.,.95],np.float32)
    x=bloom(x,sp.get('bloom',1.))*2.**(m['ex']+(.28 if ext else 0.)+sp.get('px',.6 if sp.get('sky')=='squall' else 0.))
    yy,xx=np.mgrid[-1:1:H*1j,-1:1:W*1j].astype(np.float32); x=x*(1-.30*np.clip((xx**2*.55+yy**2*.75),0,1.4)**1.3)[...,None]
    o=x[...,::-1].astype(np.float32).copy(order='C'); P.applyRGB(o); o=np.clip(o,0,1); 
    c=.5; o=np.clip(o,0,1); g=o**1.16; o=g+(g*g*(3-2*g)-g)*.42                       # contrast
    l=o@np.array([.2126,.7152,.0722],np.float32); o=l[...,None]+(o-l[...,None])*1.10
    sh=(1-np.clip(l*2.4,0,1))[...,None]; o=o+sh*np.array([.000,.002,.007],np.float32)
    if grain:
        if _gr is None: _gr=[cv2.GaussianBlur(np.random.default_rng(i).normal(0,1,(H+64,W+64)).astype(np.float32),(0,0),.75) for i in range(6)]
        r=np.random.default_rng(m['n']); g=_gr[m['n']%6]; a,b=r.integers(0,64,2); o=o+(g[a:a+H,b:b+W]*(.0085+.010*np.sqrt(np.clip(l,0,1))*(1-l))*grain)[...,None]
    return (np.clip(o,0,1)*255+.5).astype(np.uint8)[...,::-1]
if __name__=='__main__':
    import film as F,glob
    names=[x['name'] for x in F.S] if sys.argv[1]=='all' else sys.argv[1].split(','); us=sys.argv[2].split(',') if len(sys.argv)>2 else ['50']; w=int(sys.argv[3]) if len(sys.argv)>3 else 270; nc=int(sys.argv[4]) if len(sys.argv)>4 else 9; I=[]
    for n in names:
        for u in us:
            p=f'{R}/st/{n}_{u}.exr'
            if not os.path.exists(p): continue
            c,z=exr(p); m=json.load(open(p[:-4]+'.json')); sw=c.shape[1]; o=finish(c[...,:3],c[...,3],z,m,F.BY[n],max(w,sw),max(w,sw)*16//9,grain=.0 if w<500 else 1); o=cv2.resize(o,(w,w*16//9),interpolation=cv2.INTER_AREA); I.append(cv2.putText(o.copy(),n+' '+u,(5,16),0,.45,(0,255,255),1))
    while len(I)%nc: I.append(np.zeros_like(I[0]))
    cv2.imwrite(R+'/out/c.jpg',np.vstack([np.hstack(I[i:i+nc]) for i in range(0,len(I),nc)]),[1,92])
