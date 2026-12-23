# 036 SOUNDING, full cut: every ring is placed in 3D (depth per clip) and fired by a real footfall or click
import cv2,numpy as np,subprocess,sys,json
sys.path.insert(0,'cave')
W,H,FPS=1080,1920,30
END=30.4
GOLD=np.float32([.27,.66,1.0]);BONE=np.float32([.74,.92,1.0])
def rd(p):
    c=cv2.VideoCapture(p);o=[]
    while 1:
        k,f=c.read()
        if not k:return o
        o.append(f)
dis=cv2.DISOpticalFlow_create(1);gx,gy=np.meshgrid(np.arange(480,dtype=np.float32),np.arange(832,dtype=np.float32))
sm=lambda u:(lambda u:u*u*(3-2*u))(np.clip(u,0,1))
class Clip:
    def __init__(s,f,key,mat=None):
        s.F=rd(f);s.c={};z=np.load(f'geo/{key}.npz');d=np.median(z['d'],0);s.M=np.load(f'mat/{mat}.npy') if mat else None;d=s.clean(d) if mat else d;d=cv2.GaussianBlur(d,(0,0),1.5);d=(d-d.min())/np.ptp(d);s.z=1/(.075+.925*d)
        f0=.5*832/np.tan(np.radians(27));s.P=np.dstack([(gx-240)/f0*s.z,(gy-416)/f0*s.z,s.z]).astype(np.float32)
    def clean(s,d):   # remove her from the depth map: rock only
        u=cv2.dilate((s.M.max(0)>40).astype(np.uint8),np.ones((17,17),np.uint8));lo,hi=d.min(),d.max();q=cv2.resize(((d-lo)/(hi-lo)*65535).astype(np.float32),(240,416));v=cv2.resize(u,(240,416),interpolation=0)>0
        n=np.arange(240)
        for y in range(416):
            k=~v[y]
            if v[y].any() and k.any():q[y,v[y]]=np.interp(n[v[y]],n[k],q[y,k])
        q=np.where(v,cv2.GaussianBlur(q,(0,0),5),q);return np.where(u>0,cv2.resize(q,(480,832))/65535*(hi-lo)+lo,d)
    def at(s,q):
        q=float(np.clip(q,0,len(s.F)-1.001));i=int(q);t=q-i;a,b=s.F[i],s.F[i+1]
        if i not in s.c:
            s.c={i:(dis.calc(cv2.cvtColor(a,6),cv2.cvtColor(b,6),None),dis.calc(cv2.cvtColor(b,6),cv2.cvtColor(a,6),None))}
        f,g=s.c[i];x=cv2.remap(a,gx-f[...,0]*t,gy-f[...,1]*t,1);y=cv2.remap(b,gx-g[...,0]*(1-t),gy-g[...,1]*(1-t),1);o=cv2.addWeighted(x,1-t,y,t,0)
        m=None if s.M is None else cv2.addWeighted(s.M[i],1-t,s.M[i+1],t,0).astype(np.float32)/255
        return o,m
    def foot(s,q):
        m=s.M[int(np.clip(round(q),0,80))];ys,xs=np.where(m>150);y=int(min(np.percentile(ys,99.3),831));x=int(np.median(xs[ys>y-25]));return s.src(x,y)
    def src(s,x,y):return s.P[int(y),int(x)].copy()
