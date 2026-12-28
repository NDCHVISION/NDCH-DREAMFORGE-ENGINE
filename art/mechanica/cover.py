"""Cover from a clean film frame: python3 cover.py frame.jpg "TITLE" "first line" out.jpg [emblem]
The mark must be on every cover; pass `emblem` when the frame does not already show it."""
import sys,os,cv2,numpy as np,cairocffi as cairo
from PIL import ImageFont,Image,ImageDraw
W,H=1080,1920; fr,T,sub,out=sys.argv[1:5]; F='CG7.ttf'
img=cv2.resize(cv2.imread(fr),(W,H),interpolation=cv2.INTER_CUBIC).astype('f4'); yy=np.mgrid[0:H,0:W][0]; K=float(os.environ.get('DARK','.74')); img*=(1-K*np.clip((yy-1270+(K-.74)*500)/250,0,1))[...,None]
def fit(t,mx,sz,gap):
    while True:
        f=ImageFont.truetype(F,sz); w=sum(f.getlength(c) for c in t)+gap*(len(t)-1)
        if w<=mx: return f,w
        sz-=2
L=Image.new('L',(W,H)); d=ImageDraw.Draw(L); f,w=fit(T,930,190,12); x=(W-w)/2; base=1552
for c in T: d.text((x,base),c,font=f,fill=255,anchor='ls'); x+=f.getlength(c)+12
S=Image.new('L',(W,H)); d=ImageDraw.Draw(S); f2,_=fit(sub,930,58,0); d.text((W/2,1642),sub,font=f2,fill=255,anchor='ms')
g=np.interp(yy,[base-f.size*.68,base-f.size*.30,base],[0,.55,1]); ramp=np.stack([np.interp(g,[0,.55,1],[p,q,r]) for p,q,r in ((168,79,43),(230,171,117),(252,219,168))],-1)
a=np.asarray(L,'f4')/255; b=np.asarray(S,'f4')/255; sh=cv2.GaussianBlur(np.maximum(a,b),(0,0),14); img*=(1-.75*np.clip(sh*1.4,0,1))[...,None]; img=img*(1-a[...,None])+ramp*a[...,None]; img=img*(1-b[...,None])+np.array([225,240,245])*b[...,None]
if 'emblem' in sys.argv:
    e=cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../assets/brand/ndch_emblem_gold_rgba.png'),-1).astype('f4'); ys,xs=np.where(e[...,3]>20); e=e[ys.min():ys.max()+1,xs.min():xs.max()+1]; h=150; e=cv2.resize(e,(round(e.shape[1]*h/e.shape[0]),h),interpolation=cv2.INTER_AREA); X=(W-e.shape[1])//2; Y=1235; al=e[...,3:]/255; s=np.zeros((H,W),'f4'); s[Y:Y+h,X:X+e.shape[1]]=al[...,0]; img*=(1-.7*np.clip(cv2.GaussianBlur(s,(0,0),16)*1.5,0,1))[...,None]; r=img[Y:Y+h,X:X+e.shape[1]]; r[:]=r*(1-al)+e[...,:3]*al
cv2.imwrite(out,np.clip(img,0,255).astype('u1'),[1,94])
