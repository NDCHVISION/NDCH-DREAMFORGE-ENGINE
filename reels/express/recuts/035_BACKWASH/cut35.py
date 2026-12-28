import cv2,numpy as np,subprocess,sys
src='/home/claude/work/seq/035_BACKWASH_ndch_reel.mp4'
G,G1=np.load('gold.npy',mmap_mode='r'),np.load('gold1.npy',mmap_mode='r')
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
    if gold:   # sunlit spray, not fire: hold back the orange in the bright water
        hot=np.clip((o[...,2:3]-o[...,0:1]-.10)/.30,0,1)*np.clip((o[...,2:3]-.35)/.35,0,1);lh=o.mean(-1,keepdims=True);o=o*(1-.52*hot)+(lh*np.float32([.90,1.01,1.035])*.90)*(.52*hot)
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
    if 14.95<=t<16.55:return zoom(grade(G1[int(np.clip(296-(t-13.2)*30,0,296))],n,1),2.15+.10*(t-14.95),250,1120)   # tight on the water
    if t<16.55:return zoom(grade(G1[int(np.clip(296-(t-13.2)*30,0,296))],n,1),1.0+.035*(t-13.2),600,900)      # the sea draws back
    if t<18.60:return zoom(grade(G[int(min(len(G)-1,40+(t-16.55)*44))],n,1),1.0+.04*(t-16.55),540,900)          # the hit
    if t<20.02:return zoom(grade(G[int(min(len(G)-1,130+(t-18.6)*44))],n,1),1.75+.09*(t-18.6),470,760)
    if t<22.10:return zoom(grade(G1[int(min(296,92+(t-20.02)*48))],n,1),1.0+.05*(t-20.02),500,980)              # it falls and turns
    return zoom(grade(G1[int(min(296,176+(t-22.1)*34))],n,1),1.72+.08*(t-22.1),330,1010)[:,::-1].copy()                        # the wash runs back
# --- the last shot, clean, in the finished colour
P5=[]
_c=cv2.VideoCapture('/home/claude/ndch-dreamforge-engine/reels/express/presets/NDCH_041_BACKWASH/clip05.mp4')
while 1:
    k,f=_c.read()
    if not k:break
    P5.append(cv2.imencode('.jpg',f,[1,98])[1])
p5=lambda i:cv2.resize(cv2.imdecode(P5[int(np.clip(i,0,len(P5)-1))],1),(1080,1920),interpolation=cv2.INTER_CUBIC)
_c=cv2.VideoCapture(src);_c.set(1,1220);R0=_c.read()[1]      # 40.67: find where clip05 is
_s=lambda x:cv2.resize(x,(135,240),interpolation=3).astype(np.float32)[80:220].mean(2)
_r=_s(R0);_z=lambda a:(a-cv2.GaussianBlur(a,(0,0),6)).ravel();K0=int(np.argmax([np.corrcoef(_z(_s(p5(i))),_z(_r))[0,1] for i in range(len(P5))]));print('clip05 at 40.67 =',K0)
_a=cv2.GaussianBlur(p5(K0),(0,0),3)[::6,::6].astype(np.float32)/255;_b=cv2.GaussianBlur(R0,(0,0),3)[::6,::6].astype(np.float32)/255
_m=np.ones(_a.shape[:2],bool);_m[205:240]=False
_q=np.linspace(0,1,256);LT=[np.interp(np.arange(256)/255,np.maximum.accumulate(np.quantile(_a[_m][:,k],_q))+_q*1e-5,np.quantile(_b[_m][:,k],_q)).astype(np.float32) for k in range(3)]
_ap=lambda x:np.stack([np.interp(x[...,k],np.arange(256)/255,LT[k]) for k in range(3)],-1).astype(np.float32)
_o=np.maximum(_ap(_a),.004)
_g=cv2.GaussianBlur(_b.mean(2)*_m+1e-4,(0,0),14)/cv2.GaussianBlur(_o.mean(2)*_m+1e-4,(0,0),14);_g[~_m]=np.interp(np.where(~_m)[0],[204,240],[1,1])*_g[204][np.where(~_m)[1]]*(np.interp(np.where(~_m)[0],[204,240],[1,_g[241].mean()/max(_g[203].mean(),1e-3)]));_g=np.clip(_g,.02,1.3);GM=cv2.resize(cv2.GaussianBlur(_g.astype(np.float32),(0,0),5),(1080,1920))[...,None]
def last(n):
    t=n/30;i=K0+(t-40.667)*24*.8;j=int(min(i,len(P5)-2));u=min(1,max(0,i-j));f=cv2.addWeighted(p5(j),1-u,p5(j+1),u,0).astype(np.float32)/255
    f=_ap(f)*GM;f=np.clip(f*255+GR[n%6]*.5,0,255).astype(np.uint8)
    e=np.clip((t-43.75)/1.75,0,1)**2.2;z=1+.03*(t-41.9)+2.6*e;return zoom(f,z,540+4*e,960+(880-960)*min(1,e*2.2))
