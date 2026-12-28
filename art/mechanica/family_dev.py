"""Develop the two renders from family.py: fam_full (everyone) with fam_face (the child at twice the size) laid in, then print and paint."""
import numpy as np,cv2,os; H=os.path.dirname(os.path.abspath(__file__))
x=np.load('fam_full.npy').astype('f4'); y=np.load('fam_face.npy').astype('f4'); x=cv2.resize(x,(3200,4000),interpolation=cv2.INTER_CUBIC); h,w=x.shape[:2]
m=np.zeros((h,w),'f4'); m[int(h*(1-.505)):int(h*(1-.295)),int(w*.380):int(w*.620)]=1; m=cv2.GaussianBlur(m,(0,0),6)[...,None]; x=np.maximum(x*(1-m)+y*m,0); r=np.random.default_rng(3)
tm=lambda x,e:np.clip((lambda y:y*(2.51*y+.03)/(y*(2.43*y+.59)+.14))(np.maximum(x*e,0)),0,1)**(1/2.2)
g=tm(x@np.array([.42,.46,.12],'f4'),1.30); g=np.clip((g-.06)*1.10,0,1)**1.12; g=cv2.GaussianBlur(g,(0,0),1.3); yy,xx=np.mgrid[0:h,0:w].astype('f4'); v=1-.42*np.clip(np.hypot((xx/w-.5)/.62,(yy/h-.48)/.68),0,1.4)**3; n=cv2.GaussianBlur(r.normal(size=(h,w)).astype('f4'),(0,0),1.5)*.075; fade=cv2.resize(r.normal(size=(9,7)).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC)*.018
p=np.clip(g*v*.86+.07+n+fade,0,1); sep=np.dstack([p**.86*.98+.02,p**1.02*.90+.03,p**1.30*.74+.05]); cv2.imwrite(H+'/films/family_photo.jpg',np.clip(sep[...,::-1]*255,0,255).astype('u1'),[1,90])
# the sign painter's version: flat, few colours, hard edges, a line where forms meet
x=cv2.resize(x,(1600,2000),interpolation=cv2.INTER_AREA); h,w=2000,1600; c=tm(x,1.55); s=(np.clip(c,0,1)*255).astype('u1')
for _ in range(4): s=cv2.bilateralFilter(s,9,24,6)
s=cv2.medianBlur(s,5); q=s.reshape(-1,3).astype('f4'); sub=q[r.choice(len(q),60000)]; cv2.setRNGSeed(5); _,lb,cen=cv2.kmeans(sub,13,None,(3,40,.5),2,cv2.KMEANS_PP_CENTERS); d=((q[:,None,:]-cen[None])**2).sum(2); L=d.argmin(1).reshape(h,w).astype('u1'); L=cv2.medianBlur(L,5); lu=cen@np.array([.3,.59,.11]); rank=np.empty(13,int); rank[np.argsort(lu)]=np.arange(13)
pal=np.array([(22,26,38),(34,38,54),(62,38,34),(96,50,36),(128,64,42),(150,62,44),(168,84,54),(186,104,66),(202,126,80),(214,150,98),(226,176,120),(236,202,152),(242,226,190)],'f4'); m=pal[rank][L]*.60+cen[L]*.40
e=cv2.morphologyEx(cv2.cvtColor(s,cv2.COLOR_RGB2GRAY),cv2.MORPH_GRADIENT,np.ones((3,3),'u1')).astype('f4'); e=np.clip((cv2.GaussianBlur(e,(0,0),1.2)-9)/18,0,1); m=cv2.GaussianBlur(m,(0,0),1.)*(1-.72*e[...,None])+np.array([26,24,34],'f4')*.72*e[...,None]
st=cv2.GaussianBlur(r.normal(size=(h,w)).astype('f4'),(0,0),sigmaX=9,sigmaY=1.3); m+=st[...,None]*32; cv2.imwrite(H+'/films/family_mural.jpg',np.clip(m[...,::-1],0,255).astype('u1'),[1,93])
