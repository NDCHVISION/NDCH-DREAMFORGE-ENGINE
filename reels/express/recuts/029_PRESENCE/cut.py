import sys;sys.path.insert(0,'..')
from lib import *
from tl import *
P='NDCH_035_PRESENCE_';C={i:rd(P+f'stem_clip0{i}.mp4') for i in range(1,6)}
ST=lambda n:cv2.imread(P+f'still_{n}.png')
import os
G='/home/claude/work/re/gen/'
def newclip(k,take):
    v=G+f'ndch_vid_{k}.mp4';w=G+f'wan_{k}_take{take}.mp4';return (rd(v),24.,1) if os.path.exists(v) else (rd(w),16.,0)
C[9],FPS,VEO=newclip('pres',2)
FACE=ST('clip01_v2');SHELL=ST('clip02_v2');HOL=ST('clip03_v1')
ez=lambda a,c,q:float(np.exp(np.log(a)+(np.log(c)-np.log(a))*q))
def eyes(t):u=t/K(5);q=out(u);return cam(clip(C,5,.05+.55*t),ez(2.55,1.22,q),450+70*q,690+120*q)
def shell1(t):u=(t-K(5))/(K(10)-K(5));q=e(u);return cam(clip(C,2,.05+.8*(t-K(5))),ez(1.95,1.06,q),470+60*q,700+230*q)
def lips(t):u=t-K(10);return cam(FACE,2.75+.12*u,430-14*u,985,-3+1.6*u)
def corner(t):u=t-K(13);return cam(clip(C,1,.25+.9*u),2.9+.10*u,620-20*u,640,2)
def walk(t):u=t-K(15);return cam(clip(C,2,1.15+1.05*u),2.0-.08*u,845-95*u,1300,0)
def far(t):u=(t-K(20))/(K(26)-K(20));q=e(u);return cam(clip(C,3,.02+.34*u*(K(26)-K(20))),2.15-.38*q,830-50*q,850-45*q)   # only her, getting smaller; the shell's back waits
def face2(t):u=t-K(26);return cam(clip(C,5,2.05+.45*u),1.32+.05*u,560,720)
def room(t):u=t-K(30);return cam(clip(C,4,.3+1.2*u),1.14+.05*u,560,1050)
def alone(t):                                    # the smile is for someone else; then the door closes
    u=t-K(30);return light(cam(clip(C,9,(.6+1.9*u) if VEO else .9+.76*u,FPS),1.30+.16*u,560,760),.90*vig+.06)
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
    u=(t-K(54))/(END-K(54));f=cam(clip(C,1,2.95*(1-e((t-K(54)-.45)/1.75))),ez(1.30,ZE,e(u)),500-50*e(u),760-60*e(u));
    return light(f,np.full((480,270),float(e((t-K(54))/.55)),np.float32))
M2=np.zeros_like(SH2)
def made(t):u=t-K(37.9);return cam(SH2,1.34+.14*u,500,800)                     # on "the same": her face, cast
def hollow(t):                                  # the back of it: nothing there
    u=t-K(50);return light(cam(HOL,1.55+.55*e(u/1.1),330,1280,2*u),.96*vig+.03)
def under(t):                                   # what lives behind it: her, in the kitchen, before the dark
    u=t-K(51.5);return light(cam(clip(C,9,(3.2+.5*u) if VEO else 3.05+.45*u,FPS),2.30+.14*u,560,690),np.clip(1.02-1.05*e((u-.80)/.30),0,1)*(.9*vig+.06))
