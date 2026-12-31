import cv2,numpy as np
r=cv2.imread('base.png',-1).astype(np.float32);H,W=r.shape[:2];b,g,rd,a=[r[...,i] for i in range(4)]
mk=cv2.imread('mask.png',-1);m=((mk[...,1]>110)&(mk[...,3]>110)).astype(np.uint8)
rng=np.random.default_rng(4)
def ns(s,seed,sy=None):q=np.random.default_rng(seed).normal(0,1,(int(H/(sy or s))+4,int(W/s)+4)).astype(np.float32);return cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC)
d=cv2.distanceTransform(m,cv2.DIST_L2,5);R=62.;q=np.clip(d/R,0,1);h=R*np.sqrt(np.clip(1-(1-q)**2,0,1))*.95       # padded
h=cv2.GaussianBlur(h,(0,0),5)
h+=(ns(150,1)*7+ns(70,2)*3.2)*np.clip(d/40,0,1);h=cv2.GaussianBlur(h,(0,0),2.5)                             # soft dents, as if pressed by a hand
gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8;gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8
# nap: short fibres combed down and to the right, stroked both ways in patches
f=np.random.default_rng(9).normal(0,1,(H,W)).astype(np.float32);k=np.zeros((9,9),np.float32);cv2.line(k,(3,0),(5,8),1,1);k/=k.sum();f=cv2.filter2D(f,-1,k);f/=f.std()
st=cv2.GaussianBlur(ns(95,5)+.6*ns(45,6),(0,0),8);st/=st.std()
gx+=f*.065;gy+=f*.045
N=np.dstack([-gx,-gy,np.ones_like(gx)]);N/=np.linalg.norm(N,axis=2,keepdims=True)
nz=np.clip(N[...,2],0,1);L=np.array([-.52,-.62,.58]);L/=np.linalg.norm(L);dl=np.clip(N@L,0,1);L2=np.array([.75,.35,.35]);L2/=np.linalg.norm(L2);d2=np.clip(N@L2,0,1)
rim=(1-nz)**1.15
I=.15+.42*dl+.10*np.clip(st,-1.3,1.6)*(.4+dl);sheen=rim*(1.25*dl+.60*d2+.10)
I*=1+.16*f;sheen*=1+.22*f
deep=np.array([10,4,92],np.float32);light=np.array([58,44,226],np.float32)         # BGR: wine body, rose sheen
v=np.clip(I,0,2)[...,None]*deep*1.95+np.clip(sheen,0,2)[...,None]*light*1.45
ao=np.clip(d/16,0,1)**.6;v*=(.30+.70*ao)[...,None]
M=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.1)[...,None]
o=r.copy();o[...,:3]=r[...,:3]*np.array([1,1,1])*(1-M)+np.clip(v,0,255)*M;o[...,3]=np.maximum(a,M[...,0]*255)
# lift the gold a little so it reads on black
gd=(1-M);o[...,:3]=np.clip(o[...,:3]*(1+.35*gd),0,255)
ys,xs=np.where(o[...,3]>20);o=o[ys.min()-6:ys.max()+7,xs.min()-6:xs.max()+7]
cv2.imwrite('velvet_R.png',o.astype(np.uint8));print(o.shape)
al=o[...,3:]/255;bg=np.full(o.shape[:2]+(3,),16,np.float32);x=(bg*(1-al)+o[...,:3]*al).astype(np.uint8);sm=[cv2.resize(x,None,fx=s,fy=s,interpolation=cv2.INTER_AREA) for s in(.75,.2,.1)]
c=np.full((sm[0].shape[0],sm[0].shape[1]+260,3),16,np.uint8);c[:sm[0].shape[0],:sm[0].shape[1]]=sm[0];c[60:60+sm[1].shape[0],-230:-230+sm[1].shape[1]]=sm[1];c[400:400+sm[2].shape[0],-200:-200+sm[2].shape[1]]=sm[2];cv2.imwrite('r1.jpg',c)
