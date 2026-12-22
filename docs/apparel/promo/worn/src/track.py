import cv2,numpy as np,sys
name,take,q0=sys.argv[1],sys.argv[2],eval(sys.argv[3])  # q0: (cx,ty,pw,tilt) on 832x1440
SC=1108/480
P=cv2.imread('print.png',-1);ph0,pw0=P.shape[:2]
cap=cv2.VideoCapture(f'clips/{name}_take{take}.mp4');F=[]
while 1:
  r,f=cap.read()
  if not r:break
  F.append(f)
cx,ty,pw,tilt=q0;ph=pw*ph0/pw0;a=np.deg2rad(tilt)
q=(np.float32([[-pw/2,0],[pw/2,0],[pw/2,ph],[-pw/2,ph]])@np.float32([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])+[cx,ty])*(480/832)
# template at 2x for tracking on 960x1664 frames
K=2
src=np.float32([[0,0],[pw0,0],[pw0,ph0],[0,ph0]]);M=cv2.getPerspectiveTransform(src,(q*K).astype(np.float32))
TW,TH=pw0//2,ph0//2;S=np.diag([.5,.5,1.]);T=cv2.resize(P,(TW,TH),interpolation=cv2.INTER_AREA)
Tg=(cv2.cvtColor(T[...,:3],cv2.COLOR_BGR2GRAY)*(T[...,3]/255.)+25*(1-T[...,3]/255.)).astype(np.uint8)
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
X,Y=np.meshgrid(np.arange(TW,dtype=np.float32),np.arange(TH,dtype=np.float32));pad=np.zeros((TH,TW),np.float32)
ker=cv2.createCLAHE(3,(6,6));Mt=M@np.linalg.inv(S) # half-template -> frame
flow=np.zeros((TH,TW,2),np.float32);out=[]
gx=np.stack(np.meshgrid(np.arange(10,TW-10,12),np.arange(10,TH-10,12)),-1).reshape(-1,2)
for k,f in enumerate(F):
  g=cv2.cvtColor(cv2.resize(f,None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC),cv2.COLOR_BGR2GRAY)
  for it in range(4):
    W=cv2.warpPerspective(g,Mt,(TW,TH),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
    fl=dis.calc(ker.apply(cv2.GaussianBlur(Tg,(0,0),1.5)),ker.apply(W),None)
    d=fl[gx[:,1],gx[:,0]];tex=cv2.GaussianBlur(cv2.absdiff(Tg,cv2.GaussianBlur(Tg,(0,0),6)),(0,0),4)[gx[:,1],gx[:,0]]
    ok=tex>6
    A=gx[ok].astype(np.float32);B=A+d[ok]
    H,inl=cv2.findHomography(A,B,cv2.RANSAC,4)
    if H is None:break
    Mt=Mt@H
  # residual smooth non-rigid
  W=cv2.warpPerspective(g,Mt,(TW,TH),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
  fl=dis.calc(ker.apply(cv2.GaussianBlur(Tg,(0,0),1.5)),ker.apply(W),None)
  w=np.clip(cv2.GaussianBlur(cv2.absdiff(Tg,cv2.GaussianBlur(Tg,(0,0),6)),(0,0),4)-4,0.01,20).astype(np.float32)
  mg=np.linalg.norm(fl,axis=2);w[mg>28]=0.001
  num=cv2.GaussianBlur(fl*w[...,None],(0,0),22);den=cv2.GaussianBlur(w,(0,0),22);sm=num/(den[...,None]+1e-3)
  flow=sm if k==0 else .5*flow+.5*sm
  Wr=cv2.remap(W,X+sm[...,0],Y+sm[...,1],cv2.INTER_LINEAR);c=np.corrcoef(Wr.ravel(),Tg.ravel())[0,1]
  # map template pts -> frame coords (480 space)
  pts=np.stack([X+sm[...,0],Y+sm[...,1]],-1);mp=cv2.perspectiveTransform(pts.reshape(-1,1,2),Mt).reshape(TH,TW,2)/K
  out.append((mp[::7,::7].astype(np.float32),c))
print(name,take,len(F),'corr',' '.join(f'{c:.2f}' for _,c in out[::6]),'min',min(c for _,c in out))
np.savez(f'trk_{name}{take}.npz',m=np.stack([m for m,_ in out]),c=[c for _,c in out])
