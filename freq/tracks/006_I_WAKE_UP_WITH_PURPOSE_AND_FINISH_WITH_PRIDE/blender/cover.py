# FREQ 006 covers in the 005 "affirmations" layout: huge Anton type, the runner facing the Acropolis at sunrise, the NDCH emblem.
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
from grade import grade
F='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'; Y=(255,214,0)
def sun(p,sx,sy,k):
    x=cv2.imread(p).astype(np.float32)/255; h,w=x.shape[:2]; YY,X=np.mgrid[0:h,0:w].astype(np.float32); r=np.hypot(X-sx,YY-sy)/k; th=np.arctan2(YY-sy,X-sx)
    dark=cv2.GaussianBlur((x.max(2)<.20).astype(np.float32),(0,0),1.2); ray=.55+.45*np.cos(th*14+1.3*np.sin(th*5)); g=np.exp(-(r/.09)**2)*1.5+np.exp(-r/.22)*.95+np.exp(-r/.75)*.55*ray
    sky=np.clip((sy+.06*k-YY)/(.12*k),0,1)*.75+.25; g=(g*sky*(1-.88*dark))[...,None]*np.array([.16,.55,1.0],np.float32)+(np.exp(-(r/.055)**2)*(1-.88*dark))[...,None]*np.array([.75,.35,.1],np.float32)
    x=x*np.array([.62,.80,1.0],np.float32)*.82; x=1-(1-np.clip(x,0,1))*(1-np.clip(g,0,1)); return Image.fromarray(grade((np.clip(x,0,1)*255).astype(np.uint8),'day')[...,::-1])
def fit(d,s,w): 
    z=20
    while True:
        b=d.textbbox((0,0),s,font=ImageFont.truetype(F,z+2)); 
        if b[2]-b[0]>w: return ImageFont.truetype(F,z)
        z+=2
def line(im,s,x,y,w,fill,box=None,pad=0):
    d=ImageDraw.Draw(im); f=fit(d,s,w-2*pad); b=d.textbbox((0,0),s,font=f); h=b[3]-b[1]
    if box: d.rectangle((x,y,x+w,y+h+2*pad),fill=box)
    d.text((x+pad+(w-2*pad-(b[2]-b[0]))/2-b[0],y+pad-b[1]),s,font=f,fill=fill); return y+h+2*pad
E_=Image.open('/home/claude/ndch-dreamforge-engine/assets/brand/ndch_emblem_gold_rgba.png').convert('RGBA'); E_=E_.crop(E_.getbbox())
def emblem(im,cx,y,w):
    e=E_.resize((w,int(E_.height*w/E_.width)),Image.LANCZOS); a=e.split()[3]; s=Image.new('L',im.size,0); s.paste(a,(int(cx-w/2),y)); s=Image.fromarray(cv2.GaussianBlur(np.array(s),(0,0),9)); im.paste((6,4,2),(0,0),s.point(lambda v:min(255,int(v*1.6)))); im.paste(e,(int(cx-w/2),y),e); return y+e.height
v=sun('out/cov_v.png',SV:=560,1165,1920); v=v.convert('RGB'); a=np.array(v).astype(np.float32); g=np.clip((1050-np.arange(1920))/330,0,1)[:,None,None]; v=Image.fromarray((a*(1-g*.96)).astype(np.uint8))
y=emblem(v,540,190,150)+34
for s,c,b in(('I WAKE UP',(255,255,255),None),('WITH PURPOSE',Y,None),('AFFIRMATIONS',(8,8,8),Y)): y=line(v,s,90,y,900,c,b,18 if b else 0)+26
print('text ends',y); v.save('out/COVER_006_v.jpg',quality=95,subsampling=0)
h=Image.new('RGB',(1920,1080),(6,6,6)); p=sun('out/cov_p.png',420,520,1080); h.paste(p,(1160,0)); a=np.array(h).astype(np.float32); m=np.clip((np.arange(1920)-1160)/220,0,1)**.8; m[:1160]=1; a*=m[None,:,None]; h=Image.fromarray(a.astype(np.uint8)); emblem(h,1810,44,130)
t=Image.new('RGBA',(1210,900),(0,0,0,0)); y=0
for s_,c,b in(('I WAKE UP',(255,255,255,255),None),('WITH PURPOSE',Y+(255,),None),('AFFIRMATIONS',(8,8,8,255),Y+(255,))): y=line(t,s_,0,y,1130,c,b,18 if b else 0)+22
t=t.crop((0,0,1140,y-22)).resize((1140,1000),Image.LANCZOS); h.paste(t,(40,40),t); h.save('out/COVER_006_h.jpg',quality=95,subsampling=0)
