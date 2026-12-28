import cv2,numpy as np,subprocess,sys
from tl import END
cv2.setNumThreads(2);W,H=1080,1920;P='NDCH_038_FREE_FALL_'
def rd(p):
    c=cv2.VideoCapture(p);o=[]
    while 1:
        k,f=c.read()
        if not k:return o
        o.append(cv2.imencode('.jpg',f,[1,98])[1])
C={i:rd(P+f'stem_clip0{i}.mp4') for i in range(1,6)}
dis=cv2.DISOpticalFlow_create(1);YY,XX=np.mgrid[0:1280,0:720].astype(np.float32);dc={}
def dec(c,i):
    if (c,i) not in dc:
        if len(dc)>6:dc.clear()
        dc[c,i]=cv2.imdecode(C[c][i],1)
    return dc[c,i]
def clip(c,s):   # frame at s seconds, optical-flow in-between
    x=min(max(s*24,0),len(C[c])-1);i=int(x);u=x-i;A=dec(c,i)
    if u<.04 or i+1>=len(C[c]):return A
    B=dec(c,i+1);g=lambda z:cv2.cvtColor(cv2.resize(z,(360,640),interpolation=3),6)
    a,b=g(A),g(B);f1=cv2.resize(dis.calc(a,b,None),(720,1280))*2;f2=cv2.resize(dis.calc(b,a,None),(720,1280))*2
    wa=cv2.remap(A,XX-u*f1[...,0],YY-u*f1[...,1],1,borderMode=1);wb=cv2.remap(B,XX-(1-u)*f2[...,0],YY-(1-u)*f2[...,1],1,borderMode=1)
    return cv2.addWeighted(wa,1-u,wb,u,0)
def cam(f,z,cx,cy,rot=0,sharp=.45):   # cx,cy in 1080x1920 space whatever the source size
    k=f.shape[1]/W;h2,w2=H/z/2,W/z/2;cx=np.clip(cx,w2,W-w2);cy=np.clip(cy,h2,H-h2)
    if rot:z*=1+abs(rot)*.03
    M=cv2.getRotationMatrix2D((cx*k,cy*k),rot,z/k);M[0,2]+=540-cx*k;M[1,2]+=960-cy*k
    g=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
    if sharp and z/k>1.3:g=cv2.addWeighted(g,1+sharp,cv2.GaussianBlur(g,(0,0),1.8),-sharp,0)
    return g
e=lambda u:float(np.clip(u,0,1)**2*(3-2*np.clip(u,0,1)));out=lambda u:1-(1-float(np.clip(u,0,1)))**3
rng=np.random.default_rng(7)
gy,gx=np.mgrid[0:480,0:270].astype(np.float32)
def light(f,m):   # multiply by a quarter-size float map
    m=cv2.resize(m.astype(np.float32),(W,H),interpolation=1);m8=np.clip(m*128,0,255).astype(np.uint8);return cv2.multiply(f,cv2.merge([m8]*3),scale=1/128)
vig=1-.42*np.clip(np.hypot((gx-135)/190,(gy-235)/330)-.45,0,1)
# wind: streaks that stream past him; drawn small, blurred, added
ST=rng.random((90,5))
def wind(f,t,k,cx=.5,cy=.42,radial=True):
    if k<=0:return f
    a=np.zeros((480,270),np.uint8)
    for r in ST:
        p=(r[0]+t*(1.6+1.6*r[1]))%1
        if radial:
            th=r[2]*6.283;d0=60+p*330;ln=16+60*p*r[3];q=(np.cos(th),np.sin(th));x0,y0=cx*270+q[0]*d0*.75,cy*480+q[1]*d0;x1,y1=x0+q[0]*ln,y0+q[1]*ln
        else:x0=r[2]*270;x1=x0+(r[3]-.5)*8;y0=520-p*620;y1=y0+30+70*r[4]
        cv2.line(a,(int(x0*8),int(y0*8)),(int(x1*8),int(y1*8)),int(70+130*r[4]),1,cv2.LINE_AA,3)
    a=cv2.GaussianBlur(a,(0,0),.8);a=cv2.resize(a,(W,H),interpolation=1)
    return cv2.add(f,cv2.merge([cv2.convertScaleAbs(a,alpha=v*k) for v in(.55,.75,.95)]))
