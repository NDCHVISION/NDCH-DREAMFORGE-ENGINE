import cv2,numpy as np,sys
def rd(p):
    c=cv2.VideoCapture(p);o=[]
    while 1:
        k,f=c.read()
        if not k:return o
        o.append(f)
for s,d in(('NDCH_041_BACKWASH_clip03_wan_take2.mp4','gold'),('NDCH_041_BACKWASH_clip03_collision_wan_take2.mp4','coll')):
    F=rd(s);print(len(F),F[0].shape)
    F=[cv2.bilateralFilter(f,7,16,5) for f in F]
    D=cv2.DISOpticalFlow_create(2);D.setVariationalRefinementIterations(5);h,w=F[0].shape[:2];gx,gy=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32));O=[]
    for a,b in zip(F,F[1:]):
        A,B=cv2.cvtColor(a,6),cv2.cvtColor(b,6);u=cv2.GaussianBlur(D.calc(A,B,None),(0,0),4);v=cv2.GaussianBlur(D.calc(B,A,None),(0,0),4)
        for k in range(4):
            t=k/4;p=cv2.remap(a,gx-t*u[...,0],gy-t*u[...,1],1,borderMode=1);q=cv2.remap(b,gx-(1-t)*v[...,0],gy-(1-t)*v[...,1],1,borderMode=1);O.append(cv2.addWeighted(p,1-t,q,t,0))
    np.save(d+'.npy',np.array(O));print(d,len(O))
