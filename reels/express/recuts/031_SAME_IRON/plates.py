import cv2,numpy as np
E=cv2.imread('empty.png');g=lambda x:cv2.cvtColor(cv2.resize(x,(720,1280),interpolation=3),6)
sf=cv2.SIFT_create(8000)
# polygons (2160x3840, in the source image) holding the object and its shadow
PO={'ore':[(760,1700),(1060,1660),(1330,1740),(1480,1960),(1500,2250),(1330,2520),(1080,2480),(800,2130)],
'shackle':[(690,1750),(1540,1750),(1560,2100),(1500,2420),(1220,2660),(930,2560),(720,2250)],
'key':[(870,1390),(1190,1340),(1370,1440),(1400,1600),(1330,1840),(1420,2200),(1540,2360),(1540,2620),(1250,2800),(1030,2690),(1040,1900),(880,1680)]}
OB={}
for n,p in PO.items():
    I=cv2.imread(n+'.png');m=np.zeros((1280,720),np.uint8);m[380:1080,60:640]=255;cv2.fillPoly(m,[np.int32(p)//3],0)
    k1,d1=sf.detectAndCompute(g(E),None);k2,d2=sf.detectAndCompute(g(I),m)
    M=[a for a,b in cv2.BFMatcher().knnMatch(d2,d1,k=2) if a.distance<.78*b.distance]
    A,inl=cv2.estimateAffinePartial2D(np.float32([k2[x.queryIdx].pt for x in M]),np.float32([k1[x.trainIdx].pt for x in M]),ransacReprojThreshold=5);A[:,2]*=3
    if n=='key':A=np.float64([[1,0,-4],[0,1,8]])
    print(n,len(M),int(inl.sum()),A.round(3).tolist())
    W=cv2.warpAffine(I,A,(2160,3840),flags=cv2.INTER_CUBIC,borderMode=1);q=np.zeros((3840,2160),np.uint8);cv2.fillPoly(q,[np.int32(p)],255);q=cv2.warpAffine(q,A,(2160,3840))
    # tone match on a ring round the object
    ring=(cv2.dilate(q,np.ones((121,121)))>0)&(q==0);c=[E[ring][:,k].mean()/W[ring][:,k].mean() for k in range(3)];W=np.clip(W*np.float32(c),0,255)
    a=cv2.GaussianBlur(cv2.erode(q,np.ones((41,41))),(0,0),26).astype(np.float32)[...,None]/255
    P=(E*(1-a)+W*a).astype(np.uint8);cv2.imwrite('P_'+n+'.png',P)
    # tight matte of the metal: grey where the skin is orange
    lab=cv2.cvtColor(cv2.GaussianBlur(P,(0,0),2),cv2.COLOR_BGR2LAB).astype(int);r=np.int32(cv2.transform(np.float32([p]),A)[0]);roi=np.zeros((3840,2160),np.uint8);cv2.fillPoly(roi,[r],255)
    chroma=np.hypot(lab[...,1]-128,lab[...,2]-128)
    if n=='ore':
        o=((lab[...,0]<62)|(chroma<14))&(roi>0)
    else:o=(chroma<(15 if n=='shackle' else 15))&(roi>0)
    o=o.astype(np.uint8)*255;K=lambda k:cv2.getStructuringElement(2,(k,k));o=cv2.morphologyEx(cv2.morphologyEx(o,cv2.MORPH_CLOSE,K(31)),cv2.MORPH_OPEN,K(13))
    nb,l,st,_=cv2.connectedComponentsWithStats(o);o=(l==1+np.argmax(st[1:,4])).astype(np.uint8)*255
    if n=='ore':o=cv2.morphologyEx(o,cv2.MORPH_CLOSE,K(91))
    cv2.imwrite('M_'+n+'.png',cv2.GaussianBlur(o,(0,0),3))
cv2.imwrite('P_empty.png',E)
# hand matte for parallax
s=cv2.resize(E,(540,960),interpolation=3);G=np.full((960,540),2,np.uint8)
hand=np.int32([[(20,345),(45,340),(110,400),(130,480),(180,400),(190,170),(230,140),(262,190),(265,380),(300,140),(340,125),(355,180),(330,400),(375,200),(420,180),(435,230),(400,420),(465,290),(495,310),(440,520),(390,650),(330,760),(345,960),(20,960),(90,800),(120,700),(60,560),(35,420)]]);cv2.fillPoly(G,hand,3);core=cv2.erode((G==3).astype(np.uint8),np.ones((17,17)));G[core>0]=1
cv2.grabCut(s,G,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK);o=((G==1)|(G==3)).astype(np.uint8);nb,l,st,_=cv2.connectedComponentsWithStats(o);o=(l==1+np.argmax(st[1:,4])).astype(np.uint8)*255;cv2.imwrite('M_hand.png',o)
