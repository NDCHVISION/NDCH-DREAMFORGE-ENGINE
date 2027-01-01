# FREQ 006 · final edit from the per-shot renders: grade, beat pulse, light leaks, kaleidoscope, sung-word captions, loop.
# edit_final.py <shots dir> <vertical|wide> <audio.wav> <out.mp4> [--start frame --frames n --loop n] [--still t,t,..]
import cv2,sys,os,glob,re,subprocess,ctypes,argparse,numpy as np
from PIL import Image,ImageDraw,ImageFont
from kaleido import kaleido
A=argparse.ArgumentParser(); [A.add_argument(x) for x in('shots','shape','audio','out')]
A.add_argument('--start',type=int,default=0); A.add_argument('--frames',type=int); A.add_argument('--loop',type=int,default=0); A.add_argument('--still'); A.add_argument('--open',type=int); A.add_argument('--cont',action='store_true'); A.add_argument('--openn',type=int,default=21); A.add_argument('--swap',default=''); A.add_argument('--melt',type=int); A.add_argument('--font',default='/home/claude/ndch-dreamforge-engine/assets/fonts/NDCHFreqSerif-Regular.ttf'); a=A.parse_args()
FPS=24; W,H=(1080,1920) if a.shape=='vertical' else (1920,1080); TOTAL=4666; m=1080
HERE=os.path.dirname(os.path.abspath(__file__)); so=ctypes.CDLL(HERE+'/fast.so'); NOISE=np.clip(np.random.default_rng(6).normal(0,3,4194304),-12,12).astype(np.int8)
CUT=[0,3,5.6,8,10,14,18,22,26,30,34,42,48]+list(range(50,66,2))+[66,70,74,78,82,86,90,94,98,106,114,130,134,138,142]+list(range(146,162,2))+[162,166,172,178,188]
NIGHT=lambda t:t<34 or 114<=t<130 or 146<=t
TITLE=set([2,6,10,14,18,20,22])|set(range(26,48,2))|set(range(50,64,2))|set(range(66,80,2))|set(range(82,114,2))|set(range(116,128,2))|set(range(130,144,2))|set(range(146,160,2))|{162,166,170,174,182,186,190}
W1=[('I',-.82),('WAKE',-.61),('UP',-.42),('WITH',-.24),('PURPOSE',-.10),('AND',.19),('FINISH',.43),('WITH',.70),('PRIDE',.90)]
P={'WR':('WAKE,','RISE'),'PO':('PURPOSE','ON'),'FP':('FINISH','PROUD'),'SE':('START,','END')}
TAG={24:[('WR',-.45,-.12),('PO',.60,.80)],48:[('FP',-.52,-.30),('SE',.43,1.02)],64:[('SE',-.56,0.),('WR',.52,.98)],80:[('WR',-.45,-.06),('PO',.62,.84)],114:[('WR',-.53,.01)],128:[('FP',-.52,-.30),('SE',.44,.98)],144:[('FP',-.52,-.30),('SE',.38,.98)],160:[('FP',-.53,-.29),('SE',.40,.95)],176:[('FP',-.52,-.30),('WR',.52,.98)],192:[('FP',-.50,-.28),('SE',.42,.95)]}
LIFT=float(os.environ.get('LIFT','1.25'))
HARD=set(range(50,98,2))|set(range(146,178,2))
# captions as (start, end, rows, [(word, on time)...])
CUES=[]
for b in sorted(TITLE):
    hold=b+1.12 if (b+2 in TITLE) else b+1.42 if (b+2 in TAG) else b+1.7
    CUES+=[(b-.86,b+.15,[W1[:4],W1[4:5]],b),(b+.15,hold,[W1[5:8],W1[8:]],b)]
for b,ph in TAG.items():
    for i,(p,x,y) in enumerate(ph): CUES.append((b+x-.04,b+(ph[i+1][1]-.05 if i+1<len(ph) else y+.62),[[(P[p][0],x),(P[p][1],y)]],b))
