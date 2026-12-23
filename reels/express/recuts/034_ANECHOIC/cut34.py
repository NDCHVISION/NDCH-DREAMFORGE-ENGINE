import cv2,numpy as np,subprocess,re,sys
src='034_ANECHOIC_ndch_reel.mp4';D='/home/claude/ndch-dreamforge-engine/reels/express/presets/NDCH_040_ANECHOIC/'
class JL(list):   # frames kept compressed, decoded on use: memory is shared with the 3D renders
    def __getitem__(s,i):return cv2.imdecode(list.__getitem__(s,i),1)
def rd(p):
    c=cv2.VideoCapture(p);o=[]
    while 1:
        k,f=c.read()
        if not k:break
        o.append(cv2.imencode('.jpg',f,[1,98])[1])
    return JL(o)
P={k:rd(p) for k,p in {1:D+'clip01.mp4',2:'c2_pre.mp4',3:D+'clip03.mp4',4:D+'clip04.mp4'}.items()};H=rd('c2_hair.mp4')
def tm(s):h,m,x=s.replace(',','.').split(':');return int(h)*3600+int(m)*60+float(x)
cap=[(tm(a),tm(b),t.strip()) for a,b,t in re.findall(r'(\S+) --> (\S+)\n(.*?)(?:\n\n|\Z)',open('040_ANECHOIC.srt').read(),re.S)]
Y,X=slice(1140,1430),slice(60,1020)
def clipof(n):
    if n<138:return 1,min(131,8+.77*n)
    if 152<=n<456:return 2,6+.7555*(n-150)
    if 474<=n<748:return 3,64+.7555*(n-527)
    if 772<=n<1110:return 4,10+.6457*(n-754)
    return None
def up(f):return cv2.resize(f,(1080,1920),interpolation=cv2.INTER_CUBIC)
def pre(c,i,S=None):
    S=S or P[c];return up(S[int(np.clip(round(i),0,len(S)-1))])
def cm(f):   # caption pixels: bright, unlike the plate
    return None
def plate(n,f,t):
    if not any(a-.05<=t<=b+.05 for a,b,_ in cap):return f
    q=clipof(n)
    if q is None:return f
    g=pre(*q);F,G=f[Y,X].astype(np.float32),g[Y,X].astype(np.float32)
    fl=cv2.GaussianBlur(F,(0,0),1);gl=cv2.GaussianBlur(G,(0,0),1)
    # robust fit preset -> finished grade, then find what the plate cannot explain
    rows=np.ones(F.shape[:2],bool);rows[110:250,120:840]=False;out=np.zeros_like(F)
    for c in range(3):
        A=np.stack([gl[...,c],gl[...,c]**2/255,gl.mean(2),np.ones(rows.shape)],-1).reshape(-1,4);k,*_=np.linalg.lstsq(A[rows.ravel()][::7],fl[...,c][rows][::7],rcond=None);k0=A@k;out[...,c]=k0.reshape(rows.shape)
    r=(fl.mean(2)-out.mean(2));m=(r>38).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((2,2),np.uint8));box=np.zeros_like(m);ys,xs=np.where(m[40:270]>0)
    if len(xs)<60:return f
    x0,x1=np.percentile(xs,[.5,99.5]);y0,y1=np.percentile(ys+40,[.5,99.5]);box[max(0,int(y0)-24):int(y1)+26,max(0,int(x0)-26):int(x1)+26]=1
    a=cv2.GaussianBlur(box.astype(np.float32),(0,0),7)[...,None]
    det=G-gl;h=f.copy();h[Y,X]=np.clip(F*(1-a)+(out+det)*a,0,255);return h
def zoom(f,z,cx,cy):
    if z<1.002:return f
    w,h=1080/z,1920/z;x=np.clip(cx-w/2,0,1080-w);y=np.clip(cy-h/2,0,1920-h)
    g=cv2.warpAffine(f,np.float32([[z,0,-x*z],[0,z,-y*z]]),(1080,1920),flags=cv2.INTER_LANCZOS4,borderMode=1)
    if z>1.2:b=cv2.GaussianBlur(g,(0,0),1.5);g=cv2.addWeighted(g,1.35,b,-.35,0)
    return g
