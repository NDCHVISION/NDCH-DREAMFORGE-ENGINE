import cv2,numpy as np,subprocess,sys
from tl import END
import pool,grow
cv2.setNumThreads(2);W,H=1080,1920;P='NDCH_039_HEARTWOOD_'
def rd(p):
    c=cv2.VideoCapture(p);o=[]
    while 1:
        k,f=c.read()
        if not k:return o
        o.append(cv2.imencode('.jpg',f,[1,98])[1])
C={1:rd(P+'stem_clip01.mp4'),5:rd(P+'stem_clip05.mp4'),6:rd('preset_clip04.mp4')}
dis=cv2.DISOpticalFlow_create(1);YY,XX=np.mgrid[0:1280,0:720].astype(np.float32);dc={}
def dec(c,i):
    if (c,i) not in dc:
        if len(dc)>6:dc.clear()
        dc[c,i]=cv2.imdecode(C[c][i],1)
    return dc[c,i]
def clip(c,s):
    x=min(max(s*24,0),len(C[c])-1);i=int(x);u=x-i;A=dec(c,i)
    if u<.04 or i+1>=len(C[c]):return A
    B=dec(c,i+1);g=lambda z:cv2.cvtColor(cv2.resize(z,(360,640),interpolation=3),6)
    a,b=g(A),g(B);f1=cv2.resize(dis.calc(a,b,None),(720,1280))*2;f2=cv2.resize(dis.calc(b,a,None),(720,1280))*2
    wa=cv2.remap(A,XX-u*f1[...,0],YY-u*f1[...,1],1,borderMode=1);wb=cv2.remap(B,XX-(1-u)*f2[...,0],YY-(1-u)*f2[...,1],1,borderMode=1)
    return cv2.addWeighted(wa,1-u,wb,u,0)
def cam(f,z,cx,cy,rot=0,sharp=.45):
    k=f.shape[1]/W;h2,w2=H/z/2,W/z/2;cx=np.clip(cx,w2,W-w2);cy=np.clip(cy,h2,H-h2)
    if rot:z*=1+abs(rot)*.03
    M=cv2.getRotationMatrix2D((cx*k,cy*k),rot,z/k);M[0,2]+=540-cx*k;M[1,2]+=960-cy*k
    g=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
    if sharp and z/k>1.3:g=cv2.addWeighted(g,1+sharp,cv2.GaussianBlur(g,(0,0),1.8),-sharp,0)
    return g
e=lambda u:float(np.clip(u,0,1)**2*(3-2*np.clip(u,0,1)));out=lambda u:1-(1-float(np.clip(u,0,1)))**3
rng=np.random.default_rng(7);gy,gx=np.mgrid[0:480,0:270].astype(np.float32);yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def light(f,m):
    m=cv2.resize(m.astype(np.float32),(W,H),interpolation=1) if m.shape!=(H,W) else m.astype(np.float32);m8=np.clip(m*100,0,255).astype(np.uint8);return cv2.multiply(f,cv2.merge([m8]*3),scale=1/100)
vig=1-.45*np.clip(np.hypot((gx-135)/190,(gy-235)/330)-.45,0,1)
# rain drawn in code for the shots made from stills: gold, back-lit, on three depths
RN=rng.random((150,5))
def rain(f,t,k=1.,x0=0.,x1=1.,slant=.05):
    a=np.zeros((960,540),np.uint8)
    for r in RN:
        d=r[4];sp=1.5+1.7*d;p=(r[0]+t*sp)%1.25-.12;x=(x0+(x1-x0)*r[1]+slant*p)*540;ln=(18+54*d);y=p*960
        cv2.line(a,(int(x*8),int(y*8)),(int((x-slant*ln*.55)*8),int((y-ln)*8)),int(40+110*d*d),1,cv2.LINE_AA,3)
    a=cv2.resize(cv2.GaussianBlur(a,(0,0),.7),(W,H),interpolation=1);return cv2.add(f,cv2.merge([cv2.convertScaleAbs(a,alpha=v*k) for v in(.42,.68,.95)]))
