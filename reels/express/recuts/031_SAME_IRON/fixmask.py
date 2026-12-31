import cv2,numpy as np
S=lambda pts,ox:np.int32([[(x-ox)*1.875+600,y*1.875+1300] for x,y in pts])
m=np.zeros((3840,2160),np.uint8)
cv2.fillPoly(m,[S([(708,290),(732,258),(775,258),(797,290),(797,325),(784,345),(782,400),(805,460),(855,505),(930,522),(1000,505),(1043,455),(1058,400),(1058,350),(1045,330),(1045,295),(1065,275),(1105,275),(1128,300),(1126,335),(1113,350),(1110,440),(1080,520),(1025,575),(940,600),(855,590),(780,540),(738,460),(732,345),(708,325)],640)],255)
cv2.imwrite('M_shackle.png',cv2.GaussianBlur(m,(0,0),4))
m[:]=0;f=1.875;E=lambda c,a,v:cv2.ellipse(m,(int(c[0]*f+600),int(c[1]*f+1300)),(int(a[0]*f),int(a[1]*f)),4,0,360,v,-1)
E((273,150),(113,87),255);E((270,152),(85,55),0)
for p in([(1518,215),(1580,215),(1572,290),(1585,300),(1590,318),(1580,330),(1577,700),(1555,712),(1527,700),(1524,330),(1515,318),(1518,295),(1530,285)],[(1575,572),(1663,572),(1663,610),(1625,612),(1625,632),(1662,640),(1660,678),(1575,670)]):cv2.fillPoly(m,[S(p,1280)],255)
cv2.imwrite('M_key.png',cv2.GaussianBlur(m,(0,0),4))
# key plate: beside the ring keep the master's own fingers
E0=cv2.imread('P_empty.png').astype(np.float32);K=cv2.imread('P_key.png').astype(np.float32)
t=cv2.GaussianBlur(cv2.dilate(m,np.ones((25,25))),(0,0),7).astype(np.float32)/255;y=np.clip((np.arange(3840)-1640)/120,0,1)[:,None];inner=np.zeros((3840,2160),np.uint8);cv2.ellipse(inner,(1106,1585),(170,112),4,0,360,255,-1);t=np.maximum(np.maximum(t,cv2.GaussianBlur(inner,(0,0),6)/255.),y)[...,None]
cv2.imwrite('P_key.png',(E0*(1-t)+K*t).astype(np.uint8))
