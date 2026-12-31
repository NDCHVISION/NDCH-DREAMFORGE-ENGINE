"""LIVING LINE, second generation. Blender lights a plain clay scene and reports, for every pixel, where on its own surface it lies; the picture is then drawn from that in code, line by line.
Lines belong to the surface, not the screen: they are counted along the object's own coordinates, so they travel with it. Spacing is held even on screen by doubling or halving the count as a surface comes near or goes away.
  mat(K,...) in build(); engrave(F,f,path,W,H,cap) from comp.py."""
import numpy as np,cv2,os
from math import *
def setup(K,spp_denoise=True):
    v=K.S.view_layers[0]
    for n in ('ph','ik'):
        a=v.aovs.add(); a.name=n; a.type='COLOR'
    v.use_pass_normal=True; r=K.S.render; r.use_motion_blur=False; r.image_settings.color_depth='32'; r.image_settings.exr_codec='ZIP'; K.S.cycles.pixel_filter_type='BOX'; K.S.cycles.filter_width=.6
ID=[0]
def mat(K,name,col=(.95,.70,.32),a=(.42,.55,.72),b=(.72,-.60,.35),scale=1.,rest=False,tone=.8,ro=.9,met=0.,em=None,ang=False,keep=False,extra=None,emc=(1,1,1)):
    """a, b: the two directions the graver runs across, in object space (or rest space for people). ang: count round the z axis instead (lathes, balls)."""
    ID[0]+=1; i=ID[0]
    def fn(t):
        p=t.a('Attribute',attribute_name='rest').outputs['Vector'] if rest else t.pos()
        dot=lambda d:t.a('VectorMath',{0:p,1:tuple(float(x)*scale for x in d)},operation='DOT_PRODUCT').outputs['Value']
        A,B=dot(a),dot(b); c=col
        if extra: e=extra(t,p); A=e.get('a',A); B=e.get('b',B); c=e.get('col',col)
        o=t.a('OutputAOV',{'Color':t.a('CombineXYZ',{'X':A,'Y':B,'Z':float(i)}).outputs[0]},aov_name='ph'); q=t.a('OutputAOV',{'Color':c if hasattr(c,'node') else (*c,1.)},aov_name='ik')
        d=dict(col=(tone,)*3,ro=ro,met=met)
        if em: d.update(em=emc,es=em)
        if extra and 'tone' in e: d['col']=e['tone']
        if extra and 'es' in e: d.update(em=emc,es=e['es'])
        return d
    return K.mat(name,fn)
def load(p):
    import OpenEXR
    o={}
    for q in OpenEXR.File(p).parts:
        n=q.name(); c=[v.pixels for v in q.channels.values()]; ks=list(q.channels); c=c[0] if len(c)==1 else np.stack([q.channels[k].pixels for k in sorted(ks,key=lambda k:'RGBXYZA'.find(k[-1]))],-1)
        for k,s in (('img','Combined'),('Z','Depth'),('N','Normal'),('ph','.ph'),('ik','.ik')):
            if s in n: o[k]=np.nan_to_num(c.astype('f4'),posinf=1e9)
    o['img']=o['img'][...,:3]; o['ph']=o['ph'][...,:3]; o['ik']=o['ik'][...,:3]; return o
def _noise(n,beta,seed):
    r=np.random.default_rng(seed); q=np.fft.fftfreq(n)*n; k=np.hypot(*np.meshgrid(q,q)); k[0,0]=1; x=np.fft.ifft2(np.fft.fft2(r.normal(size=(n,n)))*k**-beta*(k>=3)).real; return (x/x.std()).astype('f4')
