# Run s7_04_jump_cut.py first (writes alpha4.png, clean4.png), then s7_04_jump.py. Paths point at the season work folder.
# S7 slide IV pickup, "Anansi jumped anyway": he loads, the branch bends, he launches on "jumped" and falls toward the river
import cv2,numpy as np,subprocess,shutil,os
from s7_04_jump_cut import legs
R='/home/claude/work/recall7/'
im=cv2.imread(R+'plates/plate04.png').astype(np.float32);clean=cv2.imread('clean4.png').astype(np.float32);al=cv2.imread('alpha4.png',0).astype(np.float32)/255
H,W=al.shape;yy,xx=np.mgrid[0:H,0:W].astype(np.float32);PAD=140
X0,X1,Y0,Y1=0,860,640,1180
B0=np.array([500.,850.])                                          # pivot: between body and head
best=np.full((H,W),1e9,np.float32);lab=np.zeros((H,W),np.int32)
for i,l in enumerate(legs):
    m=np.full((H,W),255,np.uint8);cv2.polylines(m,[np.array(l)],False,0,1);d=cv2.distanceTransform(m,cv2.DIST_L2,5);t=d<best;best[t]=d[t];lab[t]=i
wt=np.clip((np.hypot(xx-470,(yy-830)*1.0)-125)/230,0,1);wt=wt*wt*(3-2*wt)
def crop(a): return cv2.copyMakeBorder(a[Y0:Y1,X0:X1],PAD,PAD,PAD,PAD,cv2.BORDER_CONSTANT,value=0)
spr=crop(np.dstack([im*al[...,None],al]));sw=crop(wt);sl=cv2.copyMakeBorder(lab[Y0:Y1,X0:X1].astype(np.float32),PAD,PAD,PAD,PAD,cv2.BORDER_REPLICATE)
sw=cv2.copyMakeBorder(wt[Y0:Y1,X0:X1],PAD,PAD,PAD,PAD,cv2.BORDER_REPLICATE);h,w_=sw.shape;sy,sx=np.mgrid[0:h,0:w_].astype(np.float32);px=sx-PAD+X0
FX,FY=B0[0]-X0+PAD,B0[1]-Y0+PAD
ez=lambda x:(lambda x:x*x*(3-2*x))(min(max(x,0),1))
CUTIN,LOAD,J=3.90,4.75,5.36                                       # slide seconds: the cut, he starts to sink, "jumped"
V0,G,VX=500.,980.,335.
def bend(x,t):                                                    # the branch gives under him, then whips back
    if t<J: b=16*ez((t-LOAD)/(J-LOAD))
    else: u=t-J;b=16*np.exp(-4.2*u)*np.cos(15*u)-10*np.exp(-5*u)*np.sin(15*u)
    return b*np.clip(x/840,0,1.05)**2
bm=cv2.GaussianBlur(((yy>860)&(yy<1330)).astype(np.float32),(0,0),25)
rng=np.random.default_rng(5);mot=np.c_[rng.uniform(0,1080,46),rng.uniform(0,1920,46),rng.uniform(1.0,2.4,46),rng.uniform(-14,14,46),rng.uniform(-30,-8,46)]
def cam(t):
    a=ez((t-CUTIN)/(J-CUTIN));u=max(t-J,0);f=ez(u/1.5)
    z=1.42+.16*a-.26*f;return 470+30*a+400*f,905-10*a+520*f*f,z
def frame(t,cl=True):
    cx,cy,z=cam(t);hw,hh=540/z,960/z;cx=min(max(cx,hw),W-hw);cy=min(max(cy,hh),H-hh)
    U,V=np.meshgrid(np.arange(1080,dtype=np.float32),np.arange(1920,dtype=np.float32));mx=(U-540)/z+cx;my=(V-960)/z+cy
    sea=np.clip((my-1328)/50,0,1);ox=(np.sin(my/7+t*2.4)*3+np.sin(my/19-t*1.4+mx/120)*2.2)*sea
    dy=bend(mx,t)*cv2.remap(bm,mx,my,cv2.INTER_LINEAR)
    f=cv2.remap(clean,(mx+ox).astype(np.float32),(my-dy).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    acc=0;N=1 if t<J else 11
    for k in range(N):
        tt=t+(k-(N-1)/2)*.0022 if N>1 else t;tt=max(tt,J) if t>=J else tt
        if tt<J:
            e=ez((tt-LOAD)/(J-LOAD));br=3*np.sin(tt*3.1);p=B0+[-14*e,0]
            ddx=14*e*sw*1.0;ddy=(46*e+br)*(1-sw)+bend(px,tt)*sw;ang=-5*e;sc=1.
        else:
            u=tt-J;vy=-V0+G*u;p=B0+[-14+VX*u,46*np.exp(-u*9)-V0*u+.5*G*u*u];sp=ez(u/.12);sett=ez((u-.35)/.5)
            lagx,lagy=-VX*.17*sp,-max(min(vy,560),-560)*.105*sp                       # the feet trail behind the body
            kick=16*ez((u-.25)/.3);ddx=(lagx+kick*np.sin(u*17+sl*1.9))*sw;ddy=(lagy+kick*.8*np.cos(u*17+sl*1.9)-30*sett)*sw
            ang=-5-17*ez(u/.25)+52*ez((u-.25)/1.3);sc=1-.20*ez((u-.4)/1.3)
        s=cv2.remap(spr,(sx-ddx).astype(np.float32),(sy-ddy).astype(np.float32),cv2.INTER_CUBIC,borderValue=0)
        r=np.radians(ang);K=sc*z;A=K*np.array([[np.cos(r),-np.sin(r)],[np.sin(r),np.cos(r)]]);o=np.array([(p[0]-cx)*z+540,(p[1]-cy)*z+960])
        acc=acc+cv2.warpAffine(s,np.float32(np.c_[A,o-A@np.array([FX,FY])]),(1080,1920),flags=cv2.INTER_CUBIC,borderValue=0)
    s=np.clip(acc/N,0,255);a_=np.clip(s[...,3:],0,1);f=f*(1-a_)+s[...,:3]
    for a,b,r,vx,vy in mot: cv2.circle(f,(int((a+vx*t)%1080*8),int((b+vy*t)%1920*8)),int(r*8),(190,205,215),-1,cv2.LINE_AA,3)
    return np.clip(f,0,255).astype(np.uint8)
if __name__=='__main__':
    if not os.path.exists(R+'old/t04_v12.mp4'): shutil.copy(R+'shots/t04.mp4',R+'old/t04_v12.mp4')
    old=cv2.VideoCapture(R+'old/t04_v12.mp4');N=int(old.get(7))
    q=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p',R+'shots/t04.mp4'],stdin=subprocess.PIPE)
    for n in range(N):
        t=n/30-.5;ok,o=old.read();q.stdin.write((o if t<CUTIN-1e-3 else frame(t)).tobytes())
    q.stdin.close();q.wait();print('ok',N)
