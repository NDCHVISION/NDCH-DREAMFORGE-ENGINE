# S7 v15 pickups: cut-outs from the plates. Writes crow.png, figleg.png, clean3.png, denleg.png, clean8.png, spider5.png, clean5.png
import cv2,numpy as np
R='/home/claude/work/recall7/plates/';load=lambda n:cv2.imread(R+n)
def cut(im,prob,sure,it=6,band=None):
    ys,xs=np.where(prob>0);p=30;y0,y1,x0,x1=max(ys.min()-p,0),ys.max()+p,max(xs.min()-p,0),xs.max()+p
    g=np.full(im.shape[:2],cv2.GC_BGD,np.uint8);g[prob>0]=cv2.GC_PR_FGD
    if band is not None: g[(band>0)&(prob==0)]=cv2.GC_BGD
    g[sure>0]=cv2.GC_FGD;s=g[y0:y1,x0:x1].copy();cv2.grabCut(im[y0:y1,x0:x1],s,None,np.zeros((1,65)),np.zeros((1,65)),it,cv2.GC_INIT_WITH_MASK)
    m=np.zeros(im.shape[:2],np.uint8);m[y0:y1,x0:x1]=np.where((s==1)|(s==3),255,0)
    k,l,st,_=cv2.connectedComponentsWithStats(m);m=np.where(l==1+np.argmax(st[1:,4]),255,0).astype(np.uint8);return m
def poly(sh,pts): m=np.zeros(sh,np.uint8);cv2.fillPoly(m,[np.int32(pts)],255);return m
def line(sh,pts,w): m=np.zeros(sh,np.uint8);cv2.polylines(m,[np.int32(pts)],False,255,w);return m
def save(n,im,m): a=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3),np.uint8)),(3,3),0);cv2.imwrite(n,np.dstack([im,a]))
D=lambda m,k:cv2.dilate(m,np.ones((k,k),np.uint8))
E_=lambda m,k:cv2.erode(m,np.ones((k,k),np.uint8))
G5=[[(560,515),(480,440),(385,262),(268,165),(262,100),(288,44)],[(575,515),(480,470),(370,392),(215,376),(105,432),(54,520)],[(580,550),(440,512),(290,583),(230,670),(215,765)],[(600,585),(500,660),(484,705),(458,795),(487,909)],
       [(755,490),(862,303),(1015,190),(1000,95),(943,32)],[(765,510),(893,383),(1073,358),(1185,406),(1224,494)],[(765,545),(918,495),(1003,590),(1005,680),(975,745)],[(750,580),(850,640),(868,738),(834,831)]]
def shift(im,hole,d):                                              # texture from the right-hand neighbour, so no smear
    h=cv2.GaussianBlur(hole.astype(np.float32)/255,(7,7),0)[...,None];return np.clip(im*(1-h)+np.roll(im,-d,1)*h,0,255).astype(np.uint8)
