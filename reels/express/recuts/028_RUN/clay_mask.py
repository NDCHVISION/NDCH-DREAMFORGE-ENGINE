import cv2,numpy as np
G='/home/claude/work/re/gen/';CL=cv2.imread(G+'ndch_gen_run2.png');h,w=CL.shape[:2];yy,xx=np.mgrid[0:h,0:w]
g=cv2.GaussianBlur(CL,(0,0),1.6);b=np.uint8(g[...,2]<31)*255
b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(9,9)))
n,l,s,_=cv2.connectedComponentsWithStats(b)
for i in range(1,n):
    if s[i,4]<9000 :b[l==i]=0
th=np.radians(15.653280258178711);dx,dy=xx-466.43402099609375,yy-876.26123046875;E=((dx*np.cos(th)+dy*np.sin(th))/480.4044189453125)**2+((-dx*np.sin(th)+dy*np.cos(th))/531.236328125)**2
b[(E>1.0)&(yy<1095)]=255;b[yy>1095]=0
b=cv2.dilate(b,cv2.getStructuringElement(2,(5,5)))
b=cv2.threshold(cv2.GaussianBlur(b,(0,0),6),127,255,0)[1]
cv2.imwrite(G+'clay_mask.png',255-b)
