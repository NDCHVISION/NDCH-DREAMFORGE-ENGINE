import sys;_a=sys.argv;sys.argv=['x','none']
src_=open('render.py').read().split("if __name__=='__main__':")[0].replace("in(1,3,4)}","in(1,2,3,4)}").replace("T=14.5","T=13.0834").replace("NDCH  ·  024","NDCH  ·  024 II")
exec(src_);sys.argv=_a
_src=src
def ld(f,a,b):
    c=cv2.VideoCapture(f);F=[]
    while 1:
        ok,x=c.read()
        if not ok:break
        F.append(x if a<=len(F)<b else None)
    return F
G1=ld('src/shot1_glasses_off.mp4',8,72);G2=ld('src/shot2.mp4',8,84)
def gs(F,t):
    return F[int(round(t*24))]
PT=np.zeros((241,2));PT[137]=(230,400)
for rng_ in(range(138,241),range(136,129,-1)):
    for k in rng_:
        q=k-1 if k>137 else k+1;x,y=PT[q].round().astype(int);T_=V[1][q][y-26:y+30,x-62:x+52];R_=V[1][k][y-40:y+44,x-76:x+66];m_=cv2.matchTemplate(R_,T_,cv2.TM_CCOEFF_NORMED);_,_,_,l_=cv2.minMaxLoc(m_);PT[k]=(x+l_[0]-14,y+l_[1]-14)
def arm(im):                                   # clip 4: take the two gold pieces off the arm, filled along the arm; teal back to blue
    h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);g=((h[...,0]>15)&(h[...,0]<38)&(h[...,1]>95)&(h[...,2]>90)).astype(np.uint8);g[:380]=0;g[640:]=0;g[:,:200]=0;g[:,600:]=0
    n,lb,st,ce=cv2.connectedComponentsWithStats(cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((5,5))));c=sorted([i for i in range(1,n) if st[i,4]>70 and st[i,3]>5],key=lambda i:-st[i,4])[:2]
    if len(c)<2:return im
    c.sort(key=lambda i:ce[i,0]);(ax,ay),(bx,by)=ce[c[0]],ce[c[1]];an=math.degrees(math.atan2(by-ay,bx-ax));M=cv2.getRotationMatrix2D(((ax+bx)/2,(ay+by)/2),an,1)
    R=cv2.warpAffine(im,M,(720,1280),flags=cv2.INTER_CUBIC).astype(np.float32);m=cv2.warpAffine(cv2.dilate(np.isin(lb,c).astype(np.uint8),np.ones((11,11))).astype(np.float32),M,(720,1280))
    p=lambda x,y:M@[x,y,1];(px,py),(qx,_)=p(ax,ay),p(bx,by)
    sl=np.arange(720);out=R.copy();y0,y1=int(py-26),int(py+27)
    w=(1-np.clip(m*1.6,0,1))[y0:y1];w[:,:int(px-46)]=0;w[:,int(qx+75):]=0
    z=R[y0:y1];sk=(z[...,2]-z[...,0]>8);w=w*(~sk)
    num=cv2.GaussianBlur(z*w[...,None],(0,0),16,sigmaY=.7);den=cv2.GaussianBlur(w,(0,0),16,sigmaY=.7)[...,None]
    fl=num/(den+1e-3);k=cv2.GaussianBlur(np.clip(m*1.6,0,1),(0,0),1.4)[y0:y1,:,None]*np.clip(den*30,0,1);out[y0:y1]=z*(1-k)+fl*k
    Mi=cv2.invertAffineTransform(M);bk=cv2.warpAffine(out,Mi,(720,1280),flags=cv2.INTER_CUBIC);kk=cv2.warpAffine(np.pad(k[...,0],((y0,1280-y1),(0,0))),Mi,(720,1280))[...,None]
    return np.clip(im*(1-np.clip(kk*1.5,0,1))+bk*np.clip(kk*1.5,0,1),0,255).astype(np.uint8)
def blue(im):
    h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype(np.float32);k=((h[...,0]>66)&(h[...,0]<112)&(h[...,1]>70)&(h[...,2]>28)).astype(np.float32);k[:380]=0;k[760:]=0;k=cv2.GaussianBlur(k,(0,0),1.2)[...,None]
    v=im.max(2,keepdims=True).astype(np.float32);return np.clip(im*(1-k)+v*np.float32([1.08,.36,.10])*k,0,255).astype(np.uint8)
