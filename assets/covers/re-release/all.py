import os;os.chdir(os.path.dirname(os.path.abspath(__file__)));os.makedirs('out',exist_ok=True)
from stamp import stamp
import cv2,numpy as np
P='../'
J=[('032_FREE_FALL_vertical.png',882,396,212),('033_HEARTWOOD_vertical.png',882,396,212),('023_AXIOM_SECOND_VERSION_vertical.png',882,396,212),('031_SAME_IRON_vertical.png',930,396,212),('031_SAME_IRON_tiktok.png',882,396,212),
('ASCENT_MOTION_cover_vertical.jpg',1000,292,124),('REALMS_002_II_SOVEREIGN_lamp_vertical.jpg',938,374,148),('REALMS_002_II_SOVEREIGN_lamp_horizontal.jpg',None,None,None),('REALMS_001_ABUNDANCE_photoreal_vertical.jpg',925,396,212),('REALMS_001_ABUNDANCE_photoreal_horizontal.jpg',None,None,None),('FREQ_001_I_LOVE_MYSELF_vertical.jpg',935,425,196),('FREQ_001_I_LOVE_MYSELF_horizontal.jpg',None,None,None),('FREQ_001_I_LOVE_MYSELF_instagram.png',None,None,None)]
V=[];HH=[]
for f,x,y,h in J:
    i=cv2.imread(P+f);print(f,i.shape)
    if x is None:
        H,W=i.shape[:2];x,y,h=int(W*.925),int(H*.17),int(H*.22)
    if 'instagram' in f:H,W=i.shape[:2];x,y,h=int(W*.875),int(H*.165),int(H*.115)
    n=f.rsplit('.',1);d=f'out/{n[0]}_R.{n[1]}'
    if i.shape[0]>i.shape[1] and i.shape[1]!=1080 and 'instagram' not in f:s=i.shape[1]/1080;x,y,h=x*s,y*s,h*s
    stamp(P+f,d,x,y,h);o=cv2.imread(d);(V if o.shape[0]>1.6*o.shape[1] else HH).append(o)
V=[V[k] for k in(0,1,2,4,5,6,8,9)]
s=np.hstack([cv2.resize(v,(405,720),interpolation=3) for v in V]);cv2.imwrite('v.jpg',s)
cv2.imwrite('h.jpg',np.hstack([cv2.resize(v,(int(v.shape[1]*400/v.shape[0]),400),interpolation=3) for v in HH]))
