import cv2,numpy as np
c=cv2.VideoCapture('src/NDCH_029_AXIOM_stem_clip01.mp4');F=[]
while 1:
    ok,f=c.read()
    if not ok:break
    F.append(f)
F=np.stack(F);print(F.shape, [float(np.abs(F[i].astype(int)-F[0]).mean()) for i in (24,72,120,200,239)])
m=np.median(F[:12],axis=0).astype(np.uint8)
cv2.imwrite('plate0.png',m);cv2.imwrite('plate239.png',F[239])