def src(n,t):
    im=_src(n,t)
    if n==4 and t<4.4:im=arm(im)
    if n==4 and t<4.4:im=blue(im)
    if n==4:
        im=im.copy();h_=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);k=((h_[...,0]>15)&(h_[...,0]<38)&(h_[...,1]>95)&(h_[...,2]>70)).astype(np.uint8);k=cv2.GaussianBlur(cv2.dilate(k,np.ones((5,5))).astype(np.float32),(0,0),1.5)[...,None];k[1040:]=0;k[:,:60]=0
        gr=im.max(2,keepdims=True).astype(np.float32);im=np.clip(im*(1-k)+gr*np.float32([.55,.20,.12])*k,0,255).astype(np.uint8)
    if n==4 and (t<1.3 or t>4.6):
        q=im[655:775,170:460].astype(np.float32);k=cv2.GaussianBlur(cv2.dilate((q.max(2)>85).astype(np.uint8),np.ones((3,3))).astype(np.float32),(0,0),1)[...,None];im[655:775,170:460]=np.clip(q*(1-k)+q.max(2,keepdims=True)*np.float32([1.0,.38,.12] if t<2 else [.07,.06,.06])*.95*k,0,255).astype(np.uint8)
    if n==4 and t>4.6:
        q=im[300:760,560:720];z=q.astype(np.int16);k=cv2.dilate(((z[...,0]-z[...,2]>14)&(z[...,0]>34)).astype(np.uint8),np.ones((9,9)));im[300:760,560:720]=cv2.inpaint(q,k,5,cv2.INPAINT_TELEA);return im
    if n!=1:return im
    im=im.copy();fi=min(max(t*24,130),239.9);k0=int(fi);px=PT[k0]*(1-(fi-k0))+PT[min(k0+1,240)]*(fi-k0);x1,cy=px
    for a,b_,u,v in((3,44,-3,16),(178,236,-18,8)):
        X0,X1,Y0,Y1=int(x1+a),int(x1+b_),int(cy+u),int(cy+v);r=im[Y0:Y1,X0:X1];rr=cv2.morphologyEx(cv2.copyMakeBorder(r[...,2],6,6,6,6,cv2.BORDER_REFLECT),cv2.MORPH_TOPHAT,np.ones((7,7)))[6:-6,6:-6]
        z=r.astype(np.int16);sk=((z[...,2]-z[...,0])>25);m=cv2.dilate(((rr>7)&~sk).astype(np.uint8),np.ones((3,3)));
        if a<100:im[Y0:Y1,X0:X1]=cv2.inpaint(r,m,3,cv2.INPAINT_TELEA)
        else:
            bm=(((z[...,0]-z[...,2])>45)&~sk).astype(np.uint8);cl=cv2.morphologyEx(cv2.copyMakeBorder(bm,40,40,40,40,cv2.BORDER_REPLICATE),cv2.MORPH_CLOSE,np.ones((3,39)))[40:-40,40:-40];ker=(0,0);W_=cv2.GaussianBlur(bm.astype(np.float32),ker,3.5)[...,None]+1e-3;fl=cv2.GaussianBlur(r.astype(np.float32)*bm[...,None],ker,6,sigmaY=1.2)/(cv2.GaussianBlur(bm.astype(np.float32),ker,6,sigmaY=1.2)[...,None]+1e-3)
            k=cv2.GaussianBlur(((cl>0)&(bm==0)&~sk).astype(np.float32),(3,3),0)[...,None];im[Y0:Y1,X0:X1]=np.clip(r*(1-k)+fl*k,0,255).astype(np.uint8)
    hs=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);k=((hs[...,1]>88)&((hs[...,0]<20)|(hs[...,0]>172))&(hs[...,2]>45)).astype(np.float32);k[:,:430]=0;k[760:]=0;k=cv2.GaussianBlur(cv2.morphologyEx(k,cv2.MORPH_CLOSE,np.ones((25,25))),(0,0),4)[...,None]
    return np.clip(im*(1-k*np.float32([.52,.46,.40])),0,255).astype(np.uint8)
CHM=np.load('chisel_mask.npy')[...,None];CHI=cv2.imread('slab_w.png').astype(np.float32)   # real chisel painted onto this exact slab; the slab never moves
_s1=src
def src(n,t):
    im=_s1(n,t)
    return im if n!=1 else np.clip(im*(1-CHM)+CHI*CHM,0,255).astype(np.uint8)
sm=lambda x:float(np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)))
S={i:cv2.resize(cv2.imread(f'src/NDCH_030_FRAMES_still_clip0{i}_v2.png'),(W,H),interpolation=3) for i in(3,4)}
gy,gx=np.mgrid[0:480,0:270].astype(np.float32)
up=lambda m:cv2.resize(m.astype(np.float32),(W,H),interpolation=1)[...,None]
def cam(im,z,cx,cy,rot=0,sh=.4,g=1.):          # cx,cy in 1080x1920 space
    k=im.shape[1]/W;h2,w2=H/z/2,W/z/2;cx=np.clip(cx,w2,W-w2);cy=np.clip(cy,h2,H-h2);z*=1+abs(rot)*.02
    M=cv2.getRotationMatrix2D((cx*k,cy*k),rot,z/k);M[0,2]+=540-cx*k;M[1,2]+=960-cy*k
    o=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
    if im.dtype==np.uint8:
        if sh and z/k>1.3:o=cv2.addWeighted(o,1+sh,cv2.GaussianBlur(o,(0,0),1.8),-sh,0)
        o=o.astype(np.float32)/255
    return np.clip(o,0,1)**g
