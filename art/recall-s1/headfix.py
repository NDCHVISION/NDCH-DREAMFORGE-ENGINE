import cv2,numpy as np
SL={'06_the_plumb':(1,450,300),'07_the_storm':(.98,448,296),'08_the_web':(.66,480,342),'09_the_dawn':(.54,489,345),'10_the_turn':(.9,458,408)}
def fix(im8,slide,crop=(0,0),k=1.0,gain=True):
  s,ox,oy=SL[slide]
  P=lambda x,y:(int(round((ox+(x-450)*s-crop[0])*k)),int(round((oy+(y-300)*s-crop[1])*k)))
  L=lambda v:max(1,int(round(v*s*k)))
  im=im8.astype(np.float32);H,W=im.shape[:2];d=L(150)
  sh=np.roll(im,d,axis=0)
  if gain:
    cx=P(540,0)[0];cols=np.r_[max(0,cx-L(110)):cx-L(88),cx+L(88):min(W,cx+L(110))]
    g=cv2.GaussianBlur(im,(0,0),3)
    sh=sh*((g[:,cols].mean(1)+1)/(np.roll(g,d,axis=0)[:,cols].mean(1)+1))[:,None,:]
  m=np.zeros((H,W),np.float32)
  cv2.circle(m,P(540,399),L(63),1,-1); m[max(0,P(0,474)[1]):]=0
  cv2.circle(m,P(540,338),L(12),1,-1)
  kk=np.zeros_like(m);cv2.ellipse(kk,P(541,435),(L(35),L(35)),0,0,360,1,-1)
  m=cv2.GaussianBlur(m*(1-kk),(0,0),max(1,1.8*s*k))
  res=sh*m[...,None]+im*(1-m[...,None])
  rim=np.zeros_like(m);cv2.ellipse(rim,P(541,435),(L(35),L(35)),0,180,360,1,L(6))
  res=res*(1-0.55*cv2.GaussianBlur(rim,(0,0),max(1,2*s*k))[...,None])
  return np.clip(res,0,255).astype(np.uint8)
