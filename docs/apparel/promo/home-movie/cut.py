import cv2,numpy as np,subprocess,os
from PIL import Image,ImageDraw,ImageFont
FPS=30;W,H=1080,1920
def clip(t,d):
    r=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.3f}','-i','saga.mpeg','-t',f'{d:.3f}','-vf','bwdif=0,scale=640:480:flags=lanczos,setsar=1,hqdn3d=2.5:2:5:4,fps=30','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,480,640,3)
# start, source length, output length, crop x start -> end
S=[(300.35,1.72,71/30,158,150),(557.9,2.75,71/30,330,165),(651.62,2.05,71/30,58,352),(478.7,3.55,117/30,172,188)]
LOOP=10
rng=np.random.default_rng(91)
def look(f,x,z=1.0):
    w=270/z;h=480/z;cy=240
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
    im=Image.new('RGBA',(W,H));sh=Image.new('L',(W,H));d=ImageDraw.Draw(im);s=ImageDraw.Draw(sh)
    for ln in lines:
        tot=sum(font.getlength(a) for a,_ in ln);x=(W-60-tot)/2
        for a,c in ln:
            d.text((x,y),a,font=font,fill=c+(255,));s.text((x,y),a,font=font,fill=255,stroke_width=10);x+=font.getlength(a)
        y+=138
    a=np.asarray(im).astype(np.float32)/255;sh=np.asarray(sh).astype(np.float32)/255
    sh=np.clip(cv2.GaussianBlur(sh,(0,0),16)*1.0+cv2.GaussianBlur(sh,(0,0),4)*.45,0,.80)
    return a[...,2::-1],a[...,3:],sh[...,None]
T=[(0,2.35,text([[('WHO REMEMBERS',CR)],[('WAITING',GO)]])),(2.367,4.72,text([[('A WEEK TO SEE',CR)],[('A PICTURE?',GO)]])),(7.35,10.68,text([[('SOME MEMORIES',CR)],[('WERE JUST ',CR),('OURS.',GO)]],330))]
frames=[]
for k,(t,sd,od,x0,x1) in enumerate(S):
    c=clip(t,sd+.2);n=round(od*FPS)
    for i in range(n):
        u=i/n;j=min(len(c)-1,int(u*sd*FPS));frames.append((c[j],float(np.interp(u,[0,.2,.4,.6,.8,1],[45,64,98,168,248,318])) if k==2 else x0+(x1-x0)*u,1+ .05*u))
pre=clip(S[0][0]-LOOP/FPS*S[0][1]/S[0][2],.6)
N=len(frames);print(N/FPS)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','v.mp4'],stdin=subprocess.PIPE)
for n,(f,x,z) in enumerate(frames):
    g=look(f,x,z)
    if n>=N-LOOP:
        a=(n-(N-LOOP)+1)/(LOOP+1);q=look(pre[int((n-(N-LOOP))*S[0][1]/S[0][2])],S[0][3],1.0);a=a*a*(3-2*a);g=g*(1-a)+q*a
    g=g*vig
    gr=cv2.resize(rng.normal(0,1,(960,540)).astype(np.float32),(W,H))[...,None];g=g+gr*.028
    g=g*(1+.012*np.sin(n*1.7)+.006*rng.normal())
    # tiny dust, 1 in 5 frames
    if rng.random()<.2:
        cx,cy=int(rng.integers(60,W-60)),int(rng.integers(60,1100));cv2.ellipse(g,(cx,cy),(int(rng.integers(3,8)),2),float(rng.integers(0,180)),0,360,(.12,.12,.14),-1,cv2.LINE_AA)
    tt=n/FPS
    for a,b,(c,al,sh) in T:
        if a<=tt<b:
            e=1 if a==0 else min(1,(tt-a)/.12+.25); e*=min(1,(b-tt)/.12)
            g=g*(1-sh*e);g=g*(1-al*e)+c*al*e
    p.stdin.write((np.clip(g,0,1)*255).astype(np.uint8).tobytes())
p.stdin.close();p.wait()
