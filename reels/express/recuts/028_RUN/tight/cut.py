import sys;sys.path.insert(0,'..')
from lib import *
from tl import *
P='NDCH_034_RUN_';C={i:rd(P+f'stem_clip0{i}.mp4') for i in range(1,6)}
ST=lambda n:cv2.imread(P+f'still_{n}.png')
S2=ST('clip02_v2');S3=ST('clip03_v2');S3b=ST('clip03_v1')
G='/home/claude/work/re/gen/'
C[9]=rd(G+'ndch_vid_run.mp4');CL=cv2.imread(G+'ndch_gen_run2.png');RW=cv2.imread(G+'ndch_gen_run3.png')
pulse=lambda t,a=.02:a*np.exp(-((t/b)%1)*5)        # the engine's beat in the camera
W9=lambda t,s,z,cx,cy,r=0:cam(clip(C,9,s),z,cx,cy,r)
SP=lambda s0,u:(round(s0*24)+int(u*30+.01))/24+1e-4             # fast spokes: one real frame per frame, never blended
W9s=lambda s,z,cx,cy,r=0:cam(clip(C,9,s,flow=False),z,cx,cy,r)
def open_(t):return W9(t,.75+1.05*t,1.62+.06*t,700,620,-1)            # his hands start it
def face(t):u=t-K(2);return cv2.convertScaleAbs(cam(clip(C,4,3.36+.10*u),1.95+.12*u,560,520),alpha=.86)
# the clay twin, laid exactly over the moving wheel
_g=lambda f:cv2.cvtColor(cv2.resize(f,(720,1280)),6)
def lock(s):
    o=cv2.ORB_create(3000);m=np.zeros((1280,720),np.uint8);m[640:1280,90:720]=255;a=_g(dec(C,9,0));b_=_g(dec(C,9,int(s*24)));ka,da=o.detectAndCompute(a,m);kb,db=o.detectAndCompute(b_,m)
    mt=sorted(cv2.BFMatcher(cv2.NORM_HAMMING,True).match(da,db),key=lambda q:q.distance)[:300];M,_=cv2.estimateAffinePartial2D(np.float32([ka[q.queryIdx].pt for q in mt]),np.float32([kb[q.trainIdx].pt for q in mt]),ransacReprojThreshold=2);return M
