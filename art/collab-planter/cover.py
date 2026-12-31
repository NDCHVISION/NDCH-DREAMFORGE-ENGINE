import numpy as np,cv2,json
from PIL import Image,ImageDraw,ImageFont
import post0 as P,shots as S
W,H=1080,1920; x,z=P.exr('cov/h1_0060.exr'); g=P.grade(x,z,S.R['h1'].ex+.15,None); g=(np.clip(g,0,1)*255).astype(np.uint8)
M=np.float32([[1.06,0,-.03*W],[0,1.06,-40]]); g=cv2.warpAffine(g,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
yy=np.arange(H)[:,None,None]; g*=1-.72*np.clip((760-yy)/420,0,1)**.8*.9; g*=1-.65*np.clip((yy-1480)/300,0,1)
im=Image.fromarray(np.clip(g,0,255).astype(np.uint8)).convert('RGBA'); d=ImageDraw.Draw(im); F=lambda n,s:ImageFont.truetype(f'fonts/{n}.ttf',s); CR=(245,242,235,255); GD=(233,196,106,255)
y=262
for s,c in(('THE MAN WHO',CR),('STOLE HIMSELF',GD)):
    f=F('Anton',200); q=F('Anton',int(200*900/d.textlength(s,font=f))); b=q.getbbox(s); d.text((540,y-b[1]),s,font=q,fill=c,anchor='mt' if False else 'ma',stroke_width=2,stroke_fill=(8,6,5,255)); y+=b[3]-b[1]+26
def sp(y,s,f,c,tr):
    w=sum(d.textlength(k,font=f)+tr for k in s)-tr; x_=540-w/2
    for k in s: d.text((x_,y),k,font=f,fill=c,anchor='lm'); x_+=d.textlength(k,font=f)+tr
sp(y+34,'ROBERT SMALLS, 1862',F('Bebas',64),CR,7)
em=Image.open('fonts/emblem.png').convert('RGBA'); em=em.crop(em.getbbox()); em=em.resize((int(em.width*104/em.height),104),Image.LANCZOS); im.alpha_composite(em,(540-em.width//2,1392))
for out,line in(('cover_vertical.jpg','@TRUECRIMESBYAMMA  ×  @NDCHVISION'),('cover_vertical_solo.jpg','@NDCHVISION')):   # solo: used unless she agrees to the credit
    base=im.copy(); d=ImageDraw.Draw(base); sp(1822,line,F('Bebas',46),CR,2); base.convert('RGB').save(out,quality=94); print(out,base.size)
