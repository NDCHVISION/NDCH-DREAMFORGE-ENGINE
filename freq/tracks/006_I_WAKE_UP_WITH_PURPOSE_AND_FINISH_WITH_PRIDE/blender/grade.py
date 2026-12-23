import cv2,sys,numpy as np
def grade(a,mode='day'):
    x=a.astype(np.float32)/255; h,w=x.shape[:2]; s=cv2.resize(x,(w//4,h//4),interpolation=cv2.INTER_AREA)
    k=np.clip((s.max(2,keepdims=True)-(.80 if mode=='day' else .62))*4,0,1)*s; m=min(h,w)/1080
    g=cv2.GaussianBlur(k,(0,0),6*m)*.35+cv2.GaussianBlur(k,(0,0),30*m)*.40; g=cv2.resize(g,(w,h)); g*=np.array([.72,.92,1.10],np.float32)
    x=1-(1-x)*(1-np.clip(g*(.55 if mode=='day' else .8),0,1))
    x=np.clip(x,0,1); c=x*x*(3-2*x); x=x*.35+c*.65; x=x**(1.12 if mode=='day' else 1.0)
    l=x@np.array([.114,.587,.299],np.float32); l=l[...,None]; x=l+(x-l)*1.28
    x+= (1-l)**3*np.array([.030,.008,-.012],np.float32)
    Y,X=np.mgrid[-1:1:h*1j,-1:1:w*1j].astype(np.float32); x*=(1-.30*np.clip((X*X+Y*Y)/2,0,1)**1.3)[...,None]
    x+=np.random.default_rng(1).normal(0,.008,(h,w,1)).astype(np.float32)
    return (np.clip(x,0,1)*255).astype(np.uint8)
if __name__=='__main__': cv2.imwrite(sys.argv[2],grade(cv2.imread(sys.argv[1]),sys.argv[3] if len(sys.argv)>3 else 'day'))
