import glob,re,cv2,numpy as np,collections,json
R=json.load(open('cut.json'))['R']; D=collections.defaultdict(dict); Z={}
for p in sorted(glob.glob('parts/part_*.mp4')):
    n,a=re.match(r'.*part_([a-z0-9]+)_(-?\d+)\.mp4',p).groups(); c=cv2.VideoCapture(p); i=int(a)
    while 1:
        o,f=c.read()
        if not o: break
        Z[n]=f.shape; D[n][i]=cv2.resize(f,(300,533),interpolation=cv2.INTER_AREA); i+=1
T=[]
for n in R:
    if n not in D: print('none',n); continue
    F=D[n]; k=sorted(F); a,b=R[n]; miss=[i for i in range(a,b) if i not in F]; d=[np.abs(F[x].astype(int)-F[y]).mean() for x,y in zip(k,k[1:]) if y==x+1]
    print(n,R[n],k[0],k[-1],Z[n],'missing',len(miss),miss[:3],'step med %.2f max %.2f@%d'%(np.median(d),max(d),int(np.argmax(d))))
    T.append(np.hstack([cv2.putText(F[k[int(q*(len(k)-1))]].copy(),f'{n} {k[int(q*(len(k)-1))]}',(6,20),0,.55,(90,255,90),1) for q in(.02,.5,.98)]))
for j in range(0,len(T),4): cv2.imwrite(f't/all{j//4}.jpg',np.vstack([np.hstack((T[j:j+4]+[T[0]*0]*3)[i:i+2]) for i in(0,2)]))
