# S7 slide IX pickup. Run in one folder, in order: s7_09_cut.py, s7_09_cut2.py (alpha.png, clean.png), s7_09_leap.py (writes shots/t09.mp4). Paths point at the season work folder.
import cv2,numpy as np,json,subprocess,shutil,os
R='/home/claude/work/recall7/'
exec(open('s7_09_cut.py').read().split("pr=np.zeros")[0].split("im=cv2")[0]); src=open('s7_09_cut.py').read(); exec(src[src.index('legs='):src.index('pr=np.zeros')])
im=cv2.imread(R+'plates/plate09.png').astype(np.float32);clean=cv2.imread('clean.png').astype(np.float32);al=cv2.imread('alpha.png',0).astype(np.float32)/255
H,W=al.shape;yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
X0,X1,Y0,Y1=190,750,580,910                       # sprite box
best=np.full((H,W),1e9,np.float32);lab=np.zeros((H,W),np.int32)
for i,l in enumerate(legs):
    m=np.full((H,W),255,np.uint8);cv2.polylines(m,[np.array(l)],False,0,1);d=cv2.distanceTransform(m,cv2.DIST_L2,5);t=d<best;best[t]=d[t];lab[t]=i
wt=np.clip((np.hypot(xx-475,(yy-700)*1.1)-95)/170,0,1)
spr=np.dstack([im*al[...,None],al])[Y0:Y1,X0:X1];sl,sw=lab[Y0:Y1,X0:X1],wt[Y0:Y1,X0:X1];sx,sy=xx[Y0:Y1,X0:X1]-X0,yy[Y0:Y1,X0:X1]-Y0
FX,FY=475-X0,850-Y0                               # anchor: middle of the feet
def ez(x): x=min(max(x,0),1);return x*x*(3-2*x)
C=3.50; CR=.16; AIR=.62; RUN=.95; CUT=C+CR+AIR+RUN+.05   # crouch, leap, run, then the empty back
L0=np.array([475.,850.]);L1=np.array([905.,574.])
def pose(u):
    """u = seconds after the cut -> anchor, scale, squash, leg swing amplitude, phase, tuck, angle"""
    if u<CR: e=ez(u/CR);return L0+[0,10*e],1.0,1-.10*e,0,0,0,0
    u-=CR
    if u<AIR:
        s=u/AIR;p=L0*(1-s)+L1*s;p=p+[0,-150*4*s*(1-s)];return p,1+(.40-1)*s,1+.06*np.sin(np.pi*s),0,0,np.sin(np.pi*s),-16*np.cos(np.pi*s)
    u-=AIR
    v=u/RUN;return L1+[560*v**1.15,-4*abs(np.sin(u*26))],.40-.02*v,1-.12*np.exp(-u*14),30,u*30,0,0
def draw(bg,u,cam):
    p,sc,sq,amp,ph,tuck,ang=pose(u)
    dx=amp*np.sin(ph+sl*2.4)*sw;dy=(-np.maximum(0,amp*.5*np.cos(ph+sl*2.4))-46*tuck)*sw
    s=cv2.remap(spr,sx-dx.astype(np.float32),sy-dy.astype(np.float32),cv2.INTER_LINEAR,borderValue=0)
    cx,cy,z=cam;k=sc*z;c_,s_=np.cos(np.radians(ang)),np.sin(np.radians(ang))
    A=np.array([[k*c_,-k*sq*s_],[k*s_,k*sq*c_]]);o=np.array([(p[0]-cx)*z+540,(p[1]-cy)*z+960])
    M=np.float32(np.c_[A,o-A@np.array([FX,FY])])
    w=cv2.warpAffine(spr if False else s,M,(1080,1920),flags=cv2.INTER_AREA if k<1 else cv2.INTER_LINEAR,borderValue=0)
    return w
