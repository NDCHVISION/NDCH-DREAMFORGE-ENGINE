import cv2,numpy as np
p=cv2.imread('plate0.png'); H,W=p.shape[:2]
bg=p.astype(np.float32).copy()
def fill(y0,y1,x0,x1,m=6):
    for y in range(y0,y1):
        a=bg[y,x0-m:x0].mean(0); b=bg[y,x1:x1+m].mean(0)
        t=np.linspace(0,1,x1-x0)[:,None]; bg[y,x0:x1]=a*(1-t)+b*t
orig=bg.copy()
fill(0,322,513,527)
for y in range(118,290):
    for x in range(511,529):
        k=.68; ya=y+k*(x-509); yb=y-k*(530-x)
        A=cv2.remap(orig,np.float32([[509]]),np.float32([[ya]]),1)[0,0]; B=cv2.remap(orig,np.float32([[530]]),np.float32([[yb]]),1)[0,0]
        t=(x-509)/21; bg[y,x]=A*(1-t)+B*t
fill(316,752,484,560)
rng=np.random.default_rng(1)
n=rng.normal(0,1.6,(H,W,1)).astype(np.float32); m=np.zeros((H,W),np.float32); m[0:322,513:527]=1; m[316:752,484:560]=1
m=cv2.GaussianBlur(m,(0,0),2)[...,None]; sm=cv2.GaussianBlur(bg,(0,0),1.6); 
fillz=np.zeros((H,W),np.float32); fillz[0:752,484:560]=1
bg2=np.clip(bg+n*m,0,255); cv2.imwrite('bg.png',bg2.astype(np.uint8))
# bob silhouette traced off the plate
L=[(517,318),(514,322),(514,332),(509,338),(507,345),(508,372),(505,378),(505,386),(500,389),(489,402),(490,420),(495,520),(501,620),(511,690),(521,747)]
R=[(523,747),(531,690),(541,620),(548,520),(551,420),(551,402),(541,389),(537,386),(537,378),(533,372),(533,345),(531,338),(526,332),(526,322),(523,318)]
S=8; big=np.zeros((H*2,W*2),np.uint8)
cv2.fillPoly(big,[np.array([(int(x*2),int(y*2)) for x,y in L+R],np.int32)],255,cv2.LINE_AA)
a=cv2.resize(cv2.GaussianBlur(big,(0,0),1.2),(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
PAD=700
rgba=np.zeros((H+PAD,W,4),np.float32); rgba[PAD:,:,:3]=p; rgba[PAD:,:,3]=a*255
col=np.median(p[0:315,517:522].astype(np.float32),axis=0); print(col, p[100,512:528].mean(1), p[200,512:528].mean(1))
prof=np.array([.35,.95,1,.45],np.float32)
for y in range(0,PAD+322):
    src=p[max(0,y-PAD)] if y>=PAD else p[0]
    for i,x in enumerate(range(518,522)):
        rgba[y,x,:3]=np.maximum(p[max(0,y-PAD),x],[120,124,126]) if y>=PAD else [150,154,156]
        rgba[y,x,3]=prof[i]*255
np.save('bob.npy',rgba); cv2.imwrite('bobtest.png',rgba[PAD:].astype(np.uint8))
t=rgba[PAD:]; al=t[...,3:]/255; cv2.imwrite('chk.png',np.hstack([bg2,bg2*(1-al)+t[...,:3]*al]).astype(np.uint8)[:1000])