CUES.sort(); 
for i in range(len(CUES)-1): c=CUES[i]; CUES[i]=(c[0],min(c[1],CUES[i+1][0]),c[2],c[3])
fnt={}; fp=lambda s:fnt.setdefault(s,ImageFont.truetype(a.font,s)); layers={}
def layer(key,rows,shown):
    if key in layers: return layers[key]
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); y=int(H*(.70 if H>W else .74)); solo=len(rows)==1; n=0
    if solo: y+=int(m*.055)
    for r,row in enumerate(rows):
        big=solo or r==1; s=int(m*(.118 if big else .060)); sp=m*.024
        while sum(d.textlength(w,font=fp(s)) for w,_ in row)+sp*(len(row)-1)>820: s-=2
        ws=[d.textlength(w,font=fp(s)) for w,_ in row]; x=(W-sum(ws)-sp*(len(row)-1))/2
        for (w,_),ww in zip(row,ws):
            if n<shown: d.text((x,y),w,font=fp(s),fill=(255,196,84,255) if big else (245,238,226,255),stroke_width=max(2,int(m*.004)),stroke_fill=(8,6,8,255))
            n+=1; x+=ww+sp
        y+=int(m*.082)
    q=np.array(im); al=q[...,3]; sh=cv2.GaussianBlur(al,(0,0),17).astype(np.float32)/255*.8; box=cv2.boundingRect((sh>.01).astype(np.uint8)); X,Y,ww,hh=box
    s_=slice(Y,Y+hh),slice(X,X+ww); al=al[s_].astype(np.float32)[...,None]/255; sh=sh[s_][...,None]; layers[key]=(s_,al,(1-al)*(1-sh),q[s_][...,2::-1].astype(np.float32)); return layers[key]
FIRST=0   # a cut opens with the whole first row on screen, and it stays
def text(x,t,force=False):
    for i,(s,e,rows,b) in enumerate(CUES):
        if s<=t<e or (force and i==force-1):
            sh=max(len(rows[0]) if FIRST and i==FIRST-1 else 1,sum(t>=b+w[1]-.04 for r in rows for w in r)); s_,al,k,c=layer((i if 0 else str(rows),sh),rows,sh); x[s_]=(x[s_]*k+c*al+.5).astype(np.uint8); return x
    return x
