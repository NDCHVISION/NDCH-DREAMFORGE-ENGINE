import cv2,numpy as np,subprocess,sys
src='/home/claude/work/seq/035_BACKWASH_ndch_reel.mp4'
G,C=np.load('gold.npy'),np.load('coll.npy')
# grade: learn source -> finished colour from the old collision shot, apply to the new takes
def fit():
    P=cv2.VideoCapture('/home/claude/ndch-dreamforge-engine/reels/express/presets/NDCH_041_BACKWASH/clip03.mp4');c=cv2.VideoCapture(src);A=[];B=[]
    for n in(440,456,600):
        P.set(1,int(17+.79*(n-432)));p=cv2.GaussianBlur(cv2.resize(P.read()[1],(270,480),interpolation=3),(0,0),3);c.set(1,n);f=cv2.GaussianBlur(cv2.resize(c.read()[1],(270,480),interpolation=3),(0,0),3)
        s=np.r_[150:320,360:460];A.append(p[s].reshape(-1,3)[::5]);B.append(f[s].reshape(-1,3)[::5])
    return np.vstack(A).astype(np.float32)/255,np.vstack(B).astype(np.float32)/255
A,B=fit();ft=lambda x:np.stack([x[...,0],x[...,1],x[...,2],x[...,0]**2,x[...,1]**2,x[...,2]**2,np.ones(x.shape[:-1],np.float32)],-1)
MU,SD,MB,SB=A.mean(0),A.std(0),B.mean(0),B.std(0);print(MU,SD,MB,SB)
GN=np.clip(SB/SD,.8,1.25);GN=GN*.5+GN.mean()*.5
g=np.arange(33,dtype=np.float32)/32;yy,xx=np.mgrid[0:1920,0:1080].astype(np.float32);V=1-.30*np.clip((np.hypot((xx-540)/760,(yy-960)/1250)-.45)/.75,0,1)**1.5;V=V[...,None]
rng=np.random.default_rng(3);GR=[cv2.GaussianBlur(rng.normal(0,1,(1920,1080)).astype(np.float32),(0,0),.8)[...,None]*4.2 for _ in range(6)]
def grade(j,n,gold=0):
    f=cv2.resize(j,(1108,1920),interpolation=cv2.INTER_CUBIC)[:,14:1094];b=cv2.GaussianBlur(f,(0,0),3);f=cv2.addWeighted(f,1.45,b,-.45,0).astype(np.float32)/255
    o=(f-MU)*GN+MB
    o=np.maximum(o,f*.62)
    if gold:o=o*.45+(f*np.float32([.80,.90,1.0]))*.55
    l=o.mean(-1,keepdims=True);o=l+(o-l)*(1.0 if gold else .92);o=np.where(o>.8,.8+(o-.8)*.6,o)
    return np.clip(o*255*V+GR[n%6],0,255).astype(np.uint8)
def zoom(f,z,cx,cy,bot=None):
    if z<1.002:return f
    w,h=1080/z,1920/z;x=np.clip(cx-w/2,0,1080-w);y=np.clip(cy-h/2,0,1920-h)
    if bot:y=min(y,bot-h)
    r=cv2.warpAffine(f,np.float32([[z,0,-x*z],[0,z,-y*z]]),(1080,1920),flags=cv2.INTER_LANCZOS4,borderMode=1)
    if z>1.2:b=cv2.GaussianBlur(r,(0,0),1.6);r=cv2.addWeighted(r,1.4,b,-.4,0)
    return r
