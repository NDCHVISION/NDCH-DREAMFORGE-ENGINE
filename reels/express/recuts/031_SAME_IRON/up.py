import cv2,numpy as np,torch,sys
from spandrel import ModelLoader
m=ModelLoader().load_from_file('x4v3.pth').eval()
for a,b in [s.split('=') for s in sys.argv[1:]]:
    i=cv2.imread(a);x=torch.from_numpy(i[:,:,::-1].copy()).permute(2,0,1)[None].float()/255
    H=i.shape[0];out=[]
    with torch.no_grad():
        for y in range(0,H,256):
            y0=max(0,y-16);y1=min(H,y+272);o=m(x[:,:,y0:y1]);out.append(o[:,:,(y-y0)*4:(y-y0)*4+min(256,H-y)*4])
    o=(torch.cat(out,2)[0].clamp(0,1).permute(1,2,0).numpy()[:,:,::-1]*255).astype(np.uint8)
    o=cv2.resize(o,(2160,3840),interpolation=cv2.INTER_AREA);lan=cv2.resize(i,(2160,3840),interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(b,cv2.addWeighted(o,.7,lan,.3,0));print(b)
