import sys;sys.path.insert(0,'..')
from lib import *
from tl import *
P='NDCH_035_PRESENCE_';C={i:rd(P+f'stem_clip0{i}.mp4') for i in range(1,6)}
ST=lambda n:cv2.imread(P+f'still_{n}.png')
FACE=ST('clip01_v2');SHELL=ST('clip02_v2');HOL=ST('clip03_v1')
ez=lambda a,c,q:float(np.exp(np.log(a)+(np.log(c)-np.log(a))*q))
def eyes(t):u=t/K(5);q=out(u);return cam(clip(C,5,.05+.55*t),ez(2.55,1.22,q),450+70*q,690+120*q)
def shell1(t):u=(t-K(5))/(K(10)-K(5));q=e(u);return cam(clip(C,2,.05+.8*(t-K(5))),ez(1.95,1.06,q),470+60*q,700+230*q)
def lips(t):u=t-K(10);return cam(FACE,2.75+.12*u,430-14*u,985,-3+1.6*u)
def corner(t):u=t-K(13);return cam(clip(C,1,.25+.9*u),2.9+.10*u,620-20*u,640,2)
def walk(t):u=t-K(15);return cam(clip(C,2,.15+1.35*u),2.35-.08*u,845-95*u,1300,0)
def far(t):u=(t-K(20))/(K(26)-K(20));q=e(u*1.05);return cam(clip(C,3,.02+.28*u),ez(3.0,1.0,q),285+255*q,1390-430*q)
def face2(t):u=t-K(26);return cam(clip(C,5,2.05+.45*u),1.32+.05*u,560,720)
def room(t):u=t-K(30);return cam(clip(C,4,.3+1.2*u),1.14+.05*u,560,1050)
def alone(t):u=t-K(30);return light(cam(clip(C,4,6.3+.7*u),1.16+.04*u,560,1000),.86*vig+.06)
def window(t):u=t-K(33);return light(cam(clip(C,4,8.0+.55*u),2.45+.14*u,640,905),.9*vig+.04)
# the same face, half alive and half made
def sim(p1,p2,q1,q2):
    a=np.subtract(p2,p1);c=np.subtract(q2,q1);s=np.hypot(*c)/np.hypot(*a);r=np.arctan2(c[1],c[0])-np.arctan2(a[1],a[0]);R=s*np.float32([[np.cos(r),-np.sin(r)],[np.sin(r),np.cos(r)]]);T=np.subtract(q1,R@np.float32(p1));return np.float32(np.c_[R,T])
EL,ER=(287,707),(613,682);ML,MR=(330,655),(508,632)
SH2=cv2.warpAffine(SHELL,sim(ML,MR,EL,ER),(FACE.shape[1],FACE.shape[0]),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
_yy,_xx=np.mgrid[0:FACE.shape[0],0:FACE.shape[1]].astype(np.float32);_edge=14*np.sin(_yy/61)+9*np.sin(_yy/23+1)
def half(t):
    u=(t-K(36))/(K(40)-K(36));x=1150-690*out(u*1.35);d=_xx+_edge-x+(_yy-700)*.16;m=np.clip(d/3+.5,0,1)[...,None]
    sh=np.exp(-np.clip(-d,0,999)/26)[...,None]*.55;f=FACE*(1-m)*(1-sh)+SH2*m;rim=np.exp(-(d-4)**2/18)[...,None];f=f*(1-rim*.8)+np.float32([196,216,232])*rim*.8
    return cam(np.clip(f,0,255).astype(np.uint8),1.28+.10*u,500,800)
X=[(1,.15,.5,0),(1,2.55,.5,0),(5,2.35,.4,0),(1,4.1,.35,0)]
def expr(t):
    u=t-K(40);k=min(3,int(u/(1.5*b)));v=u-k*1.5*b;c,s,r,_=X[k];return cam(clip(C,c,s+r*v),[1.45,2.9,1.7,3.1][k]+.16*v,[520,610,560,470][k],[760,640,700,800][k],[0,-3,0,4][k])
def orbit(t):u=t-K(46);return cam(clip(C,2,5.1+1.9*u),1.34+.05*u,560,900)
def inside(t):
    u=(t-K(50))/(K(54)-K(50));q=u*u*(3-2*u);f=cam(HOL,ez(2.5,9.5,q),292,1378,6*q,.2);return light(f,np.clip(1.06-1.05*e((u-.5)/.45)+.0*gx,0,1.06))
def wake(t):
    u=(t-K(54))/(END-K(54));f=cam(clip(C,1,2.95*(1-e((u-.18)/.62))),ez(1.5,2.55,e(u)),500-50*e(u),740-50*e(u));return light(f,np.full((480,270),float(e(u/.24)),np.float32))
SH=[(0,eyes),(K(5),shell1),(K(10),lips),(K(13),corner),(K(15),walk),(K(20),far),(K(26),face2),(K(30),alone),(K(33),window),(K(36),half),(K(40),expr),(K(46),orbit),(K(50),inside),(K(54),wake)]
_s=np.clip((gy-285)/110,0,1);SC=cv2.resize(np.dstack([(1-.50*_s*_s*(3-2*_s))*(.94+.06*vig)]*3).astype(np.float32),(W,H));SC=np.clip(SC*255,0,255).astype(np.uint8)
lut=np.zeros((256,1,3),np.uint8);_x=np.arange(256)/255;_c=np.clip(_x+.07*np.sin(2*np.pi*(_x-.5)),0,1)
for ch,g in enumerate((1.03,1.02,1.0)):lut[:,0,ch]=np.clip(_c**g*250,0,255)
def frame(t,n):
    i=max(k for k,s in enumerate(SH) if t>=s[0]-1e-6);return finish(cv2.LUT(sat(SH[i][1](t),.88),lut),n,SC)
if __name__=='__main__':run(frame,END,sys.argv[1:],'plate')
