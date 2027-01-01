# S7 slide III from 2.6 s: a crow steps in for a fig, Anansi's leg comes down across its beak, the crow backs off with nothing
import cv2,numpy as np,subprocess,shutil,os
R='/home/claude/work/recall7/';H,W=1920,1280
cl=cv2.imread('clean3.png').astype(np.float32);load=lambda n:(lambda a:np.dstack([a[...,:3]*(a[...,3:]/255.),a[...,3]/255.]).astype(np.float32))(cv2.imread(n,-1).astype(np.float32))
CR,LG=load('crow.png'),load('figleg.png');ez=lambda x:(lambda x:x*x*(3-2*x))(min(max(x,0),1))
U,V=np.meshgrid(np.arange(1080,dtype=np.float32),np.arange(1920,dtype=np.float32));yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
KN=np.array([846.,862.]);CF=np.array([204.,358.]);SC=.80
T0,CUT,SLAM,HIT=2.6,5.2,3.86,4.02
rng=np.random.default_rng(6);mot=np.c_[rng.uniform(0,1080,40),rng.uniform(0,1920,40),rng.uniform(1.,2.2,40),rng.uniform(-10,10,40),rng.uniform(-22,-6,40)]
fea=[(rng.uniform(-30,60),rng.uniform(-90,-20),rng.uniform(-170,40),rng.uniform(-260,-60),rng.uniform(0,6.28),rng.uniform(-6,6),rng.uniform(16,30)) for _ in range(7)]
bodyw=np.clip(1.4-np.hypot((xx-655)/1.05,yy-650)/230,0,1);bodyw=bodyw*bodyw*(3-2*bodyw);fw=np.exp(-((xx-720)/220)**4-((yy-470)/110)**4)
def leg(t):                                                            # degrees at the knee: lifts, comes down, trembles, holds
    if t<SLAM-.34: return 0
    if t<SLAM: return -15*ez((t-SLAM+.34)/.34)
    if t<HIT: return -15+60*((t-SLAM)/(HIT-SLAM))**1.6
    return 45+2.6*np.exp(-(t-HIT)*9)*np.sin((t-HIT)*46)
def crow(t):                                                           # foot x, foot y, lean (deg)
    e=ez((t-2.80)/.36);h=np.sin(np.pi*min(max((t-2.80)/.36,0),1));x=398+192*e;y=964+130*e-46*h;lean=24*ez((t-3.34)/.32)+2.5*np.sin(t*7)*(t<3.3)-8*h
    if t>HIT-.03: u=t-HIT+.03;e=ez(u/.34);h=np.sin(np.pi*min(u/.34,1));x+=-192*e;y+=-130*e-52*h;lean=lean*(1-ez(u/.1))-20*h+12*ez((u-.8)/.5)+1.2*np.sin(t*5)
    return x,y,lean
def warp(spr,piv,at,ang,sc,cam):
    cx,cy,z=cam;a=np.radians(ang);K=sc*z;A=K*np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]);o=np.array([(at[0]-cx)*z+540,(at[1]-cy)*z+960])
    return cv2.warpAffine(spr,np.float32(np.c_[A,o-A@piv]),(1080,1920),flags=cv2.INTER_CUBIC,borderValue=0)
def cam(t):
    if t<CUT: v=(t-T0)/(CUT-T0);z,cx,cy=1.50+.10*v,672+14*v,1050+4*v
    else: v=(t-CUT)/2.4;z,cx,cy=2.5-.16*v,455+14*v,930+4*v             # close on the crow left with nothing, the leg between it and the fig
    if HIT<=t<HIT+.5: u=t-HIT;cy+=9*np.exp(-u*9)*np.sin(u*60);z*=1+.03*np.exp(-u*7)
    hw,hh=540/z,960/z;return min(max(cx,hw),W-hw),min(max(cy,hh),H-hh),z