# ---- pool: every drop is a real time, so the sound can land on it
HITS=[(1.50,560,860,1.15),(2.62,430,1130,1.1),(3.28,690,660,1.1)]
t=3.78;gap=.40;i=0;PTS=[(560,900),(380,760),(720,1010),(500,1210),(660,620),(330,980),(800,820),(560,1060),(450,600),(700,1180),(600,760),(380,1130)]
DR=[]
while t<6.72:
    x,y=PTS[i%12];DR.append((t,x+37*(i//12)%60-20,y+(53*(i//12))%70-30,1.0));t+=gap;gap=max(.075,gap*.865);i+=1
HITS+=DR;LAST=[(8.98,560,900,1.2),(10.55,600,985,.55),(11.75,610,1040,.32)];MATCH=(14.58,540,900,1.5)
ALLH=HITS+LAST
def wat(t,hs,dim=1.):
    f=pool.water([(x,y,t-h,a) for h,x,y,a in hs if 0<=t-h<2.6]);return light(f,np.full((480,270),dim)) if dim!=1 else f
# ---- growth rings
R3=cv2.resize(cv2.imread('NDCH_039_clip03.jpg'),(W,H));RCX,RCY=540,955
rr=np.sqrt(((xx-RCX)*1.0)**2+((yy-RCY)*.985)**2);ang=np.arctan2(yy-RCY,xx-RCX);wob=rr*(1+.022*np.sin(ang*3+1)*np.clip(rr/200,0,1)+.012*np.sin(ang*5+2)*np.clip(rr/200,0,1))
grain=cv2.cvtColor(R3,6).astype(np.float32);grain=np.clip((cv2.GaussianBlur(grain,(0,0),9)-cv2.GaussianBlur(grain,(0,0),1))/14+.35,0,1.6)   # brightest in the dark lines between rings
KN=[17.55+.42*k for k in range(7)];RK=[34,78,128,186,254,334,424]
def ember(f,t):
    g=np.zeros((H,W),np.float32)
    for h,r in zip(KN,RK):
        a=t-h
        if a<0:continue
        g+=np.exp(-((wob-r)/(9+.022*r))**2)*(.24+.66*np.exp(-a/.34))
    g*=grain;return cv2.add(f,np.clip(np.dstack([g*14,g*62,g*150]),0,255).astype(np.uint8))
# ---- the ring in the leaves at his feet (clip 5)
FT=[None]
def ground(f,t,cx,cy,z):
    a=t-30.95
    if a<=0:return f
    R=330*out(a/1.5);dx=(xx-cx)/1.0;dy=(yy-cy)/.20;d=np.sqrt(dx*dx+dy*dy);w=10+R*.05
    b=np.exp(-((d-R)/w)**2)*(yy>cy-R*.2-20);l=cv2.cvtColor(f,6).astype(np.float32);tex=np.clip((l-6)/34,0,1.7)
    b*=tex*(.50+.62*np.exp(-a/.6))*(1-np.exp(-((xx-cx)/62)**4)*(yy<cy+6));return cv2.add(f,np.clip(np.dstack([b*26,b*98,b*190]),0,255).astype(np.uint8))
# ---- shots
def s_eye0(t):return cam(clip(1,3.55+.75*t),1.62+.20*t,520,690)
def s_hit1(t):u=t-1.42;return cam(wat(t,HITS),2.0+.16*u,560,880,-3+3*u)
def s_hit2(t):u=t-2.58;return cam(wat(t,HITS),2.5+.2*u,430,1110,4)
def s_eye1(t):u=t-2.95;return cam(clip(1,4.45+.5*u),2.5+.2*u,600,640)
def s_hit3(t):u=t-3.24;return cam(wat(t,HITS,.74),2.6+.2*u,700,740,-5)
def s_pile(t):u=(t-3.72)/3.1;return cam(wat(t,HITS),1.06+1.5*u*u+.25*u,555,900,-7*u*u)
def s_eye2(t):u=t-6.82;return light(cam(clip(1,4.0+.42*u),1.98+.05*u,500,640),vig*.98)
def s_last(t):u=t-8.9;return light(cam(wat(t,LAST),1.55+.06*u,555,930),vig*.82)
def s_sink(t):
    u=(t-10.1)/3.6;f=cam(wat(t,LAST,.95),1.61+.50*u,555+45*u,930+120*u,8*u*u);return light(f,vig*(.88-.30*e((u-.30)/.70)))
def nored(f):   # a red speck of light through his ear
    b,g,r=[x.astype(np.int16) for x in cv2.split(f)];k=((r-g>70)&(g<95)&(XX<230)).astype(np.float32);k=cv2.GaussianBlur(cv2.dilate(k,np.ones((9,9))),(0,0),4)[...,None];d=np.dstack([b*.9,g*.9,g*1.35]).astype(np.float32);return np.clip(f*(1-k)+d*k,0,255).astype(np.uint8)
def s_src(t):u=t-12.38;return light(cam(nored(clip(1,4.35+.40*u)),1.92+.10*u,345,640),vig*np.interp(u,[0,1.34],[.72,.95]))
def s_face(t):u=t-13.72;return light(cam(clip(1,.9+.8*u),1.10+.06*u,500,800),np.full((480,270),1.04))
def s_match(t):
    f=wat(t,[MATCH],.9);return cam(f,1.5+.5*(t-14.86),540,900+(-0),0)
def s_rings(t):
    u=t-15.2;f=cam(R3,1.10+.07*u+.24*np.exp(-u/.075),RCX+9*np.exp(-u/.10)*np.sin(u*95),RCY+11*np.exp(-u/.10)*np.cos(u*80),-2*u*.5);return light(rain(f,t,.35),vig*(1.18+.5*np.exp(-u/.12)))
def s_deep(t):
    u=t-17.3;f=ember(R3,t);return light(cam(f,1.25+.30*u+.055*u*u,RCX,RCY,-2.1-3.4*u*.6),vig*(1.05-.10*u/3.2))
def s_walk(t):
    u=t-20.5;f=clip(6,.35+.80*u);f=pool.grade(f)/255;f=np.clip((f**1.38)*np.array([.80,1.0,1.16],np.float32)*1.22,0,1);f=(f*255).astype(np.uint8);f=cam(f,1.42+.03*u,470+52*u,560+8*u);m=np.interp(gx,[0,150,270],[1.0,.92,.50]);return light(f,m*vig*1.0)
def lapse(t):   # years going past: slow swings of low sun, never a flash
    k=e((t-26.4)/.4)*(1-e((t-28.6)/.5));s=np.sin(2*np.pi*1.15*(t-26.4));c=135+120*s;return 1+k*(.34*np.exp(-((gx-c)/95)**2)-.16)
def s_rail(t):
    u=t-23.25;v=e(u/2.95);f=cam(G0,1.34+.05*u,330+420*v,900+20*v);return light(rain(f,t,.8),vig*1.42)
def s_grow(t):
    u=t-26.2;p=float(np.clip((t-26.22)/2.42,0,1));p=.62*p+.38*p*p*(3-2*p);f=grow.grow(p);z=1.4875+.36*e(u/2.7)+.035*max(0,u-2.0);sh=1.6*np.sin(np.pi*p);f=cam(f,z,746+sh*np.sin(t*47)-22*e(u/3),920+sh*np.sin(t*39+1))
    b=e((t-28.0)/1.1);m=vig*1.42*lapse(t)*(1+b*.38*np.exp(-(((gx-120)/110)**2+((gy-235)/120)**2)));return light(rain(f,t,.8*(1-.3*b)),m)
def s_oak(t):
    t-=.8
    u=t-29.3;z=1.22-.17*e(u/4.0);cx,cy=470,1010
    f=clip(5,.05+.5*min(u,5.2));k=0
    f=cam(f,1.0,540,960,0,0);pass
    q=np.clip((t-33.95)/.62,0,1);z2=z+4.2*q**2.4;f=cam(f,z2,cx+(FEET[0]-cx)*min(1,q*2.2),cy+(FEET[1]-470-cy)*min(1,q*2.2));g=e((t-30.9)/1.8);f=light(f,vig*(1.02+.10*g)*(1+.42*g*np.exp(-(((gx-120)/75)**2+((gy-330)/110)**2)))*(1-e((q-.40)/.60)))
    return f
FEET=(330,1762)
G0=grow.grow(0)
SH=[(0,s_eye0),(1.42,s_hit1),(2.58,s_hit2),(2.95,s_eye1),(3.24,s_hit3),(3.72,s_pile),(6.82,s_eye2),(8.9,s_last),(10.1,s_sink),(12.38,s_src),(13.72,s_face),(14.86,s_match),(15.2,s_rings),(17.3,s_deep),(20.5,s_walk),(23.25,s_rail),(26.2,s_grow),(30.1,s_oak)]
GR=[np.clip(rng.normal(0,3.0,(H//2,W//2)),-12,12) for _ in range(6)];GP=[cv2.resize(np.clip(g,0,12).astype(np.uint8),(W,H)) for g in GR];GN=[cv2.resize(np.clip(-g,0,12).astype(np.uint8),(W,H)) for g in GR]
scr=1-.56*np.exp(-((gy-383)/44)**4)*np.exp(-((gx-135)/125)**6);SC=np.clip(cv2.resize((scr*(.93+.07*vig)).astype(np.float32),(W,H))*255,0,255).astype(np.uint8);SC=cv2.merge([SC]*3)
def frame(t,n):
    i=max(k for k,s in enumerate(SH) if t>=s[0]-1e-6);f=SH[i][1](t)
    if 15.2-1e-6<=t<15.2+3/30:   # five-frame snap, ripple to wood
        k=(t-15.2)*30/3;o=s_match(t);f=cv2.addWeighted(f,.35+.65*k,o,.65*(1-k),0)
    f=cv2.multiply(f,SC,scale=1/255);j=n%6;return cv2.subtract(cv2.add(f,cv2.merge([GP[j]]*3)),cv2.merge([GN[j]]*3))
if __name__=='__main__':
    a=[float(x) for x in sys.argv[1:]]
    if a:
        S=[cv2.resize(frame(t,int(t*30)),(270,480),interpolation=3) for t in a]
        for s,t in zip(S,a):cv2.putText(s,f'{t:.2f}',(6,20),0,.55,(255,255,255),1)
        while len(S)%8:S.append(S[0]*0)
        cv2.imwrite('p33.jpg',np.vstack([np.hstack(S[i:i+8]) for i in range(0,len(S),8)]))
    else:
        o=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p plate33.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(int(round(END*30))):o.stdin.write(frame(n/30,n).tobytes())
        o.stdin.close();print(o.wait(),n+1)
