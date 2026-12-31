# S7 slide VII pickup (v14): he drinks at the rim, the crocodile watches, then the hole. Run in the pickups folder; writes shots/t07.mp4. Paths point at the season work folder.
import cv2,numpy as np
from s7_05_07_splash_and_hole import R,pipe,keep,ez,P,H,W,U0,V0,hole
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# the leak and the puddle are not there yet
src=P.copy();G=cv2.GaussianBlur
m=np.zeros((H,W),np.float32);m[862:1062,498:556]=1;cv2.ellipse(m,(524,1034),(92,36),0,0,360,1,-1);m=G(m,(0,0),5)
sh=np.roll(P,-104,1);lo=G(P,(0,0),22);lo2=G(sh,(0,0),22);A=sh/np.maximum(lo2,4)*np.clip(cv2.inpaint(np.clip(cv2.resize(P,(W//4,H//4)),0,255).astype(np.uint8),(cv2.resize(m,(W//4,H//4))>.05).astype(np.uint8)*255,9,cv2.INPAINT_TELEA).astype(np.float32).repeat(4,0).repeat(4,1),0,255)
A=np.clip(G(A,(0,0),.8),0,255);src=src*(1-m[...,None])+A*m[...,None]
hm=np.zeros((H,W),np.float32);cv2.circle(hm,(528,819),13,1,-1);hm[819:872,517:541]=1;up=cv2.inpaint(np.clip(src,0,255).astype(np.uint8),(hm>0).astype(np.uint8)*255,5,cv2.INPAINT_TELEA).astype(np.float32);hm=G(hm,(0,0),1.2);src=src*(1-hm[...,None])+up*hm[...,None]
sp=np.zeros((H,W),np.float32);cv2.fillPoly(sp,[np.array([(563,530),(588,522),(684,562),(780,612),(808,642),(767,648),(690,612),(610,566)])],1);sp=G(sp,(0,0),4)
hd=np.clip(1.55-np.hypot((xx-884),(yy-602)*1.0)/118,0,1);hd=hd*hd*(3-2*hd);hd*=np.clip((xx-806)/26,0,1)
ab=np.clip(1.5-np.hypot((xx-1085)/1.05,yy-525)/165,0,1)
wa=np.clip((yy-150)/60,0,1)*np.clip((330-yy)/40,0,1)*np.clip((xx-420)/80,0,1)
ey=np.exp(-(((xx-196)/40)**4+((yy-411)/30)**4))
rng=np.random.default_rng(4);mot=np.c_[rng.uniform(0,1080,44),rng.uniform(0,1920,44),rng.uniform(1.,2.4,44),rng.uniform(-10,10,44),rng.uniform(-22,-6,44)]
CUT=3.72
def gulp(t):                                                         # he dips, drinks, lifts a little
    x=(t-.2)/.72;f=x%1;return (ez(f/.35) if f<.35 else 1-ez((f-.35)/.65)) if x>0 else 0
def frame(t):
    if t<2.6: v=ez((t+.35)/2.7);z,cx,cy=1.72-.34*v,330+390*v,520+75*v          # from the crocodile's eye across to him at the pot
    elif t<CUT: v=(t-2.6)/2.1;z,cx,cy=2.15+.22*v,800+22*v,640-12*v               # his mouth at the rim
    else: v=(t-CUT)/(4.6-CUT);z,cx,cy=2.6+.16*v,262+10*v,452-6*v                 # the crocodile watches him drink
    hw,hh=540/z,960/z;cx=min(max(cx,hw),W-hw);cy=min(max(cy,hh),H-hh);mx=(U0-540)/z+cx;my=(V0-960)/z+cy
    rm=lambda a:cv2.remap(a,mx,my,cv2.INTER_LINEAR)
    g=gulp(t);H_,S_,B_,W_,E_=rm(hd),rm(sp),rm(ab),rm(wa),rm(ey);d=np.hypot(mx-806,(my-640)*1.5)
    dx=-13*g*H_+(np.sin(d/8-t*13)*2.6*np.exp(-d/150)+np.sin(mx/13+t*4)*.9)*S_+np.sin(my/6+t*2.2)*2.6*W_
    dy=(15*g)*H_+(np.sin(d/8-t*13)*2.2*np.exp(-d/150)+np.sin(mx/17-t*3.3)*.8)*S_
    pu=.030*gulp(t-.22)*B_;dx+=(mx-1085)*pu;dy+=(my-525)*pu
    sq=.42*ez((t-.7)/.5)*(1-.5*ez((t-1.9)/.5)) if t<CUT else .06+.46*ez((t-CUT-.22)/.4);eyy=(my-411)*(1/(1-sq)-1)*E_
    f=cv2.remap(src,(mx-dx).astype(np.float32),(my-dy+eyy).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    f+=(np.clip(np.sin(d/8-t*13),0,1)**3*np.exp(-d/110)*S_*34)[...,None]*np.array([.35,.7,1.])
    for a,b,r,vx,vy in mot: cv2.circle(f,(int((a+vx*t)%1080*8),int((b+vy*t)%1920*8)),int(r*8),(150,180,205),-1,cv2.LINE_AA,3)
    return np.clip(f,0,255).astype(np.uint8)
if __name__=='__main__':
    o=keep('t07');N=int(o.get(7));q=pipe(R+'shots/t07.mp4')
    for n in range(N):
        t=n/30-.5;q.stdin.write((frame(t) if t<4.6-1e-3 else hole(t,4.6)).tobytes())
    q.stdin.close();q.wait();print('soup ok')
