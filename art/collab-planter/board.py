import cv2,numpy as np,glob,sys
import post0 as P,shots as S
O="h1 h2 coins tray shadow whistle hat wharf hat peg wharf2 below bow fort gun low whistle hold dawn wide house house2 gold free".split(); L="1a 1b 2 3 4a 4c 4d 5a 5c 5d 6a 6b 6c 7a 7b 8a 8c 9 10a 10b 11a 11b 12a 12b-13".split(); I=[]
for n,l in zip(O,L):
    x,z=P.exr(glob.glob(f'st/{n}_*.exr')[0]); o=(P.grade(x,z,S.R[n].ex,S.R[n].fog)*255).astype(np.uint8)[...,::-1].copy(); o=cv2.resize(o,(270,480),interpolation=cv2.INTER_AREA); cv2.putText(o,l,(8,28),0,.8,(0,255,255),2); I.append(o)
cv2.imwrite('board.jpg',np.vstack([np.hstack(I[i:i+8]) for i in(0,8,16)]),[1,90])