N1=_noise(512,1.2,1); N2=_noise(512,.4,2)
def _lk(T,u,v): return cv2.remap(T,((u%1.)*511).astype('f4'),((v%1.)*511).astype('f4'),cv2.INTER_LINEAR)
def lines(ph,c,S,same,seed=0.):
    """pixel coverage of one family of cuts; c is how much of the surface they should fill"""
    gx=cv2.Sobel(ph,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(ph,cv2.CV_32F,0,1,ksize=3)/8; g=np.hypot(gx,gy); g=np.where(same,g,0); g=np.maximum(cv2.medianBlur(g,5),1e-7); l=np.log2(1/(g*S)); k=np.floor(np.clip(l,-6,16)); q=np.exp2(k); s1=1/(g*q); t=np.clip(s1/S-1,0,1); se=s1/(1+t); psi=ph*q; d1=np.abs(psi-np.round(psi))*s1; h=psi+.5; d2=np.abs(h-np.round(h))*s1; w1=se*c; w2=w1*t
    f=lambda w,d:np.clip(w*.5-d+.5,0,1)*np.clip(w*1.6,0,1); return np.maximum(f(w1,d1),f(w2,d2))*(g<.45)*(g>2e-6)
def draw(o,W,H,st):
    """one engraved layer: returns linear-ish rgb 0..1"""
    s=H/1920; ph=o['ph']; I=ph[...,2]; Z=np.minimum(o['Z'],1e4); same=np.ones(I.shape,bool); I_=np.round(I)
    e=cv2.morphologyEx(I_,cv2.MORPH_GRADIENT,np.ones((3,3),'u1'))>.01; same=~e
    T=np.maximum(o['img']@np.array([.3,.5,.2],'f4'),0)*st.get('ex',1.); T=T/(1+T*st.get('knee',.35)); T=np.clip(T,0,1)**st.get('gam',.8)
    a,b=ph[...,0],ph[...,1]; n=_lk(N1,a*.37+.11*I_,b*.37); n2=_lk(N2,a*1.9,b*1.9); a=a+st.get('wav',.006)*_lk(N1,b*.9+.3,a*.31); b=b+st.get('wav',.006)*_lk(N1,a*.8,b*.33+.6)
    S=st.get('S',7.5)*s; dark=st.get('dark',True); v=T if dark else 1-T; v=np.clip(v*(1+.10*n+.10*n2),0,1); c1=np.clip(v*st.get('c1',.78),0,.86); c1=np.where(v<.03,0,np.maximum(c1,0)); x0=st.get('x0',.52); c2=np.clip((v-x0)/(1-x0),0,1)*st.get('c2',.62)
    L=lines(a,c1,S,same); L2=lines(b,c2,S*1.05,same); L=1-(1-L)*(1-L2)
    iz=1/np.maximum(Z,.02); lap=np.abs(cv2.Laplacian(iz,cv2.CV_32F,ksize=1))/iz; N=o.get('N'); cr=np.zeros_like(T)
    if N is not None:
        cr=sum(np.abs(cv2.Sobel(N[...,i],cv2.CV_32F,1,0,ksize=3))+np.abs(cv2.Sobel(N[...,i],cv2.CV_32F,0,1,ksize=3)) for i in range(3))/8; cr=np.clip((cr-.22)*3.2,0,1)*(Z<1e3)
    E=np.maximum(np.clip((lap-.012)*34,0,1),e.astype('f4')*.9); E=cv2.GaussianBlur(np.maximum(E,cr*.7).astype('f4'),(0,0),st.get('ol',.85)*s+.2)*st.get('olg',1.7); E=np.clip(E,0,1)
    ik=o['ik']; ln=1-(1-L)*(1-E*np.clip(.35+v*1.1,0,1) if dark else 1-(1-L)*(1-E)*0-0) if dark else 1-(1-L)*(1-E)
    gl=np.clip(.62+.55*v+.16*n,.25,1.5) if dark else np.ones_like(v); fill=st.get('fill',.055)
    if dark: rgb=np.array(st['ground'],'f4')+ik*(fill*v+.012)[...,None]; rgb=rgb*(1-ln[...,None])+ik*gl[...,None]*ln[...,None]
    else: pap=np.array(st['ground'],'f4')*(1-.16*v)[...,None]; pm=st.get('wash',.35); pap=pap*(1-pm+pm*o['ik'].clip(0,1)/max(1e-3,1.)); rgb=pap*(1-ln[...,None])+np.array(st['ink'],'f4')*ln[...,None]
    bg=Z>=9e3
    if bg.any(): rgb=np.where(bg[...,None],np.array(st.get('sky',st['ground']),'f4'),rgb)
    return rgb.astype('f4'),v,I_
G=None
def finish(rgb,W,H,f,cap,ca,st):
    s=H/1920; q=cv2.resize(rgb,(W//4,H//4),interpolation=cv2.INTER_AREA); hi=np.maximum(q-st.get('bt',.35),0); b=.5*cv2.GaussianBlur(hi,(0,0),2.5*s)+.5*cv2.GaussianBlur(hi,(0,0),10*s)+.35*cv2.GaussianBlur(hi,(0,0),30*s); rgb=rgb+cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR)*st.get('bloom',.45)
    yy,xx=np.mgrid[0:H,0:W].astype('f4'); vg=1-st.get('vig',.28)*np.clip(np.hypot((xx/W-.5)*1.5,(yy/H-.5)*1.25)-.25,0,1)**1.6; rgb=rgb*vg[...,None]; r=np.random.default_rng(f+77); gr=cv2.resize(r.normal(size=(H//2,W//2)).astype('f4'),(W,H),interpolation=cv2.INTER_LINEAR)*st.get('grain',.010); o=np.clip((np.clip(rgb,0,1)+gr[...,None])*255+.5,0,255)
    if cap is not None and ca>0: al=cap[...,3:].astype('f4')/255*ca; o=o*(1-al)+cap[...,:3].astype('f4')*ca
    return np.clip(o+.5,0,255).astype('u1')
