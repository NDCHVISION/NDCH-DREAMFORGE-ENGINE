import cv2,numpy as np,OpenEXR,glob
def rd(n):
    c=OpenEXR.File(f'a/h/{n}.exr').channels(); k=list(c)[0]; 
    if 'RGB' in c: return c['RGB'].pixels.astype(np.float32)
    if 'RGBA' in c: return c['RGBA'].pixels[...,:3].astype(np.float32)
    return np.stack([c[q].pixels for q in 'RGB'],-1).astype(np.float32)
Lm=lambda i:i@np.array([.2126,.7152,.0722],np.float32)
def save(i,n):
    h=i.shape[0]; i[h//2+3:]=i[h//2-6:h//2].mean((0,1))*.35; cv2.imwrite(f'sky/{n}.hdr',i[...,::-1].astype(np.float32)); j=cv2.resize(i,(900,450),interpolation=cv2.INTER_AREA); cv2.imwrite(f'out/sky_{n}.jpg',np.clip(1-np.exp(-j*1.5/np.median(Lm(j)[:200]+1e-6)*.5),0,1)[...,::-1]**(1/2.2)*255)
def info(i,n):
    l=cv2.GaussianBlur(Lm(i),(0,0),5); y,x=np.unravel_index(l.argmax(),l.shape); H,W=l.shape; print(n,'peak az(blender deg)',round(180-(x+.5)/W*360,1),'el',round(90-(y+.5)/H*180,1),'max',round(float(l.max()),1),'med',round(float(np.median(l[:H//2])),3))
for src,out in(('qwantani_dawn_puresky','dawn'),('qwantani_sunrise_puresky','sunrise'),('qwantani_mid_morning_puresky','morning'),('qwantani_late_afternoon_puresky','late'),('qwantani_night_puresky','night'),('qwantani_dusk_2_puresky','dusk')):
    i=rd(src); info(i,out); m=np.median(Lm(i)[:i.shape[0]//2]); i=np.minimum(i,m*400); save(i/m*(.25 if out!='night' else .02),out)
i=rd('overcast_soil_puresky'); l=Lm(i); l=l/np.median(l[:l.shape[0]//2]); o=(l**1.9)[...,None]*np.array([.42,.56,.80],np.float32)*.02; H,W=o.shape[:2]; az=((180-(np.arange(W)+.5)/W*360+180)%360)-180; el=90-(np.arange(H)+.5)/H*180; g=(np.exp(-(az[None]/34)**2)*np.exp(-((el[:,None]-5)/11)**2))[...,None]; o=o*(1+1.6*g)+g*np.array([.62,.72,.84],np.float32)*.032
save(o.astype(np.float32),'rain')
