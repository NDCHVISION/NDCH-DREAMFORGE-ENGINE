import cv2,numpy as np,subprocess
from scipy.ndimage import gaussian_filter1d as g1
c=cv2.VideoCapture('c2_pre.mp4');F=[]
while 1:
    k,f=c.read()
    if not k:break
    F.append(f)
N=len(F);A={0:(190,125,190,35),31:(156,107,178,36),62:(153,103,172,35),93:(179,110,182,36),124:(189,100,172,36),155:(173,98,172,37),186:(144,85,165,39),217:(152,93,175,42)}
A={k:(270+x/2,440+t/2,440+b/2,w/2) for k,(x,t,b,w) in A.items()}
ks=sorted(A);P=np.zeros((N,2));
def box(n,cx,cy,m):return F[n][int(cy-m):int(cy+m),int(cx-m):int(cx+m)]
def track(k0,seq):
    cx,cy=A[k0][0],(A[k0][1]+A[k0][2])/2+4;T=box(k0,cx,cy,26);out={}
    px,py=cx,cy
    for n in seq:
        R=F[n][int(py)-34:int(py)+34,int(px)-34:int(px)+34];r=cv2.matchTemplate(R,T,cv2.TM_CCOEFF_NORMED);_,v,_,l=cv2.minMaxLoc(r)
        px,py=int(px)-34+l[0]+26,int(py)-34+l[1]+26;out[n]=(px,py,v)
        T=box(n,px,py,26)
    return out
for a,b in zip(ks,ks[1:]+[N]):
    fw=track(a,range(a,min(b+1,N)));bw=track(b,range(b,a-1,-1)) if b in A else None
    for n in range(a,min(b,N)):
        w=(n-a)/(b-a) if bw else 0
        P[n]=np.array(fw[n][:2])*(1-w)+(np.array(bw[n][:2])*w if bw else 0)
P=g1(P,1.6,axis=0);W=np.interp(range(N),ks,[A[k][3] for k in ks]);H=np.interp(range(N),ks,[A[k][2]-A[k][1] for k in ks])
yy,xx=np.mgrid[0:1280,0:720].astype(np.float32);rng=np.random.default_rng(1);tex=cv2.GaussianBlur(rng.normal(0,1,(80,80)).astype(np.float32),(0,0),.8);tex/=tex.std()
np.save("headpath.npy",P);o=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 720x1280 -r 24 -i - -c:v libx264 -preset slow -crf 14 -pix_fmt yuv420p c2_hair.mp4'.split(),stdin=subprocess.PIPE);S=[]
for n,f in enumerate(F):
    cx,cy=P[n];w,h=W[n]+1.5,H[n];top=cy-4-h/2
    d=((xx-cx)/w)**2+((yy-(top+h*.56))/(h*.6))**2
    m=np.clip((1.06-d)/.22,0,1);fade=np.clip((top+h*1.02-yy)/(h*.38),0,1);m*=fade
    m=cv2.GaussianBlur(m,(0,0),.8)
    g=f.astype(np.float32);lum=g.mean(2,keepdims=True)
    t=np.zeros((1280,720),np.float32);iy,ix=int(cy)-40,int(cx)-40;t[iy:iy+80,ix:ix+80]=tex
    hair=np.float32([15,17,22])+lum*np.float32([.07,.085,.11])+t[...,None]*2.2
    rim=np.clip(1-abs(d-.92)/.16,0,1)*np.clip((top+h*.5-yy)/(h*.5),0,1);hair+=rim[...,None]*np.float32([10,30,48])
    out=g*(1-m[...,None])+hair*m[...,None]
    ramp=np.clip((yy-(cy+118))/45,0,1)*np.clip((cy+355-yy)/20,0,1);leg=ramp*(abs(xx-cx)<62)
    bl=np.clip((g[...,0]-g[...,2]+4)/10,0,1)*leg;bl=cv2.GaussianBlur(bl,(0,0),1.6)
    out*=1-.62*bl[...,None]
    out=np.clip(out,0,255).astype(np.uint8);o.stdin.write(out.tobytes())
    if n%31==15 or n%31==0:S.append(cv2.resize(out[440:660,int(cx)-95:int(cx)+95],(285,330),interpolation=2))
    if n in(40,150,230):S.append(cv2.resize(out[430:980,int(cx)-158:int(cx)+159],(285,495))[:330])
o.stdin.close();o.wait()
while len(S)%6:S.append(S[0]*0)
cv2.imwrite('hair.png',np.vstack([np.hstack(S[i:i+6]) for i in range(0,len(S),6)]))