CROW=[(30,560),(100,490),(165,400),(235,310),(300,245),(400,180),(490,130),(560,85),(640,62),(720,72),(780,105),(805,140),(850,155),(900,195),(930,235),(932,258),(880,240),(820,222),(775,230),(735,250),(715,290),(690,330),(650,385),(600,430),(560,470),(530,500),(490,535),(540,580),(600,585),(628,605),(626,632),(605,612),(560,605),(592,640),(575,640),(530,608),(500,610),(532,650),(530,678),(505,670),(470,625),(480,660),(480,685),(465,680),(440,635),(420,612),(400,615),(360,628),(355,605),(410,595),(385,545),(350,530),(300,540),(230,580),(130,660),(40,735),(0,765),(0,690),(60,610),(150,515),(110,535)]
if __name__=='__main__':
    im=load('plate03.png');sh=im.shape[:2];c=np.array(CROW)/2.4+[0,100];m=poly(sh,c)
    save('crow.png',im,m)
    LEG=[(850,765+100-100),(955,868),(985,960),(1010,1060),(1025,1160),(1032,1252)]
    L=[(846,860),(955,964),(990,1062),(1012,1160),(1028,1252)]                                      # plate px (grid labels)
    im3=im;prob=line(sh,L,44);sure=line(sh,L[:-1],12);m=cut(im3,prob,sure);save('figleg.png',im3,m)
    hole=D(m|line(sh,L,46),9);hole[:864]=0;hole[864:884,:862]=0;hole[862:915,862:912]=255;L2=line(sh,[(895,795),(955,868),(1040,890),(1085,1010),(1105,1100),(1116,1165)],56)|line(sh,[(1020,880),(1080,1000),(1115,1165)],56);cl=shift(im3,hole,64);bad=np.roll(L2,-64,1)&hole;ip=cv2.inpaint(im3,hole,5,cv2.INPAINT_TELEA);bb=cv2.GaussianBlur(bad.astype(np.float32)/255,(9,9),0)[...,None];cl=np.clip(cl*(1-bb)+ip*bb,0,255).astype(np.uint8);cv2.imwrite('clean3.png',cl)
    z=np.full_like(im,(120,0,120));v=lambda im,a:(im*(a[...,None]/255.)+z*(1-a[...,None]/255.)).astype(np.uint8)
    cr=cv2.imread('crow.png',-1);r1=np.hstack([cv2.resize(v(cr[...,:3],cr[...,3])[100:420,0:420],(840,640)),cv2.resize(v(im3,m)[800:1300,760:1160],(512,640)),cv2.resize(cl[800:1300,760:1160],(512,640))]);cv2.imwrite('/tmp/wt/c3.jpg',r1)
    im8=load('plate08.png');sh=im8.shape[:2];L=[(468,611),(440,643),(414,675),(396,722),(380,776)]
    prob=line(sh,L,26);cv2.circle(prob,(468,610),13,255,-1);sure=line(sh,L[:-1],6)|line(sh,L[-2:],3);m=cut(im8,prob,sure);save('denleg.png',im8,m)
    hole=D(m|line(sh,L+[(376,786)],16),9);hole[:,472:]=0;cl=shift(im8,hole,-42);cv2.imwrite('clean8.png',cl)
    r2=np.hstack([cv2.resize(v(im8,m)[580:800,340:560],None,fx=3,fy=3),cv2.resize(cl[580:800,340:560],None,fx=3,fy=3)]);cv2.imwrite('/tmp/wt/c8.jpg',r2)
    im5=load('plate05.png');sh=im5.shape[:2]
    G=G5
    prob=np.zeros(sh,np.uint8)
    for l in G: prob|=line(sh,l,40)
    cv2.ellipse(prob,(592,345),(140,148),15,0,360,255,-1);cv2.ellipse(prob,(670,532),(98,82),0,0,360,255,-1);cv2.polylines(prob,[np.int32([(640,590),(655,632)])],False,255,16);cv2.polylines(prob,[np.int32([(720,590),(708,630)])],False,255,16)
    sure=np.zeros(sh,np.uint8);cv2.ellipse(sure,(592,345),(118,122),15,0,360,255,-1);cv2.ellipse(sure,(670,532),(78,62),0,0,360,255,-1)
    for l in G: sure|=line(sh,l[1:-1],5)
    m=cut(im5,prob,sure);save('spider5.png',im5,m)
    fl=im5.astype(np.float32);mm=m|prob;ok=1-(D(mm,31)>0).astype(np.float32);s=8;W,H=1280,1920;so=cv2.resize(ok,(W//s,H//s),interpolation=cv2.INTER_AREA);sc=cv2.resize(fl*ok[...,None],(W//s,H//s),interpolation=cv2.INTER_AREA);b=cv2.GaussianBlur(sc,(0,0),14)/np.maximum(cv2.GaussianBlur(so,(0,0),14),1e-3)[...,None]
    b=cv2.resize(b,(W,H),interpolation=cv2.INTER_CUBIC);h=cv2.GaussianBlur((D(mm,15)>0).astype(np.float32),(0,0),6)[...,None];cl=fl*(1-h)+b*h;yy=np.arange(H,dtype=np.float32)[:,None,None];k=np.clip((905-yy)/45,0,1);X_=np.arange(W)[None,:,None];k=np.maximum(k,np.clip((75-np.abs(X_-472))/18,0,1)*np.clip((916-yy)/8,0,1));lum=cv2.GaussianBlur(np.minimum(cl,60),(0,0),70).max(2,keepdims=True);top=lum*np.array([.30,.62,1.],np.float32)*np.clip((yy-60)/-900+1,0,1);cl=cl*(1-k)+top*k+np.random.default_rng(3).normal(0,1.3,(H,W,1))*k;cv2.imwrite('clean5.png',np.clip(cl,0,255).astype(np.uint8))
    cv2.imwrite('/tmp/wt/c5.jpg',np.hstack([v(im5,m)[0:1000],np.clip(cl,0,255).astype(np.uint8)[0:1000]])[::2,::2])
