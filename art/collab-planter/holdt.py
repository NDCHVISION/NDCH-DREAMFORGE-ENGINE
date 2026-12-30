import sys; sys.argv=['x']; import numpy as np,cv2,edit as D
c=lambda a,b:np.corrcoef(a,b)[0,1]
def th(f): return cv2.resize(D.frame(f)@np.array([.299,.587,.114]),(18,32),interpolation=cv2.INTER_AREA).ravel()
for a,b in((25.33,32.)):
    s=round(a*24); r=th(s); o=[]
    for f in range(s,round(b*24),4):
        t=th(f); k=c(r,t)
        if k<.5: print('new at %.2f (held %.2f) corr %.2f'%(f/24,(f-s)/24,k)); s=f; r=t
        o.append('%.2f'%k)
    print(' '.join(o))
