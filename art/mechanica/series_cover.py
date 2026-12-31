"""The NDCH MECHANICA series mark, laid over a finished cover (cover.py output):
    python3 series_cover.py in.jpg out.jpg [drop]
A dark steel plate with the series name, and a brass rack along its edge, always in the same place. It sits inside
Instagram's 3:4 grid crop (y 240 to 1680), so the series reads on the grid as well as full screen."""
import sys,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H,S=1080,1920,3
def font(sz): return ImageFont.truetype('CG7.ttf',sz)  # made by setup.sh, like cover.py
def spaced(d,t,cx,y,f,gap):
    w=sum(f.getlength(c) for c in t)+gap*(len(t)-1); x=cx-w/2
    for c in t: d.text((x,y),c,font=f,fill=255,anchor='ls'); x+=f.getlength(c)+gap
    return w
def mark():
    m=Image.new('L',(W*S,H*S)); d=ImageDraw.Draw(m); R=lambda *b:d.rectangle([v*S for v in b],fill=255)
    spaced(d,'NDCH MECHANICA',W/2*S,325*S,font(64*S),19*S)
    R(0,EDGE,W,EDGE+5)                                             # the rack: a bar with teeth hanging into the picture
    for i in range(-1,46): X=i*24+6; d.polygon([(v*S,h*S) for v,h in ((X,EDGE+5),(X+12,EDGE+5),(X+9.5,EDGE+17),(X+2.5,EDGE+17))],fill=255)
    return np.asarray(m.resize((W,H),Image.LANCZOS),'f4')/255
EDGE=356
def apply(src,out,drop=0):
    """drop: slide the picture down this many pixels when the plate would cover the emblem."""
    img=cv2.imread(src).astype('f4'); assert img.shape[:2]==(H,W),f'{src} is not {W}x{H}'
    yy=np.mgrid[0:H,0:W][0].astype('f4')
    if drop:
        low=np.vstack([np.repeat(img[:1],drop,0),img[:H-drop]]); k=np.clip((yy-1250)/90,0,1)[...,None]; img=low*(1-k)+img*k
    below=np.clip((yy-EDGE)/90,0,1); img*=(.35+.65*below)[...,None]                       # shadow the plate throws on the picture
    plate=np.array([13,12,14],'f4')*(1+.5*np.clip((yy-200)/156,0,1))[...,None]           # dark steel, lit from below
    rng=np.random.default_rng(7); brush=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype('f4'),(0,0),sigmaX=40,sigmaY=.6); plate=plate+brush[...,None]*9
    on=(yy<EDGE)[...,None]; img=np.where(on,np.clip(plate,0,60),img)
    a=mark(); g=np.where(yy<EDGE,np.interp(yy,[280,306,326],[0,.55,1]),np.interp(yy,[EDGE,EDGE+17],[.15,.8]))
    ramp=np.stack([np.interp(g,[0,.55,1],c) for c in ((168,79,43),(230,171,117),(252,219,168))],-1)  # BGR
    img=img*(1-a[...,None])+ramp*a[...,None]
    cv2.imwrite(out,np.clip(img,0,255).astype('u1'),[1,94])
if __name__=='__main__': apply(sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 0)