ab=Clip('new2/ab_sounding_above_clip_take2.mp4','above','above');nar=Clip('new2/sounding_narrows_clip_take2.mp4','nar','nar');way=Clip('new2/sounding_way_out_clip_take2.mp4','way','way')
f1=Clip('raw/sounding_clip01_r2_take1.mp4','f1');f2=Clip('raw/sounding_clip01_r2_take2.mp4','f2')
def rings(c,ev,t,D=None):
    """soft wavefront E, light left behind it A; ev: (time, source xyz, gain, speed, life)"""
    E=np.zeros((832,480),np.float32);A=E.copy()
    for t0,S,g,sp,life in ev:
        s=t-t0
        if s<0 or s>life:continue
        d=np.linalg.norm(c.P-S,axis=2);r=sp*s**.9;w=.05*sp+.045*r;fd=g*(1-s/life)**1.3*min(1,s/.04)
        E=np.maximum(E,np.exp(-np.minimum(((d-r)/w)**2,60))*fd);A=np.maximum(A,np.exp(-np.clip(r-d,0,None)/(.55*sp+.35*r))/(1+np.exp(np.clip((d-r)/(w*.6),-50,50)))*fd)
    return E,A
def grade(x,s=.6,tint=(.98,.95,.93)):l=x.mean(2,keepdims=True);return (l+(x-l)*s)*np.float32(tint)
def light(x,m,E,A,amb,gain=2.3,front=1.,rim=.8,shield=.85,pw=0.):
    """x: plate 0-1. The rock is only as bright as the sound makes it; she stays a shape with a lit edge."""
    l=x.mean(2,keepdims=True);pool=np.clip((l-.40)/.14,0,1)*pw;tex=np.clip(l*2.6,0,1.4)**.85*(1-pool*(.62-.55*np.clip(E,0,1)[...,None]));k=np.clip(E,0,1)[...,None]
    Lm=(A*.75+E*1.5*front)[...,None]
    if m is not None:
        back=cv2.GaussianBlur(E+.5*A,(0,0),16);inn=cv2.GaussianBlur(m,(0,0),2.6);edge=np.clip(m*(1-inn)*2.4,0,1);Lm=Lm*(1-shield*m[...,None])
    o=x*amb+tex*Lm*gain*.5*(GOLD*(1-.4*k)+BONE*.4*k)
    if m is not None:o=o+(edge*back*rim)[...,None]*GOLD*.9
    return o
