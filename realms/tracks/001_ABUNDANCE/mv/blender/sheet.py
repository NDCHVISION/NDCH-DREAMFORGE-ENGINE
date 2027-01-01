"""sheet.py dir W out.jpg frames cols : finish frames and lay them out"""
import sys,json,cv2,numpy as np,comp2 as C
d,W,out,fr,cols=sys.argv[1],int(sys.argv[2]),sys.argv[3],[int(q) for q in sys.argv[4].split(',')],int(sys.argv[5]); I=[]
for k in fr:
    x,z=C.exr(f'{d}/{k:04d}.exr'); m=json.load(open(f'{d}/{k:04d}.json')); o=C.finish(x,z,m,W,W*16//9,grain=0 if W<700 else 1).copy(); cv2.putText(o,f'{k} {k/24:.2f}s',(8,24),0,.6,(255,255,255),2); I.append(o)
while len(I)%cols: I.append(np.zeros_like(I[0]))
cv2.imwrite(out,np.vstack([np.hstack(I[i:i+cols]) for i in range(0,len(I),cols)]),[1,92])
