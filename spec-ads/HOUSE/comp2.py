"""grade + type + label: python3 comp2.py mara|pip frames_dir mix.wav out.mp4 [--clean]"""
import cv2,numpy as np,sys,subprocess,glob
from PIL import Image,ImageDraw,ImageFont
ad,src,wav,out=sys.argv[1:5]; clean='--clean' in sys.argv; T=__import__(ad+'_times'); W,H=1080,1920
F=lambda f,s:ImageFont.truetype('fonts/'+f+'.ttf',s); CREAM=(250,238,212)
CF,CS={'mara':('ZillaSlab-Bold',80),'pip':('LilitaOne',84)}[ad]; CAPY,LABY=1462,1592
def layer(draw):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); draw(ImageDraw.Draw(im)); a=np.asarray(im).astype(np.float32); return a[...,:3]*(a[...,3:]/255),a[...,3:]/255
def shadowed(L,k=.75,s=13,dy=4):
    c,a=L; sh=cv2.GaussianBlur(np.roll(a[...,0],dy,0),(0,0),s)[...,None]; return c,a,np.clip(sh*1.8,0,1)*k
def box(L,pad=70):
    c,a,sh=L; ys=np.where(np.maximum(a,sh).max((1,2))>.004)[0]; y0,y1=max(0,ys[0]-4),min(H,ys[-1]+4); return y0,y1,c[y0:y1],a[y0:y1],sh[y0:y1]
def label(d):
    f=F('BarlowCondensed-Bold',42); w=f.getlength("AI-generated. No human performer is depicted."); d.rounded_rectangle((W/2-w/2-26,LABY-34,W/2+w/2+26,LABY+34),16,fill=(14,9,6,150)); d.text((W/2,LABY),"AI-generated. No human performer is depicted.",font=f,fill=(*CREAM,255),anchor='mm')
LAB=box(shadowed(layer(label),.85,8,2))
caps=[]
import json; L=json.load(open(f'vo/lips_{ad}.json')); ks=list(T.VO)
for n,k in enumerate(ks):
    s=T.VO[k]-.04; e=T.VO[k]+L[k]['dur']+.30; e=min(e,T.VO[ks[n+1]]-.06) if n+1<len(ks) else e; e=min([e]+[c-.02 for c in T.CUT.values() if c>s+.3])
    cs=CS
    while F(CF,cs).getlength(T.TX[k])>890: cs-=2
    caps.append((s,e,box(shadowed(layer(lambda d:d.text((W/2,CAPY),T.TX[k],font=F(CF,cs),fill=(255,250,236,255),anchor='mm',stroke_width=3,stroke_fill=(20,12,6,255))),.8))))
def card(d):
    if ad=='mara':
        d.text((W/2,262),"HARROW",font=F('ZillaSlab-Bold',212),fill=(*CREAM,255),anchor='mm'); g=F('ZillaSlab-Bold',62); s="PACK CO."; x=W/2-sum(g.getlength(c)+20 for c in s)/2+10
        for c in s: d.text((x,396),c,font=g,fill=(*CREAM,255),anchor='lm'); x+=g.getlength(c)+20
        for x in range(170,W-190,46): d.rounded_rectangle((x,456,x+30,463),4,fill=(226,178,92,255))
        d.text((W/2,520),"Built for people who exist.",font=F('ZillaSlab-SemiBold',66),fill=(*CREAM,255),anchor='mm')
    else:
        f=F('Anton-Regular',160); a,b=f.getlength("SMALL "),f.getlength("MENACE"); x=W/2-(a+b)/2; d.text((x,232),"SMALL",font=f,fill=(*CREAM,255),anchor='lm'); d.text((x+a,232),"MENACE",font=f,fill=(255,104,54,255),anchor='lm')
        d.text((W/2,374),"Small pepper. Long memory.",font=F('LilitaOne',64),fill=(*CREAM,255),anchor='mm')
