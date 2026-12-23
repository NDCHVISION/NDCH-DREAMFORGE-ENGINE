# Real skin for the face shots: a pore and crease map built once in face space, carried by the face's own motion,
# lit from the same side as the shot. Also breaks up and lowers the waxy shine of the 480p source.
import cv2,numpy as np
Q=4;SW,SH=480,832
def cells(step,seed):
    r=np.random.default_rng(seed);w,h=SW*Q,SH*Q;s=step*Q;gx,gy=np.meshgrid(np.arange(0,w+s,s),np.arange(0,h+s,s));px=gx+r.uniform(-.48,.48,gx.shape)*s;py=gy+r.uniform(-.48,.48,gx.shape)*s
    m=np.full((h,w),255,np.uint8);ok=(px>=0)&(px<w-1)&(py>=0)&(py<h-1);m[py[ok].astype(int),px[ok].astype(int)]=0
    d,lab=cv2.distanceTransformWithLabels(m,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);d=d.astype(np.float32)/s
    var=r.uniform(.25,1.,lab.max()+1).astype(np.float32)[lab];edge=(cv2.morphologyEx(lab.astype(np.float32),cv2.MORPH_GRADIENT,np.ones((3,3)))>0).astype(np.float32);return d,var,edge
def height():
    H=0
    for st,a,b,sd in ((2.9,1.,.55,1),(1.7,.5,.30,2)):
        d,v,e=cells(st,sd);H=H-a*np.exp(-(d/.20)**2)*v-b*cv2.GaussianBlur(e,(0,0),1.1)*(.4+.6*v)
    r=np.random.default_rng(9);n=lambda s:cv2.resize(r.normal(0,1,(int(SH/s)+2,int(SW/s)+2)).astype(np.float32),(SW*Q,SH*Q),interpolation=cv2.INTER_CUBIC)
    keep=np.clip(.75+.35*n(26),.25,1.3);return cv2.GaussianBlur(H*keep,(0,0),.9),.55*n(40)+.35*n(15)+.22*n(6)
HM,MOT=height();gx=cv2.Sobel(HM,5,1,0);gy=cv2.Sobel(HM,5,0,1);k=np.percentile(np.abs(gx),97);BUMP=np.clip((.85*gx+.5*gy)/k,-1.6,1.6);PIT=HM/np.percentile(np.abs(HM),97);MOT/=MOT.std()
yy,xx=np.mgrid[0:SH,0:SW].astype(np.float32)
def ell(cx,cy,rx,ry,a=0,s=.16):
    c,q=np.cos(np.radians(a)),np.sin(np.radians(a));u=((xx-cx)*c+(yy-cy)*q)/rx;v=(-(xx-cx)*q+(yy-cy)*c)/ry;return 1/(1+np.exp((np.hypot(u,v)-1)/s))
REF={'f1':(64,ell(222,350,185,290,0,.05),[ell(105,297,52,30,-6),ell(305,270,56,32,-6),ell(100,228,66,20,-8),ell(300,200,82,26,8),ell(222,530,82,48,0)]),
     'f2':(46,ell(210,320,165,255,0,.05),[ell(115,290,46,27,-6),ell(283,260,48,28,-6),ell(108,240,56,17,-6),ell(272,207,74,24,-14),ell(215,478,72,42,-2)])}
dis=cv2.DISOpticalFlow_create(2)
class Skin:
    def __init__(s,c,key):
        i,face,no=REF[key];s.ref=cv2.cvtColor(c.F[i],6);r=c.F[i].astype(np.float32);warm=np.clip((r[...,2]-r[...,0]*1.02)/14+.25,0,1);m=face*cv2.GaussianBlur(warm,(0,0),3)
        for e in no:m=m*(1-e)
        s.m=m.astype(np.float32);s.lip=no[4].astype(np.float32)
    def apply(s,x,frame,M):
        """x: graded shot at output size, 0-1. frame: the source frame. M: source to output affine."""
        f=cv2.GaussianBlur(dis.calc(cv2.cvtColor(frame,6),s.ref,None),(0,0),9);Hh,Ww=x.shape[:2];I=cv2.invertAffineTransform(M)
        Y,X=np.mgrid[0:Hh,0:Ww].astype(np.float32);u=I[0,0]*X+I[0,2];v=I[1,1]*Y+I[1,2];u,v=u.astype(np.float32),v.astype(np.float32);d=cv2.remap(f,u,v,1);u+=d[...,0];v+=d[...,1]
        mk=cv2.remap(s.m,u,v,1)[...,None];g=lambda t:cv2.remap(t,u*Q,v*Q,1)[...,None]
        l=x.mean(2,keepdims=True);soft=cv2.GaussianBlur(cv2.resize(l,(270,480)),(0,0),7);soft=cv2.resize(soft,(Ww,Hh))[...,None]
        sh=np.maximum(0,l-soft*1.06);y=x*(1-mk*.62*sh/np.maximum(l,1e-3));y=y/(1+mk*.55*np.maximum(0,y.mean(2,keepdims=True)-.30))      # less shine
        b,p,mo=g(BUMP),g(PIT),g(MOT);z=np.clip(3.0/M[0,0],.55,.95)
        y=y*(1+mk*(z*(.115*b+.10*p)+.035*mo));y=y+mk*np.maximum(0,b)*l*.05*z
        return np.clip(y*(1+mk*mo*np.float32([-.012,.0,.022])),0,None)
