import cv2,numpy as np,subprocess,sys,math
import cairocffi as C
W,H,FPS=1080,1920,24
HUB=str(__import__('pathlib').Path(__file__).resolve().parents[3])+'/'
T=15.0; N=int(T*FPS)
bg=cv2.imread('bg.png').astype(np.float32)/255; bob=np.load('bob.npy')/255; PAD=700
bob[...,:3]*=bob[...,3:]                         # premultiply
def grade(x,g=.84,gain=1.10): return np.clip(x,0,1)**g*gain
bg=grade(bg); a=bob[...,3:]; bob[...,:3]=grade(bob[...,:3]/np.maximum(a,1e-3),.8,1.18)*a
up=lambda im:cv2.resize(im,None,fx=1.5,fy=1.5,interpolation=cv2.INTER_LANCZOS4)
bg=up(bg); bg=np.clip(bg+.35*(bg-cv2.GaussianBlur(bg,(0,0),1.6)),0,1.2); bob=np.clip(up(bob),0,1.3); bob[...,3]=np.clip(bob[...,3],0,1); PAD=int(PAD*1.5)
PX,PY=519.5*1.5,-420.                            # where the wire hangs from, above frame
TILT=12.5
def ease(x): x=min(max(x,0),1); return x*x*x*(x*(6*x-15)+10)
def swing(t):
    """how far the line looks wrong, deg. Already moving at t=0; one heavy overshoot, then it hangs there."""
    if t<0: return 0
    k=lambda u,w,d:0 if u<0 else 1-math.exp(-d*u)*(math.cos(w*u)+.10*math.sin(w*u))
    return TILT*(.50*k(t,3.6,2.4)+.50*k(t-2.0,6.0,3.0))
def M(rot,cx,cy,s,ox=0,oy=0):
    m=cv2.getRotationMatrix2D((cx,cy),rot,s); m[0,2]+=ox; m[1,2]+=oy; return m
