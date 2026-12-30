import cv2,numpy as np,torch,time
from spandrel import ModelLoader
torch.set_num_threads(2);m=ModelLoader().load_from_file('x4v3.pth').eval();t=time.time()
for n in range(48,122):
    i=cv2.imread(f'e5/i{n:03d}.png');
    if i is None:continue
    x=torch.from_numpy(i[:,:,::-1].copy()).permute(2,0,1)[None].float()/255;out=[]
    with torch.no_grad():
        for y in range(0,1280,320):
            y0=max(0,y-12);y1=min(1280,y+332);o=m(x[:,:,y0:y1]);out.append(o[:,:,(y-y0)*4:(y-y0)*4+320*4])
    o=(torch.cat(out,2)[0].clamp(0,1).permute(1,2,0).numpy()[:,:,::-1]*255).astype(np.uint8);o=cv2.resize(o,(1440,2560),interpolation=3)
    cv2.imwrite(f'e5/o{n:03d}.jpg',cv2.addWeighted(o,.75,cv2.resize(i,(1440,2560),interpolation=2),.25,0),[1,96])
    if n%10==0:print(n,round(time.time()-t),flush=True)
print('done',flush=True)
