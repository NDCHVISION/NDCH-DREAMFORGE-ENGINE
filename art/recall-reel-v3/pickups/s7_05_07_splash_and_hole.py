# S7 pickups: slide VII "Anansi's pot had a hole in it" (the hole itself, from the plate) and slide V, his feet hit the river
import cv2,numpy as np,subprocess,shutil,os
R='/home/claude/work/recall7/'
def pipe(o): return subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
def keep(n):
    if not os.path.exists(R+f'old/{n}_v12.mp4'): shutil.copy(R+f'shots/{n}.mp4',R+f'old/{n}_v12.mp4')
    return cv2.VideoCapture(R+f'old/{n}_v12.mp4')
ez=lambda x:(lambda x:x*x*(3-2*x))(min(max(x,0),1))
# ---- VII
P=cv2.imread(R+'plates/plate07.png').astype(np.float32);H,W=P.shape[:2]
U0,V0=np.meshgrid(np.arange(1080,dtype=np.float32),np.arange(1920,dtype=np.float32))
HX,HY,PX,PY=528,822,523,1036                                       # hole, puddle (plate px)
rng=np.random.default_rng(2);mot=np.c_[rng.uniform(0,1080,40),rng.uniform(0,1920,40),rng.uniform(1.,2.4,40),rng.uniform(-10,10,40),rng.uniform(-22,-6,40)]
def hole(t,t0):
    u=t-t0;v=min(u/2.7,1);v=.5*v+.5*ez(v);z=2.15-.25*v;cx,cy=560-18*v,932+58*v
    mx=(U0-540)/z+cx;my=(V0-960)/z+cy
    # the puddle spreads; the stream wavers and thickens
    g=1+.42*ez(u/2.6);w=np.exp(-(((mx-PX)/95)**4+((my-PY)/34)**4));sx_=mx+(PX+(mx-PX)/g-mx)*w;sy_=my+(PY+(my-PY)/(1+.25*(g-1))-my)*w
    s=np.clip((my-HY-6)/14,0,1)*np.clip((PY-14-my)/14,0,1);near=np.exp(-((mx-HX+3)/26)**4)*s
    wob=(np.sin(my/21-u*17)*1.5+np.sin(my/9-u*31)*.6)*near;thick=1+.55*ez(u/.8)*near
    sx_=np.where(near>.02,HX-2+(sx_-HX+2)/thick+wob,sx_)
    f=cv2.remap(P,sx_.astype(np.float32),sy_.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    core=np.exp(-((mx-HX+2)/9)**2)*s;f=f*(1+.38*core*np.sin(my/15-u*26))[...,None]
    for k in range(-2,9):                                             # heavy drops ride down the stream
        a=u-k*.37
        if 0<a<.62:
            y=HY+8+60*a+520*a*a
            if y<PY-6:
                rx,ry=5.2,8.5+9*a;d=((mx-HX+2)/rx)**2+((my-y)/ry)**2;b=np.clip(1.25-d,0,1)[...,None];hl=np.clip(1-((mx-HX+4)/2.2)**2-((my-y+3)/5)**2,0,1)[...,None]
                f=f*(1-b)+np.array([28,96,176.])*b+hl*np.array([90,130,90.])
        q=u-k*.37-.56
        if 0<q<.6:                                                    # and ring the puddle
            r=16+95*q;d=np.abs(np.hypot((mx-PX),(my-PY)/.30)-r);f+=(np.exp(-(d/3.2)**2)*70*(1-q/.6)*w)[...,None]*np.array([.35,.75,1.])
    for a,b,r,vx,vy in mot: cv2.circle(f,(int((a+vx*t)%1080*8),int((b+vy*t)%1920*8)),int(r*8),(150,180,205),-1,cv2.LINE_AA,3)
    return np.clip(f,0,255).astype(np.uint8)
# ---- V
rg=np.random.default_rng(8)
def burst(x,y,n,p): 
    s=rg.normal(0,1,n);return dict(x=x+s*14,y=np.full(n,float(y)),vx=s*150*p+rg.normal(0,60,n),vy=-rg.gamma(3.2,170,n)*p*np.exp(-(s/1.7)**2)-120,r=rg.gamma(1.6,.75,n)+.7,h=rg.random(n))
BU=[(383,980,burst(383,980,520,1.05),0.),(815,962,burst(815,962,360,.9),.07)]
Gv=2100.
def splash(f,u):
    if u<0 or u>1.5: return f
    f=f.astype(np.float32);lay=np.zeros_like(f)
    for x,y,b,d in BU:
        a=u-d
        if a<0: continue
        for k,(r0,sp) in enumerate(((0,1.),(.13,.8),(.27,.62))):
            q=a-r0
            if q>0:
                rx=24+430*sp*(1-np.exp(-q*2.3));cv2.ellipse(lay,(int(x*8),int(y*8)),(int(rx*8),int(rx*.22*8)),0,0,360,tuple(float(c)*max(0,1-q/1.15)*(.9-.25*k) for c in (58,92,122)),max(1,int(5-3*q)),cv2.LINE_AA,3)
        cr=np.exp(-a*7)*np.clip(a*30,0,1)                              # the first sheet of water
        if cr>.01:
            yy,xx=np.mgrid[0:1920,0:1080].astype(np.float32);hgt=260*(1-np.exp(-a*9));dd=np.exp(-((xx-x)/(34+190*a))**2)*np.clip((y-yy)/20,0,1)*np.exp(-np.clip(y-yy,0,None)/max(hgt*.45,1))
            lay+=(dd*cr)[...,None]*np.array([120,150,172.])*.8
        for X,Y,vx,vy,r,h in zip(b['x'],b['y'],b['vx'],b['vy'],b['r'],b['h']):
            y1=Y+vy*a+.5*Gv*a*a
            if y1>y+30 or a<.01: continue
            a0=max(a-.04,0);x1=X+vx*a;p0=(int((X+vx*a0)*8),int((Y+vy*a0+.5*Gv*a0*a0)*8));c=(np.array([92,112,128.])*(.35+.6*h)+(np.array([70,110,140.]) if h>.9 else 0))*np.clip(1.15-a*.8,.2,1)
            cv2.line(lay,p0,(int(x1*8),int(y1*8)),tuple(map(float,c)),max(1,int(round(r))),cv2.LINE_AA,3)
    glow=cv2.GaussianBlur(lay,(0,0),7)*.35
    return np.clip(255-(255-f)*(1-np.clip(lay,0,255)/255)*(1-np.clip(glow,0,255)/255),0,255).astype(np.uint8)
if __name__=='__main__':
    o=keep('t07');N=int(o.get(7));q=pipe(R+'shots/t07.mp4')
    for n in range(N):
        t=n/30-.5;_,f=o.read();q.stdin.write((f if t<4.6-1e-3 else hole(t,4.6)).tobytes())
    q.stdin.close();q.wait()
    o=keep('t05');N=int(o.get(7));q=pipe(R+'shots/t05.mp4')
    for n in range(N):
        t=n/30-.5;_,f=o.read();q.stdin.write(splash(f,t-2.0).tobytes())
    q.stdin.close();q.wait();print('ok')
