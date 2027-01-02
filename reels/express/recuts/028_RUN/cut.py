import sys;sys.path.insert(0,'..')
from lib import *
from tl import *
P='NDCH_034_RUN_';C={i:rd(P+f'stem_clip0{i}.mp4') for i in range(1,6)}
ST=lambda n:cv2.imread(P+f'still_{n}.png')
S2=ST('clip02_v2');S3=ST('clip03_v2');S3b=ST('clip03_v1')
def mend(im):
    cx,cy,rx,ry=(568,1392,196,214);yy,xx=np.mgrid[0:im.shape[0],0:im.shape[1]].astype(np.float32);q=np.hypot((xx-cx)/rx,(yy-cy)/ry);an=np.degrees(np.arctan2(yy-cy,xx-cx))%360
    k=((q<1.06)&(q>.70)&(an>160)&(an<232)).astype(np.float32);k=cv2.GaussianBlur(k,(0,0),5)[...,None]
    fl=cv2.remap(im,2*cx-xx,yy,1);return (im*(1-k)+fl*.9*k).astype(np.uint8)
S2=mend(S2);_k=np.zeros(S2.shape[:2],np.uint8);cv2.circle(_k,(462,1808),44,255,-1);S2=cv2.inpaint(S2,_k,9,cv2.INPAINT_TELEA);S5=ST('clip05_v1')
pulse=lambda t,a=.02:a*np.exp(-((t/b)%1)*5)        # the engine's beat in the camera
def hubs(s,z,t):return cam(clip(C,3,s),z+pulse(t,.03),540,960)
def open_(t):return hubs(3.2+1.9*t,1.30-.05*t,t)
def face(t):u=t-K(2);return cv2.convertScaleAbs(cam(clip(C,4,3.36+.10*u),1.95+.12*u,560,520),alpha=.86)
def half(f,cx,cy,z,h):                       # one engine in a band h px high
    kx,ky=f.shape[1]/W,f.shape[0]/H;M=np.float32([[z/kx,0,540-cx*z],[0,z/ky,h/2-cy*z]]);g=cv2.warpAffine(f,M,(W,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
    return cv2.addWeighted(g,1.7,cv2.GaussianBlur(g,(0,0),2.4),-.7,0)
F0=dec(C,5,0)
def stack(s,z,cut,dim=1.):
    f=np.zeros((H,W,3),np.uint8);f[:cut]=cv2.convertScaleAbs(half(clip(C,5,s),272,872-38*min(1,s),z,cut),alpha=1.25)
    if cut<H-60:f[cut+6:]=cv2.convertScaleAbs(half(F0,838,900,z,H-cut-6),alpha=1.6*dim)
    return f
def pair(t):u=t-K(4);return stack(.02+.80*u,2.05+.06*u,960)
def dead(t):
    u=t-K(7);f=cam(S5,2.28+.05*u,815,1005);return light(sat(f,.05),.80*vig)
def row(t):
    u=t-K(10);k=int(u/b);v=u/b-k;return cam(clip(C,2,.3+1.9*u),1.12+.16*k+.10*out(v*2.2),430+22*k,1180-95*k,(-1)**k*.9)
def con1(t):u=t-K(14);return cam(S2,3.05+.1*u,350+70*u,1290+120*u,-7,.12)
def con2(t):u=t-K(15.2);return cam(S2,3.0+.1*u,640-60*u,1250+110*u,8,.12)
def det1(t):u=t-K(16.6);return cam(S2,3.3+.12*u,520+60*u,960+50*u,4,.12)
def det2(t):u=t-K(17.8);return cam(S2,3.5+.12*u,600,1420-60*u,-5,.12)
# the mold: only the outline survives
m=cv2.imread('moldmask.png',0)
ring=np.zeros_like(m);cv2.ellipse(ring,(568,1392),(184,203),0,150,275,255,26,cv2.LINE_AA);m=np.maximum(m,ring)
mF=cv2.GaussianBlur(m,(0,0),1.6).astype(np.float32)[...,None]/255
def mold(t):
    u=t-K(19);q=e((u-.50)/.55);bg=sat(S2,1-.9*q).astype(np.float32)*(1+.18*q)+4*q
    f=bg*(1-mF)+sat(S2,1-.35*q).astype(np.float32)*(1-.74*q)*mF
    return cam(np.clip(f,0,255).astype(np.uint8),1.92+.06*u,545,1400)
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
def sys1(t):u=t-K(32);return cv2.flip(cam(clip(C,3,5.2+2.6*u),2.0+.22*u+pulse(t,.05),745-30*u,520,-3),1)
def sys2(t):u=t-K(33);return cam(clip(C,3,3.0+2.2*u),1.75+pulse(t,.05),560,990,5)
def hands(t):u=t-K(34);return cam(clip(C,4,.06+.75*u),1.72+.07*u,560,1330,-1.5)
def smile(t):u=t-K(33);return cam(clip(C,4,9.02+.45*u),1.50+.06*u,520,620)
def solo(t):u=t-K(37);return stack(.3+.8*u,2.5+.1*u,H)
def last(t):u=t-K(38);q=e((u-.66)/.34);return stack(.02+.80*u,2.05+.06*u+.10*q,int(960+960*q),1-.6*e(u/.9))
def end(t):return hubs(3.2+1.9*(t-END),1.30-.05*(t-END)+.0,t)
SH=[(0,open_),(K(2),face),(K(4),pair),(K(7),dead),(K(10),row),(K(14),con1),(K(15.2),con2),(K(16.6),det1),(K(17.8),det2),(K(19),mold),(K(24),hub),(K(27),dive),(K(29),mind),(K(32),sys1),(K(33),smile),(K(34),hands),(K(37),solo),(K(38),last),(K(40.8),end)]
SC=scrim(342,.5);SCn=scrim(342,0)
lut=np.zeros((256,1,3),np.uint8);_x=np.arange(256)/255;_c=np.clip(_x+.10*np.sin(2*np.pi*(_x-.5))*.9-.0,0,1)
for ch,(lift,gm) in enumerate([(.018,.97),(.006,1.0),(0,1.0)]):lut[:,0,ch]=np.clip((np.clip(_c,0,1)**gm*(1-lift)+lift*(1-_x))*255,0,255)
def frame(t,n):
    i=max(k for k,s in enumerate(SH) if t>=s[0]-1e-6);f=SH[i][1](t);d=t-SH[i][0]
    if SH[i][0]==K(24) and d<.2:f=cv2.convertScaleAbs(f,alpha=1+.5*(1-d/.2))
    return finish(cv2.LUT(sat(f,.76),lut),n,SC)
if __name__=='__main__':run(frame,END,sys.argv[1:],'plate')