# ---- the copies: one figure lifted from clip 2, multiplied
f0=np.mean([V[2][i].astype(np.float32) for i in range(50,62)],0)[330:930,220:500]/255
bg=(f0[:,:24].mean(1,keepdims=True)+f0[:,-24:].mean(1,keepdims=True))/2
V[2]=None
lum=cv2.GaussianBlur(f0.mean(2)/np.maximum(bg.mean(2),.02),(0,0),1.5);wx=np.exp(-((np.arange(280)-140)/62.)**8)[None]
FIG=1-np.clip(1.25-lum*1.15,0,1)*wx;FIG[:95]=1;GLO=np.clip(f0-f0[...,2:3]*1.05,0,1)*np.exp(-((np.arange(280)-140)/100.)**6)[None,:,None];GLO[260:]=0
def P(q):return (np.array(q,np.float32)-[0,1200])*[1,1]
OUT=P([(45,1300),(60,1277),(130,1267),(250,1267),(370,1273),(430,1300),(480,1308),(535,1303),(590,1275),(700,1262),(850,1265),(930,1278),(936,1350),(905,1365),(890,1480),(860,1545),(700,1573),(610,1566),(565,1530),(540,1440),(522,1390),(490,1376),(458,1390),(440,1450),(410,1530),(370,1561),(250,1573),(130,1556),(95,1500),(72,1372),(47,1360)])
L1=P([(125,1330),(170,1300),(300,1290),(390,1298),(430,1335),(435,1380),(415,1490),(380,1540),(290,1553),(180,1545),(140,1515),(118,1420)]);L2=P([(560,1340),(600,1300),(700,1285),(820,1288),(865,1320),(860,1420),(845,1500),(800,1545),(690,1552),(610,1535),(580,1480),(560,1400)])
def smooth(p):
    p=np.asarray(p,np.float64)
    for _ in range(3):q=np.roll(p,-1,0);p=np.stack([.75*p+.25*q,.25*p+.75*q],1).reshape(-1,2)
    return p
gm=np.zeros((560,1180),np.uint8);sf=lambda p:np.round((smooth(p)+[100,40])).astype(np.int32)
cv2.fillPoly(gm,[sf(OUT)],255,cv2.LINE_AA);hole=np.zeros_like(gm);cv2.fillPoly(hole,[sf(L1),sf(L2)],255,cv2.LINE_AA);RIM=np.clip(gm.astype(np.float32)-hole,0,255)/255;LEN=hole.astype(np.float32)/255
_t=cv2.resize(cv2.imread('src/NDCH_030_FRAMES_still_clip01_v2.png')[740:1220,100:1000],(980,523)).astype(np.float32)/255
TEXR=np.zeros((560,1180,3),np.float32);TEXR[40:560,100:1080]=_t[:520]
_m3=(RIM>.6).astype(np.float32);_w=cv2.GaussianBlur(_m3,(0,0),7)[...,None]+1e-3;_f=cv2.GaussianBlur(TEXR*_m3[...,None],(0,0),7)/_w;TEXR=TEXR*_m3[...,None]+_f*(1-_m3[...,None])
def glasses(w,on=1.,rot=0,heat=0.):                     # w = width of the frames in px; returns premultiplied colour, alpha, pad
    k=w/890.;gw,gh=max(8,int(1180*k)),max(5,int(560*k));pad=int(w*.75)
    r=cv2.resize(RIM,(gw,gh),interpolation=cv2.INTER_AREA);l=cv2.resize(LEN,(gw,gh),interpolation=cv2.INTER_AREA)
    tx=cv2.copyMakeBorder(cv2.resize(TEXR,(gw,gh),interpolation=cv2.INTER_AREA),pad,pad,pad,pad,cv2.BORDER_REPLICATE)
    r=cv2.copyMakeBorder(r,pad,pad,pad,pad,0,value=0);l=cv2.copyMakeBorder(l,pad,pad,pad,pad,0,value=0)
    if rot:M=cv2.getRotationMatrix2D((r.shape[1]/2,r.shape[0]/2),rot,1);r=cv2.warpAffine(r,M,r.shape[::-1]);l=cv2.warpAffine(l,M,l.shape[::-1]);tx=cv2.warpAffine(tx,M,l.shape[::-1])
    edge=np.clip(r-cv2.erode(cv2.GaussianBlur(r,(0,0),max(.4,w*.006)),np.ones((3,3)),iterations=max(1,int(w*.008))),0,1)
    lin=np.linspace(1.15,.75,r.shape[0])[:,None]
    tx=np.clip(tx*np.float32([1.02,1.25,1.25])+np.float32([.05,.02,.014]),0,1)
    c=tx*r[...,None]*lin[...,None]+edge[...,None]*np.float32([.26,.20,.16])*.55+l[...,None]*np.float32([.055,.035,.028])
    c+=cv2.GaussianBlur(r,(0,0),w*.06)[...,None]*np.float32([.05,.012,.004])+.55*heat*(cv2.GaussianBlur(r,(0,0),w*.18)[...,None]*np.float32([.55,.14,.02])+r[...,None]*np.float32([.45,.28,.12]))
    return c*on,r*on