ZE,CE=1.75,(450,700)                            # where her face and its cast meet, frame for frame
_m=np.float64([(328,682),(420,678),(545,665),(350,803),(360,885),(440,880)]);_h=np.float64([(345,705),(505,695),(700,665),(425,895),(430,1010),(555,1012)])   # eye corners, nose, mouth: cast, then living face
SB=1.52;TB=1.96                                 # her blink in the clip, and when it lands: on "mistake"
def _track():                                  # follow the same points on her face from frame 0 to the closed lids
    p=np.float32(_h)[:,None];g=lambda i:cv2.cvtColor(cam(dec(C,1,i),1.0,540,960,sharp=0),6);a=g(0);q=p.copy()
    for i in range(1,int(round(SB*24))+1):b=g(i);q,_,_=cv2.calcOpticalFlowPyrLK(a,b,q,None,winSize=(61,61),maxLevel=4);a=b
    A,_=cv2.estimateAffinePartial2D(p,q,ransacReprojThreshold=14);return (_h@A[:,:2].T)+A[:,2]
_h0=_h;_h=_track();ZB=1.84
_mc,_hc=_m.mean(0),_h.mean(0);_L0=np.linalg.lstsq(_m-_mc,_h-_hc,rcond=None)[0].T;_s0=np.sqrt(np.linalg.det(_L0));_B0=_L0/_s0
def cast(t,q):                                  # q=0: the cast laid exactly on her living face; q=1: the whole thing, hollow, on its pole
    L=_s0**(1-q)*(_B0*(1-q)+np.eye(2)*q);z=ez(ZB,1.06,q);ct=np.array(CE)*(1-q)+np.array([530.,930.])*q;c=_hc*(1-q)+_mc*q;A=z*L;B=z*(c-L@_mc-ct)+np.array([540.,960.])
    w=lambda im:cv2.warpAffine(im,np.float32(np.c_[A*1080/im.shape[1],B]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
    k=e((q-.30)/.12);a=w(SHELL) if k<1 else None
    if k<=0:return a
    g=w(clip(C,2,1.0+.55*max(0,t-TB)));return g if k>=1 else cv2.addWeighted(a,1-k,g,k,0)
def live(t):return cam(clip(C,1,min(SB,SB*t/TB)),ZE+(ZB-ZE)*e(t/TB),450,700)
def reveal(t):                                  # she looks at you, she blinks, and the lids are porcelain
    if t<TB-.10:return live(t)
    k=e((t-TB+.10)/.16);u=max(0,(t-TB-.04)/(K(10)-TB-.04));c=cast(t,1-(1-u)**2.4 if u>0 else 0.)
    return c if k>=1 else cv2.addWeighted(live(t),1-k,c,k,0)
SH=[(0,reveal),(K(10),lips),(K(13),corner),(K(15),walk),(K(20),far),(K(26),face2),(K(30),alone),(K(37.9),made),(K(40),expr),(K(46),orbit),(K(50),hollow),(K(51.5),under),(K(54),wake)]
_s=np.clip((gy-285)/110,0,1);SC=cv2.resize(np.dstack([(1-.50*_s*_s*(3-2*_s))*(.94+.06*vig)]*3).astype(np.float32),(W,H));SC=np.clip(SC*255,0,255).astype(np.uint8)
lut=np.zeros((256,1,3),np.uint8);_x=np.arange(256)/255;_c=np.clip(_x+.10*np.sin(2*np.pi*(_x-.5))-.012,0,1)
for ch,g in enumerate((1.03,1.02,1.0)):lut[:,0,ch]=np.clip(_c**g*238,0,255)
_g=[cv2.resize(np.random.default_rng(k).normal(0,1,(1210,690)).astype(np.float32),(W+40,H+40),interpolation=cv2.INTER_LINEAR) for k in range(7)]
def grit(f,n):                                   # 16 mm grain, strongest in the mids
    o=(n*13)%40;g=_g[n%7][o:o+H,(n*29)%40:(n*29)%40+W];y=f.mean(2).astype(np.float32)/255;return np.clip(f+(g*(3.8+12.*y*(1-y)*2))[...,None],0,255).astype(np.uint8)
def frame(t,n):
    i=max(k for k,s in enumerate(SH) if t>=s[0]-1e-6);return grit(finish(cv2.LUT(sat(SH[i][1](t),.64),lut),n,SC),n)
if __name__=='__main__':run(frame,END,sys.argv[1:],'plate')
