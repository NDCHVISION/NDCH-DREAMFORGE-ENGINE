import cv2,numpy as np,subprocess,re
src=open('base.py').read();exec(src[:src.index("P=rd(")]);exec(src[src.index("def slow"):src.index("o=subprocess")])
im=lambda n:up(cv2.imread(f'raw/{n}.webp'))
P=rd(D+'clip05.mp4');q=[np.percentile(cv2.resize(f,(90,160))[125:,:,2],99) for f in P];d=np.diff(q);print('clip5 steps',[round(i/24,2) for i in range(1,len(d)-1) if d[i]>25 and d[i]>=d[i-1] and d[i]>=d[i+1]])
def crop(f,z,x,y):
    w,h=1080/z,1920/z;a=np.clip(x*1080-w/2,0,1080-w);b=np.clip(y*1920-h/2,0,1920-h);g=cv2.warpAffine(f,np.float32([[z,0,-a*z],[0,z,-b*z]]),(1080,1920),flags=4);return cv2.addWeighted(g,1.3,cv2.GaussianBlur(g,(0,0),1.6),-.3,0)
F1=slow(rd('raw/sounding_clip01_r2_take1.mp4'),150);F1b=slow(rd('raw/sounding_clip01_r2_take2.mp4'),150);B=slow(rd('raw/sounding_clip03_take1.mp4'),300);E5=slow(rd('raw/sounding_clip05_take1.mp4'),240);E5=E5
o=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p base3.mp4'.split(),stdin=subprocess.PIPE)
n=0
def put(f):
    global n;o.stdin.write(f.tobytes());n+=1
S=lambda a,b:range(round((b-a)*30))
W=im('sounding_s2_wide_take1');M1=im('sounding_cave_master_take1');M2=im('sounding_cave_master_take2');T=im('sounding_s4_topdown_take1')
hs=cv2.cvtColor(T,40).astype(np.float32);hs[...,1]*=.45;hs[...,2]=np.minimum(hs[...,2]*1.15,150);T=cv2.cvtColor(hs.astype(np.uint8),54)
def boots(f):
    q=cv2.cvtColor(f,40);m=((q[...,0]<22)&(q[...,1]>70)).astype(np.float32);m[:1250]=0;m=cv2.GaussianBlur(m,(0,0),4)[...,None];d=f.astype(np.float32);g=d.mean(2,keepdims=True);t=(g*.55+d*.45)*.48;return np.clip(d*(1-m)+t*m,0,255).astype(np.uint8)
for i in S(0,3):put(up(F1[i]))
for i in S(3,6.6):put(W)
for i in S(6.6,10.2):put(up(B[i]))
M1c=crop(M1,1.25,.40,.45)
for i in S(10.2,13.4):put(M1c)
for i in S(13.4,16):put(crop(up(F1b[30+i]),1.7,.47,.62))
M2c=crop(M2,1.55,.5,.66)
for i in S(16,19.2):put(M2c)
for i in S(19.2,21.6):put(crop(up(B[129+i]),1.6,.5,.72))
Wc=crop(W,1.9,.22,.40)
for i in S(21.6,24.8):put(Wc)
for i in S(24.8,28.8):put(T)
for i in S(28.8,32):put(boots(up(E5[24+i])))
K=S(32,36)
gy,gx=np.mgrid[0:1920,0:1080].astype(np.float32);R=np.hypot(gx-630,(gy-1060))
for i in K:
    f=crop(boots(up(E5[120+i])),1.5+.012*i,.5,.42);t=i/30-2.75
    if t>0:
        r=t*1150;k=1/(1+np.exp(-(R-r)/45));f=np.clip(f*(k[...,None]*.96+.04)+np.exp(-((R-r)/20)**2)[...,None]*np.float32([79,169,198])*1.5,0,255).astype(np.uint8)
    put(f)
o.stdin.close();print(o.wait(),n/30)
