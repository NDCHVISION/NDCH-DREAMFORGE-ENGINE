import cv2,numpy as np
from hd import rd
L=lambda i:(i@np.array([.2126,.7152,.0722],np.float32))
def roll(i,px): return np.roll(i,px,1)
def stars(W,H):
    i=rd('a/h/kloppenheim_02_puresky_8k.exr'); l=L(i); b=cv2.GaussianBlur(l,(0,0),9)
    s=np.clip(l-b*1.25,0,None); s=np.clip(s-cv2.morphologyEx(s,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)),0,None); big=cv2.dilate((cv2.blur((s>np.percentile(s,99.9)).astype(np.float32),(9,9))>.22).astype(np.uint8),np.ones((13,13),np.uint8)); s[big>0]=0; s[H//2-60:]=0
    s=roll(s[...,None],W//2)[...,0]     # moon side of the photo goes behind us
    s=np.minimum(s,np.percentile(s[s>0],99.97)); return s/np.percentile(s[s>0],99.9)
def disc(W,H,u,el,rad):
    y,x=np.mgrid[0:H,0:W].astype(np.float32); az=(x+.5)/W*2*np.pi; e=np.pi/2-(y+.5)/H*np.pi
    a0=u*2*np.pi; e=e; ce=np.cos(e); d=np.stack([ce*np.cos(az),ce*np.sin(az),np.sin(e)],-1); m=np.array([np.cos(el)*np.cos(a0),np.cos(el)*np.sin(a0),np.sin(el)],np.float32)
    return np.degrees(np.arccos(np.clip(d@m,-1,1)))
def save(i,n):
    cv2.imwrite(f'sky/{n}.hdr',i[...,::-1].astype(np.float32)); j=cv2.resize(i,(1200,600),interpolation=cv2.INTER_AREA); j=1-np.exp(-j*6); cv2.imwrite(f'sky/{n}.jpg',(np.clip(j,0,1)**(1/2.2)*255)[...,::-1])
# calm: broken cloud under a low sun -> moon
i=rd('a/h/table_mountain_1_puresky_8k.exr'); H,W=i.shape[:2]; l=L(i)
pk=np.unravel_index(cv2.GaussianBlur(l,(0,0),8).argmax(),l.shape); el=np.pi/2-(pk[0]+.5)/H*np.pi; print('sun',pk[1]/W,np.degrees(el))
i=roll(i,W//2-pk[1]); l=L(i); print('pct',np.percentile(l[:H//2],[5,50,95,99.9]))
A=disc(W,H,.5,el,1)
sat=(i.max(2)-i.min(2))/(i.max(2)+1e-6); blue=np.clip((i[...,2]-i[...,0])/(i.max(2)+1e-6),0,1)
cloud=1-np.clip((blue-.18)/.42,0,1)                       # white cloud vs blue gaps
k=l/np.median(l[:H//2]); T_=3.2; k=np.where(k>T_,T_*(k/T_)**.30,k)
v=k**1.35
clear=np.clip(v*.35,0,1.2); lum=(clear*(1-cloud)+v*cloud)
cl=lum[...,None]*(np.array([.30,.45,.78],np.float32)*(1-cloud[...,None])+np.array([.62,.74,.95],np.float32)*cloud[...,None])*.010
halo=(np.exp(-A/2.2)*.55+np.exp(-A/9)*.05)[...,None]*np.array([.80,.90,1.],np.float32)
st=stars(W,H)[...,None]*np.array([.9,.95,1.],np.float32)*.55*(1-cloud[...,None])**2.0
hor=np.clip(1-np.abs(np.linspace(-90,90,H))/9,0,1)[:,None,None]
o=cl+st*np.clip((A[...,None]-8)/25,0,1)+halo*(.35+.65*(1-cloud[...,None]))*.35
o[A<.42]=np.array([14,14.6,15.2]); o[H//2+4:]=o[H//2-4:H//2+4].mean((0,1))*.6
save(o,'calm')
# clear: real stars, faint gradient
s=stars(W,H); e=np.linspace(90,-90,H)[:,None]
g=(.0035+.012*np.exp(-np.clip(e,0,90)/9))[...,None]*np.array([.42,.60,1.],np.float32)*np.ones((H,W,1),np.float32)
o=g+s[...,None]*np.array([.95,.97,1.])*.8*np.clip((e[...,None]-1)/8,0,1)+halo*.35; o[A<.42]=np.array([14,14.6,15.2]); o[H//2+4:]=.004
save(o,'clear')
i=rd('a/h/overcast_soil_puresky_4k.exr'); h,w=i.shape[:2]; l=L(i); l=l/np.median(l[:h//2]); o=(l**1.8)[...,None]*np.array([.40,.52,.72],np.float32)*.0075; o[h//2+2:]=.003; save(o,'squall')
print(np.degrees(el)); open('sky/el.txt','w').write(str(np.degrees(el)))