def shake(t,a):return a*(np.sin(t*41)+.6*np.sin(t*67+1)),a*(np.sin(t*53+2)+.6*np.sin(t*31)),a*.035*np.sin(t*37)
# ---- stills
lum=np.arange(256)/255.
def ramp(st):xs=[s[0] for s in st];return np.stack([np.interp(lum,xs,[s[1][c] for s in st]) for c in range(3)],-1).astype(np.uint8)[:,None]
GOLD=ramp([(0,(8,7,10)),(.25,(26,27,44)),(.5,(52,84,140)),(.75,(105,168,224)),(1,(205,232,250))])
def gold(f,k):g=cv2.cvtColor(f,6);return cv2.addWeighted(cv2.applyColorMap(g,GOLD),k,f,1-k,0)
VX=cv2.imread(P+'still_clip00_v2.png');VX=gold(cv2.convertScaleAbs(VX,alpha=1.25,beta=-14),.85)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def swirl(f,cx,cy,asp,R,ang):
    dx,dy=xx-cx,(yy-cy)/asp;r=np.sqrt(dx*dx+dy*dy);a=ang*np.exp(-(r/R)**2);c,s=np.cos(a),np.sin(a)
    return cv2.remap(f,cx+dx*c-dy*s,cy+(dx*s+dy*c)*asp,1,borderMode=1)
S2=cv2.resize(cv2.imread(P+'still_clip02_v2.png'),(W,H),interpolation=3)
wm=np.zeros((H,W),np.uint8);wm[180:452,548:566]=255;S2=cv2.inpaint(S2,wm,4,cv2.INPAINT_TELEA)
S3=cv2.resize(cv2.imread(P+'still_clip03_v2.png'),(W,H),interpolation=3)
lampm=np.exp(-(((gx-78)/120)**2+((gy-235)/170)**2)*.5);win=np.zeros((480,270));win[5:240,84:238]=1;win=cv2.GaussianBlur(win,(0,0),4)
DU=rng.random((60,4))
def dust(f,t,k,x0=.1,x1=.8,y0=.3,y1=.8):
    a=np.zeros((960,540),np.uint8)
    for r in DU:
        x=x0+(x1-x0)*((r[0]+.02*t*(r[1]-.3)+.01*np.sin(t*.9+r[2]*9))%1);y=y0+(y1-y0)*((r[1]-.025*t*(.4+r[2]))%1);cv2.circle(a,(int(x*540*8),int(y*960*8)),int((.5+1.1*r[3])*8),int(200*(.5+.5*np.sin(t*1.3+r[2]*20))**2),-1,cv2.LINE_AA,3)
    a=cv2.resize(cv2.GaussianBlur(a,(0,0),1),(W,H));return cv2.add(f,cv2.merge([cv2.convertScaleAbs(a,alpha=v*k) for v in(.45,.8,1)]))
def bench(t,on):   # lamp lit still; on=0..1
    m=(.10+.32*win)*(1-on)+on*(.62+.62*lampm);return light(S3,m)
def beat(t,cs,w=.10):return sum(np.exp(-((t-c)/w)**2) for c in cs)
HB=[25.02,25.36,25.86,26.18]
# ---- shots: (start, function)
def s_face0(t):
    x,y,r=shake(t,5+3*t);return wind(cam(clip(1,.05+.42*t),1.95+.16*t,540+x,585+y,r),t,.55,.5,.45)
def s_fall(t):
    u=t-2.1;x,y,r=shake(t,7);z=1.0+1.15*out(u/.55)*.62+.16*u;return wind(cam(clip(2,.95*u),z,575+x,930+y,r+2.5*np.sin(u*1.5)),t,.6,.52,.5)
