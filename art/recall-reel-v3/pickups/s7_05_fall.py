# S7 slide V: one continuous fall into the river, one impact, he comes up with the crocodiles closing in, then the jaws
import cv2,numpy as np,sys
from s7_03_figs import load,ez,pipe,keep,U,V,R,H,W,sheet
cl=cv2.imread('clean5.png').astype(np.float32);SP=load('spider5.png')
from s7_v15_cuts import G5
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
Y0,Y1=0,960;SP=SP[Y0:Y1];h=Y1-Y0;PAD=60;SP=cv2.copyMakeBorder(SP,PAD,PAD,PAD,PAD,cv2.BORDER_CONSTANT,value=0)
best=np.full((h,W),1e9,np.float32);lab=np.zeros((h,W),np.float32)
for i,l in enumerate(G5): m=np.full((h,W),255,np.uint8);cv2.polylines(m,[np.int32(l)],False,0,1);d=cv2.distanceTransform(m,cv2.DIST_L2,5);t=d<best;best[t]=d[t];lab[t]=i
wt=np.clip((np.hypot(xx[:h]-640,yy[:h]-470)-170)/330,0,1);wt=wt*wt*(3-2*wt);bd=lambda a:cv2.copyMakeBorder(a,PAD,PAD,PAD,PAD,cv2.BORDER_REPLICATE)
ab=np.zeros((h,W),np.uint8);cv2.ellipse(ab,(592,345),(152,160),15,0,360,255,-1);cv2.ellipse(ab,(670,532),(100,84),0,0,360,255,-1);cv2.rectangle(ab,(632,585),(660,640),255,-1);cv2.rectangle(ab,(702,585),(730,640),255,-1)
lg=np.zeros((h,W),np.uint8)
for l in G5: cv2.polylines(lg,[np.int32(l[1:])],False,255,46)
ab=cv2.GaussianBlur((ab&~lg).astype(np.float32)/255,(5,5),0);sw,sl=bd(wt),bd(lab);AB=bd(ab)[...,None];BODY=SP*AB;LEGS=SP*(1-np.clip(AB*1.0,0,1));sy,sx=np.mgrid[0:SP.shape[0],0:SP.shape[1]].astype(np.float32);PV=np.array([645.+PAD,520.+PAD])      # his head
HIT,JAW=1.62,3.02;WL=1112.;X=612.;S0,S1=.60,.50
def pos(t):                                                           # head height in the plate, scale, lean, how far the legs trail (up +), sprawl
    if t<HIT: u=(t+.35)/(HIT+.35);return 60+(WL-105-60)*(.30*u+.70*u*u),S0+(S1-S0)*u,-9+13*u,np.clip(.35+u*.9,0,1.15),0
    u=t-HIT;sink=120*np.sin(min(u/.62,1)*np.pi)*np.exp(-u*.6)                      # under, and up again
    bob=5*np.sin(u*5.2)*min(u/.8,1);return WL-105+70*(1-np.exp(-u*9))+sink-26*ez((u-.3)/.5)+bob,S1,4*np.exp(-u*3)+1.5*np.sin(u*3),1.1*np.exp(-u*10),ez(u/.35)
CROC=[((0,560,1130,1420),62,-4),((560,1280,1130,1440),-66,-4),((0,450,920,1125),58,8),((840,1280,975,1140),-62,6),((130,450,870,1005),40,14),((820,1200,880,1040),-44,12),((520,760,895,1060),0,16)]
def box(b): a,b1,c,d=b;f=lambda v,lo,hi,s:np.clip((v-lo)/s,0,1)*np.clip((hi-v)/s,0,1);xs=60;return cv2.GaussianBlur((np.clip((xx-a)/90,0,1) if a>0 else np.clip(xx/160,0,1))*(np.clip((b1-xx)/70,0,1) if b1<1280 else np.clip((1280-xx)/160,0,1))*f(yy,c,d,26),(0,0),6)
CW=[(box(b),dx,dy) for b,dx,dy in CROC]
WX=sum(w*dx for w,dx,dy in CW).astype(np.float32);WY=sum(w*dy for w,dx,dy in CW).astype(np.float32);wat=np.clip((yy-900)/60,0,1)
def cam(t):
    y,*_=pos(min(t,HIT));e=ez((t+.2)/(HIT+.2));z=1.34-.02*e;cy=y+(960-560)/z*(1-e)+e*(150);cx=628
    if t>HIT: u=t-HIT;cy+=13*np.exp(-u*7)*np.sin(u*52);cx+=6*np.exp(-u*7)*np.sin(u*41);z*=1+.05*np.exp(-u*5)+.10*ez(u/1.6)
    hw,hh=540/z,960/z;return min(max(cx,hw),W-hw),min(max(cy,hh),H-hh),z
