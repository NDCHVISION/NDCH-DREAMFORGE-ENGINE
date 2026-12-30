import cv2,numpy as np,subprocess,sys
from tl import END
cv2.setNumThreads(2);W,H=1080,1920
def rd(p):
    c=cv2.VideoCapture(p);o=[]
    while 1:
        k,f=c.read()
        if not k:return o
        o.append(cv2.imencode('.jpg',f,[1,98])[1])
C={i:rd(f's{i}.mp4') for i in(1,2,4,5)}
dis=cv2.DISOpticalFlow_create(1);YY,XX=np.mgrid[0:1280,0:720].astype(np.float32);dc={}
AN=np.array([0,56,72,120,150,190,230]);AX=[559,580,587,608,621,644,667];AY=[983,1012,1024,1055,1077,1117,1156]
def dec(c,i):
    if (c,i) not in dc:
        if len(dc)>6:dc.clear()
        f=cv2.imdecode(C[c][i],1)
        if c==1:   # the stray glowing hook in the sand goes
            x,y=int(np.interp(i,AN,AX)),int(np.interp(i,AN,AY));r=f[y-62:y+66,x-46:min(720,x+50)];m=((r[...,2].astype(int)-r[...,0])>105).astype(np.uint8);m[:, :12]=0
            m=cv2.dilate(m,np.ones((17,17)));f[y-62:y+66,x-46:min(720,x+50)]=cv2.inpaint(r,m,7,cv2.INPAINT_TELEA)
            if i<24:   # scribble-like sparks over the sand
                Z=f[500:640,205:325];O=cv2.morphologyEx(Z,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(7,7)));w=np.clip((Z.astype(np.float32).mean(2)-O.mean(2)-26)/12,0,1);w=cv2.GaussianBlur(cv2.dilate(w,np.ones((5,5))),(0,0),1.2)[...,None];f[500:640,205:325]=(Z*(1-w)+cv2.GaussianBlur(O,(0,0),1.5)*w).astype(np.uint8)
            if i<62:
                q=np.clip((i-36)/24.,0,1)**1.5;reach=640+q*480;X=f[660:1130,392:].astype(np.float32);yy=np.arange(660,1130)[:,None];hot=np.maximum(np.clip((X[...,2]-X[...,0]-88)/50,0,1),np.clip((X.mean(2)-140)/35,0,1));core=cv2.GaussianBlur(np.clip((X.mean(2)-118)/30,0,1),(0,0),1.1);rim=(np.roll(np.roll(core,3,0),3,1)-np.roll(np.roll(core,-3,0),-3,1))[...,None];hot=cv2.GaussianBlur(cv2.dilate(hot,np.ones((7,7))),(0,0),1.6)
                xx=np.arange(392,720)[None];hot=hot*np.clip((yy-reach)/60,0,1)*np.clip((600-xx)/16,0,1)*np.clip((yy-664)/14,0,1)*np.clip((xx-394)/34,0,1);g=np.clip(X.mean(2,keepdims=True)/255,0,1);sand=np.roll(f[560:1030,200:528],0,0).astype(np.float32).mean(2,keepdims=True)/70
                cold=np.float32([13,20,34])*(1.55-.75*g)*(.60+.40*np.clip(sand,.3,1.9))+np.clip(rim,-.7,.7)*np.float32([7,13,21]);f[660:1130,392:]=(X*(1-hot[...,None])+cold*hot[...,None]).astype(np.uint8)
        if c==1 and i<62:
            Z=f[650:1140,385:];w=np.float32(1.1*(1-np.clip((i-40)/20.,0,1)));f[650:1140,385:]=cv2.addWeighted(Z,1+w,cv2.GaussianBlur(Z,(0,0),1.6),-w,0)
        dc[c,i]=f
    return dc[c,i]
def clip(c,s):
    x=min(max(s*24,0),len(C[c])-1);i=int(x);u=x-i;A=dec(c,i)
    if u<.04 or i+1>=len(C[c]):return A
    B=dec(c,i+1);g=lambda z:cv2.cvtColor(cv2.resize(z,(360,640),interpolation=3),6)
    a,b=g(A),g(B);f1=cv2.resize(dis.calc(a,b,None),(720,1280))*2;f2=cv2.resize(dis.calc(b,a,None),(720,1280))*2
    wa=cv2.remap(A,XX-u*f1[...,0],YY-u*f1[...,1],1,borderMode=1);wb=cv2.remap(B,XX-(1-u)*f2[...,0],YY-(1-u)*f2[...,1],1,borderMode=1)
    return cv2.addWeighted(wa,1-u,wb,u,0)
