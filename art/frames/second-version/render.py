import cv2,numpy as np,subprocess,sys,math,glob
import cairocffi as C, freetype_face as ft
W,H,FPS=1080,1920,24; T=14.5; N=int(T*FPS); HUB=str(__import__('pathlib').Path(__file__).resolve().parents[3])+'/'
def load(n):
    c=cv2.VideoCapture(glob.glob(f'src/*stem_clip0{n}.mp4')[0]);F=[]
    while 1:
        ok,f=c.read()
        if not ok:return F
        F.append(f)
V={n:load(n) for n in(1,3,4)}
def ease(x): x=min(max(x,0),1); return x*x*x*(x*(6*x-15)+10)
def snap(u,w=17,d=9): return 0 if u<=0 else 1-math.exp(-d*u)*math.cos(w*u)
def src(n,t):
    F=V[n];p=min(max(t*24,0),len(F)-1.001);i=int(p);f=p-i
    return F[i] if f<.03 else cv2.addWeighted(F[i],1-f,F[i+1],f,0)
def full(n,t,s=1,cx=.5,cy=.5,dx=0,dy=0,g=.9,rot=0):
    im=src(n,t); k=1.5*s; m=cv2.getRotationMatrix2D((720*cx,1280*cy),rot,k); m[0,2]+=W*(.5)-720*cx+dx; m[1,2]+=H*.5-1280*cy+dy
    m[0,2]+= (cx-.5)*W; m[1,2]+=(cy-.5)*H
    o=cv2.warpAffine(im,m,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    o=cv2.addWeighted(o,1.4,cv2.GaussianBlur(o,(0,0),1.8),-.4,0).astype(np.float32)/255
    return np.clip(o,0,1)**g*1.03
FACE=(.42,.40)
# hits: when the wall jumps, and how many copies wide it becomes (odd, so the original stays centred)
HITS=[(.62,3),(1.16,5)]
COLOR,WEIGHT,ANGLE=1.80,2.93,4.02
def zoom(t):
    z=1+.0*t
    for a,b in HITS: z+= (b-z0(a))*snap(t-a) if t>a else 0
    z+=2*snap(t-ANGLE,13,8)                                   # 7 wide
    if t>5.2: z*= math.exp(.24*(t-5.2)+ .36*max(0,t-6.9)**1.25)        # pulls away until nobody is anybody
    return z
def z0(a): return {.62:1,1.16:3}[a]
def wall(t):
    z=zoom(t); push=1.0+.10*min(t,.62)/.62
    rot=-9*snap(t-ANGLE,15,7)*(1-ease((t-5.2)/1.3)) if t>ANGLE else 0
    im=src(3,1.0+t*.9)
    if z<1.02: return full(3,1.0+t*.9,1.06*push,.44,.42)
    cw,ch=W/z,H/z; a,b=max(8,math.ceil(cw)),max(14,math.ceil(ch)); q=1.5
    big=cv2.resize(im,(max(int(a*q),8),max(int(b*q),14)),interpolation=cv2.INTER_AREA if a*q<720 else cv2.INTER_CUBIC)
    m=cv2.getRotationMatrix2D((big.shape[1]*.44,big.shape[0]*.42),rot,1/q*(1.17)); m[0,2]+=a*.47-big.shape[1]*.44; m[1,2]+=b*.45-big.shape[0]*.42
    tile=cv2.warpAffine(big,m,(a,b),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)
    if a>200: tile=cv2.addWeighted(tile,1.35,cv2.GaussianBlur(tile,(0,0),1.3),-.35,0)
    tile=np.clip(tile.astype(np.float32)/255,0,1)**.86*1.05
    g=max(1,int(a*.012)); 
    if a>24: tile[:g]=tile[-g:]=0; tile[:,:g]=tile[:,-g:]=0
    # copies are dead grey until "the color"
    f=ease((t-COLOR)/.16); grey=tile.mean(2,keepdims=True)*np.float32([.80,.80,.82]); cop=grey*(1-f)+tile*f
    fl=math.exp(-max(0,t-COLOR)*6) if t>COLOR else 0; cop=cop+fl*np.float32([.62,.20,.06])*(.25+tile)
    R=min(64,int(math.ceil(z*1.35))|1); R=R if R%2 else R+1; c=R//2
    row=np.tile(cop,(R,R,1)) if R*a<9000 else np.tile(cop,(R,R,1))
    lost=1-ease((t-6.9)/1.3)                                   # the original stops standing out
    y0,x0=c*b,c*a; row[y0:y0+b,x0:x0+a]=tile*(1+.22*lost)*lost+cop*(1-lost)
    if lost>.02 and a>30:
        k=max(2,int(a*.018)); col=np.float32([.42,.77,.91]); 
        for sl in(np.s_[y0:y0+k,x0:x0+a],np.s_[y0+b-k:y0+b,x0:x0+a],np.s_[y0:y0+b,x0:x0+k],np.s_[y0:y0+b,x0+a-k:x0+a]): row[sl]=row[sl]*(1-lost)+col*lost
    s=cw/a; dy=0
    if WEIGHT-.16<t: 
        u=t-WEIGHT; dy=-ch*(.9*(1-((u+.16)/.16)**2)) if u<0 else 34*math.exp(-u*7)*math.sin(u*34)
    if u_scroll(t): dy+=0
    m=np.float32([[s,0,W/2-(x0+a/2)*s],[0,s,H/2-(y0+b/2)*s+dy]])
    return cv2.warpAffine(row,m,(W,H),flags=cv2.INTER_LINEAR if s>.7 else cv2.INTER_AREA)
def u_scroll(t): return False
CUT,CLR,PUSH=9.02,10.62,13.55
LX,LY=.645,.435                                                # right lens, glasses on the step
def lens(t):
    u=(t-CLR); s=1.10+.05*u; p=ease((t-PUSH)/(T-PUSH)); s=s*(1+6.5*p**2.2)
    im=src(1,.02+.5*min(u,3.2)*.95); k=1.5*s; px,py=720*(.52*(1-min(1,p*3))+LX*min(1,p*3)),1280*(.44*(1-min(1,p*3))+LY*min(1,p*3))
    tx,ty=W*.5,H*(.40+.06*p)
    m=np.float32([[k,0,tx-k*px],[0,k,ty-k*py]]); o=cv2.warpAffine(im,m,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    o=cv2.addWeighted(o,1.3,cv2.GaussianBlur(o,(0,0),1.8),-.3,0).astype(np.float32)/255; o=np.clip(o,0,1)**1.06*.92
    x=ease((p-.35)/.62)
    if x>0: o=o*(1-x)+full(3,1.0,1.06*(1-.10*(1-ease(p))),.44,.42)*x
    return o
def frame(t):
    if t<CUT:
        o=wall(t); k=sum(9*math.exp(-(t-a)*9) for a in(.62,1.16,COLOR,WEIGHT,WEIGHT,ANGLE) if t>=a)
        if k>.5: o=np.roll(o,(int(k*math.sin(t*61)),int(k*math.cos(t*53))),(0,1))
        return o*(1-.45*ease((t-8.2)/.8)*(t>8.2))
    if t<CLR:
        u=(t-CUT)/(CLR-CUT); return full(4,2.75+2.95*u,1.05+.05*u,.5,.5,g=.74)
    return lens(t)
BONE=(245/255,242/255,235/255); GOLD=(233/255,196/255,106/255)
CUES=[(0,1.70,[["They","can","copy"],["the","frames."]],["frames."]),(1.80,2.78,[["The","color."]],[]),(2.90,3.72,[["The","weight."]],[]),(3.82,5.08,[["The","exact","angle."]],[]),
(5.20,5.77,[["And","you","start"]],[]),(5.77,6.82,[["watching"],["them","do","it."]],[]),(6.90,7.95,[["Long","enough"],["to","forget"]],["forget"]),(7.95,8.95,[["what","you","were"],["looking","at."]],[]),
(9.25,10.45,[["Take","them","off."]],["off."]),(10.85,12.75,[["The","lenses","were"],["always","clear."]],["clear."])]
def layer(lines,acc,size=122,lead=118):
    y0=1382-(len(lines)-1)*lead; s=C.ImageSurface(C.FORMAT_ARGB32,W,H);c=C.Context(s);ft.set_face(c);c.set_font_size(size);c.set_line_join(C.LINE_JOIN_ROUND)
    for ps in(0,1):
        for i,ws in enumerate(lines):
            sp=size*.24;w=sum(c.text_extents(x)[4] for x in ws)+sp*(len(ws)-1);x=(W-w)/2;assert w<W-110,(ws,w)
            for q in ws:
                c.move_to(x,y0+i*lead)
                if ps==0:c.text_path(q);c.set_source_rgba(.03,.03,.04,.95);c.set_line_width(15);c.stroke()
                else:c.set_source_rgb(*(GOLD if q in acc else BONE));c.show_text(q)
                x+=c.text_extents(q)[4]+sp
    return np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4).astype(np.float32)/255
def shade(L,g=1.7,m=.72): return np.clip(cv2.resize(cv2.GaussianBlur(cv2.resize(L[...,3],None,fx=.25,fy=.25),(0,0),16),(W,H))*g,0,m)
LAY=[(a,b,L,shade(L)) for a,b,l,acc in CUES for L in[layer(l,acc)]]
def title():
    s=C.ImageSurface(C.FORMAT_ARGB32,W,H);c=C.Context(s);ft.set_face(c);c.set_font_size(150);c.set_source_rgb(*BONE);tx="FRAMES";tr=22;w=sum(c.text_extents(q)[4]+tr for q in tx)-tr;x=(W-w)/2
    for q in tx:c.move_to(x,1330);c.show_text(q);x+=c.text_extents(q)[4]+tr
    c.set_font_size(54);c.set_source_rgb(*GOLD);q="NDCH  ·  024";w=c.text_extents(q)[4];h=66;x0=(W-(w+22+h*1.3))/2;c.move_to(x0+h*1.3+22,1428);c.show_text(q)
    L=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4).astype(np.float32)/255;L=L.copy()
    e=cv2.imread(HUB+'assets/brand/ndch_emblem_gold_rgba.png',-1).astype(np.float32)/255;yy,xx=np.where(e[...,3]>.1);e=e[yy.min():yy.max(),xx.min():xx.max()];e[...,:3]*=e[...,3:]
    e=cv2.resize(e,(int(e.shape[1]*h/e.shape[0]),h),interpolation=cv2.INTER_AREA);L[1376:1376+h,int(x0):int(x0)+e.shape[1]]=e;return L
