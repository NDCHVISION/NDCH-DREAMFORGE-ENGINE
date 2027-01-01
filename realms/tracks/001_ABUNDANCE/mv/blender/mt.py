import comp2 as C,json,cv2,numpy as np,sys
I=[]
for q in sys.argv[2:]:
    b,k=q.split(':'); x,z=C.exr(f'st/{sys.argv[1]}/{b}/{int(k):04d}.exr'); I.append(C.finish(x,z,json.load(open(f'st/{sys.argv[1]}/{b}/{int(k):04d}.json')),1080,1920)[:, :])
cv2.imwrite('out/mt.jpg',np.hstack(I))