def mat(sw,z,cx,cy,rot=0):
    k=sw/W;h2,w2=H/z/2,W/z/2;cx=np.clip(cx,w2,W-w2);cy=np.clip(cy,h2,H-h2);M=cv2.getRotationMatrix2D((cx*k,cy*k),rot,z/k);M[0,2]+=540-cx*k;M[1,2]+=960-cy*k;return M
def cam(f,z,cx,cy,rot=0,sharp=.45):
    if rot:z*=1+abs(rot)*.03
    M=mat(f.shape[1],z,cx,cy,rot);k=f.shape[1]/W;fl=cv2.INTER_CUBIC if z/k>.8 else cv2.INTER_AREA
    g=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
    if sharp and z/k>1.3:g=cv2.addWeighted(g,1+sharp,cv2.GaussianBlur(g,(0,0),1.8),-sharp,0)
    return g
HI={}
def hi5(s):   # the crucible take, sharpened; in-betweens by optical flow
    x=s*24;i=int(x);u=x-i
    def g(n):
        if n not in HI:
            if len(HI)>4:HI.clear()
            HI[n]=cv2.imread(f'e5/o{n+1:03d}.jpg')
        return HI[n]
    A=g(i)
    if u<.04:return A
    B=g(i+1);q=lambda z:cv2.cvtColor(cv2.resize(z,(360,640),interpolation=3),6);a,b=q(A),q(B);f1=cv2.resize(dis.calc(a,b,None),(1440,2560))*4;f2=cv2.resize(dis.calc(b,a,None),(1440,2560))*4
    return cv2.addWeighted(cv2.remap(A,X4-u*f1[...,0],Y4-u*f1[...,1],1,borderMode=1),1-u,cv2.remap(B,X4-(1-u)*f2[...,0],Y4-(1-u)*f2[...,1],1,borderMode=1),u,0)
Y4,X4=np.mgrid[0:2560,0:1440].astype(np.float32)
e=lambda u:float(np.clip(u,0,1)**2*(3-2*np.clip(u,0,1)));out=lambda u:1-(1-float(np.clip(u,0,1)))**3
rng=np.random.default_rng(31);gy,gx=np.mgrid[0:480,0:270].astype(np.float32)
def light(f,m):
    if m.ndim==2:m=np.dstack([m]*3)
    m=cv2.resize(m.astype(np.float32),(W,H),interpolation=1);return cv2.multiply(f,np.clip(m*100,0,255).astype(np.uint8),scale=1/100)
flick=lambda t:1+.045*np.sin(t*9.1)+.035*np.sin(t*14.7+1)+.025*np.sin(t*23.3+2)
EM=rng.random((46,6))
def embers(f,t,k):
    a=np.zeros((960,540),np.uint8);b=a.copy()
    for r in EM:
        p=(r[0]+t*(.10+.22*r[1]))%1;x=(r[2]+.05*np.sin(t*1.7+r[3]*9)+.10*p)%1;y=1.05-1.15*p;L=int(255*min(1,6*p*(1-p))*(.45+.55*r[4]));big=r[5]>.86
        cv2.circle(b if big else a,(int(x*540*8),int(y*960*8)),int((5+7*r[4] if big else .7+1.2*r[4])*8),int(L*(.35 if big else 1)),-1,cv2.LINE_AA,3)
    a=cv2.add(cv2.GaussianBlur(a,(0,0),.7),cv2.GaussianBlur(b,(0,0),3.5));a=cv2.resize(a,(W,H));return cv2.add(f,cv2.merge([cv2.convertScaleAbs(a,alpha=v*k) for v in(.18,.55,1)]))
