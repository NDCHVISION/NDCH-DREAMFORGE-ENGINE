"""EXR loading, plus a quick contact sheet: python3 prev.py ren sheet.jpg 640 6
"""
import OpenEXR,numpy as np,cv2,sys,glob
def load(p):
    img=d=None
    for q in OpenEXR.File(p).parts:
        c=next(iter(q.channels.values())).pixels
        if 'Combined' in q.name(): img=c[...,:3].astype('f4')
        if 'Depth' in q.name(): d=c.astype('f4')
    return img,d
def tm(x,e=1.): 
    x=np.maximum(x*e,0); x=x*(2.51*x+.03)/(x*(2.43*x+.59)+.14); return (np.clip(x,0,1)**(1/2.2)*255).astype('u1')
if __name__=='__main__':
    fs=sorted(glob.glob(sys.argv[1]+'/*.exr')); h=int(sys.argv[3]) if len(sys.argv)>3 else 960; ims=[]
    for f in fs:
        i,d=load(f); i=tm(i)[...,::-1]; ims.append(cv2.resize(i,(h*9//16,h),interpolation=cv2.INTER_AREA))
    n=int(sys.argv[4]) if len(sys.argv)>4 else 4
    while len(ims)%n: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(sys.argv[2],np.vstack([np.hstack(ims[k:k+n]) for k in range(0,len(ims),n)]))