rm=np.random.default_rng(4);MO=[(rm.uniform(0,1080),rm.uniform(0,1),rm.uniform(.6,1.5),rm.uniform(1,2.3)) for _ in range(70)]
rg=np.random.default_rng(12);nP=1150;ss=rg.normal(0,1,nP);PT=dict(x=X+ss*46,vx=ss*130+rg.normal(0,40,nP),vy=-(rg.gamma(3.4,118,nP))*np.exp(-(ss/1.9)**2)-90,r=rg.gamma(1.6,.62,nP)+.55,h=rg.random(nP),d=rg.uniform(0,.12,nP))
def frame(t):
    cx,cy,z=cam(t);mx=((U-540)/z+cx).astype(np.float32);my=((V-960)/z+cy).astype(np.float32);u=t-HIT;P=lambda x,y:((x-cx)*z+540,(y-cy)*z+960)
    c=ez((u-.25)/1.25);wv=cv2.remap(wat,mx,my,1);r=np.hypot(mx-X,(my-WL)*3.4)
    ring=0
    if u>0: ring=sum(np.exp(-((r-(40+520*(u-a)))/34)**2)*np.clip(1-(u-a)/1.3,0,1)*(u>a) for a in (0,.16,.34))
    dx=cv2.remap(WX,mx,my,1)*c+(2.2*np.sin(my/6+t*2.6)+ring*5*np.sin(r/9))*wv*.7;dy=cv2.remap(WY,mx,my,1)*c+(1.2*np.sin(mx/22+t*2)+ring*7)*wv
    f=cv2.remap(cl,(mx-dx).astype(np.float32),(my-dy).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    f+=(ring*wv)[...,None]*np.array([30,52,70.],np.float32)*(.6 if u>0 else 0)
    N=11 if .1<t<HIT+.05 else 1;acc=0
    for k in range(N):
        tt=t+(k-(N-1)/2)*.0022;y,sc,ang,tr,spr=pos(tt)
        fl=np.sin(tt*15+sl*1.7)*(6 if tt<HIT else 5*np.exp(-(tt-HIT)*1.2)+2.5)
        ddy=(-150*tr+fl-70*spr*(sx-PV[0]>-9e9))*sw;ddx=(np.sign(sx-PV[0])*(-34*tr+46*spr)+fl*.5)*sw
        s=cv2.remap(LEGS,(sx-ddx).astype(np.float32),(sy-ddy).astype(np.float32),cv2.INTER_CUBIC,borderValue=0);s=s*(1-BODY[...,3:])+BODY;a=np.radians(ang);K=sc*z;M=K*np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]);o=np.array(P(X,y));acc=acc+cv2.warpAffine(s,np.float32(np.c_[M,o-M@PV]),(1080,1920),flags=cv2.INTER_AREA,borderValue=0)
    s=np.clip(acc/N,0,255)
    if u>-.12:                                                        # the river closes over what is under it
        wl=WL+6+3*np.sin(mx/17+t*7)+2*np.sin(mx/7-t*9);un=np.clip((my-wl)/3,0,1)*np.clip((my-WL+60)/20,0,1);s=s*(1-un*(.80+.2*np.clip((my-wl)/90,0,1)))[...,None]
    a=np.clip(s[...,3:],0,1);f=f*(1-a)+np.minimum(s[...,:3],255*a)
    if u>0:
        lay=np.zeros_like(f);sx0,sy0=P(X,WL)
        for a0,sp in ((0,1.),(.13,.8),(.3,.62)):
            q=u-a0
            if 0<q<1.4: rx=(46+330*sp*(1-np.exp(-q*2.1)))*z;cv2.ellipse(lay,(int(sx0*8),int(sy0*8)),(int(rx*8),int(rx*.24*8)),0,0,360,tuple(float(v)*(1-q/1.4) for v in (52,84,112)),max(1,int(5-3*q)),cv2.LINE_AA,3)
        cr=np.exp(-u*5)*min(u*28,1)
        if cr>.01: hg=290*z*(1-np.exp(-u*8));wd=(70+230*u)*z;e=((U-sx0)/wd);jag=1+.35*np.sin(U/23+3)*np.sin(U/9);dd=np.exp(-(np.abs(e)-.62)**2*9)*np.clip((sy0-V)/20,0,1)*np.exp(-np.clip(sy0-V,0,None)/(np.maximum(hg*.42,1)*jag));lay+=(dd*cr)[...,None]*np.array([104,128,146.])
        for x0,vx,vy,r0,hh_,d in zip(PT['x'],PT['vx'],PT['vy'],PT['r'],PT['h'],PT['d']):
            q=u-d
            if q<.01: continue
            f1=lambda q:(x0+vx*q,WL-4+vy*q+.5*980*q*q);X1,Y1_=f1(q)
            if Y1_>WL+26: continue
            p0,p1=P(*f1(max(q-.03,0))),P(X1,Y1_);cc=(np.array([92,112,128.])*(.35+.6*hh_)+(np.array([60,100,130.]) if hh_>.9 else 0))*np.clip(1.2-q*.7,.2,1);cv2.line(lay,(int(p0[0]*8),int(p0[1]*8)),(int(p1[0]*8),int(p1[1]*8)),tuple(map(float,cc)),max(1,int(round(r0*1.3))),cv2.LINE_AA,3)
        gl=cv2.GaussianBlur(lay,(0,0),7)*.3;f=255-(255-np.clip(f,0,255))*(1-np.clip(lay,0,255)/255)*(1-np.clip(gl,0,255)/255)
    sp=560*z*(.3+min(max(t+.35,0)/1.97,1)*1.4) if t<HIT else 0         # gold dust rushing up past the lens as he falls
    q=pos(min(t,HIT))[0]*z*1.25
    for x0,p0,k,r in MO:
        y0=(p0*1920-q*k)%1920;fa=1 if t<HIT else max(0,1-(t-HIT)*3)
        if fa>0: cv2.line(f,(int(x0*8),int(y0*8)),(int(x0*8),int((y0+sp*k*.022+1)*8)),tuple(v*fa for v in (62,120,168)),max(1,int(r)),cv2.LINE_AA,3)
    return np.clip(f,0,255).astype(np.uint8)