# ---- the one hand: a master plate, three things it holds
HM=cv2.GaussianBlur(cv2.resize(cv2.imread('M_hand2.png',0),(2160,3840),interpolation=1),(0,0),4).astype(np.float32)[...,None]/255;WALL=cv2.imread('wall.png').astype(np.float32)
P={};SD={}
g3=np.float32([.60,.84,1.07])
for n in('empty','ore','shackle','key'):
    x=cv2.imread(f'P_{n}.png').astype(np.float32);om=cv2.imread(f'M_{n}.png',0).astype(np.float32)[...,None]/255 if n!='empty' else 0.;hm=np.maximum(HM,om);x*=g3;x=255*(x/255)**1.06*1.04;x=x*hm+(WALL*.72+x*.10)*(1-hm);P[n]=np.clip(x,0,255).astype(np.uint8)
    if n!='empty':
        m=cv2.resize(cv2.imread(f'M_{n}.png',0),(1080,1920),interpolation=3);b=(m>127).astype(np.uint8);SD[n]=(cv2.distanceTransform(b,2,5)-cv2.distanceTransform(1-b,2,5)).astype(np.float32)
del HM,WALL
nz=cv2.GaussianBlur(rng.normal(0,1,(1920,1080)).astype(np.float32),(0,0),14);nz/=nz.std()
KL=np.clip(1.22-np.hypot((gx-70)/250,(gy-120)/430)*.62,.25,1.25)   # forge key light, upper left
def molten(sd,M,h,t):   # h = heat 0..1 ; returns coverage and colour in screen space
    s=cv2.warpAffine(sd,M,(W,H),flags=1,borderValue=-400);n=cv2.warpAffine(np.roll(nz,int(t*40),0),M,(W,H),flags=1)
    a=np.clip(s*.5+.5,0,1);core=np.clip(h*(1.05+.10*n)+.0,0,1.2)[...,None]
    col=np.where(core<.6,np.float32([10,60,220])*(core/.6),np.float32([10,60,220])+(np.float32([150,232,255])-np.float32([10,60,220]))*np.clip((core-.6)/.45,0,1))
    return a[...,None],col.astype(np.float32),np.exp(-np.clip(-s,0,400)/120)
