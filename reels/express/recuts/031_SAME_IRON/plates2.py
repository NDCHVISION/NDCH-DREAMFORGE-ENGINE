import cv2,numpy as np
E=cv2.imread('P_empty.png');K=cv2.imread('P_key.png');S=cv2.imread('P_shackle.png');f=1.875
# 1 the shackle gets its crossbar: a bolt cut from the key's own round shaft, lit the same way
X=lambda x:int((x-640)*f+600);Yc=lambda y:int(y*f+1300)
sh=K[Yc(345):Yc(560),int((1520-1280)*f+600):int((1580-1280)*f+600)].copy();bar=cv2.rotate(sh,cv2.ROTATE_90_CLOCKWISE)   # left-lit shaft becomes top-lit bar
x0,x1=X(784),X(1056);y0,y1=Yc(306),Yc(318);L=int(np.hypot(x1-x0,y1-y0));T=62;bar=cv2.resize(bar,(L,T),interpolation=3).astype(np.float32)
v=np.linspace(-1,1,T)[:,None,None];bar=np.clip(bar*0+np.float32([58,62,66])*(.35+1.25*np.exp(-((v+.45)/.34)**2)+.25*np.exp(-((v-.75)/.2)**2)),0,255)
g=np.random.default_rng(2).normal(0,1,(T,L)).astype(np.float32);g=cv2.GaussianBlur(g,(0,0),2.2);bar*=1+.22*(g/g.std())[...,None]*.6
a=np.degrees(np.arctan2(y1-y0,x1-x0));M=cv2.getRotationMatrix2D((L/2,T/2),-a,1);M[0,2]+=(x0+x1)/2-L/2;M[1,2]+=(y0+y1)/2-T/2
B=cv2.warpAffine(bar,M,(2160,3840));m=cv2.warpAffine(np.full((T,L),255,np.uint8),M,(2160,3840));m=cv2.GaussianBlur(m,(0,0),1.6)
sd=cv2.GaussianBlur(np.roll(np.roll(m,46,0),16,1),(0,0),20).astype(np.float32)[...,None]/255
O=cv2.imread('M_shackle.png',0).astype(np.float32)[...,None]/255     # the U stays in front at the eyes
out=S*(1-sd*np.float32([.62,.58,.5])*(1-O));am=m.astype(np.float32)[...,None]/255*(1-O*.96);out=out*(1-am)+B*am
cv2.imwrite('P_shackle.png',out.astype(np.uint8));cv2.imwrite('M_shackle.png',np.maximum(cv2.imread('M_shackle.png',0),m))
# 2 true hand matte by skin colour, plus the sleeve
lab=cv2.cvtColor(cv2.GaussianBlur(cv2.resize(E,(1080,1920),interpolation=3),(0,0),1.2),cv2.COLOR_BGR2LAB).astype(int);old=cv2.resize(cv2.imread('M_hand.png',0),(1080,1920))
skin=((lab[...,1]>133)&(lab[...,2]>134)&(lab[...,0]>22)).astype(np.uint8)*255
near=cv2.dilate(old,np.ones((41,41)));skin&=near;skin=cv2.morphologyEx(skin,cv2.MORPH_OPEN,np.ones((5,5)))
n,l,st,_=cv2.connectedComponentsWithStats(skin);skin=(l==1+np.argmax(st[1:,4])).astype(np.uint8)*255;skin=cv2.morphologyEx(skin,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(17,17)))
inv=255-skin;n,l,st,_=cv2.connectedComponentsWithStats(inv);
for i in range(1,n):
    if st[i,4]<9000:skin[l==i]=255
cuff=old.copy();cuff[:1590]=0;m=np.maximum(skin,cuff);cv2.imwrite('M_hand2.png',m)
w=cv2.imread('p42.png')[60:877,0:460];w=cv2.resize(w,(2160,3840),interpolation=3);w=cv2.GaussianBlur(w,(0,0),16);cv2.imwrite('wall.png',w)
