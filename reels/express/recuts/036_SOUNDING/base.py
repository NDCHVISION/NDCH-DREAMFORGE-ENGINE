import cv2,numpy as np,subprocess
D='/home/claude/ndch-dreamforge-engine/reels/express/presets/NDCH_042_SOUNDING/'
def rd(p):
    c=cv2.VideoCapture(p);o=[]
    while 1:
        k,f=c.read()
        if not k:return o
        o.append(f)
def hp(f):g=cv2.resize(cv2.cvtColor(f,6),(60,104)).astype(np.float32);g=np.log(g+4);g-=cv2.GaussianBlur(g,(0,0),5);return (g-g.mean())/(g.std()+1e-6)
P=rd(D+'clip03.mp4');T={k:rd(f'raw/sounding_clip03_take{k}.mp4') for k in(1,2)}
for k,F in T.items():
    H=[hp(f) for f in F];print('take',k,[(round(n/24,1),*max((round(float((hp(P[n])*h).mean()),2),i) for i,h in enumerate(H))) for n in range(0,240,30)])
def slow(F,n):
    d=cv2.DISOpticalFlow_create(1);h,w=F[0].shape[:2];gx,gy=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32));C={};O=[]
    for q in np.linspace(0,len(F)-1.001,n):
        i=int(q);t=np.float32(q-i);a,b=F[i],F[i+1]
        if i not in C:A,B=cv2.cvtColor(a,6),cv2.cvtColor(b,6);C={i:(cv2.GaussianBlur(d.calc(A,B,None),(0,0),3),cv2.GaussianBlur(d.calc(B,A,None),(0,0),3))}
        u,v=C[i];O.append(cv2.addWeighted(cv2.remap(a,gx-t*u[...,0],gy-t*u[...,1],1,borderMode=1),1-t,cv2.remap(b,gx-(1-t)*v[...,0],gy-(1-t)*v[...,1],1,borderMode=1),t,0))
    return O
def up(f):
    h,w=f.shape[:2];s=max(1080/w,1920/h);g=cv2.resize(f,(round(w*s),round(h*s)),interpolation=cv2.INTER_CUBIC);y=(g.shape[0]-1920)//2;x=(g.shape[1]-1080)//2;g=g[y:y+1920,x:x+1080]
    return cv2.addWeighted(g,1.4,cv2.GaussianBlur(g,(0,0),2.2),-.4,0)
o=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p base.mp4'.split(),stdin=subprocess.PIPE)
w=lambda f:o.stdin.write(f.tobytes())
for f in slow(rd('raw/sounding_clip01_r2_take1.mp4'),150):w(up(f))
W=up(cv2.imread('raw/wide.webp'))
for _ in range(300):w(W)
for f in slow(T[1],300):w(up(f))
for c,n in((4,360),(5,240)):
    F=rd(D+f'clip0{c}.mp4')
    for i in np.linspace(0,len(F)-1,n):w(F[int(i)])
o.stdin.close();print(o.wait())