S0=3.7;_M=lock(S0+.9);_k=CL.shape[1]/720;CLW=cv2.warpAffine(CL,np.float32([[_M[0,0]*1.5/_k,_M[0,1]*1.5/_k,_M[0,2]*1.5],[_M[1,0]*1.5/_k,_M[1,1]*1.5/_k,_M[1,2]*1.5]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
_yy,_xx=np.mgrid[0:H,0:W].astype(np.float32);_ed=16*np.sin(_yy/70)+9*np.sin(_yy/27+2)+5*np.sin(_yy/11)
_r=np.random.default_rng(8);SPR=np.zeros((H,W),np.float32)          # clay creeps from the front bearing outward, grain by grain
for n_,a_ in((9,.16),(28,.09),(90,.05),(300,.035)):
    g_=cv2.resize(_r.normal(0,1,(int(n_*1.78)+2,n_+2)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC);SPR+=a_*g_/g_.std()*.55
SPR+=np.hypot(_xx-820,(_yy-1480)*.85)/1500.
def pair(t):                                                            # it turns to clay as you watch, and stops
    u=t-K(4);f=cv2.resize(clip(C,9,SP(S0,u),flow=False),(W,H),interpolation=cv2.INTER_CUBIC);f=cv2.addWeighted(f,1.4,cv2.GaussianBlur(f,(0,0),1.8),-.4,0)
    q=e((u-.10)/.86)*1.5-.25;m=np.clip((q-SPR)/.035+.5,0,1)[...,None];cr=np.exp(-((q-SPR+.012)/.022)**2)[...,None]
    f=f*(1-m)+CLW*m;f=f*(1-.62*cr*(1-.5*m));return cam(np.clip(f,0,255).astype(np.uint8),1.03+.03*u,540,980,0,0)
def dead(t):u=t-K(7);return light(sat(cam(CLW,1.075+.05*u,540,980,0,0),.18),.74*vig)
def row(t):                                                             # every beat, another one
    u=t-K(10);k=min(3,int(u/b));v=u/b-k;Z=[3.9,2.55,1.65,1.08,1.0];C0=[(905,330),(845,470),(745,690),(560,960),(540,960)];q=out(v*2.6)*.86+.14*v;z=np.exp(np.log(Z[k])*(1-q)+np.log(Z[k+1])*q) if k<3 else 1.08-.05*v
    a,c=C0[k],C0[min(4,k+1)];q=q if k<3 else v;return cam(RW,z,a[0]+(c[0]-a[0])*q,a[1]+(c[1]-a[1])*q)
def con1(t):u=t-K(14);return cam(CL,2.5+.1*u,170+40*u,640+170*u,-5)
def con2(t):u=t-K(15.2);return cam(CL,2.35+.1*u,520+110*u,560-40*u,6)
def det1(t):u=t-K(16.6);return cam(CL,3.5+.12*u,640+40*u,1545,3)
def detS(t):u=t-K(12.9);return cam(CL,2.5+.18*u,560,1010+30*u,-4)   # the detail they copied, inside the line that says so
def det2(t):u=t-K(17.8);return cam(CL,3.1+.12*u,905,1560-70*u,-4)
# the shape: the light goes behind it
m=cv2.imread(G+'clay_mask.png',0);mF=cv2.GaussianBlur(m,(0,0),1.8).astype(np.float32)[...,None]/255
_h,_w=CL.shape[:2];_y,_x=np.mgrid[0:_h,0:_w].astype(np.float32);BACK=(np.exp(-(((_x-430)/520)**2+((_y-800)/620)**2))[...,None]*np.clip((1105-_y)/150,0,1)[...,None]*np.float32([128,158,178])).astype(np.float32)
def mold(t):
    u=t-K(19);q=e((u-.50)/.55);f=(CL.astype(np.float32)*(1-.5*q)+BACK*q)*(1-mF)+sat(CL,1-.4*q).astype(np.float32)*(1-.80*q)*mF;return cam(np.clip(f,0,255).astype(np.uint8),1.06+.05*u,540,980)
def hubs(s,z,t):return cam(clip(C,3,s),z+pulse(t,.03),540,960)
HX,HY=530,980
def hub(t,z=None):
    u=t-K(24);return cam(clip(C,3,.1+1.35*u),z or 1.04+.06*u+pulse(t,.025),540,960)
def dive(t):
    u=(t-K(27))/(K(29)-K(27));q=u*u*(3-2*u);z=1.18*np.exp(q*2.55);px=540+(HX-540)*min(1,q*3);py=960+(HY-960)*min(1,q*3)
    f=cam(clip(C,3,.1+1.35*(t-K(24))),z,px,py,0,.3)
    # the hole opens onto his eyes
    r=46*z*1.0;cx=540+(HX-px)*z;cy=960+(HY-py)*z
    if u>.25:
        g=mind(t,z2=max(1.0,.30+.70*q));k=e((u-.25)/.35);mk=np.zeros((480,270),np.uint8);cv2.ellipse(mk,(int(cx/4*8),int(cy/4*8)),(int(r*.92/4*8),int(r*1.12/4*8)),0,0,360,255,-1,cv2.LINE_AA,3)
        mk=cv2.resize(cv2.GaussianBlur(mk,(0,0),2.2),(W,H)).astype(np.float32)[...,None]/255*k;f=(f*(1-mk)+g*mk).astype(np.uint8)
    return f
def mind(t,z2=1.):u=t-K(29);return cam(clip(C,4,5.05+.62*u),(2.30+.06*u)*z2,500,520)
def sys1(t):u=t-K(32);return W9s(SP(7.2,u),1.95+pulse(t,.05),560,1050,-2)
ADX,ADY=560,800
AD=cv2.imread(G+'ndch_gen_run4.png')
def plunge(t):                                   # into the thing that turns; then his eyes
    u=(t-K(25.95))/(K(29)-K(25.95));q=u*u*(3-2*u);z=1.10*np.exp(1.45*q);return W9s(SP(6.75,t-K(25.95)),z,540+100*min(1,q*1.6),980-25*min(1,q*1.6))
def match(t):u=t-K(24);return W9(t,5.6+1.0*u,1.06+.04*u+pulse(t,.02),540,980)      # the same frame, alive
def again(t):u=t-K(38);return cam(RW,1.25-.10*u,560,880)
def adjust(t):u=t-K(24);return cam(AD,1.10+.16*u,ADX,ADY+4*np.sin(u*5),-1+1.2*u)   # he knows where it binds
def smile(t):u=t-K(33);return cam(clip(C,4,9.02+.45*u),1.50+.06*u,520,620)
def hands(t):u=t-K(34.5);return cam(clip(C,4,.06+.75*u),1.72+.07*u,560,1330,-1.5)
def push(t):u=t-K(36.3);return W9(t,.30+1.85*u,1.06+.05*u,540,900)
def last(t):u=t-18.36;return W9s(SP(4.3,u),1.0+.07*e(u/1.3),560,900)   # it runs; the copy behind it never will
def end(t):u=t-K(40.8);return W9s(SP(7.9,u),1.45+.10*u+pulse(t,.02),600,1010)
def back(t):u=END-t;return W9(t,.75-.60*np.tanh(1.05*u/.60),1.62-.05*u,700,620+10*u,-1)
SH=[(0,open_),(K(2),face),(K(4),pair),(K(7),dead),(K(10),row),(K(12.9),detS),(K(14),con1),(K(15.2),con2),(K(16.6),det1),(K(17.8),det2),(K(19),mold),(K(24),adjust),(K(25.95),plunge),(K(29),mind),(K(32),sys1),(K(34.5),hands),(K(36.3),push),(K(38),again),(18.36,last),(K(40.8),end),(LOOP,back)]
SC=scrim(342,.5);SCn=scrim(342,0)
lut=np.zeros((256,1,3),np.uint8);_x=np.arange(256)/255;_c=np.clip(_x+.10*np.sin(2*np.pi*(_x-.5))*.9-.0,0,1)
for ch,(lift,gm) in enumerate([(.018,.97),(.006,1.0),(0,1.0)]):lut[:,0,ch]=np.clip((np.clip(_c,0,1)**gm*(1-lift)+lift*(1-_x))*255,0,255)
def frame(t,n):
    i=max(k for k,s in enumerate(SH) if t>=s[0]-1e-6);f=SH[i][1](t);d=t-SH[i][0]
    if SH[i][0]==K(24) and d<.0:f=cv2.convertScaleAbs(f,alpha=1+.5*(1-d/.2))
    return finish(cv2.LUT(sat(f,.76),lut),n,SC)
if __name__=='__main__':run(frame,END,sys.argv[1:],'plate')
