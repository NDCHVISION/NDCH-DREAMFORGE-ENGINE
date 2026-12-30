import cv2,numpy as np,subprocess,os
from PIL import Image,ImageDraw,ImageFont
FPS=30;W,H=1080,1920
def clip(t,d):
    # decode from 3 s earlier and trim: a plain -ss on this MPEG-PS file repeats a frozen first frame
    vf=f'bwdif=0,trim=start=3:end={3+d:.3f},setpts=PTS-STARTPTS,scale=640:480:flags=lanczos,setsar=1,hqdn3d=2.5:2:5:4,fps=30'
    r=subprocess.run(['ffmpeg','-v','error','-ss',f'{t-3:.3f}','-i','saga.mpeg','-t',f'{3+d+.1:.3f}','-vf',vf,'-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,480,640,3)
# start, source length, output length, crop x start -> end
S=[(301.42,1.12,1.6,150,168,240,1,1.05),(556.95,2.75,1.6,330,165,240,1,1.04),(356.35,1.25,1.2,300,205,240,1,1.05),(479.9,2.35,2.4,176,190,240,1,1.06),(272.62,1.15,1.2,206,195,135,1.7,1.82)]
LOOP=10
rng=np.random.default_rng(91)
def look(f,x,z=1.0,cy=240):
    w=270/z;h=480/z;cy=min(max(cy,h/2),480-h/2)
    M=np.float32([[w/W,0,x+135-w/2],[0,h/H,cy-h/2]])
    g=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    b=cv2.GaussianBlur(g,(0,0),5); g=cv2.addWeighted(g,1.55,b,-.55,0).astype(np.float32)/255
    g=np.clip(g*np.float32([.90,1.0,1.07])+np.float32([.0,.008,.018]),0,1)  # warm it
    g=g*.94+.02; g=g+ (g-g*g)*(g-.5)*.35
    glow=cv2.resize(cv2.GaussianBlur(cv2.resize(np.maximum(g-.72,0),(135,240)),(0,0),7),(W,H)); g=g+glow*.35
    return g
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vig=(1-.30*np.clip((((xx-W/2)/(W*.75))**2+((yy-H/2)/(H*.68))**2),0,1.3)**1.5)[...,None]
font=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf',112)
CR=(242,235,221);GO=(226,178,72)
def text(lines,y=1200):
    im=Image.new('RGBA',(W,H));sh=Image.new('L',(W,H));d=ImageDraw.Draw(im);s=ImageDraw.Draw(sh);fs=font if len(lines)>1 else ImageFont.truetype(font.path,150)
    for ln in lines:
        tot=sum(fs.getlength(a) for a,_ in ln);x=(W-60-tot)/2
        for a,c in ln:
            d.text((x,y),a,font=fs,fill=c+(255,));s.text((x,y),a,font=fs,fill=255,stroke_width=10);x+=fs.getlength(a)
        y+=138
    a=np.asarray(im).astype(np.float32)/255;sh=np.asarray(sh).astype(np.float32)/255
    sh=np.clip(cv2.GaussianBlur(sh,(0,0),16)*1.0+cv2.GaussianBlur(sh,(0,0),4)*.45,0,.80)
    return a[...,2::-1],a[...,3:],sh[...,None]
T=[(0,1.6,text([[('YOU FILMED IT.',CR)]],1190)),(4.45,6.76,text([[('THEN YOU HOPED',CR)],[('IT CAME OUT.',CR)]],330))]
frames=[]
for k,(t,sd,od,x0,x1,cy,z0,z1) in enumerate(S):
    c=clip(t,sd+.2);n=round(od*FPS)
    d=np.abs(np.diff(c[:,::8,::8].astype(float),axis=0)).mean((1,2,3));print(t,'longest hold (frames)',max(len(r) for r in ''.join('x' if v<.6 else ' ' for v in d).split(' ')))
    for i in range(n):
        u=i/n;frames.append((c[min(len(c)-1,int(u*sd*FPS))],x0+(x1-x0)*u,z0+(z1-z0)*u,cy))
N=len(frames);print(N/FPS)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','v4.mp4'],stdin=subprocess.PIPE)
for n,(f,x,z,cy) in enumerate(frames):
    g=look(f,x,z,cy)
    fl=0
    if n>=N-13: fl=((n-(N-14))/13)**1.8*.95
    if n<8: fl=.95*(1-(n+1)/9)**1.8
    if fl: g=g+np.float32([.22,.52,.95])*np.clip(1.35-xx/W*.8,0,1.2)[...,None]*fl
    g=g*vig
    gr=cv2.resize(rng.normal(0,1,(960,540)).astype(np.float32),(W,H))[...,None];g=g+gr*.028
    g=g*(1+.012*np.sin(n*1.7)+.006*rng.normal())
    # tiny dust, 1 in 5 frames
    if rng.random()<.2:
        cx,cy=int(rng.integers(60,W-60)),int(rng.integers(60,1100));cv2.ellipse(g,(cx,cy),(int(rng.integers(3,8)),2),float(rng.integers(0,180)),0,360,(.12,.12,.14),-1,cv2.LINE_AA)
    tt=n/FPS
    for a,b,(c,al,sh) in T:
        if a<=tt<b:
            e=1 if a==0 else min(1,(tt-a)/.08+.4); e*=min(1,(b-tt)/.08)
            g=g*(1-sh*e);g=g*(1-al*e)+c*al*e
    p.stdin.write((np.clip(g,0,1)*255).astype(np.uint8).tobytes())
p.stdin.close();p.wait()
