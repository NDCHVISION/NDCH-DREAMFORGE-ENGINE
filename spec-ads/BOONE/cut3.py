"""cut2.py SRC_DIR OUT.mp4 AUDIO.wav [--clean] [--fm 9x16|4x5] [--crf 17] : grade, vapour, titles, end card"""
import cv2,numpy as np,sys,subprocess,os,json,argparse; import comp as C; CUT=dict(slump=0,tab=2.5,sip=3.75,load=6.0,slam=12.5,end=14.0); END=18.75; CARD=17.15
a=argparse.ArgumentParser(); a.add_argument('src'); a.add_argument('out'); a.add_argument('wav'); a.add_argument('--clean',action='store_true'); a.add_argument('--fm',default='9x16'); a.add_argument('--crf',default='17'); a.add_argument('--segs',default='0-224'); a.add_argument('--w',type=int,default=1080); a=a.parse_args()
VP=json.load(open('vap3.json')); A=json.load(open('vo/v3.json')); TX=dict(b1="One box.",b2="Two minutes.",z1="Is it five yet?")
PR=dict(jet=(150,.55,.22,.50,.34,.95),nose=(70,.20,.40,.72,.20,.72),can=(60,.13,.45,1.0,.13,.62),dust=(26,.05,.25,.60,.15,.42),slam=(30,.05,.3,.6,.12,.30))
def vapour(im,p):
    v=VP.get(str(p)); 
    if not v: return im
    k=v['k']; t=p/12-v['t0']
    if t<=0: return im
    n,bs,l0,l1,am,al=PR[k]; D=np.zeros((480,270),np.float32); yy,xx=np.mgrid[0:480,0:270].astype(np.float32)
    for q,(x,y) in enumerate(v['p']):
        r=np.random.default_rng(40+q); s=-1 if q==0 else 1
        for m in range(n):
            b=r.uniform(0,bs); u=t-b; life=r.uniform(l0,l1); sp=r.uniform(.45,1.1); an=r.normal(0,.20)
            if u<=0 or u>life: continue
            g=1-np.exp(-u*6); w=u/life
            if k=='nose': dx,dy=s*(150*sp*g*np.cos(an)),200*sp*g*(1+an)-90*u*u*3
            elif k=='jet': b2=b%.28; dx,dy=s*(430*sp*g),(-60*sp*g+150*sp*g*an)-60*u*u
            elif k=='can': dx,dy=(26+150*u)*an*2.2+30*u,-250*sp*g-60*u
            else: h=r.uniform(-1,1); dx,dy=h*(170 if k=='dust' else 120)*g,-(46+60*sp)*g*(1-abs(h)*.5)+30*u
            rad=(9+95*u)/4*r.uniform(.8,1.3); j=np.random.default_rng(p*131+m).normal(0,1.2,2)
            D+=np.exp(-(((xx-(x+dx)/4-j[0])**2+(yy-(y+dy)/4-j[1])**2)/(2*rad*rad)))*(1-w)**1.3*min(1,u/.05)*am*min(1,14/rad)
    z=np.random.default_rng(p).standard_normal((48,27)).astype(np.float32); z=cv2.resize(cv2.GaussianBlur(z,(0,0),.8),(270,480),interpolation=cv2.INTER_CUBIC); M=1-np.exp(-D*np.clip(1+.9*z,.15,2.4)); M=np.clip(cv2.resize(cv2.GaussianBlur(M,(0,0),.8),(1080,1920),interpolation=cv2.INTER_CUBIC)[...,None]*al,0,1)
    return im*(1-M)+np.array([196,208,222] if k in('nose','can','jet') else [120,150,176],np.float32)*M
H={'9x16':1920,'4x5':1350}[a.fm]; LY=C.titles(H); W=1080
CY={'9x16':dict(b1=1748,b2=1748,z1=1640),'4x5':dict(b1=455,b2=455,z1=1190)}[a.fm]
OY=lambda p:0 if H==1920 else (300 if p<30 else 330 if p<45 else 200 if p<72 else 420 if p<160 else 230)
P=[i for q in a.segs.split(',') for i in range(int(q.split('-')[0]),int(q.split('-')[1])+1)]
cap={k:LY['cap'](TX[k],CY[k]) for k in TX}; b=A['at']['b1']; E=dict(b1=(b,b+1.02),b2=(b+1.04,2.5),z1=(A['at']['z1'],CARD))
def tag(d):
    y=300 if H==1920 else 90; f=C.F('BarlowCondensed-Bold.ttf',46); s='STEEPED 18 HOURS'; x=78; d.rectangle((60,y-26,66,y+28),fill=(*C.CREAM,255))
    for q in s: d.text((x+8,y),q,font=f,fill=(*C.CREAM,255),anchor='lm'); x+=f.getlength(q)+5
steep=C.shadowed(C.lay(tag,H),.9,12,2)
card=CARD
os.makedirs(os.path.dirname(a.out) or '.',exist_ok=True); pr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',a.wav,'-c:v','libx264','-crf',a.crf,'-preset','medium','-vf','scale=out_color_matrix=bt709','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-ar','48000','-shortest','-movflags','+faststart',a.out],stdin=subprocess.PIPE)
for p in P:
    im=cv2.imread(f'{a.src}/f{p:04d}.png'); 
    if im.shape[1]!=1080: im=cv2.resize(im,(1080,1920),interpolation=cv2.INTER_CUBIC)
    im=im.astype(np.float32)*(1.22 if p>=72 or p<30 else 1.08); im=C.grade(np.clip(vapour(im,p),0,255),p+9000,0); im=np.clip(im,0,255)[OY(p):OY(p)+H]
    for k in(0,1):
        t=p/12+k/24; y=im
        if not a.clean:
            if t>=card-.17:
                y=y*(1-.985*min(1,(t-card+.17)/.13)*LY['top'])
                if t>=card: y=C.put(y,LY['card'],min(1,(t-card+.042)/.12))
            if CUT['tab']+.2<=t<CUT['sip']: y=C.put(y,steep,min(1,(t-CUT['tab']-.2)/.12))
            for q,(s,e) in E.items():
                if s<=t<e: y=C.put(y,cap[q])
            y=y*(1-LY['strip']); y=C.put(y,LY['lab'])
        pr.stdin.write(cv2.cvtColor(np.clip(y+.5,0,255).astype(np.uint8),cv2.COLOR_BGR2RGB).tobytes())
pr.stdin.close(); pr.wait(); print(a.out,len(P)/12)
