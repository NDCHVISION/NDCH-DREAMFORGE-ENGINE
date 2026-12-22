# Living ending: dust, sky and a slow parallax push that all settle exactly on frame one at the last frame.
# Usage: python3 living_ending.py 6.21 living.mp4 (needs numpy, opencv, ffmpeg). Masks: rembg isnet-general-use. Drawn for 037 MAYBE's frame one.
import cv2,numpy as np,subprocess,sys
import os
D=os.path.dirname(os.path.abspath(__file__))+'/'; FPS=24
N=int(float(sys.argv[1])*FPS); OUT=sys.argv[2]
src=cv2.imread(D+'frame0.png'); H,W=src.shape[:2]
mall=cv2.imread(D+'m_all.png',0); mh=np.zeros((H,W),np.uint8); mh[700:1360,150:1010]=cv2.imread(D+'m_horse.png',0)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# farmer: left part of the full matte; the gate post and rails stay with the ground
farm=mall.copy(); farm[:, 260:]=0; farm[(xx>112)&(yy>700)&(yy<1180)]=0
farm=cv2.GaussianBlur(cv2.morphologyEx((farm>110).astype(np.uint8)*255,cv2.MORPH_CLOSE,np.ones((25,25))),(0,0),2)
# horse without the gate rail the matte also caught
rail=np.zeros((H,W),np.uint8); cv2.fillPoly(rail,[np.array([[150,700],[610,720],[600,790],[480,850],[330,900],[205,905],[195,1240],[150,1240]])],255)
horse=mh.copy(); horse[rail>0]=0
def lab(m,k): return cv2.GaussianBlur(cv2.dilate(m,np.ones((k,k))),(0,0),k/3).astype(np.float32)/255
still=np.clip(np.maximum(lab(farm,17),lab(horse,17)),0,1)
fence=cv2.imread(D+'m_all.png',0).copy(); fence[:, :940]=0; fence[1180:1400,560:]=mall[1180:1400,560:]
still=np.maximum(still,lab(fence,21)*0.95)
# where the dust lives: warm haze behind and under the horse
g=lambda cx,cy,sx,sy: np.exp(-(((xx-cx)/sx)**2+((yy-cy)/sy)**2))
dust=np.clip(g(330,1330,300,230)+0.8*g(520,1200,330,150)+0.5*g(260,1000,190,170),0,1)*(1-still)
sky=np.clip((300-yy)/120,0,1); dark=(cv2.cvtColor(src,cv2.COLOR_BGR2GRAY)<150).astype(np.float32)
trees=np.zeros((H,W),np.float32); trees[0:560,0:400]=1; trees=cv2.GaussianBlur(trees,(0,0),22); sky=sky*(1-trees)
q=lambda a: cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA)
rng=np.random.default_rng(37)
def noise(s): n=cv2.GaussianBlur(rng.standard_normal((H//4+200,W//4+500)).astype(np.float32),(0,0),s); return n/n.std()
n1,n2=noise(26),noise(11)
lab_far=lab(farm,9)
hs=lab(horse,5)
tail=hs*np.clip((455-xx)/240,0,1)*np.clip((1115-yy)/40,0,1)*np.clip((yy-895)/30,0,1)
mane=cv2.GaussianBlur(((xx>620)&(xx<860)&(yy>735)&(yy<892)).astype(np.float32),(0,0),14)*np.clip((875-yy+0.35*(860-xx)*0)/90,0,1)*np.clip((850-xx)/90,0,1)
horse_s=cv2.GaussianBlur((horse>120).astype(np.float32),(0,0),16)*np.clip((xx-300)/200,0,1)
ham=cv2.GaussianBlur(horse,(0,0),0.8).astype(np.float32)/255
rl=np.where((yy>1160)&(yy<1460)&(xx>540)&(xx<1000),mall,0).astype(np.uint8)
rl=cv2.morphologyEx((rl>70).astype(np.uint8)*255,cv2.MORPH_CLOSE,np.ones((9,9)))
cv2.fillPoly(rl,[np.int32(np.array([(436,1042),(446,968),(470,962),(520,948),(600,938),(700,916),(782,901),(782,950),(700,970),(600,992),(520,1012),(482,1026)])*4/3)],255)
ra=cv2.GaussianBlur(cv2.dilate(rl,np.ones((7,7))),(0,0),2.2).astype(np.float32)[...,None]/255
hole=np.maximum((cv2.dilate(horse,np.ones((9,9)))>40).astype(np.uint8)*255,cv2.dilate(rl,np.ones((27,27))))
sm=cv2.resize(src,(W//3,H//3),interpolation=cv2.INTER_AREA); hs3=cv2.resize(hole,(W//3,H//3),interpolation=cv2.INTER_NEAREST)
fill=cv2.resize(cv2.inpaint(sm,hs3,9,cv2.INPAINT_TELEA),(W,H),interpolation=cv2.INTER_CUBIC)
fill=np.clip(fill+cv2.resize(rng.normal(0,5,(H//2,W//2)).astype(np.float32),(W,H))[...,None],0,255).astype(np.uint8)
hw=cv2.GaussianBlur(hole,(0,0),2).astype(np.float32)[...,None]/255
base=np.clip(src*(1-hw)+fill*hw,0,255).astype(np.uint8)
wood=np.maximum(np.where(rail>0,mh,0),np.where((xx>940)|(farm>40),mall,0)).astype(np.uint8)
pin=cv2.GaussianBlur(cv2.dilate((wood>40).astype(np.uint8)*255,np.ones((41,41))),(0,0),12).astype(np.float32)/255
mov=np.clip(g(330,1330,300,230)+0.8*g(520,1200,330,150)+0.5*g(260,1000,190,170),0,1)*np.clip(1-1.15*pin,0,1)
mov=cv2.GaussianBlur((mov*np.clip((xx-200)/260,0,1)).astype(np.float32),(0,0),14); sky=sky.astype(np.float32)
dq,sq=q(dust.astype(np.float32)),q(still)
# particles: grit drifting through the light, moving with the horse
P=150; px=rng.uniform(-200,W,P); py=rng.uniform(900,1500,P); vx=rng.uniform(26,95,P); vy=rng.uniform(-26,-3,P); pr=rng.uniform(0.8,2.6,P); pa=rng.uniform(.25,.8,P); ph=rng.uniform(0,6.28,P)
enc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','13','-preset','veryfast','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
for i in range(N):
  t=i/FPS; T=(N-1)/FPS; r=T-t                       # r: seconds left; everything is a function of r, so r=0 is frame one
  e=min(1,r/0.7); e=e*e*(3-2*e)                     # overlays fade out as the frame lands
  k=r/(1+0.12*r)
  # layer 1: ground, sky and dust. Only haze and cloud move; wood, farmer and buildings are pinned
  dx=mov*(21*k)+sky*(9*k)+mov*3.0*min(1,r)*np.sin(yy/46+r*1.7)
  dy=mov*(8*k)+mov*3.0*min(1,r)*np.cos(xx/52+r*1.4)
  bg=cv2.remap(base,(xx+dx).astype(np.float32),(yy+dy).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
  bg=np.clip(bg*(1-ra)+src*ra,0,255).astype(np.uint8)
  # layer 2: the horse, rigid, gliding the last of its leap; only the tail and mane give
  s1=min(1,r/0.9); gx=5.2*k; gy=-1.1*k
  hx=xx+gx+s1*tail*3*np.sin(yy/120+t*2.6); hy=yy+gy+s1*(tail*8*np.sin((455-xx)/150-t*3.4)+mane*4*np.sin((860-xx)/120-t*4.0))
  hx=hx.astype(np.float32); hy=hy.astype(np.float32)
  hc=cv2.remap(src,hx,hy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).astype(np.float32); ha=cv2.remap(ham,hx,hy,cv2.INTER_LINEAR)[...,None]
  f=np.clip(bg*(1-ha)+hc*ha,0,255).astype(np.uint8)
  if r<0.35: f=cv2.addWeighted(f,r/0.35,src,1-r/0.35,0)
  # soft moving light in the dust
  ox=max(0,200-14*r); oy=60+4*r
  M=np.float32([[1,0,-ox],[0,1,-oy]]); a=cv2.warpAffine(n1,M,(W//4,H//4)); M2=np.float32([[1,0,-(300-30*r)],[0,1,-(40+9*r)]]); b=cv2.warpAffine(n2,M2,(W//4,H//4))
  haze=np.clip(0.55+0.5*a+0.28*b,0,2.2)*dq*(1-0.75*sq)*e
  haze=cv2.resize(haze.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)
  add=np.dstack([haze*13,haze*30,haze*46])
  f=cv2.add(f,np.clip(add,0,255).astype(np.uint8))
  pl=np.zeros((H,W),np.uint8)
  for j in range(P):
    x=(px[j]+vx[j]*t+200)%(W+240)-220; y=py[j]+vy[j]*t+6*np.sin(ph[j]+t*1.3)
    cv2.circle(pl,(int(x*16),int(y*16)),int(pr[j]*16),int(255*pa[j]*(0.6+0.4*np.sin(ph[j]+2*t))),-1,cv2.LINE_AA,4)
  pl=cv2.GaussianBlur(pl,(0,0),0.9); pw=pl.astype(np.float32)/255*e*(1-0.9*lab_far)
  f=np.clip(f+np.dstack([pw*70,pw*125,pw*165]),0,255).astype(np.uint8)
  # the push: eases out from 100% start of the plate? no: 108% -> 100%, so it lands on frame one
  z=1+0.085*(r/T)**1.0*(0.35+0.65*(r/T)) if T else 1
  cx,cy=W*0.10,H*0.45; A=np.float32([[z,0,cx-z*cx],[0,z,cy-z*cy]])
  f=cv2.warpAffine(f,A,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
  enc.stdin.write(f.tobytes())
enc.stdin.close(); enc.wait()