YY,XX=np.mgrid[0:1920,0:1080].astype(np.float32)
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
    F0=cv2.VideoCapture(src).read()[1];kp=cv2.VideoCapture('keep35.mp4');vf=[]
    kp.set(1,364)
    for _ in range(36):vf.append(cv2.imencode('.jpg',kp.read()[1],[1,98])[1])
    kp.set(1,0)
    only=[float(x) for x in sys.argv[1:]];c=cv2.VideoCapture(src);S=[];o=None
    if not only:o=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset veryfast -crf 10 -pix_fmt yuv420p plate35.mp4'.split(),stdin=subprocess.PIPE)
    n=-1;want={int(round(t*30)) for t in only}
    while 1:
        k,f=c.read();n+=1;kk,kf=kp.read()
        if not k or n>=1368:break
        if only and n not in want:continue
        a=np.clip((n-396)/14,0,1)*np.clip((774-n)/16,0,1)
        if n<158:   # the face: less shine, real grain
            x=kf.astype(np.float32)/255;lx=x.max(2,keepdims=True);b=cv2.GaussianBlur(x,(0,0),9);sp=np.clip((lx-.52)/.30,0,1)*np.clip((x[...,2:3]-x[...,0:1])/.14,0,1)*np.exp(-((XX-560)/420)**4-((YY-800)/620)**4)[...,None]*min(1,n/10)
            y=x*(1-.42*sp)+np.minimum(x,b)*.80*(.42*sp);ly=y.mean(2,keepdims=True);y=ly+(y-ly)*(1-.12*min(1,n/10));f=np.clip(y*255+GR[n%6]*.9*(.35+ly)*min(1,n/10),0,255).astype(np.uint8)
        elif 206<=n<250:   # a hundred voices: in on the water
            f=zoom(old(n,f),2.25+.03*(n-206)/30,330,900,CAP)
        elif n<396 or 1077<=n<1257:f=kf
        elif n>=1257:
            f=last(n);u=np.clip((n/30-45.34)/.22,0,1)
            if u>0:f=cv2.addWeighted(f,1-u,F0,u,0)
        elif 1047<=n<1077:   # home: the wave comes in on him
            i=(n-1047)*1.25;f=zoom(cv2.imdecode(vf[int(min(35,i))],1),1.62+.012*(n-1047),556,860,CAP)
        elif a<=0:f=kf
        elif a>=1:f=new(n)
        else:f=cv2.addWeighted(new(n),float(a),old(n,f),float(1-a),0)
        if o:o.stdin.write(f.tobytes())
        else:S.append(cv2.resize(f,(270,480),interpolation=3))
    if o:o.stdin.close();print(o.wait(),n)
    else:
        while len(S)%8:S.append(S[0]*0)
        cv2.imwrite('p35.png',np.vstack([np.hstack(S[i:i+8]) for i in range(0,len(S),8)]))
