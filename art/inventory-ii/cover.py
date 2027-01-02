"""026 II INVENTORY cover: new art (the three gifts held out in two hands) in the locked black velvet card."""
import os,sys,cv2,numpy as np
A=os.path.dirname(os.path.abspath(__file__));R=A+'/../../assets/covers/re-release';sys.path.insert(0,R)
from edition_ii import gold;from stamp import stamp
os.chdir(R);rng=np.random.default_rng(4);f=lambda p:cv2.imread(p).astype(np.float32)/255
C=f('../024_II_FRAMES_vertical.png');O=C.copy();F=f(A+'/cover_art.png');h,w=F.shape[:2]
# the doorway is the only light: fingertips fall into shadow, unevenly, and the steam dies as it rises
Y,X=np.mgrid[0:h,0:w].astype(np.float32);S=lambda a,b,v:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
d=S(830,1050,Y)*(.52+.20*np.clip(np.abs(X-560)/460,0,1));d=np.maximum(d,S(700,1000,Y)*S(200,40,X)*.45);F*=(1-d)[...,None]
st=S(330,60,Y)*S(360,420,X)*S(640,590,X);F*=(1-.85*st)[...,None]
# NDCH emblem, inlaid in the dark below the hands
e=cv2.imread('../../brand/ndch_emblem_gold_rgba.png',-1);ys,xs=np.where(e[...,3]>30);e=e[ys.min():ys.max()+1,xs.min():xs.max()+1].astype(np.float32)/255
H=196;W=int(e.shape[1]*H/e.shape[0]);e=cv2.resize(e,(W,H),interpolation=cv2.INTER_AREA);al=e[...,3:];y0,x0=1186,w//2-W//2;q=np.s_[y0:y0+H,x0:x0+W]
g=np.zeros((h,w),np.float32);g[q]=al[...,0];F+=(cv2.GaussianBlur(g,(0,0),38)*.10)[...,None]*np.float32([.25,.6,1]);F[q]=F[q]*(1-al)+e[...,:3]*np.linspace(1.05,.72,H)[:,None,None]*al
X0,X1,Y0,Y1=177,904,357,1444;art=cv2.resize(np.clip(F,0,1),(X1-X0,Y1-Y0),interpolation=cv2.INTER_AREA);O[Y0:Y1,X0:X1]=np.clip(cv2.addWeighted(art,1.22,cv2.GaussianBlur(art,(0,0),1),-.22,0),0,1)
for a,b,c,d in((177,248,357,390),(834,904,357,390),(177,246,1400,1444),(836,904,1400,1444)):
    p=C[c:d,a:b];m=cv2.GaussianBlur(np.clip((p[...,2]-p[...,0]-.10)*5,0,1),(0,0),.5)[...,None];O[c:d,a:b]=O[c:d,a:b]*(1-m)+p*m
P=np.s_[1462:1592,262:820];O[P]=C[1462:1592,222:262].mean((0,1))+rng.normal(0,.004,(130,558,1)).astype(np.float32)
gold(O,'INVENTORY',80,13,540,1529);gold(O,'026 II',40,9,540,1579)
for s in(np.s_[1564:1566,352:448],np.s_[1564:1566,632:728]):O[s]=np.float32([.30,.62,.90])
n='026_II_INVENTORY_vertical';cv2.imwrite(f'../{n}.png',np.clip(O*255+.5,0,255).astype(np.uint8));stamp(f'../{n}.png',f'{n}_R.png',992,96,120);stamp(f'../{n}.png',f'{n}_R_grid.png',992,500,112)