def over(f,s): a=np.clip(s[...,3:],0,1);return f*(1-a)+np.clip(np.minimum(s[...,:3],255*a),0,255)
def shade(f,k): return f*np.power(np.clip(1-k,0,1)[...,None],np.array([3.2,1.55,.95],np.float32))      # a warm shadow, so gold never turns grey
def frame(t):
    c=cam(t);cx,cy,z=c;mx=((U-540)/z+cx).astype(np.float32);my=((V-960)/z+cy).astype(np.float32);b=cv2.remap(bodyw,mx,my,1);q=cv2.remap(fw,mx,my,1);j=8*np.exp(-max(t-HIT,0)*8)*np.sin((t-HIT)*38)*(t>HIT)
    sh_=ez((t-SLAM+.34)/.3)*10
    dy=(3.2*np.sin(t*2.6)+j+sh_)*b;dx=(sh_*.6)*b+2.6*np.sin(t*5.2+mx/26)*q
    f=cv2.remap(cl,(mx-dx).astype(np.float32),(my-dy).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    x,y,ln=crow(t)
    sx,sy=(x-10-cx)*z+540,(y+6-cy)*z+960;f=shade(f,.6*np.exp(-((U-sx)/(118*z*.8))**2-((V-sy)/(20*z*.8))**2))   # its shadow on the bark
    n=5 if abs(t-HIT-.08)<.2 or 2.78<t<3.18 else 1;s=0
    for k in range(n): X=crow(t+(k-(n-1)/2)*.004);s=s+warp(CR,CF,(X[0],X[1]),X[2],SC,c)
    s=s/n;s[...,:3]*=.93;f=over(f,s)
    n=9 if SLAM-.02<t<HIT+.03 else 1;s=0
    for k in range(n): s=s+warp(LG,KN,KN+[0,sh_*.25],leg(min(t,9)+(k-(n-1)/2)*.0032),1,c)
    s=s/n;a=np.clip(s[...,3],0,1);d=cv2.GaussianBlur(np.roll(np.roll(a,int(16*z),1),int(10*z),0),(0,0),9)*.55*ez((t-SLAM+.34)/.3);f=shade(f,d*(1-a));f=over(f,s)
    ft=KN+np.array([[np.cos(np.radians(45)),-np.sin(np.radians(45))],[np.sin(np.radians(45)),np.cos(np.radians(45))]])@np.array([182.,390.])
    if t>HIT:                                                          # bark dust where the foot lands, a few loose feathers
        u=t-HIT;r=np.random.default_rng(1)
        for _ in range(60):
            vx,vy=r.normal(0,190),-r.gamma(2.4,85);X,Y=ft[0]+vx*u,ft[1]-6+vy*u+420*u*u
            if u<.75: cv2.circle(f,(int(((X-cx)*z+540)*8),int(((Y-cy)*z+960)*8)),int(r.uniform(1,3.2)*8),tuple(float(v)*max(0,1-u/.75) for v in (52,96,140)),-1,cv2.LINE_AA,3)
        for ox,oy,vx,vy,p,w,L in fea:
            X=x+90+ox+vx*(1-np.exp(-2.6*u))*.6+16*np.sin(u*3+p);Y=960+oy+vy*(1-np.exp(-3*u))*.35+62*u;al=np.clip(1.5-u*.55,0,1);aa=p+w*u*.4;d=np.array([np.cos(aa),np.sin(aa)])*L*z*.5;P=np.array([(X-cx)*z+540,(Y-cy)*z+960]);nn=np.array([-d[1],d[0]])*.22
            pts=np.array([P-d,P-d*.3+nn,P+d*.5+nn*.8,P+d,P+d*.5-nn*.8,P-d*.3-nn]);l=f.copy();cv2.fillPoly(l,[np.int32(pts*8)],(24,34,42),cv2.LINE_AA,3);cv2.line(l,tuple(np.int32((P-d*1.15)*8)),tuple(np.int32((P+d)*8)),(60,120,165),1,cv2.LINE_AA,3);f=f*(1-al)+l*al
    for a_,b_,r_,vx,vy in mot: cv2.circle(f,(int((a_+vx*t)%1080*8),int((b_+vy*t)%1920*8)),int(r_*8),(150,180,205),-1,cv2.LINE_AA,3)
    return np.clip(f,0,255).astype(np.uint8)
def pipe(o): return subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
def keep(n):
    if not os.path.exists(R+f'old/{n}_v14.mp4'): shutil.copy(R+f'shots/{n}.mp4',R+f'old/{n}_v14.mp4')
    return cv2.VideoCapture(R+f'old/{n}_v14.mp4')
def sheet(fr,ts,o): cv2.imwrite(o,np.vstack([np.hstack([cv2.resize(fr(t),(300,533),interpolation=cv2.INTER_AREA)[:400] for t in ts[k:k+6]]) for k in range(0,len(ts),6)]))
if __name__=='__main__':
    import sys
    if len(sys.argv)>1: sheet(frame,[2.65,2.95,3.3,3.6,3.8,3.9,3.96,4.02,4.1,4.25,4.6,5.1,5.25,5.8,6.3,6.6,6.9,7.1],'/tmp/wt/figs.jpg')
    else:
        o=keep('t03');N=int(o.get(7));q=pipe(R+'shots/t03.mp4')
        for n in range(N):
            t=n/30-.5;_,f=o.read();q.stdin.write((f if t<T0-1e-3 else frame(t)).tobytes())
        q.stdin.close();q.wait();print('figs ok',N)
