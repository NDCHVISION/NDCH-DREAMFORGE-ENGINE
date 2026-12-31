import cv2,numpy as np
im=cv2.imread('/home/claude/work/recall7/plates/plate04.png');H,W=im.shape[:2]
P=lambda pts:[(int((x-810)/.778),int(600+y/.778)) for x,y in pts]
legs=[P(l) for l in [
[(1090,172),(1050,145),(1003,113),(912,176),(885,235),(863,303)],[(1130,212),(1080,190),(1028,163),(937,223),(905,285),(880,354)],
[(1178,234),(1125,222),(1072,213),(1001,273),(970,325),(943,384)],[(1182,247),(1115,244),(1066,300),(1045,360),(1030,421)],
[(1255,198),(1298,113),(1376,160),(1409,215),(1427,302)],[(1262,212),(1322,160),(1378,190),(1405,235),(1424,302)],
[(1268,216),(1325,202),(1388,248),(1418,312)],[(1266,236),(1318,235),(1358,268),(1384,322)]]]
if __name__=='__main__':
    hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype(np.float32);V,S=hsv[...,2],hsv[...,1];yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    wide=np.zeros((H,W),np.uint8);nar=wide.copy()
    for l in legs: cv2.polylines(wide,[np.array(l)],False,255,44);cv2.polylines(nar,[np.array(l)],False,255,15)
    body=np.zeros((H,W),np.uint8);bx,by=P([(1140,138)])[0];hx,hy=P([(1219,228)])[0]
    cv2.ellipse(body,(bx,by),(130,98),40,0,360,255,-1);cv2.ellipse(body,(hx,hy),(72,78),0,0,360,255,-1)
    # top edge of the branch, in plate px
    bt=np.array(P([(810,283),(850,300),(900,345),(945,372),(985,365),(1040,353),(1100,350),(1160,325),(1230,305),(1320,292),(1400,303),(1460,322)]));top=np.interp(np.arange(W),bt[:,0],bt[:,1])
    below=np.clip((yy-top[None]+4)/8,0,1)
    key=np.clip((V-48)/40,0,1)
    hi=np.maximum(wide,body)/255.*key; lo=nar/255.*np.clip((V-95)/40,0,1)*np.clip((S-90)/40,0,1)
    a=hi*(1-below)+cv2.GaussianBlur(lo.astype(np.float32),(3,3),0)*below
    core=np.zeros((H,W),np.uint8);cv2.ellipse(core,(bx,by),(108,80),40,0,360,255,-1);cv2.ellipse(core,(hx,hy),(50,55),0,0,360,255,-1)
    a=cv2.morphologyEx(a.astype(np.float32),cv2.MORPH_CLOSE,np.ones((5,5)))
    a[yy<P([(0,79)])[0][1]]=0                                              # the plucked feather is gone by now
    bk=((V>50)&(body>0)&(yy>=P([(0,79)])[0][1])).astype(np.uint8);bk=cv2.morphologyEx(bk,cv2.MORPH_OPEN,np.ones((9,9)));cs,_=cv2.findContours(bk,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    solid=np.zeros((H,W),np.uint8);cv2.drawContours(solid,[c for c in cs if cv2.contourArea(c)>3000],-1,255,-1);a=np.maximum(a,cv2.GaussianBlur(solid,(3,3),0)/255.)
    k,lab,st,_=cv2.connectedComponentsWithStats((a>.35).astype(np.uint8));keep=np.isin(lab,[i for i in range(1,k) if st[i,4]>150]).astype(np.uint8);a*=cv2.dilate(keep,np.ones((5,5),np.uint8))
    # clean plate: sky from its own blur, branch from its neighbours, no crows, no feathers
    seaY=P([(0,560)])[0][1]
    branch=(yy>top[None]-3)&(xx<P([(1462,0)])[0][0]);fx0,fy0=P([(1398,372)])[0];branch&=~((xx>fx0)&(yy>fy0))
    src=im.astype(np.float32).copy();bad=((V>58)&(yy<top[None]-3)&(yy<P([(0,440)])[0][1])).astype(np.uint8)
    fe=np.zeros((H,W),np.uint8);x0,y0=P([(1400,325)])[0];x1,y1=P([(1575,470)])[0];fe[y0:y1,x0:x1]=1;bad|=fe&(V>50).astype(np.uint8)
    bad=cv2.dilate(bad,np.ones((31,31),np.uint8));bad|=(yy<640).astype(np.uint8);bad|=cv2.dilate((np.maximum(wide,body)>0).astype(np.uint8),np.ones((9,9),np.uint8))&(~branch).astype(np.uint8);bad[branch]=1
    ok=(1-bad).astype(np.float32)
    s=8;so=cv2.resize(ok,(W//s,H//s),interpolation=cv2.INTER_AREA);sc=cv2.resize(src*ok[...,None],(W//s,H//s),interpolation=cv2.INTER_AREA)
    fill=np.zeros_like(sc);wsum=np.zeros(so.shape,np.float32)
    for sig in (3,8,20,50):
        b=cv2.GaussianBlur(sc,(0,0),sig);n=cv2.GaussianBlur(so,(0,0),sig);w=np.clip(n*6,0,1)*(1-wsum);fill+=b/np.maximum(n,1e-5)[...,None]*w[...,None];wsum+=w
    fill=fill/np.maximum(wsum,1e-3)[...,None];fill=cv2.resize(cv2.GaussianBlur(fill,(0,0),2),(W,H),interpolation=cv2.INTER_CUBIC)+np.random.default_rng(1).normal(0,1.6,(H,W,1))
    m=cv2.GaussianBlur((bad*(~branch)).astype(np.float32),(15,15),0)*(~branch);clean=src*(1-m[...,None])+fill*m[...,None]
    hb=cv2.GaussianBlur(cv2.dilate(nar,np.ones((13,13),np.uint8)).astype(np.float32)/255,(7,7),0)*branch
    fr=src.copy();done=hb<.1
    for d in (32,-32,44,-44,60,-60,80,-80):
        dy=int(round(-d*.30));okk=np.roll(np.roll((hb<.1)&branch,-d,1),-dy,0);t=(~done)&okk;fr[t]=np.roll(np.roll(src,-d,1),-dy,0)[t];done|=t
    clean=clean*(1-hb[...,None])+fr*hb[...,None]
    tip=((cv2.dilate(nar,np.ones((7,7),np.uint8))>0)&(xx>P([(1360,0)])[0][0])&branch).astype(np.uint8)
    q=cv2.inpaint(src.clip(0,255).astype(np.uint8),tip*255,5,cv2.INPAINT_TELEA).astype(np.float32);tb=cv2.GaussianBlur(((xx>P([(1360,0)])[0][0])&branch).astype(np.float32),(5,5),0)[...,None]*branch[...,None];clean=clean*(1-tb)+q*tb
    cv2.imwrite('clean4.png',np.clip(clean,0,255).astype(np.uint8));cv2.imwrite('alpha4.png',(a*255).astype(np.uint8))
    z=np.full_like(im,(120,0,120));A=a[...,None];c=(im*A+z*(1-A)).astype(np.uint8)
    cv2.imwrite('/tmp/wt/j3.jpg',np.hstack([c[660:1160,0:860],clean.clip(0,255).astype(np.uint8)[660:1160,0:860]]));cv2.imwrite('/tmp/wt/j4.jpg',cv2.resize(clean.clip(0,255).astype(np.uint8),(640,960)))