def cam(x,z,cx,cy):
    w,h=480/z,832/z;a=np.clip(cx*480-w/2,0,480-w);b=np.clip(cy*832-h/2,0,832-h)
    # 480x832 -> cover 1080x1920 (scale 2.308, trims a sliver of width)
    s=2.3077*z;ox=(1080-480*2.3077)/2
    return cv2.warpAffine(x,np.float32([[s,0,-a*s+(ox if z<1.02 else 0)],[0,s,-b*s]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
yy,xx=np.mgrid[0:832,0:480].astype(np.float32)
def spot(cx,cy,rx,ry):return np.exp(-(((xx-cx*480)/(rx*480))**2+((yy-cy*832)/(ry*832))**2))
fp=[np.float32]
# ---------- shots: (start, end, fn) ----------
STEPS=[];CL=[14.12,24.28]      # clicks
def steps(clip,T0,s0,rate,con,g,sp,life,lo=-9,hi=99):
    o=[]
    for c in con:
        t=T0+(c-s0)/(16*rate)
        if lo<=t<=hi:o.append((t,clip.foot(c),g,sp,life));STEPS.append(round(t,3))
    return o
ABC=[0,14,32,45,58,70]
evA=steps(ab,0,3.,1.03,ABC,1.0,1.5,2.6,hi=3.85);evA=[(t,S,(1.5 if abs(t-2.55)<.12 else .95),(2.4 if abs(t-2.55)<.12 else 1.5),2.8) for t,S,g,sp,l in evA]
def A(t):
    x,m=ab.at(3.+16*1.03*t);x=grade(x.astype(np.float32)/255);x=np.minimum(x,.62+.2*(x-.62));E,Af=rings(ab,evA,t);o=light(x,m,E,Af,.20,2.5,pw=1.)
    q=sm((t-2.45)/1.1);z=1.85-.85*q+.05*t*(1-q);return cam(o,z,.5,.44+.06*q)
def face(c,q,lev,warm,z,cx,cy,E=None,Af=None):
    x,_=c.at(q);x=x.astype(np.float32)/255;l=x.mean(2,keepdims=True);b=grade(x,.55,(1.,.95,.92))*lev
    if warm>0:b=b+x*np.float32([.55,.95,1.35])*warm
    if E is not None:tex=np.clip(l*2.,0,1.2);b=b+(x*np.float32([.62,1.0,1.35])*1.05+tex*.10*GOLD)*(Af*.85+E*.75)[...,None]
    return cam(b,z,cx,cy)
def B1(t):u=t-3.85;return face(f1,42+u*10,1.02-.16*u/2.4,0,1.22+.05*u,.49,.565)
def B2(t):
    u=t-6.25;w=.46*np.exp(-((t-7.55)/.42)**2)*(1+.12*np.sin(t*41))*(t<8.6);d=1-.62*sm((t-7.9)/1.5)
    return face(f2,44+u*9,.80*d,w,1.62+.05*u,.48,.535)
mth=f2.src(236,470);mth[2]-=.25;m1=f1.src(232,470);m1[2]-=.25
def C2(t):
    u=t-12.9;E,Af=rings(f2,[(CL[0],mth,1.3,2.6,1.6)],t);return face(f2,1+u*14.6,.62,0,1.32+.06*u,.47,.50,E,Af)
def F(t):
    u=t-23.;E,Af=rings(f1,[(CL[1],m1,1.3,2.6,1.6)],t);return face(f1,19.5+u*7,.66,0,1.40+.05*u,.47,.505,E,Af)
evD=steps(nar,17.25,42.3,1.1,[45,75],1.25,1.9,2.2)
def D(t):
    x,m=nar.at(42.3+16*1.1*(t-17.25));x=grade(x.astype(np.float32)/255,.55);x=x*(1-.72*spot(.48,.10,.15,.17))[...,None];E,Af=rings(nar,evD,t);return cam(light(x,m,E,Af,.30,2.7),1.14+.05*(t-17.25),.5,.62)
evE=steps(ab,19.4,11.9,.95,ABC,1.15,1.7,3.2)
TR=[(c,*([None]*0)) for c in ABC]
def footpx(c):
    m=ab.M[int(np.clip(round(c),0,80))];ys,xs=np.where(m>150);y=np.percentile(ys,98);return float(np.median(xs[ys>y-25])),float(y)
_f=[(c,)+footpx(c) for c in ABC];_dx=(_f[0][1]-_f[2][1])/32;_dy=(_f[0][2]-_f[2][2])/32
TRAIL=[(c,x+(17 if i%2 else -17),y) for i,(c,x,y) in enumerate(_f)]+[(-14.*k,_f[0][1]+_dx*14*k+(17 if k%2==0 else -17),_f[0][2]+_dy*14*k) for k in (1,2,3,4,5)]
def Emap(t):
    q=11.9+16*.95*(t-19.4);x,m=ab.at(q);g8=cv2.cvtColor(x,6);bright=cv2.GaussianBlur(cv2.dilate((g8>120).astype(np.uint8)*255,np.ones((13,13),np.uint8)),(0,0),4).astype(np.float32)/255
    x=grade(x.astype(np.float32)/255);x=np.minimum(x,.50+.15*(x-.50));E,Af=rings(ab,evE,t);o=light(x,m,E,Af,.17,2.3,pw=1.)
    lines=cv2.morphologyEx(cv2.GaussianBlur(g8,(0,0),1),cv2.MORPH_BLACKHAT,np.ones((9,9),np.uint8)).astype(np.float32);lines=np.clip((lines-10)/26,0,1)*(1-bright)
    # the map: every footfall leaves its rings on the stone, and the stone carries them back behind her
    K=np.zeros((832,480),np.float32)
    for c,fx_,fy_ in TRAIL:
        age=(q-c)/15.2
        if age<0:continue
        px,py=fx_,fy_+2.0*(q-c);per=.62+.38*(py/832);e=np.hypot((xx-px),(yy-py)/.62)/per
        for j,R in enumerate((13,34,78)):
            g=sm((age-.10-.16*j)/.18);K=np.maximum(K,np.exp(-((e-R*(.75+.25*g))/1.25)**2)*g*(1.,.42,.26)[j]*np.exp(-age/9))
    fy=np.where(m>.5)[0];fy=fy.max() if len(fy) else 520;behind=1/(1+np.exp(-(yy-fy+40)/14));K=K*(.35+1.1*np.clip(x.mean(2)*2.4,0,1))*(1-m)*(.45+.55*sm((t-19.5)/1.0))+lines*.30*behind*(1-m)
    K=K*1.45;o=o+K[...,None]*(GOLD*.95+BONE*.2);o=o+.75*cv2.GaussianBlur(K,(0,0),5)[...,None]*GOLD
    return cam(o,1.20-.15*sm((t-19.4)/3.6),.5,.56-.05*sm((t-19.4)/3.6))
evG=steps(way,24.45,.8,1.2,[21,48,72],1.0,2.6,2.2)
def G(t):
    x,m=way.at(.8+16*1.2*(t-24.45));x=grade(x.astype(np.float32)/255,.88,(1,1,1));ev=[(CL[1],way.foot(2),1.4,4.2,2.4)]+evG;E,Af=rings(way,ev,t);u=sm((t-24.5)/2.3);sky=cv2.GaussianBlur(np.clip((x[...,1]-.62)/.2,0,1),(0,0),5);E=E*(1-sky);Af=Af*(1-sky);am=(.40+.57*u);am=(am+(1-am)*.62*sky)[...,None]
    return cam(light(x,m,E,Af,am,1.9,1,.5)*(1-.0*sky[...,None])*(1+sky[...,None]*(np.float32([.72,.95,1.06])-1)),1.02+.045*(t-24.45),.5,.46)
def H_(t):
    u=t-27.3;w=.42*sm(u/.5)*(1-.9*sm((t-29.0)/1.0));lev=.72*(1-.88*sm((t-28.9)/1.1));m=f1.src(120,500);m[2]-=.6
    x=face(f1,50+u*8,lev,w,1.28+.035*u,.49,.56);q=sm((t-29.75)/.3)
    return x if q<=0 else x*(1-q)+A(t-END)*q
from comp import load,shot as cshot
cc={}
def cave(q):
    k=int(q//3)*3;k=min(k,135);u=(q-k)/3
    for j in [j for j in cc if (j[0] if isinstance(j,tuple) else j) not in (k,k+3)]:cc.pop(j)
    for i in (k,k+3):
        if i not in cc:
            cc[i]=load(i)
    a,b=cc[k],cc[k+3]
    if (k,'f') not in cc:
        g=lambda c:cv2.convertScaleAbs(np.clip(c.mean(2)/(1+c.mean(2))*255,0,255)[::2,::2]);cc[(k,'f')]=(dis.calc(g(a[0]),g(b[0]),None),dis.calc(g(b[0]),g(a[0]),None))
    f,h=[cv2.resize(v,(720,1280))*2 for v in cc[(k,'f')]];X,Y=np.meshgrid(np.arange(720,dtype=np.float32),np.arange(1280,dtype=np.float32))
    ca=cv2.remap(a[0],X-f[...,0]*u,Y-f[...,1]*u,1,borderMode=1);cb=cv2.remap(b[0],X-h[...,0]*(1-u),Y-h[...,1]*(1-u),1,borderMode=1);pa=cv2.remap(a[1],X-f[...,0]*u,Y-f[...,1]*u,0,borderMode=1);pb=cv2.remap(b[1],X-h[...,0]*(1-u),Y-h[...,1]*(1-u),0,borderMode=1)
    return ca*(1-u)+cb*u,pa*(1-u)+pb*u
def stepsC(T0,s0,lo,hi):
    o=[]
    for c in (12,45,75):
        t=T0+(c-s0)/(16*1.35)
        if lo<=t<=hi:o.append(t);STEPS.append(round(t,3))
    return o
def W0(t):   # she stands still; the last of her own light dies on the far rock
    u=t-5.0;c,p=cave(3.);x=cshot(c,p,3.,[(-1.35-u*0,1.25*np.exp(-u/.75),12.5,1)] if False else [(-1.55-u,.62*(1-sm(u/1.3))+.02,12.5,1)],27.,amb=.040,raw=True);z=1.16+.10*u;M=np.float32([[z,0,540*(1-z)],[0,z,1010*(1-z)]]);return cv2.warpAffine(x,M,(W,H),flags=cv2.INTER_CUBIC)
sC1=stepsC(9.85,6,9.8,12.9);sC3=stepsC(14.25,6,14.2,17.2)
def C1(t):
    q=(t-9.85)*30;c,p=cave(q);return cshot(c,p,q,[((a-9.85),.85,5.,0) for a in sC1],6+16*1.35*(t-9.85),amb=.046,raw=True)
def C3(t):
    q=24+(t-14.25)*30;c,p=cave(q);b=24/30-14.25;return cshot(c,p,q,[(CL[0]+b,1.15,12.5,1)]+[(a+b,.42,6.,0) for a in sC3],6+16*1.35*(t-14.25),amb=.010,raw=True)
SH=[(0,3.85,A),(3.85,5.0,B1),(5.0,6.25,W0),(6.25,9.85,B2),(9.85,12.9,C1),(12.9,14.25,C2),(14.25,17.25,C3),(17.25,19.4,D),(19.4,23.0,Emap),(23.0,24.45,F),(24.45,27.3,G),(27.3,END+1,H_)]
STEPS=sorted(set(s for s in STEPS if -.3<=s<END and not (3.85<s<9.8) and not s>27.3 and not 18.6<s<18.65))
json.dump(dict(steps=STEPS,clicks=CL,cuts=[a for a,_,_ in SH]),open('marks.json','w'))
rng=np.random.default_rng(1);GR=[cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),.8)*.016 for _ in range(6)]
def frame(n):
    t=n/FPS;fn=next(f for a,b,f in SH if a<=t<b);x=np.clip(fn(t),0,None)
    # one glow and one tone curve for every shot, so the cave is one place
    s=cv2.resize(x,(W//4,H//4),interpolation=cv2.INTER_AREA);x=x+.16*cv2.resize(cv2.GaussianBlur(np.clip(s-.45,0,2),(0,0),12),(W,H))
    for a in STEPS+CL:      # weight: the frame drops a hair on each footfall
        d=t-a
        if 0<=d<.5:
            k=np.exp(-d/.11)*np.cos(d*18)*(.0045 if a in STEPS else .003);z=1.012;x=cv2.warpAffine(x,np.float32([[z,0,-(z-1)*W/2],[0,z,-(z-1)*H/2+k*H]]),(W,H),borderMode=cv2.BORDER_REPLICATE);break
    x=np.where(x>.75,.75+.25*np.tanh((x-.75)/.25),x)+GR[n%6][...,None]*(.4+x.mean(2,keepdims=True))
    return np.clip(x*255+.5,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='snap':
        for i in range(0,len(sys.argv[3:]),8):pass
        fr=[]
        for s in sys.argv[3:]:
            f=cv2.resize(frame(round(float(s)*30)),(270,480),interpolation=3);cv2.putText(f,s,(5,18),0,.5,(255,255,255),1);fr.append(f)
        while len(fr)%8:fr.append(fr[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(fr[i:i+8]) for i in range(0,len(fr),8)]))
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]);p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset veryfast -crf 11 -pix_fmt yuv420p {sys.argv[1]}'.split(),stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(frame(n).tobytes())
        p.stdin.close();p.wait()