def wear(o,x,y,w,on=1.,rot=0,heat=0.):                  # put lit frames on a face, in place
    if on<=0:return
    c,al=glasses(w,on,rot,heat);h,ww=al.shape;a,b=int(round(x-ww/2)),int(round(y-h/2));x0,x1,y0,y1=max(a,0),min(a+ww,o.shape[1]),max(b,0),min(b+h,o.shape[0])
    if x1<=x0 or y1<=y0:return
    q=np.s_[y0:y1,x0:x1];p=np.s_[y0-b:y1-b,x0-a:x1-a];o[q]=o[q]*(1-al[p][...,None])+c[p]
R0=np.random.default_rng(3)
def body():
    a=np.zeros((1400,460),np.uint8);cv2.ellipse(a,(230,135),(61,84),0,0,360,255,-1,cv2.LINE_AA)
    h=[(196,190),(194,238),(168,262),(118,282),(92,316),(82,390),(74,560),(66,900),(58,1400)];q=h+[(460-x,y) for x,y in h[::-1]]
    cv2.fillPoly(a,[np.round(smooth(q)).astype(np.int32)],255,cv2.LINE_AA);a[1300:]=np.where(np.abs(np.arange(460)-230)<172,255,0)
    return a.astype(np.float32)/255
A0=body();_e=np.clip(A0-cv2.GaussianBlur(np.roll(A0,(10,0),(0,1)),(0,0),9),0,1)*A0;_e[330:]*=.25
TEX=(_e[...,None]*np.float32([.30,.25,.23])*.55+np.float32([.030,.025,.024])*(1+.5*np.cos((np.arange(460)-230)/17.)[None,:,None]*np.clip((np.arange(1400)-300)/200.,0,1)[:,None,None])).astype(np.float32)
CW={}
def crowdc(n,t,tilt=0):
    k=(round(n,1),round(t*8),round(tilt,1))
    if k not in CW:
        if len(CW)>4:CW.clear()
        CW[k]=crowd(n,t,tilt)
    return CW[k]
# ---- his lens (still 3), 1080x1920 space
LP=np.array([(256,768),(276,757),(332,757),(394,769),(402,786),(396,826),(381,858),(360,873),(290,873),(262,861),(250,822),(251,784)],np.int32)
lm=np.zeros((H,W),np.uint8);cv2.fillPoly(lm,[cv2.approxPolyDP(LP,0,True)],255);lm=cv2.GaussianBlur(lm,(0,0),3).astype(np.float32)/255
S3=S[3].astype(np.float32)/255
_gx,_gy=np.meshgrid(np.linspace(-1,1,540),np.linspace(-1,1,960));_r2=(_gx/1.05)**2+(_gy/.62)**2;_kk=1+.20*np.clip(_r2,0,2.2)
_mx=((_gx*_kk*.92+1)/2*W).astype(np.float32);_my=((_gy*_kk*.92+1)/2*H).astype(np.float32);_vg=(1-.45*np.clip(_r2-.35,0,1))[...,None].astype(np.float32)
def eye(refl,k,sweep=1.,dim=1.,blur=0.):
    if refl is not None and k>0:refl=cv2.remap(refl.astype(np.float32),_mx,_my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)*_vg
    return eye_(refl,k,sweep,dim,blur)
