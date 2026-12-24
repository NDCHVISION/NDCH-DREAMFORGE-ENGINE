import sys,cv2,numpy as np
ad,src=sys.argv[1:3]; fr=[int(x) for x in sys.argv[3].split(',')]; out=sys.argv[4]
sys.argv=['c',ad,src,'x','y']; import comp2 as C; T=C.T; o=[]
for i in fr:
    im=cv2.imread(f'{src}/f{i:04d}.png')[...,::-1]; im=cv2.resize(im,(1080,1920),interpolation=cv2.INTER_LANCZOS4); y=C.grade(im,i)*(1-C.LOW); t=i/12
    if t>=T.CARDT+.1: y*=(1-.60*C.TOP); C.put(y,C.CARD)
    for s,e,B in C.caps:
        if s<=t<e: C.put(y,B)
    C.put(y,C.LAB); o.append(np.clip(y,0,255).astype(np.uint8)[...,::-1])
cv2.imwrite(out,cv2.resize(np.hstack(o),None,fx=.42,fy=.42,interpolation=cv2.INTER_AREA))
