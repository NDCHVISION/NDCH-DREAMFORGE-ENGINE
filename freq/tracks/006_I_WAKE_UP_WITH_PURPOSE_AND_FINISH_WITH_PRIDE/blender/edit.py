# FREQ 006 · edit: grade, beat pulse, transitions, kaleidoscope drop, captions. edit.py <frames> <fps> <WxH> <out.mp4>
import cv2,sys,os,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
from grade import grade; from kaleido import kaleido
F,fps,sz,out=sys.argv[1],float(sys.argv[2]),sys.argv[3],sys.argv[4]; W,H=map(int,sz.split('x')); N=int(194.4*fps)
CUT=[0,3,5.6,8,10,14,18,22,26,30,34,42,48]+list(range(50,66,2))+[66,70,74,78,82,86,90,94,98,106,114,130,134,138,142]+list(range(146,162,2))+[162,166,172,178,188]
NIGHT=lambda t:t<34 or 146<=t
SUNG=lambda bar:bar in {2,6,10,14}|set(range(18,50,2))|set(range(50,178,2))|{182,186,190}
HARD=set(range(50,98,2))|set(range(146,178,2))   # bars with a full kick
over=[cv2.imread(f'out/{n}_1080.png') for n in('over','over')]
fp=lambda s:ImageFont.truetype(FONT,s)
FONT=next(p for p in(sys.argv[5] if len(sys.argv)>5 else '','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if p and os.path.exists(p))
WORDS=[('I',-.82),('WAKE',-.62),('UP',-.44),('WITH',-.30),('PURPOSE',-.12),('AND',.16),('FINISH',.40),('WITH',.65),('PRIDE',.88)]
def text(img,t):
    b=round((t-.06)/2)*2
    if t-b>1.12 or t-b<-.86 or not SUNG(b): return img
    q=t-b; rows=[WORDS[:4],WORDS[4:5]] if q<.12 else [WORDS[5:8],WORDS[8:]]; im=Image.fromarray(img[...,::-1]); d=ImageDraw.Draw(im); m=min(W,H); y=int(H*(.70 if H>W else .74))
    for r,row in enumerate(rows):
        f=fp(int(m*(.060 if r==0 else .118))); ws=[d.textlength(w,font=f) for w,_ in row]; sp=m*.022; x=(W-sum(ws)-sp*(len(row)-1))/2
        for (w,a),ww in zip(row,ws):
            if q>=a-.04: d.text((x,y),w,font=f,fill=(255,196,84) if r else (245,238,226),stroke_width=max(1,int(m*.004)),stroke_fill=(8,6,8))
            x+=ww+sp
        y+=int(m*(.082 if r==0 else .13))
    return np.array(im)[...,::-1].copy()
def zoom(i,z,dx=0,dy=0,a=0):
    h,w=i.shape[:2]; M=cv2.getRotationMatrix2D((w/2,h/2),a,z); M[0,2]+=dx; M[1,2]+=dy; return cv2.warpAffine(i,M,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def raw(k):
    t=k/fps
    if 114<=t<130:
        P=[(.27,.42,8,1.0),(.36,.30,12,1.1),(.30,.62,6,.8),(.22,.5,12,.75)]; s=(t-114)/4; i=min(3,int(s)); e=s-i; e=max(0,(e-.75)/.25); e=e*e*(3-2*e); a,b=P[i],P[min(3,i+1)]
        g=lambda p,q:kaleido(over[0],W,H,t-114,p[2],p[0]+.03*np.sin(t*.7),p[1]+.03*np.cos(t*.5),p[3])
        x=g(a,0); 
        if e>0: x=cv2.addWeighted(x,1-e,g(b,0),e,0)
        return grade(x,'night')
    i=cv2.imread(f'{F}/f_{k:05d}.png')
    if i is None: return np.zeros((H,W,3),np.uint8)
    return grade(cv2.resize(i,(W,H),interpolation=cv2.INTER_CUBIC) if i.shape[:2]!=(H,W) else i,'night' if NIGHT(t) else 'day')
def frame(k):
    t=k/fps; x=raw(k); b=t%2; bar=int(t//2)*2
    if bar in HARD: p=np.exp(-b*5.5); x=zoom(x,1+.045*p,a=.5*p*(1 if bar%4 else -1))
    elif 18<=t<48: x=zoom(x,1+.015*np.exp(-(t%1)*6))
    # light leak across soft cuts, white-gold flash into the drops
    for c in CUT:
        d=t-c
        if c in(10,34,98,106,130,178,188) and abs(d)<.35: w=(1-abs(d)/.35)**2; x=cv2.addWeighted(x,1,np.full_like(x,(60,150,255)),.55*w,0)
        if c in(50,66,82,114,146,162) and 0<=d<.30: w=(1-d/.30)**2; x=cv2.addWeighted(x,1,np.full_like(x,(120,190,235)),.38*w,0)
    if 48.4<=t<50: x=(x*(1-.55*min(1,(t-48.4)/.3))).astype(np.uint8)
    x=text(x,t); im=Image.fromarray(x[...,::-1]); d=ImageDraw.Draw(im); m=min(W,H); f=fp(int(m*.034)); s='NDCH  ·  FREQ 006'; d.text(((W-d.textlength(s,font=f))/2,H*.055),s,font=f,fill=(214,176,104)); return np.array(im)[...,::-1]
if __name__=='__main__':
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-i',os.environ['SONG'],'-map','0:v','-map','1:a','-c:v','libx264','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
    for k in range(N): p.stdin.write(frame(k).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