rng=np.random.default_rng(3);mot=np.c_[rng.uniform(0,1080,60),rng.uniform(0,1920,60),rng.uniform(1.1,2.6,60),rng.uniform(-14,14,60),rng.uniform(-30,-8,60)]
old=cv2.VideoCapture(R+'old/t09_v9.mp4') if os.path.exists(R+'old/t09_v9.mp4') else None
if old is None: shutil.copy(R+'shots/t09.mp4',R+'old/t09_v9.mp4');old=cv2.VideoCapture(R+'old/t09_v9.mp4')
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p',R+'shots/t09.mp4'],stdin=subprocess.PIPE)
wm=np.clip((yy-960)/60,0,1)+.45*np.clip((yy-590)/30,0,1)*np.clip((775-yy)/20,0,1)
for n in range(262):
    t=n/30-.5
    if t<C-1e-6:
        ok,f=old.read();last=f if ok else last
        if t<2.6-1e-6:                                               # the ride, close: from the sharp plate, not the soft clip
            v=(t+.5)/3.1;z=1.72-.14*v;bob=9*np.sin(t*2.1);roll=1.1*np.sin(t*2.1+.9)
            U,V=np.meshgrid(np.arange(1080,dtype=np.float32),np.arange(1920,dtype=np.float32))
            cx,cy=470+70*v,775+5*v;mx=(U-540)/z+cx;my=(V-960)/z+cy
            w=cv2.remap(wm,mx,my,cv2.INTER_LINEAR)*1.6
            ox=(np.sin(my/9+t*2.6)*2.4+np.sin(my/23-t*1.5+mx/140)*1.8)*w;oy=np.sin(mx/37+t*2)*1.5*w
            land=1-np.clip((my-600)/60,0,1);dy=-bob*(1-land)                     # the crocodile and rider rise and fall together, the bank stays
            f=cv2.remap(clean,(mx+ox).astype(np.float32),(my+oy+dy).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
            am=5.0;ph=t*3.2;ddx=am*np.sin(ph+sl*2.4)*sw*np.clip((FY-sy)/160,0,1);ddy=-am*.8*np.cos(ph+sl*2.4)*sw*np.clip((FY-sy)/160,0,1)
            s=cv2.remap(spr,sx-ddx.astype(np.float32),sy-ddy.astype(np.float32),cv2.INTER_CUBIC,borderValue=0)
            r=np.radians(roll);A=z*np.array([[np.cos(r),-np.sin(r)],[np.sin(r),np.cos(r)]]);o=np.array([(475-cx)*z+540,(850+bob-cy)*z+960])
            s=np.clip(cv2.warpAffine(s,np.float32(np.c_[A,o-A@np.array([FX,FY])]),(1080,1920),flags=cv2.INTER_CUBIC,borderValue=0),0,255)
            a_=np.clip(s[...,3:],0,1);f=f*(1-a_)+s[...,:3]
            for a,b,r_,vx,vy in mot: cv2.circle(f,(int((a+vx*t)%1080*8),int((b+vy*t)%1920*8)),int(r_*8),(190,205,215),-1,cv2.LINE_AA,3)
            p.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes());continue
        p.stdin.write(last.tobytes());continue
    u=t-C
    if t<CUT:
        e=ez((u-.05)/1.1);cam=(560+180*e,820-90*e,1.0+.10*e)      # follow him to the bank
    else:
        v=(t-CUT)/2.6;cam=(840+130*v,955-55*v,1.42+.75*v)               # the crocodile's eye, left behind
    hw,hh=540/cam[2],960/cam[2];cam=(min(max(cam[0],hw),W-hw),min(max(cam[1],hh),H-hh),cam[2])
    U,V=np.meshgrid(np.arange(1080,dtype=np.float32),np.arange(1920,dtype=np.float32));mx=(U-540)/cam[2]+cam[0];my=(V-960)/cam[2]+cam[1]
    w=cv2.remap(wm,mx,my,cv2.INTER_LINEAR)*(1.0 if t<CUT else 1.7);ox=(np.sin(my/9+t*2.6)*2.4+np.sin(my/23-t*1.5+mx/140)*1.8)*w;oy=np.sin(mx/37+t*2)*1.5*w
    f=cv2.remap(clean,mx+ox,my+oy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if t<CUT:
        q=[draw(f,max(0,u+d),cam) for d in ((-.011,0,.011) if u>CR else (0,))];s=sum(q)/len(q);f=f*(1-s[...,3:])+s[...,:3]
    for a,b,r,vx,vy in mot: cv2.circle(f,(int((a+vx*t)%1080*8),int((b+vy*t)%1920*8)),int(r*8),(190,205,215),-1,cv2.LINE_AA,3)
    p.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes())
p.stdin.close();p.wait();print('ok',CUT)
