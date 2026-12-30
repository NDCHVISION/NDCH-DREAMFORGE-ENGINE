import comp2 as C,json,cv2,numpy as np,sys,os
o,b=sys.argv[1:3]; ks=[int(q) for q in sys.argv[3].split(',')]; x0,y0,x1,y1=[int(q) for q in sys.argv[4].split(',')] if len(sys.argv)>4 else (0,0,1080,1920); I=[]
for k in ks: x,z=C.exr(f'{o}/{b}/{k:04d}.exr'); I.append(cv2.resize(C.finish(x,z,json.load(open(f'{o}/{b}/{k:04d}.json')),1080,1920)[y0:y1,x0:x1],None,fx=360/(x1-x0),fy=360/(x1-x0),interpolation=cv2.INTER_AREA))
n=(len(I)+1)//2; I+= [I[-1]*0]*(2*n-len(I)); cv2.imwrite('out/ms.jpg',np.vstack([np.hstack(I[:n]),np.hstack(I[n:])]))
