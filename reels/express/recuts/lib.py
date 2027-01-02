import cv2,numpy as np,subprocess
cv2.setNumThreads(2);W,H=1080,1920
def rd(p):
    c=cv2.VideoCapture(p);o=[]
    while 1:
        k,f=c.read()
        if not k:return o
        o.append(cv2.imencode('.jpg',f,[1,98])[1])
dis=cv2.DISOpticalFlow_create(1);dc={}
def dec(C,c,i):
    if (c,i) not in dc:
        if len(dc)>8:dc.clear()
        dc[c,i]=cv2.imdecode(C[c][i],1)
    return dc[c,i]
def clip(C,c,s,fps=24,flow=True):
    s=float(s)
    x=min(max(s*fps,0),len(C[c])-1);i=int(x);u=x-i;A=dec(C,c,i)
    if not flow or i+1>=len(C[c]):return A if u<.5 or i+1>=len(C[c]) else dec(C,c,i+1)
    if u<.04:return A
    B=dec(C,c,i+1);h,w=A.shape[:2];YY,XX=np.mgrid[0:h,0:w].astype(np.float32);g=lambda z:cv2.cvtColor(cv2.resize(z,(w//2,h//2),interpolation=3),6)
    a,b=g(A),g(B);f1=cv2.resize(dis.calc(a,b,None),(w,h))*2;f2=cv2.resize(dis.calc(b,a,None),(w,h))*2
    wa=cv2.remap(A,XX-u*f1[...,0],YY-u*f1[...,1],1,borderMode=1);wb=cv2.remap(B,XX-(1-u)*f2[...,0],YY-(1-u)*f2[...,1],1,borderMode=1)
    return cv2.addWeighted(wa,1-u,wb,u,0)
def cam(f,z,cx,cy,rot=0,sharp=.45,lock=True):   # cx,cy in 1080x1920 space
    kx,ky=f.shape[1]/W,f.shape[0]/H
    if rot:z*=1+abs(rot)*.03
    h2,w2=H/z/2,W/z/2
    if lock:cx=np.clip(cx,w2,W-w2);cy=np.clip(cy,h2,H-h2)
    M=cv2.getRotationMatrix2D((float(cx*kx),float(cy*ky)),float(rot),float(z/kx));M[0,2]+=540-cx*kx;M[1,2]+=960-cy*ky
    g=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
    if sharp and z/kx>1.3:g=cv2.addWeighted(g,1+sharp,cv2.GaussianBlur(g,(0,0),1.8),-sharp,0)
    return g
e=lambda u:float(np.clip(u,0,1)**2*(3-2*np.clip(u,0,1)))
out=lambda u:1-(1-float(np.clip(u,0,1)))**3
gy,gx=np.mgrid[0:480,0:270].astype(np.float32)
def light(f,m):
    m=cv2.resize(np.broadcast_to(np.float32(m),(480,270)).astype(np.float32),(W,H),interpolation=1);m8=np.clip(m*128,0,255).astype(np.uint8);return cv2.multiply(f,cv2.merge([m8]*3),scale=1/128)
def sat(f,k):g=cv2.merge([cv2.cvtColor(f,6)]*3);return cv2.addWeighted(f,k,g,1-k,0)
vig=1-.42*np.clip(np.hypot((gx-135)/190,(gy-235)/330)-.45,0,1)
_r=np.random.default_rng(7);_G=[np.clip(_r.normal(0,3.2,(H//2,W//2)),-12,12) for _ in range(6)]
GP=[cv2.merge([cv2.resize(np.clip(g,0,12).astype(np.uint8),(W,H))]*3) for g in _G];GN=[cv2.merge([cv2.resize(np.clip(-g,0,12).astype(np.uint8),(W,H))]*3) for g in _G]
def scrim(y=342,d=.42):
    m=(1-d*np.exp(-((gy-y)/38)**4)*np.exp(-((gx-135)/125)**6))*(.93+.07*vig)
    return np.clip(cv2.resize(np.dstack([m**1.4,m**1.15,m]).astype(np.float32),(W,H))*255,0,255).astype(np.uint8)
def finish(f,n,SC):f=cv2.multiply(f,SC,scale=1/255);return cv2.subtract(cv2.add(f,GP[n%6]),GN[n%6])
def run(frame,END,argv,name,cols=9):
    a=[float(x) for x in argv]
    if a:
        S=[]
        for t in a:
            s=cv2.resize(frame(t,int(t*30)),(270,480),interpolation=3);cv2.putText(s,f'{t:.2f}',(6,20),0,.55,(255,255,255),1);S.append(s)
        while len(S)%cols:S.append(S[0]*0)
        cv2.imwrite(name+'.jpg',np.vstack([np.hstack(S[i:i+cols]) for i in range(0,len(S),cols)]))
    else:
        o=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p {name}.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(int(round(END*30))):o.stdin.write(frame(n/30,n).tobytes())
        o.stdin.close();print('plate',o.wait(),n+1)