GY,GX=np.mgrid[0:H,0:W].astype(np.float32)
def flexwarp(src,M,t,curl):
    I=cv2.invertAffineTransform(M);X=I[0,0]*GX+I[0,1]*GY+I[0,2];Y=I[1,0]*GX+I[1,1]*GY+I[1,2]
    xn=X/2160;base=1560+260*np.clip((xn-.62)/.3,0,1);d=np.clip(base-Y,0,None);ph=xn*5.5
    k=curl*(1+.25*np.sin(ph*2))+.016*np.sin(t*1.7+ph)+.010*np.sin(t*2.9+ph*1.7+1);k=np.clip(k,-.03,.3)
    w=d/(d+220);Y2=Y-d*k*w;X2=X+d*w*(.012*np.sin(t*1.25+ph)+.10*curl*(xn-.5))
    return cv2.remap(src,X2.astype(np.float32),Y2.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
def palm(t,a,z,cx,cy,rot=0,b=None,m=0.,heat=0.,lit=1.,warm=1.,sweep=None,curl=0.):
    """a: what the hand holds; b,m: melting into b; heat: how hot the metal is"""
    sway=.9*np.sin(t*1.15)+.35*np.sin(t*2.3+1);cx+=5*np.sin(t*.9);cy+=6*np.sin(t*1.4+.5)
    r=rot+sway;zz=z*(1+abs(r)*.03);src=P[a] if (b is None or m<.5) else P[b]
    if b is not None and .0<m<1:
        o1,k=(P[a],1-e((m-.06)/.16)) if m<.5 else (P[b],e((m-.78)/.16));S_=np.s_[1200:2900,560:1700];src=cv2.addWeighted(P['empty'][S_],1-k,o1[S_],k,0);full=P['empty'].copy();full[1200:2900,560:1700]=src;src=full
    f=flexwarp(src,mat(2160,zz,cx,cy,r),t,curl)
    if zz<1.5:f=cv2.GaussianBlur(f,(0,0),.55)
    lx=70+46*np.sin(t*.95+.4);ly=125+40*np.sin(t*.7+1);L=np.clip(1.30-np.hypot((gx-lx)/215,(gy-ly)/390)*.68,.22,1.32)*flick(t)*lit
    if sweep is not None:L=L*(.55+.95*np.exp(-(((gx*.6+gy*.35)-sweep*330)/95)**2)+.55*np.clip(sweep-.55,0,1))
    w=np.dstack([L*(1.25-.33*warm),L*(1.08-.09*warm),L*(.94+.07*warm)]);f=light(f,w)
    if heat>.01:
        M=mat(1080,zz,cx,cy,r);sd=SD[a] if b is None else SD[a]*(1-e(m))+SD[b]*e(m)
        if b is not None:sd=sd+(34+5*np.sin(t*17))*np.sin(np.pi*np.clip(m,0,1))**1.3
        A,col,gl=molten(sd,M,heat,t);ff=f.astype(np.float32);lum=np.clip(ff.mean(2,keepdims=True)/62.,.0,1.6);sh=np.clip((heat-.55)/.4,0,1);col=col*(sh+(1-sh)*(.16+.80*lum));q=A*min(1,heat*1.25)**.8;ff=ff*(1-q)+col*q
        g=(gl*heat)[...,None];ff=ff*(1+1.0*g*np.float32([.05,.5,1.0]))+g*np.float32([6,34,82])*.9;bl=cv2.resize(cv2.GaussianBlur(cv2.resize(q*col,(270,480)),(0,0),7),(W,H));f=np.clip(ff+bl*.55,0,255).astype(np.uint8)
    return embers(f,t,.8)
kick=lambda u,a=.10,d=.13:a*np.exp(-max(u,0)/d)
def shake(u,a,d=.12):k=a*np.exp(-max(u,0)/d);return k*np.sin(u*70),k*np.cos(u*58)
# ---- shots
def s_pour(t):return embers(cam(clip(1,.75+.92*t),1.50+.10*t,470,860+30*t),t,.7)
def s_flood(t):u=t-1.78;return embers(cam(clip(1,2.40+.92*u),2.0+.12*u+kick(u),360,1230),t,.8)
def s_cold(t):u=t-2.62;x,y=shake(u,14);return palm(t,'shackle',1.30+.075*u+kick(u,.22),555+x,1010+y,-1.5,lit=.98,warm=.35)
def s_chain(t):u=t-5.0;return embers(cam(clip(1,6.0+.8*u),2.05+.10*u+kick(u),310,1300),t,.8)
def s_key(t):u=t-6.0;return embers(cam(clip(1,6.9+.8*u),2.0+.10*u+kick(u),815,1290),t,.8)
def s_both(t):u=t-6.86;return embers(cam(clip(1,7.75+.75*u),1.42-.20*e(u/1.7),540,1230),t,.8)
def s_melt(t):
    u=t-8.6;m=np.clip((t-9.55)/.80,0,1);h=e((t-9.1)/.5)*(1-e((t-10.2)/.75));return palm(t,'shackle',1.42+.05*u+kick(u),560,985-25*e(m),1.0,b='key',m=m,heat=h,warm=.6+.5*h)
def s_voice(t):u=t-10.9;return embers(light(cam(clip(2,4.50+.42*u),(1.50 if t<11.78 else 2.05)+.09*u,575 if t<11.78 else 590,640 if t<11.78 else 610),np.full((480,270),flick(t))),t,.6)
def s_fire(t):u=t-12.88;f=cam(hi5(2.46+.70*u),1.04+.05*u+.05*e((t-13.7)/.3),600,985,0,.3);f=embers(cv2.convertScaleAbs(cv2.addWeighted(f,1.12,cv2.GaussianBlur(cv2.resize(f,(270,480)),(0,0),6).repeat(4,0).repeat(4,1),-.14,0),alpha=.95),t,.6);return light(molt(f,t),np.dstack([1-.34*np.clip((gy-330)/90,0,1)*e((t-13.7)/.3),1-.22*np.clip((gy-330)/90,0,1)*e((t-13.7)/.3),1-.08*np.clip((gy-330)/90,0,1)]))
def s_soft(t):
    u=t-14.95;f=light(cam(clip(2,8.40+.68*u),1.45+.05*u,560,760),np.full((480,270),flick(t)*1.12));k=np.exp(-u/.55);w=np.clip(1.15-np.hypot((gx-60)/230,(gy-330)/330),0,1.1)*k
    return embers(cv2.add(light(f,np.dstack([1+.5*w,1+1.0*w,1+1.35*w])),cv2.resize(np.dstack([4*w,20*w,46*w]).astype(np.float32),(W,H)).astype(np.uint8)),t,.6)
def s_guilt(t):u=t-16.6;q=e(u/2.4);return palm(t,'shackle',3.55-.75*q+kick(u,.2),405+175*q,935+170*q,-11+6*q,lit=1.12+.1*np.sin(u*2.2),warm=.55)
def s_hand(t):u=t-18.93;return palm(t,'empty',1.78-.16*u+kick(u,.15),470+60*u,800+70*u,9-6*u,lit=1.1,warm=1.05,sweep=.05+.95*e(u/1.1),curl=.20*(1-out(u/.8)))
def s_mold(t):u=t-20.1;q=e((u-.15)/1.35);return embers(cam(clip(1,8.55+.75*u),1.85,330+470*q,1270),t,.8)
def s_ore(t):u=t-21.9;return palm(t,'ore',1.10+.07*u+kick(u),545,985,-1,warm=.95)
def s_ore2(t):u=t-23.72;x,y=shake(u,8);return palm(t,'ore',1.72+.06*u+kick(u),560+x,1030+y,1.5,warm=.95)
def s_ore3(t):u=t-24.92;x,y=shake(u,8);return palm(t,'ore',2.40+.07*u+kick(u),560+x,1020+y,-2.5,warm=.9,lit=.92)
def s_ore4(t):u=t-26.36;x,y=shake(u,12);return palm(t,'ore',3.5+.14*u+kick(u,.3),565+x,1010+y,2,warm=1,lit=1.12)
def s_eyes(t):u=t-28.0;return embers(light(cam(clip(4,7.30+.60*u),2.30+.10*u,548,392),np.full((480,270),flick(t)*.98)),t,.6)
def s_open(t):u=t-29.52;o=out((u-.02)/.62);return palm(t,"empty",1.62-.54*o+.075*u,545+9*u,1000-40*o,2.2-1.8*o-2.1*e((u-.4)/1.1),lit=.80+.62*o,warm=1.15,sweep=.25+.95*e(u/.8),curl=.24*(1-o)-.012*o)
def molt(f,t,crust=0.):   # blown whites become gold metal; a dark skin drifts on the surface
    g=cv2.cvtColor(cv2.resize(f,(540,960),interpolation=3),6).astype(np.float32);w=np.clip((g-168)/70,0,1);w=cv2.GaussianBlur(w,(0,0),2)
    skin=0*w
    if crust:
        Y,X=np.mgrid[0:960,0:540].astype(np.float32);sw=.5+.5*np.sin(X/95+Y/38+t*2.6+1.4*np.sin(X/140-t*1.7));sw2=.5+.5*np.sin(X/61-Y/27-t*3.3)
        core=np.exp(-(((X-250)/230)**2+((Y-715)/95)**2));skin=w*np.clip((Y-590)/70,0,1)*np.clip(.62-.75*core+.26*sw*sw2,0,1)
    M=np.dstack([1-.46*w-.42*skin,1-.07*w-.34*skin,1-.05*skin]);return cv2.multiply(f,np.clip(cv2.resize(M,(W,H))*200,0,255).astype(np.uint8),scale=1/200)
def s_smelt(t):
    u=t-31.2;x,y=shake(u,5);f=cam(hi5(3.44+.42*u),1.0+.09*u+kick(u,.06),610+x,1010+y,0,.3);return embers(embers(molt(f,t),t,1),t+7.3,.8)
def s_melt2(t):
    u=t-30.98;f=cam(hi5(4.20+.40*u),1.74+.16*u+kick(u,.12),640,1085,1.2-1.5*u,.4);w=1+.05*np.sin(t*19)+.03*np.sin(t*31);return embers(embers(light(molt(f,t,1.),np.full((480,270),w)),t,1),t+3.1,.9)
def s_pourkey(t):   # the same pour, seen from the key's side: it runs to the key and fills it
    u=t-30.98;x,y=shake(u,6);return embers(cam(clip(1,1.42+1.22*u),1.72+.10*u+kick(u,.12),640+x,1060+90*e(u)+y,3-2*u),t,.9)
def s_cast(t):u=t-32.0;return embers(cam(clip(1,6.6+.8*u),2.25+.16*u+kick(u),815,1290),t,.9)
TK=32.62;BX,BY=553.,792.5;Z1=21.
F0=None
def s_final(t):
    global F0
    u=t-TK;h=1-e((u-.15)/.95);zp=e((t-33.38)/(END-33.38-.03));z=1.42*np.exp(np.log(Z1/1.42)*zp**1.35);k=e((t-33.38)/.55);cx=555+(BX-555)*k;cy=975+(BY-975)*k
    if zp<=0:return palm(t,'key',z+kick(u,.18)+.05*u,cx,cy,-1*(1-k),heat=h*.98,warm=1.05,lit=1+.05*h)
    z=z+.05*(1.27)*(1-zp)
    F0=s_pour(t-END)
    f=palm(t,'key',z,cx,cy,0,warm=1.05,lit=1.02*(1+.25*zp))
    # the opening pour waits inside the ring; keep the ring's place under the hand's sway
    sway=.9*np.sin(t*1.15)+.35*np.sin(t*2.3+1);px=cx+5*np.sin(t*.9);py=cy+6*np.sin(t*1.4+.5);zz=z*(1+abs(sway)*.03);M=mat(1080,zz,px,py,sway)
    q=M@np.float64([BX,BY,1]);s=zz/Z1;s=max(s,.001);m=np.zeros((H,W),np.uint8);ax=(82*zz,53.5*zz)
    if ax[0]<9000:cv2.ellipse(m,(int(q[0]),int(q[1])),(int(ax[0]),int(ax[1])),4-sway,0,360,255,-1,cv2.LINE_AA)
    s=max(s*1.0,2.2*zz*53.5/1920*0+s);ps=max(s,min(1,2*ax[1]/1920*1.02,1));ps=max(ps,2*ax[0]/1080*1.02) if ps<1 else 1.;ps=min(ps,1.)
    a=np.float32([[ps,0,q[0]*(1-e(zp**3))+540*e(zp**3)-540*ps],[0,ps,q[1]*(1-e(zp**3))+960*e(zp**3)-960*ps]]);g=cv2.warpAffine(F0,a,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
    al=cv2.GaussianBlur(m,(0,0),1.5+.4*zz).astype(np.float32)[...,None]/255*e((t-33.38)/.35);return (f*(1-al)+g*al).astype(np.uint8)
SH=[(0,s_pour),(1.78,s_flood),(2.62,s_cold),(5.0,s_chain),(6.0,s_key),(6.86,s_both),(8.6,s_melt),(10.9,s_voice),(12.88,s_fire),(14.95,s_soft),(16.6,s_guilt),(18.93,s_hand),(20.1,s_mold),(21.9,s_ore),(23.72,s_ore2),(24.92,s_ore3),(26.36,s_ore4),(28.0,s_eyes),(29.52,s_open),(30.98,s_pourkey),(32.0,s_cast),(TK,s_final)]
GR=[np.clip(rng.normal(0,3,(H//2,W//2)),-12,12) for _ in range(6)];GP=[cv2.resize(np.clip(g,0,12).astype(np.uint8),(W,H)) for g in GR];GN=[cv2.resize(np.clip(-g,0,12).astype(np.uint8),(W,H)) for g in GR]
vig=1-.34*np.clip(np.hypot((gx-135)/190,(gy-235)/330)-.45,0,1);scr=1-.33*np.exp(-((gy-388)/62)**2)*np.exp(-((gx-135)/150)**6);_m=scr;SC=np.clip(cv2.resize(np.dstack([vig*_m**2.4,vig*_m**1.5,vig*_m**.75]).astype(np.float32),(W,H))*255,0,255).astype(np.uint8)
def frame(t,n):
    i=max(k for k,s in enumerate(SH) if t>=s[0]-1e-6);f=SH[i][1](t);f=cv2.multiply(f,SC,scale=1/255);j=n%6;return cv2.subtract(cv2.add(f,cv2.merge([GP[j]]*3)),cv2.merge([GN[j]]*3))
if __name__=='__main__':
    a=[float(x) for x in sys.argv[2:]]
    if a:
        S=[cv2.resize(frame(t,int(t*30)),(270,480),interpolation=3) for t in a]
        for s,t in zip(S,a):cv2.putText(s,f'{t:.2f}',(6,20),0,.55,(255,255,255),1)
        while len(S)%8:S.append(S[0]*0)
        cv2.imwrite(sys.argv[1],np.vstack([np.hstack(S[i:i+8]) for i in range(0,len(S),8)]))
    else:
        o=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p {sys.argv[1]}'.split(),stdin=subprocess.PIPE)
        for n in range(int(round(END*30))):o.stdin.write(frame(n/30,n).tobytes())
        o.stdin.close();print(o.wait(),n+1)
