# Version B: Home Movie 003791 (Los Angeles family, 1958-1960). Same words, length and structure as cut.py (version A).
import cv2,numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont
FPS=30;W,H=1080,1920
def load(n):
    v=cv2.VideoCapture(f'hb/{n}.mp4');F=[]
    while 1:
        ok,f=v.read()
        if not ok:return F
        F.append(f)
C={n:load(n) for n in('punt','walk','away','turn')}
P0=22
# (clip, film frames, output seconds, crop centre x per film frame, y centre, zoom start/end). Film ran at 16 fps.
# the run back (turn 44-63) and the wind-up (punt 0-18) are one take in the film, and the video opens on punt 19: the loop has no cut
C['back']=C['turn'][44:64]+C['punt'][0:19]
pf=[19,20,21,22,23,24]+[P0+k for k in(3,4,5,6,7,8,9,10,11,20,21,22,22)]
px=[1250]*14+[1235,1130,640,500,470]
S=[('punt',pf,1.6,px,752,1.0,1.0),
   ('walk',list(range(27,66)),2.4,[1040,1120,1200],752,1.0,1.05),
   ('away',list(range(52,85)),2.0,[960,960,1010,1040],752,1.0,1.0),
   ('back',list(range(39)),2.0,[1290,1220,1180,1184,1210,1250],752,1.0,1.0)]
rng=np.random.default_rng(91)
def look(f,cx,cy,z):
    h=1040/z;w=h*9/16;cx=min(max(cx,125+w/2),1828-w/2)
    M=np.float32([[w/W,0,cx-w/2],[0,h/H,cy-h/2]])
    g=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    b=cv2.GaussianBlur(g,(0,0),2.2);g=np.clip(cv2.addWeighted(g,1.5,b,-.5,0),0,255).astype(np.float32)/255
    lo=np.float32([.035,.03,.045]);hi=np.float32([.80,.83,.90]);g=np.clip((g-lo)/(hi-lo),0,1.05)   # undo the fade
    y=(g@np.float32([.114,.587,.299]))[...,None];g=y+(g-y)*1.42
    g=np.clip(g*np.float32([.94,1.0,1.03]),0,1.05);g=g+(g-g*g)*(g-.5)*.45
    glow=cv2.resize(cv2.GaussianBlur(cv2.resize(np.maximum(g-.78,0),(135,240)),(0,0),7),(W,H));return g+glow*.3
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);vig=(1-.28*np.clip((((xx-W/2)/(W*.75))**2+((yy-H/2)/(H*.68))**2),0,1.3)**1.5)[...,None]
FP='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf';CR=(242,235,221)
def text(lines,y,size):
    fs=ImageFont.truetype(FP,size);im=Image.new('RGBA',(W,H));sh=Image.new('L',(W,H));d=ImageDraw.Draw(im);s=ImageDraw.Draw(sh)
    for ln in lines:
        x=(W-60-fs.getlength(ln))/2;d.text((x,y),ln,font=fs,fill=CR+(255,));s.text((x,y),ln,font=fs,fill=255,stroke_width=10);y+=138
    a=np.asarray(im).astype(np.float32)/255;sh=np.asarray(sh).astype(np.float32)/255
    sh=np.clip(cv2.GaussianBlur(sh,(0,0),16)+cv2.GaussianBlur(sh,(0,0),4)*.45,0,.8);return a[...,2::-1],a[...,3:],sh[...,None]
T=[(0,1.6,text(['YOU FILMED IT.'],560,150)),(4.03,5.98,text(['THEN YOU HOPED','IT CAME OUT.'],470,112))]
fr=[]
for n,ff,od,cx,cy,z0,z1 in S:
    N=round(od*FPS)
    for i in range(N):
        u=i/N;k=int(u*len(ff));x=cx[k] if len(cx)==len(ff) else float(np.interp(u,np.linspace(0,1,len(cx)),cx))
        fr.append((C[n][min(ff[k],len(C[n])-1)],x,cy,z0+(z1-z0)*u))
N=len(fr);print(N/FPS)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','15','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','vB2.mp4'],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for n,(f,x,cy,z) in enumerate(fr):
    g=look(f,x+1.5*np.sin(n*.9),cy+2*np.sin(n*1.3),z);fl=0
    if fl: g=g+np.float32([.22,.52,.95])*np.clip(1.35-xx/W*.8,0,1.2)[...,None]*fl
    g=g*vig;gr=cv2.resize(rng.normal(0,1,(960,540)).astype(np.float32),(W,H))[...,None];g=(g+gr*.022)*(1+.012*np.sin(n*1.7)+.005*rng.normal())
    for a,b,(c,al,sh) in T:
        t=n/FPS
        if a<=t<b:
            e=(1 if a==0 else min(1,(t-a)/.08+.4))*min(1,(b-t)/.08);g=g*(1-sh*e);g=g*(1-al*e)+c*al*e
    p.stdin.write((np.clip(g,0,1)*255).astype(np.uint8).tobytes())
p.stdin.close();p.wait()
