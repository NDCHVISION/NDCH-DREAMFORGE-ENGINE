import OpenEXR,cv2,numpy as np,glob,os
def rd(p):
    c=OpenEXR.File(p).channels(); k=list(c)
    if 'RGB' in c: return c['RGB'].pixels.astype(np.float32)
    if 'RGBA' in c: return c['RGBA'].pixels[...,:3].astype(np.float32)
    return np.stack([c[x].pixels for x in 'RGB'],-1).astype(np.float32)
if __name__=='__main__':
    R=[]
    for p in sorted(glob.glob('a/h/*.exr')):
        i=rd(p); print(p,i.shape,'max',i.max(),'mean',i.mean(),'peak uv',np.array(np.unravel_index(i.max(2).argmax(),i.shape[:2]))/i.shape[:2])
        j=cv2.resize(i[...,::-1],(1000,500),interpolation=cv2.INTER_AREA); j=j/(np.percentile(j,97)+1e-9); j=(np.clip(j,0,1)**(1/2.2)*255).astype(np.uint8); cv2.putText(j,os.path.basename(p),(10,480),0,.8,(0,255,255),2); R.append(j)
    if len(R)%2: R.append(np.zeros_like(R[0]))
    A=np.vstack([np.hstack(R[i:i+2]) for i in range(0,len(R),2)])
    C=[]
    for t in sorted(glob.glob('a/t/*')):
        d=cv2.resize(cv2.imread(glob.glob(t+'/diffuse*')[0]),(250,250)); cv2.putText(d,os.path.basename(t),(5,20),0,.45,(0,255,255),1); C.append(d)
    while len(C)%8: C.append(np.zeros_like(C[0]))
    B=np.vstack([np.hstack(C[i:i+8]) for i in range(0,len(C),8)])
    cv2.imwrite('out/hdri.jpg',np.vstack([A,B]))