TL=title();TS=shade(TL,1.8,.75)
def put(im,L,sh,k): return im if k<=0 else (im*(1-sh[...,None]*k))*(1-L[...,3:]*k)+L[...,:3]*k
yy,xx=np.mgrid[0:H,0:W];VIG=(1-.30*np.clip(np.hypot((xx-W/2)/(W*.80),(yy-H*.46)/(H*.62))-.5,0,1)**1.4).astype(np.float32)[...,None]
rng=np.random.default_rng(5);G=[rng.normal(0,1,(H,W)).astype(np.float32) for _ in range(6)]
def out(i):
    t=i/FPS;im=frame(t)*VIG
    for a,b,L,sh in LAY:
        if a<=t<b:im=put(im,L,sh,1 if a==0 else min(1,(t-a)/.06+.5))
    im=put(im,TL,TS,ease((t-12.80)/.25)*(1-ease((t-13.62)/.28)));im=im+G[i%6][...,None]*.010
    return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='still':
        ts=[float(x) for x in sys.argv[2:]];S=[cv2.resize(out(int(round(t*FPS))),(270,480),interpolation=cv2.INTER_AREA) for t in ts];n=8
        while len(S)%n:S.append(S[-1]*0)
        cv2.imwrite('st.jpg',np.vstack([np.hstack(S[i:i+n]) for i in range(0,len(S),n)]))
    else:
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','slow','-crf','15','-maxrate','20M','-bufsize','30M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',sys.argv[2]],stdin=subprocess.PIPE)
        for i in range(N):p.stdin.write(out(i)[...,::-1].tobytes())
        p.stdin.close();assert p.wait()==0
