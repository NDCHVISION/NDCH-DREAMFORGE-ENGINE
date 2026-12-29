"""cut2.py SRC_DIR OUT.mp4 AUDIO.wav [--clean] [--fm 9x16|4x5] [--crf 17] : grade, vapour, titles, end card"""
import cv2,numpy as np,sys,subprocess,os,json,argparse; import comp as C; from film2times import CUT,END
a=argparse.ArgumentParser(); a.add_argument('src'); a.add_argument('out'); a.add_argument('wav'); a.add_argument('--clean',action='store_true'); a.add_argument('--fm',default='9x16'); a.add_argument('--crf',default='17'); a.add_argument('--segs',default='0-245'); a.add_argument('--w',type=int,default=1080); a=a.parse_args()
VP=json.load(open('vap2.json')); A=json.load(open('vo/v2.json')); TX=dict(a1="Twelve trucks.",a2="One of me.",a3="I\u2019ve done worse math.",c1="Next one.")
T0=dict(nose=5.80,can=6.60,dust=.15,slam=15.27); PR=dict(nose=(70,.20,.40,.72,.20,.72),can=(60,.13,.45,1.0,.13,.62),dust=(26,.05,.25,.60,.15,.42),slam=(30,.05,.3,.6,.12,.30))
def vapour(im,p):
    v=VP.get(str(p)); 
    if not v: return im
    k=v['k']; t=p/12-T0[k]
    if t<=0: return im
    n,bs,l0,l1,am,al=PR[k]; D=np.zeros((480,270),np.float32); yy,xx=np.mgrid[0:480,0:270].astype(np.float32)
    for q,(x,y) in enumerate(v['p']):
        r=np.random.default_rng(40+q); s=-1 if q==0 else 1
        for m in range(n):
            b=r.uniform(0,bs); u=t-b; life=r.uniform(l0,l1); sp=r.uniform(.45,1.1); an=r.normal(0,.20)
            if u<=0 or u>life: continue
            g=1-np.exp(-u*6); w=u/life
            if k=='nose': dx,dy=s*(150*sp*g*np.cos(an)),200*sp*g*(1+an)-90*u*u*3
            elif k=='can': dx,dy=(26+150*u)*an*2.2+30*u,-250*sp*g-60*u
            else: h=r.uniform(-1,1); dx,dy=h*(170 if k=='dust' else 120)*g,-(46+60*sp)*g*(1-abs(h)*.5)+30*u
            rad=(9+95*u)/4*r.uniform(.8,1.3); j=np.random.default_rng(p*131+m).normal(0,1.2,2)
            D+=np.exp(-(((xx-(x+dx)/4-j[0])**2+(yy-(y+dy)/4-j[1])**2)/(2*rad*rad)))*(1-w)**1.3*min(1,u/.05)*am*min(1,14/rad)
    z=np.random.default_rng(p).standard_normal((48,27)).astype(np.float32); z=cv2.resize(cv2.GaussianBlur(z,(0,0),.8),(270,480),interpolation=cv2.INTER_CUBIC); M=1-np.exp(-D*np.clip(1+.9*z,.15,2.4)); M=np.clip(cv2.resize(cv2.GaussianBlur(M,(0,0),.8),(1080,1920),interpolation=cv2.INTER_CUBIC)[...,None]*al,0,1)
    return im*(1-M)+np.array([196,208,222] if k in('nose','can') else [120,150,176],np.float32)*M
H={'9x16':1920,'4x5':1350}[a.fm]; LY=C.titles(H); W=1080
CY={'9x16':dict(a1=1146,a2=1146,a3=1330,c1=1330),'4x5':dict(a1=1012,a2=1012,a3=1190,c1=1190)}[a.fm]
OY=lambda p:0 if H==1920 else (130 if p<40 else 200 if p<75 else 330 if p<93 else 230 if p<150 else 420 if p<189 else 200)
DROP=set() if a.clean and 0 else {4,5,6, 45,46, 126,127,128}   # held poses taken out: a quicker start, a shorter stare
P=[i for q in a.segs.split(',') for i in range(int(q.split('-')[0]),int(q.split('-')[1])+1) if i not in DROP]
L=A['lips']; cap={k:LY['cap'](TX[k],CY[k]) for k in TX}; E={k:(s,min(s+L[k]['dur']+.28,{'a1':A['at']['a2']-.02,'a3':CUT['tab']}.get(k,99))) for k,s in A['at'].items()}
def tag(d):
    y=300 if H==1920 else 90; f=C.F('BarlowCondensed-Bold.ttf',46); s='STEEPED 18 HOURS'; x=78; d.rectangle((60,y-26,66,y+28),fill=(*C.CREAM,255))
    for q in s: d.text((x+8,y),q,font=f,fill=(*C.CREAM,255),anchor='lm'); x+=f.getlength(q)+5
steep=C.shadowed(C.lay(tag,H),.9,12,2)
card=CUT['next']+3.12
os.makedirs(os.path.dirname(a.out) or '.',exist_ok=True); pr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',a.wav,'-c:v','libx264','-crf',a.crf,'-preset','medium','-vf','scale=out_color_matrix=bt709','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-ar','48000','-shortest','-movflags','+faststart',a.out],stdin=subprocess.PIPE)
for p in P:
    im=cv2.imread(f'{a.src}/f{p:04d}.png'); 
    if im.shape[1]!=1080: im=cv2.resize(im,(1080,1920),interpolation=cv2.INTER_CUBIC)
    if 121<=p<150:
        z=1+.17*min(1,(p-120)/2)*(1.0 if p>121 else 1.12); w=1080/z; h=1920/z; cx,cy=575,800; x0=min(max(0,cx-w/2),1080-w); y0=min(max(0,cy-h*.44),1920-h); im=cv2.warpAffine(im,np.float32([[z,0,-x0*z],[0,z,-y0*z]]),(1080,1920),flags=cv2.INTER_CUBIC)
    im=C.grade(np.clip(vapour(im,p),0,255),p+9000,0); im=np.clip(im,0,255)[OY(p):OY(p)+H]
    for k in(0,1):
        t=p/12+k/24; y=im
        if not a.clean:
            if t>=card: o=min(1,(t-card)/.14); y=y*(1-.90*o*LY['top']); y=C.put(y,LY['card'],o)
            if CUT['tab']+.5<=t<CUT['sip']: y=C.put(y,steep,min(1,(t-CUT['tab']-.5)/.12))
            for q,(s,e) in E.items():
                if s<=t<e: y=C.put(y,cap[q])
            y=y*(1-LY['strip']); y=C.put(y,LY['lab'])
        pr.stdin.write(cv2.cvtColor(np.clip(y+.5,0,255).astype(np.uint8),cv2.COLOR_BGR2RGB).tobytes())
pr.stdin.close(); pr.wait(); print(a.out,len(P)/12)