CARD=box(shadowed(layer(card),.85,24,6))
def put(im,B,o=1): y0,y1,c,a,sh=B; r=im[y0:y1]; r=r*(1-sh*o*(1-a)); im[y0:y1]=r*(1-a*o)+c*o
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VIG=(1-(.30 if ad=='mara' else .16)*np.clip(((xx/W-.5)**2*1.1+(yy/H-.47)**2*1.1)*2.1,0,1))[...,None]; TOP=np.clip(1.15-yy/760,0,1)[...,None]; LOW=(np.exp(-((yy-1490)/190)**2)*.22)[...,None]
def grade(im,i):
    x=im.astype(np.float32)/255; s=cv2.resize(x,(W//4,H//4),interpolation=cv2.INTER_AREA)**2.2; h=np.maximum(s-.60,0); b=cv2.GaussianBlur(h,(0,0),7)*.7+cv2.GaussianBlur(h,(0,0),30)*.6; b=cv2.resize(b,(W,H)); x=(x**2.2+b*np.array([1.1,.86,.62],np.float32)*.6)**(1/2.2)
    x=np.clip(x,0,None)**(.88 if ad=='mara' else .98); x=x if ad=='mara' else np.clip(x+.55*x*(1-x)*(x-.50),0,1.2); l=x.mean(2,keepdims=True); x=l+(x-l)*(1.20 if ad=='mara' else 1.12); x=x+(x-cv2.GaussianBlur(x,(0,0),1.3))*.35; x*=VIG; rg=np.random.default_rng(i); g=cv2.resize(cv2.GaussianBlur(rg.standard_normal((H//2,W//2)).astype(np.float32),(0,0),.7),(W,H),interpolation=cv2.INTER_CUBIC)[...,None]; x=x+g*(.015 if ad=='mara' else .010)*(1-.5*l); dx,dy=rg.normal(0,.3,2)
    return cv2.warpAffine(np.clip(x,0,1.05),np.float32([[1.002,0,dx-1],[0,1.002,dy-2]]),(W,H),borderMode=cv2.BORDER_REFLECT)*255
def ZOOM(t): # backpack ad only: push in on the pack as it lists its features, and again when it asks for water
    if ad!='mara' or not 3.9<=t<8.0: return (1,0,0)
    if t<5.42: return (1+.10*(t-3.9)/1.52,560,1000)
    if t<7.0: return (1.42+.05*(t-5.42),585,1010)
    return (1.0,0,0)
if __name__=='__main__':
    N=int(T.END*12); p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',wav,'-map','0:v','-map','1:a','-t',str(T.END),'-c:v','libx264','-b:v','16M','-minrate','12M','-maxrate','22M','-bufsize','30M','-preset','medium','-profile:v','high','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','320k','-ar','48000','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for i in range(N):
        im=cv2.imread(f'{src}/f{i:04d}.png'); im=im[...,::-1]; im=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4) if im.shape[1]!=W else im; t=i/12
        z=ZOOM(t)
        if z[0]>1.001: w,h=W/z[0],H/z[0]; x0=np.clip(z[1]-w/2,0,W-w); y0=np.clip(z[2]-h/2,0,H-h); im=cv2.warpAffine(im,np.float32([[z[0],0,-x0*z[0]],[0,z[0],-y0*z[0]]]),(W,H),flags=cv2.INTER_LANCZOS4)
        x=grade(im,i)
        for k in(0,1):
            tt=t+k/24; y=x.copy()
            if not clean:
                y*=1-LOW
                if tt>=T.CARDT: o=min(1,(tt-T.CARDT)/.17)*min(1,(T.END-.02-tt)/.17); o=max(0,o); y*=(1-.60*o*TOP); put(y,CARD,o)
                for s,e,B in caps:
                    if s<=tt<e: put(y,B)
                put(y,LAB)
            p.stdin.write(np.clip(y+.5,0,255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
