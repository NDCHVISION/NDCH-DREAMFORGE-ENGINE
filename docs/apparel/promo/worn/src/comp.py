import cv2,numpy as np
R='/home/claude/ndch-dreamforge-engine/docs/apparel/'
m=cv2.imread(R+'promo/source/leaving_flat.jpg');h,w=m.shape[:2];g=m.max(2)
# print extents vs shirt body in product photo
ys,xs=np.where(g[:, :]<90); print('photo',w,h,'dark bbox',xs.min(),xs.max(),ys.min(),ys.max())
yy=int(h*.62); r=np.where(g[yy]<90)[0]; print('body width at 62%',r.min(),r.max())
c=g.copy(); inner=np.zeros_like(g); inner[int(h*.18):int(h*.9),int(w*.3):int(w*.7)]=1
ys,xs=np.where((g>130)&(inner>0)); print('print bbox',xs.min(),xs.max(),ys.min(),ys.max())
P=cv2.imread(R+'print/floorplan_print.png',-1)[748:4200,568:3032]
P=cv2.resize(P,(1232,1726),interpolation=cv2.INTER_AREA); cv2.imwrite('print.png',P)
S={ # src, crop(x0,y0,w) in full px, print centre x, top y, width in out px (832x1440), tilt
 'party':('s2/party_take2.webp',54*1024/310,160*1792/543,218*1024/310,(418,190,300,0)),
 'door':('s2/door_take3.webp',70*1024/310,172*1792/543,211*1024/310,(395,190,300,-2)),
 'porch':('stills/porch_take3.webp',52*768/310,166*1344/543,214*768/310,(405,190,300,0))}
for n,(f,x0,y0,cw,(cx,ty,pw,tilt)) in S.items():
  i=cv2.imread(f);x0,y0,cw=int(x0),int(y0),int(cw);ch=int(cw*1440/832);ch=min(ch,i.shape[0]-y0);cw=int(ch*832/1440)
  o=cv2.resize(i[y0:y0+ch,x0:x0+cw],(832,1440),interpolation=cv2.INTER_LANCZOS4);cv2.imwrite(f'{n}_blank.png',o)
  ph=int(pw*1726/1232)
  src=np.float32([[0,0],[1232,0],[1232,1726],[0,1726]]);a=np.deg2rad(tilt);q=np.float32([[-pw/2,0],[pw/2,0],[pw/2,ph],[-pw/2,ph]])@np.float32([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])+[cx,ty]
  M=cv2.getPerspectiveTransform(src,q.astype(np.float32));pre=cv2.warpPerspective(P,M,(832,1440),flags=cv2.INTER_AREA)
  L=cv2.GaussianBlur(cv2.cvtColor(o,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),14)
  gy=cv2.Sobel(L,cv2.CV_32F,0,1);gx=cv2.Sobel(L,cv2.CV_32F,1,0)
  X,Y=np.meshgrid(np.arange(832,dtype=np.float32),np.arange(1440,dtype=np.float32))
  pre=cv2.remap(pre,X+np.clip(gx*1.2,-5,5),Y+np.clip(gy*1.2,-5,5),cv2.INTER_LINEAR)
  reg=L[ty:ty+ph,cx-pw//2:cx+pw//2];sh=np.clip(.88+(L-np.median(reg))/90,.6,1.0)[...,None]
  A=pre[...,3:].astype(np.float32)/255*.97
  out=o*(1-A)+pre[...,:3]*sh*A;cv2.imwrite(f'{n}_start.png',out.clip(0,255).astype(np.uint8))
cv2.imwrite('starts.jpg',np.hstack([cv2.imread(f'{n}_start.png') for n in S]+[cv2.resize(m,(832,832*h//w))[:1440] if h*832//w>=1440 else cv2.copyMakeBorder(cv2.resize(m,(832,832*h//w)),0,1440-832*h//w,0,0,cv2.BORDER_CONSTANT)]))