def jaws(im,v):                                                       # the other side of the river: mirrored, tight on the open mouth
    im=im[:,::-1];z=1.62+.16*ez(v);cx,cy=330+14*v,1130;hw,hh=540/z,960/z;cx=min(max(cx,hw),1080-hw);cy=min(max(cy,hh),1920-hh)
    return cv2.warpAffine(im,np.float32([[z,0,540-z*cx],[0,z,960-z*cy-60]]),(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
if __name__=='__main__':
    o=keep('t05')
    if len(sys.argv)>1:
        F=[o.read()[1] for _ in range(int(o.get(7)))];g=lambda t:frame(t) if t<JAW else jaws(F[min(int((t+.5)*30),len(F)-1)],(t-JAW)/1.5)
        sheet(g,[0,.4,.8,1.1,1.35,1.52,1.6,1.66,1.74,1.9,2.1,2.4,2.7,2.95,3.1,3.5,4.0,4.4],'/tmp/wt/fall.jpg')
    else:
        N=int(o.get(7));q=pipe(R+'shots/t05.mp4')
        for n in range(N):
            t=n/30-.5;_,f=o.read();q.stdin.write((frame(t) if t<JAW-1e-3 else jaws(f,(t-JAW)/1.5)).astype(np.uint8).tobytes())
        q.stdin.close();q.wait();print('fall ok',N)