def s_scream(t):
    u=t-4.0;x,y,r=shake(t,9);return wind(cam(clip(1,1.12+.80*u),1.42+.11*u,535+x,905+y,r-2),t,.6,.5,.45)
def s_vortex(t):
    u=t-5.62;f=swirl(VX,619,990,.52,430,-.55*u);z=1.35+.25*u+.16*u*u;x,y,r=shake(t,6);return wind(cam(f,z,619+x,1000+y,-12*u+r),t,.5,.5,.5)
def s_eyes(t):
    u=t-7.6;x,y,r=shake(t,8);return light(wind(cam(clip(1,3.45+.7*u),1.95+.14*u,545+x,850+y,r+3),t,.4,.5,.45),np.full((480,270),.96))
def s_reach(t):
    u=t-8.75;x,y,r=shake(t,7);return wind(cam(clip(2,2.45+.95*u),1.75+.75*e(u/1.45),585+x,1010+y,r-3+4*u),t,.65,.52,.5)
def s_rig(t):
    u=t-10.2;on=0. if t<10.52 else (1. if t<10.56 or t>10.66 else .25);on=min(1,on) if t<10.7 else 1
    return dust(cam(bench(t,on),1.0+.035*u,560,1010),t,.55*on)
def s_wide(t):
    u=t-12.95;f=cam(clip(3,.15+.9*u),1.12+.05*u,470,1130);fl=1.
    for a,b,v in((14.0,14.06,.35),(14.10,14.15,1.25),(14.17,14.25,.45),(14.36,14.41,.6)):
        if a<=t<b:fl=v
    return dust(light(f,np.full((480,270),fl)),t,.5*fl)
def s_b1(t):u=t-14.95;return cam(clip(3,4.5+.8*u),1.72+.07*u,640,1420,-4+1.5*u)
def s_b2(t):u=t-15.95;return cam(clip(3,7.1+.8*u),1.45+.07*u,430,1330,3-1.5*u)
def s_b3(t):u=t-16.85;return cam(clip(3,8.9+.85*u),1.42+.10*u,400,1450,-2+u)
def s_prof(t):u=t-18.0;return cam(clip(4,.95+.47*u),1.16+.035*u,480,800)
def s_turn(t):u=t-20.45;return cam(clip(4,2.1+.96*u),1.30+.03*u,470+60*e(u/3.5),800)
def s_heart(t):
    u=t-24.8;p=beat(t,HB);f=cam(clip(4,6.55+.45*u),2.45+.05*u+.10*p,610,690);return light(f,vig*(1.02-.0*p)*(1+.16*p)*np.clip(1.25-np.hypot((gx-135)/150,(gy-240)/260)*.55,0,1.2))
def s_tiny(t):
    u=t-26.42;f=swirl(S2,540,1545,.42,330,.55*u);x,y,r=shake(t,5);return wind(cam(f,1.03+.13*out(u/1.6),540+x,820+y,r+1.6*u,0),t,.45,.5,.4)
def s_strap(t):
    u=t-27.95;d=1-.93*e((t-29.35)/.95);p=beat(t,[30.05],.09);f=cam(clip(4,7.9+.4*u),2.12+.08*u+.05*p,620,1450,2);return light(f,vig*(d+.10*p))
def s_lock(t):
    u=t-30.65;return light(cam(clip(4,8.55+.6*u),1.42+.05*u,430,690),vig*min(1,.55+u/.25))
def s_open(t):
    u=t-31.85;return wind(cam(clip(2,3.30+.36*u),1.42-.06*u,590,960,2*np.sin(u)),t,.22,.52,.5)
def s_mem(t):
    u=t-34.2;return dust(cam(bench(t,1),1.95+.10*u,770,1040,-2+1.2*u),t,.5)
def s_look(t):
    u=t-35.5;return cam(clip(4,9.25+.7*u),1.75+1.9*e(u/.5)**2,455,670)
