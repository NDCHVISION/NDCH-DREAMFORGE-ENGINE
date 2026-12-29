import cv2,numpy as np
f=cv2.imread('f_122.jpg')
L=[(638,1100),(622,1106),(616,1122),(616,1140),(602,1152),(580,1160),(568,1175),(560,1205),(552,1230),(545,1265),(540,1312),(546,1314),(545,1330),(536,1352),(541,1356),(549,1345),(557,1328),(558,1314),(568,1314),(578,1285),(584,1243),(590,1243),(588,1280),(577,1320),(570,1360),(562,1400),(568,1425),(573,1450),(577,1490),(576,1510),(568,1525),(571,1542),(576,1550),(574,1562),(604,1562),(606,1490),(610,1452),(640,1448),(655,1455),(655,1488),(662,1525),(670,1562),(697,1562),(689,1530),(688,1512),(677,1488),(682,1455),(690,1430),(697,1395),(692,1330),(684,1290),(680,1240),(686,1240),(698,1280),(708,1312),(718,1314),(721,1330),(728,1354),(736,1355),(735,1342),(732,1312),(738,1308),(728,1260),(715,1210),(702,1172),(690,1160),(668,1152),(656,1138),(660,1118),(652,1105)]
m0=np.zeros(f.shape[:2],np.uint8); cv2.fillPoly(m0,[np.int32(L)],255)

hand=np.zeros(f.shape[:2],np.uint8)
for p in ([(551,1310),(549,1330),(543,1349)],[(724,1310),(727,1330),(731,1347)]): cv2.polylines(hand,[np.int32(p)],False,255,15,cv2.LINE_AA)
boot=np.zeros_like(hand); cv2.fillPoly(boot,[np.int32([(566,1532),(602,1532),(605,1560),(603,1568),(560,1568),(558,1555)])],255); cv2.fillPoly(boot,[np.int32([(666,1532),(692,1532),(703,1556),(703,1568),(664,1568),(664,1552)])],255)
add=cv2.GaussianBlur(cv2.bitwise_or(hand,boot),(0,0),1.2).astype(np.float32)[...,None]/255
f0=f.copy(); src=(f*(1-add)+np.array([8,8,10])*add).astype(np.uint8); m1=cv2.bitwise_or(m0,cv2.threshold(cv2.bitwise_or(hand,boot),127,255,0)[1])
k=1.19; ax,ay=640,1562; M=np.float32([[k,0,ax-k*ax],[0,k,ay-k*ay]])
big=cv2.warpAffine(src,M,(1080,1920),flags=cv2.INTER_CUBIC); mb=cv2.warpAffine(m1,M,(1080,1920),flags=cv2.INTER_LINEAR)
left=cv2.bitwise_and(cv2.dilate(m0,np.ones((9,9))),cv2.bitwise_not(cv2.erode(mb,np.ones((5,5)))))
b=cv2.inpaint(f,left,7,cv2.INPAINT_TELEA)
rail=np.zeros(f.shape[:2],np.uint8); cv2.polylines(rail,[np.int32([(500,1331),(600,1333),(700,1330),(790,1323)])],False,255,9,cv2.LINE_AA)
ra=(cv2.GaussianBlur(rail,(0,0),.8).astype(np.float32)/255*(cv2.dilate(left,np.ones((5,5)))>0))[...,None]
col=f[1328:1333,745:765].reshape(-1,3).mean(0); b=(b*(1-ra)+col*ra).astype(np.uint8)
a=cv2.GaussianBlur(cv2.erode(mb,np.ones((3,3))),(0,0),1.1).astype(np.float32)[...,None]/255
o=b*(1-a)+big*a*.85
# contact shadow
sh=np.zeros(f.shape[:2],np.float32); cv2.ellipse(sh,(570,1570),(48,9),0,0,360,1,-1); cv2.ellipse(sh,(692,1570),(48,9),0,0,360,1,-1); sh=cv2.GaussianBlur(sh,(0,0),6)[...,None]; o=o*(1-.7*sh*(1-a))
# warm rim: the lamp is in front of him, so light wraps the edges
A=a[...,0]; inn=cv2.GaussianBlur(A,(0,0),5); rim=np.clip(A*(1-inn)*2.2,0,1); Y=np.arange(1920)[:,None]; rim=cv2.GaussianBlur(rim.astype(np.float32),(0,0),1.6)*(.15+.85*np.clip((Y-1400)/110,0,1)); o=o+rim[...,None]*np.array([40,86,132])*.26
# the railing stands between him and us
fr=np.zeros(f.shape[:2],np.uint8); hl=np.zeros_like(fr)
R=[(470,1329),(500,1331),(600,1333),(700,1330),(790,1323)]
cv2.polylines(fr,[np.int32(R)],False,255,10,cv2.LINE_AA); cv2.polylines(hl,[np.int32([(x,y-5) for x,y in R])],False,255,2,cv2.LINE_AA)
R2=[(470,1408),(560,1411),(640,1412),(720,1407),(790,1402)]; cv2.polylines(fr,[np.int32(R2)],False,255,6,cv2.LINE_AA); cv2.polylines(hl,[np.int32([(x,y-3) for x,y in R2])],False,255,2,cv2.LINE_AA)
only=(cv2.GaussianBlur(mb,(0,0),1.)/255.)[...,None]
FR=fr[...,None]/255.*only; o=o*(1-FR)+np.array([15,16,18])*FR; HL=hl[...,None]/255.*only; o=o+HL*np.array([10,14,17])*.6
cv2.imwrite('f_122k.png',np.clip(o,0,255).astype(np.uint8)); c=o[1000:1640,440:860]; cv2.imwrite('k2.png',cv2.resize(np.clip(c*2,0,255).astype(np.uint8),None,fx=2,fy=2))