im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); f=fp(int(m*.036)); s='NDCH  ·  FREQ 006'; d.text(((W-d.textlength(s,font=f))/2,175 if H>W else 58),s,font=f,fill=(224,186,112,255),stroke_width=2,stroke_fill=(8,6,8,200)); q=np.array(im); HB=slice(150 if H>W else 40,240 if H>W else 120),slice(W//2-320,W//2+320); HA=q[HB][...,3:].astype(np.float32)/255; HC=q[HB][...,2::-1].astype(np.float32)
files={}
for p in glob.glob(f'{a.shots}/{a.shape}_*.mp4'): files[int(re.search(r'_(\d{5})_',p).group(1))]=p
cap=[None,-1,-1]; missing=set()
def shot(k):
    st=max([s for s in [int(np.ceil(c*24-1e-6)) for c in CUT] if s<=k]); 
    if st not in files: missing.add(st); return np.full((H,W,3),24,np.uint8)
    if cap[1]!=st or cap[2]>k-st: cap[0]=cv2.VideoCapture(files[st]); cap[1]=st; cap[2]=0; cap.append(None)
    while cap[2]<=k-st:
        ok,i=cap[0].read(); cap[2]+=1
        if ok: cap[-1]=i
    return cap[-1] if cap[-1].shape[:2]==(H,W) else cv2.resize(cap[-1],(W,H))
over=cv2.imread(HERE+'/out/over_1080.png')
def grade(x,k,mode):
    day=mode=='day'; s=cv2.resize(x,(W//4,H//4),interpolation=cv2.INTER_AREA).astype(np.float32)/255; g=np.clip((s.max(2,keepdims=True)-(.80 if day else .62))*4,0,1)*s
    g=cv2.GaussianBlur(g,(0,0),6)*.35+cv2.resize(cv2.GaussianBlur(cv2.resize(g,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),7.5),(W//4,H//4))*.40; g=cv2.resize(g,(W,H)); x=np.ascontiguousarray(x)
    so.grade(x.ctypes.data_as(ctypes.c_void_p),g.ctypes.data_as(ctypes.c_void_p),H,W,ctypes.c_float(.55 if day else .8),ctypes.c_float(1.10 if day else 1.),ctypes.c_float(LIFT),NOISE.ctypes.data_as(ctypes.c_void_p),int(k*918731%4194304)); return x
def zoom(i,z,r=0): M=cv2.getRotationMatrix2D((W/2,H/2),r,z); return cv2.warpAffine(i,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def aim(x,z,fx,fy): tx=min(0,max(W*(1-z),W/2-z*fx*W)); ty=min(0,max(H*(1-z),H/2-z*fy*H)); return cv2.warpAffine(x,np.float32([[z,0,tx],[0,z,ty]]),(W,H),flags=cv2.INTER_CUBIC)
# widescreen reframes: first frame, last frame, size from, size to, point to hold (Gemini round 1 on the full film)
REF=[(135,192,1.3,1.3,.5,.68),(1680,1776,1.25,1.25,.55,.40),(2352,2448,1.,1.12,.42,.60),(2496,2544,1.5,1.58,.38,.62),(2544,2640,1.,1.10,.52,.50),(2640,2736,1.4,1.55,.52,.47),(4080,4128,1.5,1.58,.50,.38)]
def pic(k):
    t=k/FPS
    if 114<=t<130:
        Q=[(.27,.42,8,1.0),(.36,.30,12,1.1),(.30,.62,6,.8),(.22,.5,12,.75)]; s=(t-114)/4; i=min(3,int(s)); e=max(0,(s-i-.75)/.25); e=e*e*(3-2*e); p,r=Q[i],Q[min(3,i+1)]
        g=lambda p:kaleido(over,W,H,t-114,p[2],p[0]+.03*np.sin(t*.7),p[1]+.03*np.cos(t*.5),p[3]); x=g(p)
        if e>0: x=cv2.addWeighted(x,1-e,g(r),e,0)
        if t>=129.5: u=(t-129.5)/.5; x=zoom(x,1+.6*u*u)   # push through the pattern into the run
    elif W>H and k>=4512: q=4576+(k-4512)*(4665-4576)/153; i=int(q); u=q-i; x=shot(i).copy(); x=cv2.addWeighted(x,1-u,shot(min(4665,i+1)),u,0) if u>.01 else x   # widescreen: skip the start of the last shot, where his head is out of frame
    else: x=shot(k).copy()
    for a0,a1,z0,z1,fx,fy in REF:
        if W>H and a0<=k<a1: x=aim(x,z0+(z1-z0)*(k-a0)/(a1-a0),fx,fy)
    if W>H and 2730<=k<2736: u=(k-2729)/7; x=cv2.addWeighted(x,1-u,kaleido(over,W,H,0,8,.27,.42+.03,1.0),u,0)
    if W>H and 3114<=k<3120: u=(k-3113)/7; x=cv2.addWeighted(x,1-u,shot(3120),u,0)
    if 42<=t<48: u=(t-42)/6; x=zoom(x,1+.22*u*u*(3-2*u))   # slow push-in: the wide stadium view never sits still
    if 172<=t<178: u=(t-172)/6; x=zoom(x,1+.16*u*u*(3-2*u))   # the last stand under the lights keeps moving in
    x=grade(x,k,'night' if NIGHT(t) else 'day'); bar=int(t//2)*2
    if bar in HARD: p=np.exp(-(t%2)*5.5); x=zoom(x,1+.045*p,.5*p*(1 if bar%4 else -1))
    elif 18<=t<48: x=zoom(x,1+.015*np.exp(-(t%1)*6))
    for c in CUT:
        d=t-c
        if c in(10,34,98,106,130,178,188) and abs(d)<.35: w=.55*(1-abs(d)/.35)**2; x=cv2.add(x,(60*w,150*w,255*w,0))
        if c in(50,66,82,114,146,162) and 0<=d<.30: w=.38*(1-d/.30)**2; x=cv2.add(x,(120*w,190*w,235*w,0))
    if 48.4<=t<50: x=cv2.convertScaleAbs(x,alpha=1-.55*min(1,(t-48.4)/.3))
    return x
BAND=(1-.62*np.exp(-((np.arange(H)-(1440 if H>W else 885))/(150 if H>W else 120))**2.0/1.0))[:,None,None].astype(np.float32)
LIGHT=(1-.38*(1-BAND)/max(1e-6,float((1-BAND).max()))).astype(np.float32)
if W>H: BAND=(1-.72*(1-BAND)/float((1-BAND).max())).astype(np.float32)
def dress(x,t,force=False,band=None):
    if W>H and not(band if band is not None else 114<=t<130.1) and (42<=t<114 or 130<=t<146): x=(x*LIGHT).astype(np.uint8)
    if band if band is not None else 114<=t<130.1: x=(x*BAND).astype(np.uint8)   # captions stay readable over the gold
    x=text(x,t,force); ha=HA*(0 if W>H and 1.9<=t<3 else 1); x[HB]=(x[HB]*(1-ha)+HC*ha+.5).astype(np.uint8); return x
if a.still=='ass':   # caption files for the record and for freq:qc; the picture's captions are drawn from the same cues
    ts=lambda t:f'{int(t//3600)}:{int(t//60%60):02d}:{t%60:05.2f}'; S=a.start/24; E=S+(a.frames or TOTAL-a.start)/24; y=1455 if H>W else 890
    o=['[Script Info]','ScriptType: v4.00+',f'PlayResX: {W}',f'PlayResY: {H}','[V4+ Styles]','Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding','Style: Aff,NDCH Freq Serif,96,&H00E2EEF5,&H000000FF,&H40000000,&H80000000,0,0,0,0,100,100,1,0,1,4,0,5,60,60,0,1','Style: Head,NDCH Freq Serif,39,&H0070BAE0,&H000000FF,&H60000000,&H00000000,0,0,0,0,100,100,2,0,1,2,0,8,60,60,175,1','[Events]','Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text',f'Dialogue: 0,{ts(0)},{ts(E-S)},Head,,0,0,0,,NDCH FREQ 006']
    for i,(s,e,r,b) in enumerate(c for c in CUES if c[1]>S and c[0]<E): o.append(f"Dialogue: 1,{ts(0 if i==0 and S else max(0,s-S))},{ts(min(E,e)-S)},Aff,,0,0,0,,{{\\pos({W//2},{y})}}"+'\\N'.join(' '.join(w for w,_ in q) for q in r))
    open(a.out,'w').write('\n'.join(o)+'\n'); sys.exit()
if a.still:
    for t in map(float,a.still.split(',')): cv2.imwrite(f'{a.out}_{t:07.3f}.jpg',dress(pic(round(t*24)),t))
    print('missing',sorted(missing)); sys.exit()
N=a.frames or TOTAL-a.start; S=a.start; SW=[tuple(map(int,(q+':100:50:50' if q.count(':')==2 else q+':50' if q.count(':')==4 else q).split(':'))) for q in a.swap.split(',') if q]   # song frame : film frame : length; keep both on the same place in the bar
assert all((x-y)%48==0 for x,y,*_ in SW)
def src(k): return next((y+k-x for x,y,n,*_ in SW if x<=k<x+n),k)
def punch(x,k):   # 4th to 6th numbers of a swap: size in percent, then the height and the side kept in the middle
    z,c,cx=next(((z/100,c/100,cx/100) for b,_,n,z,c,cx in SW if b<=k<b+n),(1,.5,.5)); return x if z==1 else aim(x,z,cx,c)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-ss',f'{S/24:.6f}','-t',f'{N/24:.6f}','-i',a.audio,'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','medium','-crf','16','-maxrate','15M','-bufsize','30M','-c:a','aac','-b:a','320k','-ar','48000','-movflags','+faststart',a.out],stdin=subprocess.PIPE)
CUES[:]=[c for c in CUES if not(S and c[0]<S/24 and c[1]<S/24+.12)]   # the tail of the line before the cut never shows on frame one
first=next((i+1 for i,c in enumerate(CUES) if c[1]>S/24),0); LEAD={}; FIRST=first if S and not a.cont else 0   # --cont: this piece is joined to the one before it
if a.cont: first=0
if a.loop:
    for j in range(a.loop): LEAD[j]=pic(src((a.open or S)-a.loop+j))
for n in range(N):
    k=S+n; op=a.open is not None and n<a.openn; q=a.open+n if op else src(k); x=punch(pic(q),k)
    if a.melt and 0<a.melt-k<=5: u=(6-(a.melt-k))/6; x=cv2.addWeighted(x,1-u,pic(src(a.melt)),u,0)   # a short melt into the shot that starts here   # --open: the first beat shows another moment of the film
    if a.open is not None and a.loop and 0<=n-a.openn<8: w=.6*(1-(n-a.openn)/8)**2; x=cv2.add(x,(60*w,150*w,255*w,0))
    if a.loop and n>=N-a.loop: j=n-(N-a.loop); w=(j+1)/(a.loop+1); x=cv2.addWeighted(x,1-w,LEAD[j],w,0)
    p.stdin.write(dress(x,k/24,first if S and k/24<CUES[first-1][0] else False,2736<=q<3120).tobytes())
    if n%240==0: print(n,N,flush=True)
p.stdin.close(); p.wait(); print('done, missing shots at',sorted(missing))