def bollard(f):
    y0,y1,x0,x1=1405,1595,470,612;h=y1-y0
    p=f[y1+10:y1+10+h,x0:x1].copy();m=np.zeros(p.shape[:2],np.uint8);cv2.ellipse(m,((x1-x0)//2,h//2),((x1-x0)//2-6,h//2-6),0,0,360,255,-1)
    return cv2.seamlessClone(p,f,m,((x0+x1)//2,(y0+y1)//2),cv2.NORMAL_CLIP if hasattr(cv2,'NORMAL_CLIP') else 1)
CAP=1286   # burned captions start below this row; punch-ins stay above it
def new(n):
    t=n/30
    if t<16.55:return zoom(grade(C[int(min(len(C)-1,2+(t-13.2)*36))],n),1.0+.05*(t-13.2),540,1000)
    if t<18.60:return zoom(grade(G[int(min(len(G)-1,6+(t-16.55)*46))],n,1),1.0+.04*(t-16.55),540,900)
    if t<20.70:return zoom(grade(G[int(min(len(G)-1,100+(t-18.6)*46))],n,1),1.75+.09*(t-18.6),470,760)
    if t<22.10:return zoom(grade(C[int(min(len(C)-1,122+(t-20.7)*44))],n),1.0+.04*(t-20.7),540,1000)
    return zoom(grade(C[int(min(len(C)-1,184+(t-22.1)*38))],n),1.6+.07*(t-22.1),540,960)
KN=np.float32([104,108,114,120,128,136,142,148,157]);TX=[770,776,786,868,901,933,930,914,900];BX=[772,778,786,864,897,928,924,912,900];TY=[1318,1318,1318,1330,1344,1342,1352,1370,1376];BY=[1385,1385,1390,1462,1510,1500,1552,1612,1640]
def drip(n,f):
    tx,bx,ty,by=(float(np.interp(n,KN,v)) for v in(TX,BX,TY,BY));bx+=(bx-tx)*50/(by-ty);y0,y1=int(ty)-14,int(by)+50;x0=int(min(tx,bx)-46);x1=int(max(tx,bx)+46)
    R=f[y0-30:y1+30,x0-20:x1+20].copy();g=cv2.cvtColor(R,6);th=cv2.subtract(g,cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((1,37),np.uint8)))
    m=np.zeros_like(g);h=y1-y0
    for r in range(30,30+h):
        x=int(tx+(bx-tx)*(r-30)/h)-x0+20;a=max(0,x-30);w=cv2.blur(th[r-1:r+2,a:x+30],(7,3))[1];i=int(w.argmax())
        if w[i]>16:m[r,max(0,a+i-10):a+i+11]=255
    m=cv2.dilate(m,np.ones((7,3),np.uint8));J=cv2.inpaint(R,m,4,cv2.INPAINT_TELEA);k=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),1.5)[...,None]
    f=f.copy();f[y0-30:y1+30,x0-20:x1+20]=np.clip(R*(1-k)+J*k+(GR[n%6][:R.shape[0],:R.shape[1]]*.8)*k,0,255);return f
def old(n,f):
    t=n/30
    if 43<=n<108:return zoom(f,1.66+.07*(t-1.43),float(np.interp(n,[43,54,66],[700,790,850])),700,CAP)
    if 108<=n<158:f=drip(n,f)
    if 150<=n<250 or 345<=n<424:f=bollard(f)
    if 8.33<=t<9.87:return zoom(f,1.72+.06*(t-8.33),556,900,CAP)
    if 9.87<=t<11.5:return zoom(f,2.5+.08*(t-9.87),556,985,CAP)
    if 28.88<=t<30.98:return zoom(f,1.60+.05*(t-28.88),670,560,CAP)
    if 33.5<=t<35.9:return zoom(f,1.72+.05*(t-33.5),640,800,CAP)
    if 39.0<=t<42.1:return zoom(f,1.95+.08*(t-39),540,860,CAP)
    return f
if __name__=='__main__':
    only=[float(x) for x in sys.argv[1:]];c=cv2.VideoCapture(src);S=[];o=None
    if not only:o=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset veryfast -crf 10 -pix_fmt yuv420p plate35.mp4'.split(),stdin=subprocess.PIPE)
    n=-1;want={int(round(t*30)) for t in only}
    while 1:
        k,f=c.read();n+=1
        if not k:break
        if only and n not in want:continue
        a=np.clip((n-396)/14,0,1)*np.clip((774-n)/16,0,1)
        if a<=0:f=old(n,f)
        elif a>=1:f=new(n)
        else:f=cv2.addWeighted(new(n),float(a),old(n,f),float(1-a),0)
        if o:o.stdin.write(f.tobytes())
        else:S.append(cv2.resize(f,(270,480),interpolation=3))
    if o:o.stdin.close();print(o.wait(),n)
    else:
        while len(S)%8:S.append(S[0]*0)
        cv2.imwrite('p35.png',np.vstack([np.hstack(S[i:i+8]) for i in range(0,len(S),8)]))
