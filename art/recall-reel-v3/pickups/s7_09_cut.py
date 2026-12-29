import cv2,numpy as np
im=cv2.imread('/home/claude/work/recall7/plates/plate09.png');H,W=im.shape[:2]
legs=[[(470,735),(400,703),(330,703),(290,727),(255,768),(231,810)],[(470,742),(395,728),(340,748),(303,790),(277,848)],
[(470,752),(405,742),(375,772),(352,815),(338,862)],[(488,760),(455,775),(440,810),(431,845),(427,884)],
[(548,708),(577,680),(625,685),(665,725),(688,770),(701,806)],[(550,735),(597,703),(640,728),(672,775),(688,812)],[(545,757),(595,763),(625,805),(648,864)]]
pr=np.zeros((H,W),np.uint8)
for l in legs: cv2.polylines(pr,[np.array(l)],False,255,30)
cv2.ellipse(pr,(440,662),(92,75),35,0,360,255,-1);cv2.ellipse(pr,(505,725),(55,50),0,0,360,255,-1)
hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);g=((hsv[...,2]>120)&(hsv[...,1]>120)).astype(np.uint8)*255
gc=np.full((H,W),cv2.GC_BGD,np.uint8);gc[pr>0]=cv2.GC_PR_BGD;gc[(pr>0)&(g>0)]=cv2.GC_PR_FGD
core=np.zeros_like(pr);cv2.ellipse(core,(440,660),(72,55),35,0,360,255,-1);cv2.ellipse(core,(505,725),(42,38),0,0,360,255,-1)
gc[core>0]=cv2.GC_FGD
y0,y1,x0,x1=580,900,210,730
sub=gc[y0:y1,x0:x1].copy();cv2.grabCut(im[y0:y1,x0:x1],sub,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
m=np.zeros((H,W),np.uint8);m[y0:y1,x0:x1]=np.where((sub==1)|(sub==3),255,0)
k,lab,st,_=cv2.connectedComponentsWithStats(m);m=np.where(lab==1+np.argmax(st[1:,4]),255,0).astype(np.uint8)
cv2.imwrite('mask.png',m)
hole=cv2.dilate(m,np.ones((13,13),np.uint8))
hole|=cv2.dilate(pr&g,np.ones((7,7),np.uint8))
clean=cv2.inpaint(im,hole,9,cv2.INPAINT_TELEA);cv2.imwrite('clean.png',clean)
z=np.full_like(im,(120,0,120));a=(m/255.)[...,None]
v=np.hstack([(im*a+z*(1-a)).astype(np.uint8)[560:960,150:950],clean[560:960,150:950]]);cv2.imwrite('/tmp/wt/cut.jpg',v)