def eye_(refl,k,sweep=1.,dim=1.,blur=0.):       # refl: picture seen in the lens
    o=S3*(1+.22*np.exp(-((xx+yy*.35-sweep)/130.)**2)[...,None].astype(np.float32))*dim
    if blur>.3:o=cv2.GaussianBlur(o,(0,0),blur)
    if refl is not None and k>0:
        x0,x1,y0,y1=238,414,672,985;r=cv2.resize(refl[:, :],(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
        m=lm[y0:y1,x0:x1,None]*k;q=np.s_[y0:y1,x0:x1];o[q]=o[q]*(1-m*.72)+np.clip(o[q]*.25+r*1.25,0,1)*m*.95+o[q]*0
    return np.clip(o,0,1)
# ---- man in front, three behind (still 4)
S4=S[4].copy();g=np.full((480,270),cv2.GC_BGD,np.uint8);poly=np.array([(0,42),(30,40),(95,60),(122,90),(134,140),(133,175),(125,205),(108,230),(95,270),(150,330),(200,400),(220,480),(0,480)],np.int32)
cv2.fillPoly(g,[poly],cv2.GC_PR_FGD);cv2.fillPoly(g,[np.array([(0,70),(80,75),(105,140),(95,200),(70,290),(130,350),(180,430),(185,480),(0,480)],np.int32)],cv2.GC_FGD);cv2.fillPoly(g,[np.array([(98,176),(154,176),(154,228),(98,218)],np.int32)],cv2.GC_PR_FGD)
sm4=cv2.resize(S4,(270,480),interpolation=cv2.INTER_AREA);cv2.grabCut(cv2.convertScaleAbs(sm4,alpha=1.8,beta=10),g,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
MM=cv2.GaussianBlur(cv2.resize(((g==1)|(g==3)).astype(np.float32),(W,H),interpolation=1),(0,0),3)
S4f=S4.astype(np.float32)/255;S4f=np.clip(S4f,0,1)**.82
fill=cv2.resize(cv2.inpaint(cv2.resize((S4f*255).astype(np.uint8),(270,480)),cv2.dilate((cv2.resize(MM,(270,480))>.05).astype(np.uint8),np.ones((7,7))),5,cv2.INPAINT_TELEA),(W,H),interpolation=3).astype(np.float32)/255
BK=S4f*(1-MM[...,None])+fill*MM[...,None]
_h=np.ones((H,W),np.float32)
for (x,y,k_) in((680,1164,.80),(810,1152,.25),(930,1158,.3)):_h*=1-k_*(np.exp(-((xx-x)/21.)**4-((yy-y)/25.)**4) if x>700 else np.exp(-(((xx-x)/20.)**2+((yy-y)/29.)**2)**4))
BK*=_h[...,None];S4f=S4f*_h[...,None]
G4=np.zeros((H,W,3),np.float32)
for (x,y,s) in((669,1163,.30),(810,1150,.34),(930,1157,.30)):
    w,h=int(280*s*1.3),int(600*s*1.3);a,b=int(x-w/2),int(y-h*.183);0
PL4=((676,1171,40),(810,1150,44),(930,1157,40))
def rack(u,on):                                # u 0: he is sharp. 1: they are
    b=BK.copy();[wear(b,x,y,w,on) for x,y,w in PL4];kb=14*(1-u);kf=22*u
    if kb>.4:b=cv2.GaussianBlur(b,(0,0),kb)
    f,m=S4f,MM
    if kf>.4:f=cv2.GaussianBlur(S4f*MM[...,None],(0,0),kf);m=cv2.GaussianBlur(MM,(0,0),kf);return np.clip(b*(1-m[...,None])+f*(1-.35*u),0,1)
    return np.clip(b*(1-m[...,None])+f*m[...,None],0,1)
SA=[];ST_=[]
for (ex,ey,fw,rx0,rx1) in((810,1150,44,742,882),(930,1157,40,884,984),(676,1168,40,612,722)):
    k=118/fw;M=np.float32([[k,0,230-ex*k],[0,k,130-ey*k]]);A=cv2.resize(S4,None,fx=.5,fy=.5,interpolation=3);gc=np.full(A.shape[:2],cv2.GC_BGD,np.uint8);a_=[rx0//2,rx1//2,1108//2,1572//2];gc[a_[2]:a_[3],a_[0]:a_[1]]=cv2.GC_PR_FGD
    e2,y2=ex//2,ey//2;gc[y2-12:y2+14,e2-11:e2+11]=1;gc[y2+45:1540//2,e2-19:e2+19]=1;gc[a_[2]:y2+20,a_[0]:e2-24]=cv2.GC_BGD;gc[a_[2]:y2+20,e2+24:a_[1]]=cv2.GC_BGD
    cv2.grabCut(cv2.convertScaleAbs(A,alpha=2.2,beta=8),gc,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK);mk=((gc==1)|(gc==3)).astype(np.uint8);mk=cv2.morphologyEx(cv2.morphologyEx(mk,cv2.MORPH_OPEN,np.ones((3,3))),cv2.MORPH_CLOSE,np.ones((7,7)))
    mk=cv2.GaussianBlur(cv2.resize(mk*1.,(W,H),interpolation=1),(0,0),2);mk=np.clip((mk-.35)/.4,0,1).astype(np.float32)
    al=cv2.warpAffine(mk,M,(460,1400));tx_=cv2.warpAffine(S4f.astype(np.float32),M,(460,1400),flags=cv2.INTER_CUBIC);al[1230:]=al[1229];hd=np.exp(-((np.arange(1400)-120)/85.)**4)[:,None,None];tx_=np.clip(tx_*(1-.55*hd),0,1)*.85;tx_*=(1-.96*np.clip((np.arange(1400)-880)/220.,0,1))[:,None,None]
    HP={810:[(230,59),(262,66),(278,90),(284,140),(286,188),(276,212),(328,238),(350,280),(357,350),(360,424),(96,424),(101,330),(106,295),(122,250),(176,214),(174,190),(180,140),(186,90),(202,66)],
        930:[(222,27),(258,42),(280,85),(289,150),(292,205),(338,248),(357,310),(370,424),(112,424),(120,345),(140,270),(172,232),(160,180),(158,120),(170,65),(192,38)],
        676:[(237,41),(268,52),(284,90),(287,140),(285,178),(276,196),(292,206),(336,250),(350,325),(358,424),(84,424),(98,300),(110,246),(170,208),(186,196),(180,172),(172,130),(177,80),(198,50)]}[ex]
    pm=np.zeros((1400,460),np.uint8);cv2.fillPoly(pm,[np.round(np.array(HP)*16).astype(np.int32)],255,cv2.LINE_AA,4);pm=cv2.GaussianBlur(pm,(0,0),2.0).astype(np.float32)/255;mx=np.clip((np.arange(1400)-385)/30.,0,1)[:,None].astype(np.float32);al=pm*(1-mx)+al*mx
    SA.append(al);ST_.append(tx_.astype(np.float32))
cv2.imwrite('spr.jpg',np.hstack([(np.dstack([a]*3)*(t_*2)+(1-np.dstack([a]*3))*.5)*255 for a,t_ in zip(SA,ST_)]))
CR=[]
for r,(y,s) in enumerate(((800,.17),(832,.225),(878,.30),(945,.41),(1040,.57),(1185,.80))):
    m=int(640/(300*s))+1
    for c in range(-m,m+1):
        if r==5 and c==0 and 0:continue
        CR.append((r,math.hypot((c+(.5 if r%2 else 0))*300*s/170,(3-r)*.9),s*(1+.05*R0.normal()),540+(c+(.5 if r%2 else 0))*300*s+R0.normal()*14*s,y+R0.normal()*16*s,R0.random()))
OD=sorted(range(len(CR)),key=lambda i:CR[i][1]+CR[i][5]*.8);RK={i:k for k,i in enumerate(OD)};NC=len(CR)
HZ=(np.exp(-((xx-540)/560.)**2-((yy-820)/560.)**2)).astype(np.float32)[...,None]*np.float32([.30,.25,.235])+.012
def crowd(n,t,tilt=0):
    o=HZ.copy()
    for i,(r,_,s,x,y,ph) in enumerate(CR):
        w,h=int(460*s),int(1400*s);a,b=int(x-w/2),int(y-130*s);x0,x1,y0,y1=max(a,0),min(a+w,W),max(b,0),min(b+h,H)
        if x1>x0:
            al=cv2.resize(SA[i%3],(w,h),interpolation=cv2.INTER_AREA)[y0-b:y1-b,x0-a:x1-a,None];q=np.s_[y0:y1,x0:x1];sh=.10*(1-r/5.);o[q]=o[q]*(1-al)+al*(cv2.resize(ST_[i%3],(w,h),interpolation=cv2.INTER_AREA)[y0-b:y1-b,x0-a:x1-a]*(.75+.35*r/5)+sh*np.float32([.35,.30,.28])*.3)
        on=float(np.clip(n-RK[i],0,1));wear(o,x,y,118*s,min(1,on*3),tilt,max(0,1-abs(n-RK[i]-.8)/5.) if n<NC else 0.)
    return np.clip(o,0,1)
DK=(1.12*(1-.93*np.clip((yy-1470)/60.,0,1)*np.clip((760-xx)/130.,0,1))*(1-.75*np.clip((640-xx)/40.,0,1)*np.clip((yy-1290)/60.,0,1)))[...,None].astype(np.float32)
def three(a,b,z,x,y,t):
    o=BK.copy()
    for (fx,fy,w),on in zip(((810,1150,44),(676,1171,40),(930,1157,40)),(a,b,b)):wear(o,fx,fy,w,min(1,on)*1.,0,max(math.exp(-max(0,t-.95)*5)*(on==a),math.exp(-max(0,t-1.8)*6)*(t>=1.8)))
    return cam(np.clip(o*DK,0,1),z,x,y)
hit=lambda t,a,k=9:math.exp(-(t-a)*k) if t>=a else 0
EX,EY=326,812
def macro(t,z,refl=None,k=0,sw=0,dim=1,rot=0,blur=0):return cam(eye(refl,k,sw,dim,blur),z,EX,EY,rot)
def lit(im,x,y,h=20,w=62):q=im[y-h:y+h,x-w:x+w].astype(np.float32);return float(np.clip((q[...,0]-q[...,2]).clip(0).mean()/60,0,1))
def clip2(t):
    im=src(2,t).astype(np.float32)/255
    for x,y,w in((362,506,96),(228,486,74),(504,486,74)):
        k=lit(im*255,x,y,20,w//2);X0,X1,Y0,Y1=x-w,x+w,y-70,y+70;p=im[Y0:Y1,X0:X1];gx_,gy_=np.meshgrid(np.arange(X0,X1)-x,np.arange(Y0,Y1)-y)
        m=np.exp(-(gx_/(w*.62))**6-(gy_/30.)**6)[...,None].astype(np.float32);im[Y0:Y1,X0:X1]=p*(1-m*.94)+m*.94*np.float32([.10,.045,.03])*k+0
        wear(im,x,y,w*1.0,min(1,k*2.2))
    return (np.clip(im,0,1)*255).astype(np.uint8)
c2=lambda t,z,cx=540,cy=800,rot=0,g=.92:cam(clip2(t),z,cx,cy,rot,g=g)
DD=.67
# the stone breaks where the chisel meets it: lift the burst off the cap and put it at the tip
def _soft(p,s):
    m=np.zeros((1280,720),np.uint8);cv2.fillPoly(m,[np.int32(p)],255);return cv2.GaussianBlur(m,(0,0),s).astype(np.float32)/255
_PL=G2[44].astype(np.float32);_RG=_soft([(0,120),(300,120),(300,470),(440,500),(455,690),(330,700),(0,600)],10)*(1-_soft([(318,515),(308,452),(424,250),(720,250),(720,520),(352,520),(330,540),(300,540)],4))
_DG=_soft([(0,120),(300,120),(300,505),(215,530),(185,575),(0,590)],8)[...,None]
def tip(f):
    f=f.astype(np.float32);d=f-_PL;l=d.max(2);a_=np.abs(d).max(2);b=cv2.dilate((a_>7).astype(np.uint8),np.ones((13,13))).astype(np.float32);b=(cv2.GaussianBlur(b,(0,0),3)*_RG)[...,None]*.62
    dust=np.repeat(np.clip(d-3,0,None).mean(2,keepdims=True),3,2)*b*_DG;o=f*(1-b)+_PL*b
    M=np.float32([[1.05,0,205-327*1.05],[0,.92,888-520*.92]]);q=cv2.warpAffine(dust,M,(720,1280))
    q=q*(1-_soft([(196,820),(262,700),(420,760),(470,900),(260,860),(214,905)],5)[...,None]*.40)      # behind the steel and the hand
    return np.clip(255-(255-o)*(1-np.clip(q*1.5,0,225)/255.),0,255).astype(np.uint8)
G2=[tip(x) if x is not None and i>=54 else x for i,x in enumerate(G2)]
_S=12.4167                                  # steel meets steel two frames before the loop
def shot(t):
    if t<.31:                                     # the same hit, still landing
        d=hit(t,-.02,8);f=cam(gs(G2,55/24+t),1.62-.10*t+.10*d,470+10*d*math.cos(t*80),900+22*d*math.cos(t*62),g=.86);return f*np.float32([.90,.98,1.06])
    if t<1.80:
        r=three(1,sm((t-1.12)/.1),2.1,800,1240,t) if t>.60 else None
        return macro(t,2.10+.30*(t-.31)+1.05*sm((t-.95)/1.0),r,sm((t-.62)/.14),240+620*(t-.2))
    if t<2.90:
        u=t-1.80;f=three(2,2,2.30-.12*u+.12*hit(t,1.8),800,1215,t);n=3+NC*.55*sm((u-.42)/.6)
        if u>.42:f=cam(crowdc(n,t),1.75-.65*sm((u-.42)/.65),540,960)
        return f+np.float32([.50,.17,.05])*hit(t,1.8,7)*.55
    if t<3.95:
        u=t-2.90;d=hit(t,3.02,8);return cam(src(1,5.62+(u/.12)*.62 if u<.12 else 6.24+1.0*(u-.12)),1.55+.08*u+.08*d,455,1040+46*d*math.cos((t-3.02)*30),g=1.62)*np.float32([.70,.63,.60])*(1-.45*np.clip(np.hypot((xx-520)/660.,(yy-800)/800.)-.42,0,1))[...,None].astype(np.float32)
    if t<4.62:u=t-3.95;return cam(src(4,.55+.6*u),1.55+.1*u,610,740,-11*snap(u,13,8),g=.86)
    if t<5.25:u=t-4.62;return cam(crowdc(NC,t,round(-15*snap(u,13,8))),1.75+.22*u,470,900)
    if t<7.12:
        u=t-5.25;return cam(rack(sm((u-.45)/.85),min(1,max(0,(u-.35)/.3))),1.06+.05*u+.95*sm((u-.75)/1.1),540+260*sm((u-.4)/1.1),1010+215*sm((u-.4)/1.1))
    if t<9.24:
        u=t-7.12;p=sm((u-.15)/1.75);z=2.5*math.exp(2.05*p);n=8+NC*sm(u/1.5)
        c=crowdc(n,t);into=sm((p-.52)/.35)
        a=macro(t,min(z,9),c,min(1,.35+u),1200,1-.35*p,0,4*p) if into<1 else 0
        if into>0:b=cam(c,1.25+1.35*sm((u-1.0)/1.2),600,940);bl=26*sm((u-1.55)/.6);b=cv2.GaussianBlur(b,(0,0),bl) if bl>.4 else b;a=a*(1-into)+b*into
        return a*1.
    if t<11.0:                                    # they come off. his eye never leaves
        k=int(round((t-9.24)*24));a=[8+k] if k<17 else [25+(k-17)*2] if k<25 else [41+k-25]     # one take, quicker past the brow
        f=G1[a[0]] if len(a)<2 else cv2.addWeighted(G1[a[0]],.5,G1[a[1]],.5,0);q=sm((t-9.80)/.75);u=t-9.24
        return cam(f,1.30+.05*u+.34*q,560+30*min(u,.7)+118*q,800-10*min(u,.7)-104*q,g=.92)
    fi=54-round((_S-t)*24);p=min(1,max(0,(t-11.80)/.70))**3
    f=cam(G2[max(8,min(83,fi))],1.04+.06*sm((t-11)/1.2)+.30*p+.06*hit(t,_S,7),500-20*p+7*hit(t,_S,7)*math.cos((t-_S)*70),860+20*p+18*hit(t,_S,7)*math.cos((t-_S)*55),g=.90)
    return f*np.float32([.90,.98,1.06])
TL3=cv2.warpAffine(np.roll(TL,-330,0),np.float32([[.50,0,20],[0,.50,-215]]),(W,H),flags=cv2.INTER_AREA);TS3=np.maximum(shade(TL3,1.9,.8),np.clip(cv2.GaussianBlur(cv2.dilate(TL3[...,3],np.ones((9,9))),(0,0),4)*1.1,0,.88))
CUTS=[.95,1.8,2.9,3.95,4.62,5.25]
def frame(t):
    f=shot(t);q=min(abs(t-c) for c in(7.12,))
    k=sum(8*hit(t,a) for a in(1.8,3.02,3.95,4.62))
    if k>.6:f=cv2.warpAffine(np.float32(f),np.float32([[1.02,0,-10.8+k*math.cos(t*53)],[0,1.02,-19.2+k*math.sin(t*61)]]),(W,H),borderMode=cv2.BORDER_REFLECT_101)
    if 5.25<=t<5.40:f=f*(.55+.45*(t-5.25)/.15)
    return f
CUES=[(0,1.70,[["They","can","copy"],["the","frames."]],["frames."]),(1.80,2.80,[["The","color."]],[]),(2.90,3.80,[["The","weight."]],[]),(3.90,5.15,[["The","exact","angle."]],[]),
(5.30,5.87,[["And","you","start"]],[]),(5.87,7.00,[["watching"],["them","do","it."]],[]),(7.20,8.25,[["Long","enough"],["to","forget"]],["forget"]),(8.25,9.24,[["what","you","were"],["looking","at."]],[]),
(9.50,10.80,[["Take","them","off."]],["off."]),(10.86,13.2,[["They","can't","copy"],["your","hands."]],["hands."])]
def plate(L):return np.maximum(shade(L,2.2,.80),np.clip(cv2.GaussianBlur(cv2.dilate(L[...,3],np.ones((11,11))),(0,0),5)*1.1,0,.88))
LAY=[(a,b,L,plate(L) if a in(0,10.86) else shade(L)) for a,b,l,acc in CUES for L in[np.roll(layer(l,acc,*((114,110) if a in(0,10.86) else (104,102))),72,0)]]
def out(i):
    t=i/FPS;im=frame(t)*VIG
    for a,b,L,sh in LAY:
        if a<=t<b:im=put(im,L,sh,1 if a==0 else 1)
    im=put(im,TL3,TS3,(1. if t>=11.62 else 0.)*min(1,max(0,t-11.62)/.18));im=im+G[i%6][...,None]*.010
    return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='still':
        ts=[float(x) for x in sys.argv[2:]];Q=[cv2.resize(out(int(round(t*FPS))),(270,480),interpolation=cv2.INTER_AREA) for t in ts];n=8
        for s,t in zip(Q,ts):cv2.putText(s,f'{t:.2f}',(6,20),0,.55,(255,255,255),1)
        while len(Q)%n:Q.append(Q[-1]*0)
        cv2.imwrite('st3.jpg',np.vstack([np.hstack(Q[i:i+n]) for i in range(0,len(Q),n)]))
    else:
        a,b=int(sys.argv[3]),int(sys.argv[4])
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','10','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',sys.argv[2]],stdin=subprocess.PIPE)
        for i in range(a,min(b,N)):p.stdin.write(out(i).tobytes())
        p.stdin.close();assert p.wait()==0