es=lambda u:np.clip(u,0,1)**2*(3-2*np.clip(u,0,1))
HP=np.load('headpath.npy')
def cam(t):   # (zoom, cx, cy)
    if t<2.36:return 1.20+.10*(1-(1-t/2.36)**1.5),540,1118
    if t<4.6:return 1.52+.05*(t-2.36),540,1150
    if 5.0<=t<13.52:   # one direction only: wide, closer, closer
        n=int(t*30);h=HP[min(246,max(0,int(6+.7555*(n-150))))]*1.5
        if t<8.34:z=1+.05*(t-5.0);u=(z-1)/.17;return z,540*(1-u)+h[0]*u,960
        if t<10.58:return 1.46+.05*(t-8.34),h[0],h[1]+300
        return 1.88+.05*(t-10.58),h[0],h[1]+210
    if 13.52<=t<15.48:n=int(t*30);h=HP[min(246,int(6+.7555*(n-150)))]*1.5;cy=h[1]+120;return 2.35+.12*(t-13.52),h[0],cy+(min(cy,785)-cy)*es((t-14.55)/.6)
    if 15.48<=t<16.22:u=es((t-15.48)/.74);h=HP[238]*1.5;return 1+(1.58)*(1-u),h[0]*(1-u)+540*u,785*(1-u)+960*u
    if 17.17<=t<20.04:return 1.38+.05*(t-17.17),540,900
    if 28.72<=t<30.36:return 1.24+.04*(t-28.72),540,1000
    if 20.04<=t<23.62:return 1.75+.09*(t-20.04),540,900
    if 23.62<=t<26.02:b=sum(np.exp(-((t-c)/.09)**2) for c in(23.9,24.2,25.1,25.4));return 2.5+.12*(t-23.62)+.07*b,540,900
    if 26.02<=t<26.75:u=es((t-26.02)/.73);return 1+1.79*(1-u),540,900*(1-u)+960*u
    if 32.2<=t<33.34:return 1.56+.05*(t-32.2),540,1010
    if 33.34<=t<34.78:return 2.0+.06*(t-33.34),540,985
    if 34.78<=t<36.18:return 2.7+.08*(t-34.78),540,970
    return 1,540,960