def comp(phi,roll,s,ox,oy):
    """phi: line against the room. roll: camera. phi==roll means the line is plumb and the ROOM leans."""
    phi,roll=-phi,-roll
    cam=np.vstack([M(-roll,W/2,H*.40,s,ox,oy),[0,0,1]])
    out=cv2.warpAffine(bg,cam[:2],(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    loc=np.vstack([M(phi,PX,PY,1),[0,0,1]])@np.array([[1,0,0],[0,1,-PAD],[0,0,1.]])
    b=cv2.warpAffine(bob,(cam@loc)[:2],(W,H),flags=cv2.INTER_LINEAR)
    return out*(1-b[...,3:])+b[...,:3]
rng=np.random.default_rng(7)
D=rng.uniform(0,1,(150,5))
def dust(img,t,ang):
    """motes fall along true vertical, so in the leaning frame they give the room away"""
    L=np.zeros((H//2,W//2),np.float32); a=-math.radians(ang)
    for x,y,z,p,q in D:
        d=((y+t*(.018+.05*z)*(1 if q>.0 else 1))%1)*2600-340; X=x*1500-210+12*math.sin(t*1.3+p*6)
        px=X-math.sin(a)*(d-960)*1.0; py=d
        r=.8+2.0*z*z; v=.10+.33*z*(.6+.4*math.sin(t*2+q*9))
        cv2.circle(L,(int(px*8),int(py*8)),int(r*8),float(v),-1,cv2.LINE_AA,4) if 0<=px<W and 0<=py<H else None
    L=cv2.GaussianBlur(L,(0,0),1.1); L=cv2.resize(L,(W,H))
    return img+L[...,None]*np.float32([.62,.80,.95])*.8
def load(n):
    c=cv2.VideoCapture(f'src/NDCH_029_AXIOM_stem_clip0{n}.mp4'); F=[]
    while 1:
        ok,f=c.read()
        if not ok: return F
        F.append(f)
V={2:load(2),3:load(3)}
def clip(n,t,s=1.0,ox=0,oy=0,g=.86,gain=1.08):
    F=V[n]; p=min(max(t*24,0),len(F)-1.001); i=int(p); f=p-i
    im=F[i] if f<.03 else cv2.addWeighted(F[i],1-f,F[i+1],f,0)
    m=np.float32([[1.5*s,0,W/2*(1-s)+ox],[0,1.5*s,H/2*(1-s)+oy]])
    im=cv2.warpAffine(im,m,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    im=cv2.addWeighted(im,1.4,cv2.GaussianBlur(im,(0,0),1.8),-.4,0).astype(np.float32)/255
    return grade(im,g,gain)
CUT_B,CUT_C,CUT_D=3.92,7.10,10.02
LEVEL0,LEVEL1=10.25,12.55        # camera finds true vertical
BACK0=13.55                      # the hall settles back; line stays plumb into the loop
def shot(t):
    if t<CUT_B:
        s=1.10+.05*(1-math.exp(-t*2))+.15*ease((t-1.9)/2.3); k=math.exp(-t*2.2)*7+(0 if t<2 else 13*math.exp(-(t-2)*4.5))
        ox,oy=k*math.sin(t*47),k*math.sin(t*39+.0)
        return comp(swing(t),0,s,ox+10*ease(t/2)-45*ease((t-1.9)/2.3),oy),swing(t)
    if t<CUT_C:
        u=(t-CUT_B)/(CUT_C-CUT_B); return clip(2,5.6+4.2*(u**.92),1.04+.10*u,0,-10*u,.74,1.16),0
    if t<CUT_D:
        u=(t-CUT_C)/(CUT_D-CUT_C); return clip(3,5.55+2.75*u,1.02+.05*u,0,-20,.96,1.0),0
    r=TILT*ease((t-LEVEL0)/(LEVEL1-LEVEL0)); back=ease((t-BACK0)/(T-BACK0)); phi=TILT*(1-back); r=min(r,phi) if t>LEVEL1 else r
    s=1.18+.14*ease((t-LEVEL0)/2.3)-.22*back
    return comp(phi,r,s,12*ease((t-LEVEL0)/2.3)*(1-back)+10*(1-back),0),phi-r
def frame(t):
    dt=1/FPS*.5; moving=t<CUT_B or t>=CUT_D
    if moving:
        k=5; im=sum(shot(min(max(t+(j/(k-1)-.5)*dt,0 if t<CUT_B else CUT_D),T-1e-4) if True else t)[0] for j in range(k))/k
    else: im=shot(t)[0]
    ang=shot(t)[1]
    if t<CUT_B or t>=CUT_D: im=dust(im,t if t<CUT_B else t-T,ang)
    return im
# ---- type
import freetype_face as ft
BONE=(245/255,242/255,235/255); GOLD=(233/255,196/255,106/255)
CUES=[(0,2.02,[["Even","what"],["remains","true"]],[]),(2.02,3.80,[["can","appear"],["wrong."]],["wrong."]),
 (4.14,5.36,[["Agreement"],["does","not"]],[]),(5.36,6.98,[["determine"],["what","is","true."]],["true."]),
 (7.30,8.52,[["And","disagreement"],["does","not"]],[]),(8.52,9.90,[["make","it","false."]],["false."]),
 (10.62,12.95,[["The","line"],["never","moved."]],["never"])]
def layer(lines,acc,size,y0,lead,track=0):
    s=C.ImageSurface(C.FORMAT_ARGB32,W,H); c=C.Context(s); ft.set_face(c); c.set_font_size(size); c.set_line_join(C.LINE_JOIN_ROUND)
    for pss in (0,1):
        for i,ws in enumerate(lines):
            sp=size*.24; w=sum(c.text_extents(x)[4] for x in ws)+sp*(len(ws)-1); x=(W-w)/2; assert w<W-110,(ws,w)
            for q in ws:
                c.move_to(x,y0+i*lead)
                if pss==0: c.text_path(q); c.set_source_rgba(.04,.04,.05,.9); c.set_line_width(12); c.stroke()
                else: c.set_source_rgb(*(GOLD if q in acc else BONE)); c.show_text(q)
                x+=c.text_extents(q)[4]+sp
    return np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4).astype(np.float32)/255
LAY=[]
for t0,t1,l,acc in CUES:
    y=1382-(len(l)-1)*118+ (0 if len(l)>1 else 0); L=layer(l,acc,122,y,118)
    sh=cv2.resize(cv2.GaussianBlur(cv2.resize(L[...,3],None,fx=.25,fy=.25),(0,0),14),(W,H)); LAY.append((t0,t1,L,np.clip(sh*1.5,0,.62)))
def title():
    s=C.ImageSurface(C.FORMAT_ARGB32,W,H); c=C.Context(s); ft.set_face(c)
    c.set_font_size(150); c.set_source_rgb(*BONE); tx="AXIOM"; tr=22; w=sum(c.text_extents(q)[4]+tr for q in tx)-tr; x=(W-w)/2
    for q in tx: c.move_to(x,1330); c.show_text(q); x+=c.text_extents(q)[4]+tr
    c.set_font_size(54); c.set_source_rgb(*GOLD); q="NDCH  ·  023"; w=c.text_extents(q)[4]; h=66; full=w+22+h*1.3; x0=(W-full)/2; c.move_to(x0+h*1.3+22,1428); c.show_text(q)
    L=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4).astype(np.float32)/255; L=L.copy()
    e=cv2.imread(HUB+'assets/brand/ndch_emblem_gold_rgba.png',-1).astype(np.float32)/255; al=e[...,3]>.1; yy_,xx_=np.where(al); e=e[yy_.min():yy_.max(),xx_.min():xx_.max()]; e[...,:3]*=e[...,3:]
    e=cv2.resize(e,(int(e.shape[1]*h/e.shape[0]),h),interpolation=cv2.INTER_AREA); y=1376; x=int(x0); L[y:y+h,x:x+e.shape[1]]=e; return L
TL=title(); TS=np.clip(cv2.resize(cv2.GaussianBlur(cv2.resize(TL[...,3],None,fx=.25,fy=.25),(0,0),16),(W,H))*1.5,0,.6)
T0,T1=12.98,14.62
def put(im,L,sh,k,dy=0):
    if k<=0: return im
    im=im*(1-sh[...,None]*k); return im*(1-L[...,3:]*k)+L[...,:3]*k
yy,xx=np.mgrid[0:H,0:W]; VIG=(1-.34*np.clip(np.hypot((xx-W/2)/(W*.80),(yy-H*.46)/(H*.62))-.45,0,1)**1.4).astype(np.float32)[...,None]
G=[rng.normal(0,1,(H//1,W//1)).astype(np.float32) for _ in range(6)]
def out(i):
    t=i/FPS; im=frame(t)*VIG
    for t0,t1,L,sh in LAY:
        if t0<=t<t1: im=put(im,L,sh,1 if t0==0 else min(1,(t-t0)/.08+.45))
    im=put(im,TL,TS,ease((t-T0)/.35)*(1-ease((t-T1+.35)/.35)))
    im=im+G[i%6][...,None]*.011
    return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='still':
        ts=[float(x) for x in sys.argv[2:]]; cv2.imwrite('st.jpg',np.hstack([cv2.resize(out(int(t*FPS)),(360,640),interpolation=cv2.INTER_AREA) for t in ts]))
    else:
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','slow','-crf','15','-maxrate','20M','-bufsize','30M','-x264-params','keyint=48','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',sys.argv[2]],stdin=subprocess.PIPE)
        for i in range(N): p.stdin.write(out(i)[...,::-1].tobytes())
        p.stdin.close(); assert p.wait()==0
