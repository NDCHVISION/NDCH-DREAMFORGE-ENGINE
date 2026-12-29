"""grade + optics + type: python3 comp.py frames_dir out.mp4 [--clean] (poses at 12/s, doubled to 24 fps)"""
import cv2,numpy as np,sys,subprocess,glob,os,json
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920; src,out=(sys.argv+['',''])[1:3]; clean='--clean' in sys.argv
from film_times import *
def F(f,s,wg=None):
    x=ImageFont.truetype('fonts/'+f,s)
    if wg: x.set_variation_by_axes([wg])
    return x
CREAM=(244,232,206)
def layer(draw):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); draw(ImageDraw.Draw(im)); a=np.asarray(im).astype(np.float32); return a[...,:3][...,::-1]*(a[...,3:]/255), a[...,3:]/255
def shadowed(L,k=.75,s=13,dy=4):
    c,a=L; sh=cv2.GaussianBlur(np.roll(a[...,0],dy,0),(0,0),s)[...,None]; sh=np.clip(sh*1.7,0,1)*k; return c,a,sh
LAB=shadowed(layer(lambda d:d.text((W/2,1748),"AI-generated. No human performer is depicted.",font=F('BarlowCondensed-SemiBold.ttf',37),fill=(*CREAM,235),anchor='mm')),.8,7,2)
caps={}
for n,s,e,t in CAPS: caps[(s,e)]=shadowed(layer(lambda d:d.text((W/2,CAPY),t,font=F('BarlowCondensed-Bold.ttf',82),fill=(*CREAM,255),anchor='mm')),.85)
def card(d):
    f=F('Anton-Regular.ttf',226); d.text((W/2,300),"GANTRY",font=f,fill=(*CREAM,255),anchor='mm'); g=F('BarlowCondensed-Bold.ttf',66); s="COLD BREW"; x=W/2-sum(g.getlength(c)+20 for c in s)/2+10
    for c in s: d.text((x,450),c,font=g,fill=(*CREAM,255),anchor='lm'); x+=g.getlength(c)+20
    d.text((W/2,534),"Still on the clock.",font=F('BarlowCondensed-Bold.ttf',80),fill=(*CREAM,255),anchor='mm')
CARD=shadowed(layer(card),.8,26,6)
def lay(draw,H):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); draw(ImageDraw.Draw(im)); a=np.asarray(im).astype(np.float32); return a[...,:3][...,::-1]*(a[...,3:]/255),a[...,3:]/255
def titles(H):
    """text plan per format; 9x16 keeps every word clear of the app buttons and caption strip"""
    P={1920:dict(cap=1420,lab=1852,cy=28,cs=82,ls=37),1350:dict(cap=1190,lab=1312,cy=-120,cs=76,ls=36),1080:dict(cap=930,lab=1030,cy=-175,cs=70,ls=34)}[H]
    def lay(draw):
        im=Image.new('RGBA',(W,H),(0,0,0,0)); draw(ImageDraw.Draw(im)); a=np.asarray(im).astype(np.float32); return a[...,:3][...,::-1]*(a[...,3:]/255),a[...,3:]/255
    def cap(t,y=None): return shadowed(lay(lambda d:d.multiline_text((W/2,(y or P['cap'])-(P['cs']*.5 if '\n' in t else 0)),t,align='center',spacing=14,font=F('BarlowCondensed-Bold.ttf',P['cs']),fill=(*CREAM,255),anchor='mm')),1.0,15,3)
    w=F('BarlowCondensed-SemiBold.ttf',P['ls']).getlength('AI-generated. No human performer is depicted.')/2+26; pl=Image.new('L',(W*2,H*2),0); ImageDraw.Draw(pl).rounded_rectangle((W-2*w,2*P['lab']-56,W+2*w,2*P['lab']+60),16,fill=255); strip=(np.asarray(pl.resize((W,H),Image.LANCZOS)).astype(np.float32)/255*.74)[...,None]
    c,a,sh=CARD; k=P['cy']; mv=lambda z:np.roll(z,k,0)[:H]
    return dict(cap=cap,lab=shadowed(lay(lambda d:d.text((W/2,P['lab']),"AI-generated. No human performer is depicted.",font=F('BarlowCondensed-SemiBold.ttf',P['ls']),fill=(*CREAM,240),anchor='mm')),.95,8,2),card=tuple(map(mv,(c,a,sh))),top=(lambda z:z*z*(3-2*z))(np.clip(1-(np.mgrid[0:H,0:1][0].astype(np.float32)-k-430)/330,0,1))[...,None],strip=strip)
def put(im,L,o=1): c,a,sh=L; im=im*(1-sh*o*(1-a)); return im*(1-a*o)+c*o
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VIG=(1-.34*np.clip(((xx/W-.5)**2*1.1+(yy/H-.47)**2*1.15)*2.1,0,1))[...,None]; TOP=np.clip(1-yy/980,0,1)[...,None]
def grade(im,i,t):
    x=(im.astype(np.float32)/255); lin=x**2.2; hi=np.maximum(lin-.62,0); s=cv2.resize(hi,(W//4,H//4),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(s,(0,0),6)*.9+cv2.GaussianBlur(s,(0,0),22)*.9+cv2.GaussianBlur(s,(0,0),64)*.8; b=cv2.resize(b,(W,H))*np.array([.62,.85,1.12],np.float32); lin=lin+b*.75
    x=np.clip(lin,0,None)**(1/2.2); x=x/(1+np.maximum(x-.86,0)*.6); l=x.mean(2,keepdims=True); x=l+(x-l)*1.06; x=x+(1-np.clip(l*2.6,0,1))*np.array([.020,.012,.0],np.float32)   # cool lift in the blacks
    x=x*VIG; rg=np.random.default_rng(i); g=rg.standard_normal((H//2,W//2)).astype(np.float32); g=cv2.resize(cv2.GaussianBlur(g,(0,0),.7),(W,H),interpolation=cv2.INTER_CUBIC)[...,None]; x=x+g*.017*(1-.5*l); x=x*(1+rg.normal(0,.0045)); dx,dy=rg.normal(0,.35,2)
    return cv2.warpAffine(np.clip(x,0,1.1),np.float32([[1.002,0,dx-1],[0,1.002,dy-2]]),(W,H),borderMode=cv2.BORDER_REFLECT)*255
if __name__=='__main__':
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-crf','14','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-movflags','+faststart',out],stdin=subprocess.PIPE)
    fs=sorted(glob.glob(src+'/f*.png'))
    for f in fs:
        i=int(f[-8:-4]); t=i/12; im=cv2.imread(f); im=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4) if im.shape[1]!=W else im; x=grade(im,i,t)
        for k in (0,1):
            tt=t+k/24; y=x
            if not clean:
                if tt>=CARDT: o=min(1,(tt-CARDT)/.16); y=y*(1-.52*o*TOP); y=put(y,CARD,o)
                for (s,e),L in caps.items():
                    if s<=tt<e: y=put(y,L)
                y=put(y,LAB)
            p.stdin.write(np.clip(y+.5,0,255).astype(np.uint8)[...,::-1].tobytes())
    p.stdin.close(); p.wait()