if __name__=='__main__':
    only=[float(x) for x in sys.argv[1:]];c=cv2.VideoCapture(src);S=[];o=None
    if not only:o=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset veryfast -crf 10 -pix_fmt yuv420p plate34.mp4'.split(),stdin=subprocess.PIPE)
    q=cv2.VideoCapture(src);q.set(1,1285);acc=0
    for _ in range(45):acc=acc+q.read()[1][170:310,150:930].astype(np.float32)
    acc/=45;T0=np.clip(acc-cv2.medianBlur(np.clip(acc,0,255).astype(np.uint8),61),0,None);T0[T0<1.2]=0;T0=cv2.GaussianBlur(T0,(0,0),.7);TH=T0-cv2.GaussianBlur(T0,(0,0),14);cv2.imwrite('T0.png',np.clip(T0*12,0,255))
    SCR=(np.exp(-((np.arange(1920)-1392)/105.)**4)[:,None]*np.exp(-((np.arange(1080)-540)/500.)**6)[None])[...,None].astype(np.float32)
    # last walk: clean frames before the baked title, run at a little under half speed
    q.set(1,1150);E=JL()
    for j in range(103):
        f=q.read()[1];r=f[1270:1390,180:900];m=cv2.dilate(((r.min(2)>24)).astype(np.uint8),np.ones((25,25),np.uint8))
        if m.any():r[:]=cv2.inpaint(r,m,5,cv2.INPAINT_TELEA)
        E.append(cv2.imencode('.jpg',f,[1,98])[1])
    dis=cv2.DISOpticalFlow_create(1);YY,XX=np.mgrid[0:1920,0:1080].astype(np.float32)
    def slow(x):
        i=int(x);u=x-i;A=E[i]
        if u<.02 or i+1>=len(E):return A
        B=E[i+1];s2=lambda z:cv2.cvtColor(cv2.resize(z,(540,960)),6);fl=lambda p,r:cv2.resize(dis.calc(s2(p),s2(r),None),(1080,1920))*2
        f1=fl(A,B);f2=fl(B,A);wa=cv2.remap(A,XX-u*f1[...,0],YY-u*f1[...,1],1,borderMode=1);wb=cv2.remap(B,XX-(1-u)*f2[...,0],YY-(1-u)*f2[...,1],1,borderMode=1);return cv2.addWeighted(wa,1-u,wb,u,0)
    c0=cv2.VideoCapture(src);F0=c0.read()[1];F0=zoom(plate(3,F0,.1),*cam(0))
    rng=np.random.default_rng(3)
    keep=None
    n=-1;want={int(round(t*30)) for t in only}
    while 1:
        k,f=c.read();n+=1
        if not k or n>=1314:break
        if only and n not in want:continue
        if keep is not None and n<1155:o.stdin.write(keep.read()[1].tobytes());continue
        t=n/30
        if n<1125:
            f=plate(n,f,t)
            if 150<=n<470:
                i=int(np.clip(round(6+.7555*(n-150)),0,246));a,b=up(P[2][i]).astype(np.float32),up(H[i]).astype(np.float32)
                w=1 if n<452 else max(0,1-(n-452)/18)
                r=cv2.GaussianBlur((b.mean(2)+3)/(a.mean(2)+3),(0,0),1.0);ch=np.abs(a-b).max(2);mk=cv2.GaussianBlur((ch>7).astype(np.float32),(0,0),2)[...,None]*w
                hy=HP[i][1]*1.5;head=np.clip((hy+75-np.mgrid[0:1920,0:1080][0])/12,0,1)[...,None].astype(np.float32)
                F=f.astype(np.float32);tgt=F*np.clip(r,.05,1)[...,None]
                leg=(1-head);tone=np.minimum(F,np.float32([27,20,19]));tgt=np.maximum(tgt,tone)*leg+tgt*head;hh=b*np.float32([.62,.62,.62]);tgt=tgt*(1-head)+np.minimum(hh,F+6)*head
                f=np.clip(F*(1-mk)+tgt*mk,0,255).astype(np.uint8)
            z=cam(t);f=zoom(f,*z)
            if 30.36<=t<32.2:   # the presence of you: his eyes
                q=22+(t-30.36)*20;i=int(q);u=q-i;g=cv2.addWeighted(P[1][i],1-u,P[1][i+1],u,0);g=cv2.resize(g,(1080,1920),interpolation=cv2.INTER_CUBIC)
                b=sum(np.exp(-((t-c)/.10)**2) for c in(30.75,31.05,31.95));zz=2.55+.10*(t-30.36)+.05*b;g=zoom(g,zz,556,742).astype(np.float32)/255
                Lx=g.mean(2,keepdims=True);g=(Lx*.45+g*.55)*np.float32([.80,1.0,1.30])*1.5
                sh=np.clip((XX-90)/560,0,1)[...,None];g=g*(.16+.84*sh*sh*(3-2*sh))*np.exp(-((YY-960)/900)**4)[...,None]
                gr=cv2.GaussianBlur(rng.normal(0,1,(1920,1080)).astype(np.float32),(0,0),1.1)[...,None];g=g+gr*.045*np.sqrt(np.clip(g,0,1))
                g=g*(1-.90*es((YY-1000)/340))[...,None]   # only the eyes come out of the dark; the line sits below them
                f=np.clip(g*min(1,.45+(t-30.36)/.35)*255,0,255).astype(np.uint8)
            if 17.13<=t<18.97:   # checking the screen: his face in the phone's cold light
                w=84+(t-17.13)*12.5;i=int(w);u=w-i;g=cv2.addWeighted(P[1][i],1-u,P[1][i+1],u,0);g=cv2.resize(g,(1080,1920),interpolation=cv2.INTER_CUBIC);g=zoom(g,1.26+.05*(t-17.13),540,985).astype(np.float32)/255
                Lx=g.mean(2,keepdims=True);ug=np.clip((YY-250)/900,.12,1)[...,None]*np.exp(-((XX-540)/430)**4)[...,None];fl=.85+.15*np.sin(t*9)*(np.sin(t*23)>0)
                g=(Lx*.75+g*.25)*np.float32([1.35,1.08,.84])*1.55*ug*fl*(1-.88*es((YY-1190)/130))[...,None];g=g+cv2.GaussianBlur(rng.normal(0,1,(1920,1080)).astype(np.float32),(0,0),1.1)[...,None]*.04*np.sqrt(np.clip(g,0,1))
                f=np.clip(g*255,0,255).astype(np.uint8)
            if 19.7<=t<26.1:    # keep the gold off the words
                k=np.clip((t-19.7)/.35,0,1)*np.clip((26.1-t)/.15,0,1);f=(f.astype(np.float32)*(1-.72*k*SCR)).astype(np.uint8)
            if t<4.0:   # the phone: two last buzzes, then it dies
                e=.34*sum((t>=s)*np.exp(-(t-s)/.13) for s in(.10,.30,.95,1.12))-.10*(1.25<t<2.3)*(np.sin(t*47)>.35)
                g=np.linspace(.25,1.15,1920,dtype=np.float32)[:,None,None];f=np.clip(f.astype(np.float32)*(1+e*g*np.float32([1.15,1.05,.95])),0,255).astype(np.uint8)
        elif n>=1155:
            f=slow(5+(n-1155)*(97/160) if n<1315 else 102);f=zoom(f,1.58+.05*(t-38.5),600,800) if t<40.95 else zoom(f,1+.012*(t-38.5),560,760)
            d=1-.30*es((t-41.0)/.5)
            if d<1:f=cv2.convertScaleAbs(f,alpha=float(d))
            u=es((t-43.5)/.30)
            if u>0:f=cv2.addWeighted(f,1-u,F0,u,0)
        if o:o.stdin.write(f.tobytes())
        else:S.append(cv2.resize(f,(270,480),interpolation=3))
    if o:o.stdin.close();print(o.wait(),n)
    else:
        while len(S)%8:S.append(S[0]*0)
        cv2.imwrite('p34.png',np.vstack([np.hstack(S[i:i+8]) for i in range(0,len(S),8)]))
