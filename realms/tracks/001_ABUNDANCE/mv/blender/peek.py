open('/proc/self/oom_score_adj','w').write('1000')      # if memory runs out, this dies, never the render
import comp2 as C,json,cv2,numpy as np,sys
I=[]
for k in [int(q) for q in sys.argv[1].split(',')]:
    x,z=C.exr(f'st/final/{k:04d}.exr'); m=json.load(open(f'st/final/{k:04d}.json')); x=cv2.resize(x,(720,1280),interpolation=cv2.INTER_AREA); z=cv2.resize(z,(720,1280),interpolation=cv2.INTER_NEAREST); I.append(C.finish(x,z,m,720,1280,grain=0).copy())
cv2.imwrite('out/peek.jpg',np.hstack(I),[1,91])
