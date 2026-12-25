"""EXR scan maps -> 8-bit, skies -> 8-bit upper hemisphere"""
import glob,os,cv2,numpy as np,OpenEXR
for p in glob.glob('a/m/*/textures/*.exr'):
    q=p[:-4]+'.png' if '_nor_' in p else p[:-4]+'.jpg'
    if os.path.exists(q): continue
    c=OpenEXR.File(p).channels(); 
    a=c['RGB'].pixels if 'RGB' in c else (c['RGBA'].pixels[...,:3] if 'RGBA' in c else np.repeat(list(c.values())[0].pixels[...,None],3,2) if len(c)<3 else np.stack([c[k].pixels for k in 'RGB'],-1))
    a=np.asarray(a,np.float32); a=(np.clip(a,0,1)*255+.5).astype(np.uint8); cv2.imwrite(q,a[...,::-1] if '_nor_' in p else a[...,0])
for n in('calm','clear','squall'):
    i=cv2.imread(f'sky/{n}.hdr',-1).astype(np.float32); h=i.shape[0]//2; u=i[:h]; hor=u[-3:].mean((0,1)); print(n,u.max(),np.percentile(u,99.9),hor)
    u=np.clip(u/1.0,0,1); s=np.where(u<=.0031308,12.92*u,1.055*u**(1/2.4)-.055); s=s*255+np.random.default_rng(1).uniform(-.5,.5,s.shape); cv2.imwrite(f'sky/{n}.png',np.clip(s+.5,0,255).astype(np.uint8))
    e=cv2.resize(i,(1024,512),interpolation=cv2.INTER_AREA); cv2.imwrite(f'sky/{n}_s.hdr',e)
