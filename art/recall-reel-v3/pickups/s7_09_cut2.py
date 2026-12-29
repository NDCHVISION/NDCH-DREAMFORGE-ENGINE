import cv2,numpy as np
exec(open('s7_09_cut.py').read().split("hsv=cv2")[0])
im=im.astype(np.float32);hsv=cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_BGR2HSV).astype(np.float32);Vv,Sv=hsv[...,2],hsv[...,1]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
wide=np.zeros((H,W),np.uint8);nar=wide.copy()
for l in legs: cv2.polylines(wide,[np.array(l)],False,255,34);cv2.polylines(nar,[np.array(l)],False,255,13)
wide=cv2.GaussianBlur(wide,(5,5),0)/255.;nar=cv2.GaussianBlur(nar,(5,5),0)/255.
low=np.clip((yy-762)/16,0,1)                       # below here the legs lie on the scales: stricter key, tighter path
a_hi=wide*np.clip((Vv-62)/45,0,1); a_lo=nar*np.clip((Vv-112)/45,0,1)*np.clip((Sv-90)/40,0,1)
a=a_hi*(1-low)+a_lo*low
def close(x): return cv2.morphologyEx(x.astype(np.float32),cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
a=close(a)
gm=(cv2.imread('mask.png',0)/255.).astype(np.float32); a=np.maximum(a,cv2.GaussianBlur(cv2.morphologyEx(gm,cv2.MORPH_CLOSE,np.ones((9,9))),(3,3),0))
k,lab,st,_=cv2.connectedComponentsWithStats((a>.35).astype(np.uint8))
keep=np.isin(lab,[i for i in range(1,k) if st[i,4]>120]).astype(np.uint8);a*=cv2.dilate(keep,np.ones((5,5),np.uint8))
hole=cv2.GaussianBlur(cv2.dilate(np.maximum(wide,(a>.05)).astype(np.float32),np.ones((15,15),np.uint8)),(11,11),0)
bodyb=np.zeros((H,W),np.uint8);cv2.ellipse(bodyb,(450,690),(125,105),30,0,360,255,-1);hole=np.maximum(hole,cv2.GaussianBlur(bodyb,(31,31),0)/255.)
sh=lambda d:np.roll(im,-d,axis=1)
water=sh(520)                                       # open water from the right of the same painting
hb=(hole>.3).astype(np.uint8); hbl=((cv2.GaussianBlur(cv2.dilate(nar.astype(np.float32),np.ones((13,13),np.uint8)),(9,9),0)))
scales=im.copy();done=(hbl<.1)
for d in (34,-34,44,-44,56,-56,70,-70,90,-90):
    src_ok=np.roll(hbl<.1,-d,axis=1);take=(~done)&src_ok;s=sh(d);scales[take]=s[take];done|=take
back=786-10*np.sin((xx-230)/480*np.pi)              # line of the crocodile's back
w=np.clip((back-yy)/10+.5,0,1)[...,None]
fillw=water; clean=im.copy()
hw=hole[...,None]*w; clean=clean*(1-hw)+fillw*hw
hs_=hbl[...,None]*(1-w); clean=clean*(1-hs_)+cv2.GaussianBlur(scales,(3,3),0)*hs_
cv2.imwrite('clean.png',np.clip(clean,0,255).astype(np.uint8));cv2.imwrite('alpha.png',(a*255).astype(np.uint8))
z=np.full_like(im,(120,0,120));A=a[...,None]
cv2.imwrite('/tmp/wt/cut.jpg',np.vstack([(im*A+z*(1-A))[560:960,150:950],clean[560:960,150:950]]))