TC=35.93
def s_canopy(t):
    u=t-TC;f=clip(5,.05+1.18*u);f=cam(f,1.02,540,960,0)
    if u<.34:   # the fabric fills: shrink the canopy, let it burst to size
        s=float(.30+.70*out(u/.30)+.10*np.sin(min(1,u/.30)*3.14));dx,dy=xx-540,yy-330;r=np.sqrt((dx/520)**2+(dy/380)**2);w=np.exp(-(r/.85)**4);k=1+(1/s-1)*w;f=cv2.remap(f,540+dx*k,330+dy*k,1,borderMode=1)
    x,y,r=shake(t,16*np.exp(-u/.16));z=1.02+.30*np.exp(-u/.10)+.02*u;f=cam(f,z,540+x,900+y,r)
    fl=np.exp(-u/.05);
    if fl>.03:f=cv2.add(f,tuple([float(v*fl) for v in(60,95,125)]+[0]))
    k=np.clip((t-(END-.2))/.2,0,1)
    if k>0:d=int(H*k*k);g=np.vstack([f,s_face0(0)])[d:d+H];f=cv2.blur(g,(1,161))
    return f
SH=[(0,s_face0),(2.1,s_fall),(4.0,s_scream),(5.62,s_vortex),(7.6,s_eyes),(8.75,s_reach),(10.2,s_rig),(12.95,s_wide),(14.95,s_b1),(15.95,s_b2),(16.85,s_b3),(18.0,s_prof),(20.45,s_turn),(24.8,s_heart),(26.42,s_tiny),(27.95,s_strap),(30.65,s_lock),(31.85,s_open),(34.2,s_mem),(35.5,s_look),(TC,s_canopy)]
GR=[np.clip(rng.normal(0,3.2,(H//2,W//2)),-12,12) for _ in range(6)];GP=[cv2.resize(np.clip(g,0,12).astype(np.uint8),(W,H)) for g in GR];GN=[cv2.resize(np.clip(-g,0,12).astype(np.uint8),(W,H)) for g in GR]
scr=1-.42*np.exp(-((gy-342)/38)**4)*np.exp(-((gx-135)/125)**6)
_m=scr*(.93+.07*vig);SC=np.clip(cv2.resize(np.dstack([_m**1.55,_m**1.2,_m]).astype(np.float32),(W,H))*255,0,255).astype(np.uint8)
def frame(t,n):
    i=max(k for k,s in enumerate(SH) if t>=s[0]-1e-6);f=SH[i][1](t)
    # bridges: sky motion smears into the next sky shot
    for c in(2.1,4.0,5.62,7.6,8.75):
        q=abs(t-c)
        if q<.07:f=cv2.blur(f,(1,int(70*(1-q/.07))|1))
    if 17.72<t<18.0:f=cv2.addWeighted(f,1,cv2.GaussianBlur(cv2.resize(f,(270,480)),(0,0),9).repeat(4,0).repeat(4,1),1.1*(t-17.72)/.28,0)   # lamp gold blooms into daylight
    if 18.0<=t<18.4:k=1-(t-18)/.4;f=cv2.add(f,tuple([float(v*k*k) for v in(14,50,90)]+[0]))
    f=cv2.multiply(f,SC,scale=1/255);j=n%6;m=cv2.merge([GP[j]]*3);f=cv2.subtract(cv2.add(f,m),cv2.merge([GN[j]]*3));return f
if __name__=='__main__':
    a=[float(x) for x in sys.argv[1:]]
    if a:
        S=[cv2.resize(frame(t,int(t*30)),(270,480),interpolation=3) for t in a]
        for s,t in zip(S,a):cv2.putText(s,f'{t:.2f}',(6,20),0,.55,(255,255,255),1)
        while len(S)%9:S.append(S[0]*0)
        cv2.imwrite('p32.jpg',np.vstack([np.hstack(S[i:i+9]) for i in range(0,len(S),9)]))
    else:
        o=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p plate32.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(int(round(END*30))):o.stdin.write(frame(n/30,n).tobytes())
        o.stdin.close();print(o.wait(),n+1)
