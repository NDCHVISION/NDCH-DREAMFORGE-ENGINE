import cv2,numpy as np,sys
W,H=1080,1920
B=cv2.imread('NDCH_039_clip04.jpg').astype(np.float32)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
rng=np.random.default_rng(3)
def noise(sx,sy,seed):
    r=np.random.default_rng(seed).normal(0,1,(int(H/sy)+3,int(W/sx)+3)).astype(np.float32);return cv2.resize(r,(W,H),interpolation=cv2.INTER_CUBIC)
top=lambda x:826+.0835*x; bot=lambda x:938+.098*x          # rail edges, straight on across the trunk
TIP=575
# ---- the rail carried on across the trunk, textured from its own iron
v=(yy-top(xx))/(bot(xx)-top(xx))
SW=538.;d=np.maximum(xx-SW,0)
s1=SW-150+np.abs((d+150)%300-150)*0+np.abs(150-(d%300));  # walk back and forth over 395..545
srcx=np.where(xx<SW,xx,s1).astype(np.float32);srcy=top(srcx)+v*(bot(srcx)-top(srcx))
R=cv2.remap(B,srcx,srcy.astype(np.float32),cv2.INTER_CUBIC)
R*=(1+.10*noise(60,300,4))[...,None]*np.interp(xx,[0,575,800,1080],[1,1,.95,.8]).astype(np.float32)[...,None]
edge=np.clip((v)*(bot(xx)-top(xx))/2.2,0,1)*np.clip((1-v)*(bot(xx)-top(xx))/2.2,0,1)
railm=edge*np.clip((xx-505)/25,0,1)
hi=np.exp(-((v-.03)*(bot(xx)-top(xx))/3.5)**2)*np.clip(noise(26,400,9)*.5+.55,0,1.3)      # wet top edge
R+=hi[...,None]*np.array([70,110,150],np.float32)*np.interp(xx,[560,700,1080],[.5,.8,.35]).astype(np.float32)[...,None]
yc=(top(xx)+bot(xx))/2;hh=(bot(xx)-top(xx))/2
n1=noise(46,3000,11);n2=noise(17,3000,12);n1b=noise(40,3000,21);n2b=noise(15,3000,22)
FR=np.clip((xx-585)/45,0,1);FR=FR*FR*(3-2*FR);MK=(xx>520).astype(np.float32)
ss=lambda a:np.clip(a,0,1)**2*(3-2*np.clip(a,0,1))
def grow(p):
    """p 0 = iron lies in front of the trunk, 1 = the photo: the tree has closed over it"""
    dx=np.clip((xx-TIP)/505,0,1);side=yy<yc
    loc=lambda a,b:ss(np.clip(p*1.62-.62*(1-dx)**1.2,0,1)+(.10*a+.05*b)*np.sin(np.pi*np.clip(p,0,1)))
    g=np.where(side,loc(n1,n2),loc(n1b,n2b));o=hh*1.03*(1-g)*MK;od=o*FR
    dy=yy-yc;ad=np.abs(dy);D=330.
    src=np.where(ad<D,np.maximum(ad-od,0)*D/np.maximum(D-od,1),ad);my=yc+np.sign(dy)*src
    # the burl swells: early on the wood around it is flatter
    q=1-ss(p);bx,by=xx-690,my-930;r2=(bx/300)**2+(by/260)**2;w=np.exp(-r2*1.3);k=1+.30*q*w*np.clip((xx-TIP)/90,0,1)
    bark=cv2.remap(B,(690+bx*k).astype(np.float32),(930+by*(1+(k-1)*.6)).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
    age=1-.50*q*np.exp(-r2*1.1);bark*=age[...,None]
    on=np.clip((ad-o)/2.5,0,1)*(1) ;fr=FR;on=1-(1-on)*np.clip((o-.5)/3,0,1)*MK
    lip=np.exp(-np.clip(ad-o,0,999)/13)*(o>1.5)*fr;act=np.sin(np.pi*np.clip(g,0,1))
    bark*=(1+(.75*lip*act*np.where(side,.35,1.0)))[...,None]
    bark+=(np.exp(-((ad-o-7)/7)**2)*act*fr)[...,None]*np.array([20,48,80],np.float32)*np.where(side,.35,1.)[...,None]  # fresh wood at the lip
    sh=1-FR*.78*np.exp(-np.clip(o-ad,0,999)/16)*np.clip(g*6,0,1)              # shadow the lip throws on the iron
    rail=R*sh[...,None]
    base=bark
    # the iron's own shadow on the trunk while it still stands off it
    c=np.exp(-((yy-bot(xx)-14)/20)**2)*np.clip((xx-560)/60,0,1)*(1-ss(p*1.6));base*=(1-.55*c)[...,None]
    m=(railm*(1-on))[...,None]
    seam=np.exp(-(ad/6)**2)*np.exp(-o/5)*fr*(1-ss((p-.8)/.2))*(g>.8);base*=(1-.6*seam)[...,None]
    return np.clip(base*(1-m)+rail*m,0,255).astype(np.uint8)
if __name__=='__main__':
    S=[cv2.resize(grow(p)[420:1500],(540,540),interpolation=3) for p in(0,.25,.42,.58,.74,.88,.95,1)]
    cv2.imwrite('grow.jpg',np.vstack([np.hstack(S[:4]),np.hstack(S[4:])]))
