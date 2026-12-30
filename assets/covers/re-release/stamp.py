import cv2,numpy as np,sys
R=cv2.imread(''+__file__.rsplit('/',1)[0]+'/velvet_R.png',-1).astype(np.float32)
def stamp(src,dst,cx,cy,h,q=95):
    f=cv2.imread(src).astype(np.float32);k=h/R.shape[0];r=cv2.resize(R,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);hh,w=r.shape[:2];r[...,:3]=np.clip(r[...,:3]*(1.38 if h<200 else 1.),0,255);x,y=int(cx-w/2),int(cy-hh/2)
    A=np.zeros(f.shape[:2],np.float32);C=np.zeros_like(f);A[y:y+hh,x:x+w]=r[...,3]/255;C[y:y+hh,x:x+w]=r[...,:3]
    # it sits on the cover: a tight contact shadow and a soft one falling down and right
    for dx,dy,s,o in((h*.02,h*.03,h*.02,.75),(h*.05,h*.08,h*.08,.65)):
        S=cv2.GaussianBlur(cv2.warpAffine(A,np.float32([[1,0,dx],[0,1,dy]]),A.shape[::-1]),(0,0),s);f*=(1-o*S)[...,None]
    o=f*(1-A[...,None])+C*A[...,None];cv2.imwrite(dst,np.clip(o,0,255).astype(np.uint8),[1,q] if dst.endswith("jpg") else [])
