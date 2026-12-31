"""Parts + cut.json -> the film. The frame is the cell: full, slammed into a box, widening, open.
python edit.py film out.mp4 [clean]   |   python edit.py still 1.2,3.4 sheet.jpg"""
import json,sys,os,glob,subprocess,math,re,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920; J=json.load(open('cut.json')); S=J['lines']; CUT=J['cut']; NF=J['end']; B={c['id']:c for c in CUT}; at=lambda i:B[i]['f0']/24
F=lambda n,s:ImageFont.truetype('fonts/'+n+'.ttf',s); SM=lambda x:(lambda k:k*k*(3-2*k))(min(1,max(0,x))); SL=J['slam']; AR=S['09b']['t0']-.02
CREAM=(245,242,235); GOLD=(233,196,106)
# ------------------------------------------------ pictures
class Parts:
    def __init__(s): s.c={}; s.src=os.environ.get('PARTS','parts')
    def get(s,shot,f):
        a=J['R'][shot][0]
        if shot not in s.c:
            if len(s.c)>1: s.c.pop(next(iter(s.c)))
            fr={}
            for p in sorted(glob.glob(f'{s.src}/part_{shot}_*.mp4')):
                n0=int(re.search(r'_(-?\d+)\.mp4$',p).group(1)); w,h=map(int,subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip().split(',')[:2])
                q=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',f'scale={W}:{H}:flags=lanczos:in_color_matrix=bt709','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout; k=len(q)//(W*H*3); d=np.frombuffer(q,np.uint8).reshape(k,H,W,3)
                for i in range(k): fr[n0+i]=d[i]
            s.c[shot]=fr
        fr=s.c[shot]; 
        if f in fr: return fr[f]
        if not fr: return np.full((H,W,3),40,np.uint8)
        return fr[min(fr,key=lambda q:abs(q-f))]
PT=Parts()
FOC={'h1':.50,'h2':.60,'coins':.50,'tray':.47,'shadow':.53,'hat':.42,'whistle':.52,'wharf':.55,'don':.50,'kin':.57,'below':.56,'bow':.52,'fort':.62,'gun':.50,'low':.53,'hold':.58}
PULL=46; LAND=15          # frames of pull-back; the wide frame it lands on
HATW=(0.,0.,1.)
def pic(f):
    c=next((c for c in CUT if c['f0']<=f<c['f1']),CUT[-1])
    if c['id']=='free' and NF-f<=PULL:      # the pull-back: the hat on the wall falls away to the size and place of the hat on his head
        a=c['f1']-c['f0']-PULL; q=min(1,(PULL-(NF-f))/(PULL-7)); q=q*q*(3-2*q); return PT.get('free',round(a+(LAND-a)*q)),c
    return PT.get(c['shot'],f-c['f0']+c['off']),c
# ------------------------------------------------ the box: (cx,cy,w,h) through time
FULL=(540,960,1080,1920); B1=(540,742,900,1030); B2=(540,752,948,1130); B3=(540,770,996,1230); B4=(540,790,1040,1330)
KEY=[(0,FULL),(SL,B1),(at('wharf'),B2),(at('kin'),B3),(at('fort'),B4),(AR,FULL)]
def box(t):
    k=max(i for i,(a,_) in enumerate(KEY) if a<=t+1e-6); a,b=KEY[k]
    if k==0: return b
    p=KEY[k-1][1]; d=t-a
    if k==1: q=min(1,d/.09); e=q**2.2; r=tuple(x+(y-x)*e for x,y in zip(p,b)); s=1+.035*math.sin(max(0,d-.09)*42)*math.exp(-max(0,d-.09)*13) if q>=1 else 1; return (r[0],r[1],r[2]*s,r[3]*s)
    if k==len(KEY)-1: q=min(1,d/.75); e=1-(1-q)**3.2; return tuple(x+(y-x)*e for x,y in zip(p,b))
    q=min(1,d/.30); e=1-(1-q)**3; return tuple(x+(y-x)*e for x,y in zip(p,b))
def tape(t):
    """how damaged the tape is, 0..1"""
    if t>=AR+.35: return 0.
    v=.30 if t<SL else .42; v+=.9*math.exp(-abs(t-SL)*9)+.95*math.exp(-t*2.6)
    for i in('wharf','kin','fort','low'): v+=.45*math.exp(-abs(t-at(i))*11)
    if t>J['whistle']: v+=.35*math.exp(-abs(t-J['whistle']-.1)*5)
    return min(1.2,v)*(1-SM((t-AR)/.35))
rg=np.random.default_rng(3); GR=[cv2.GaussianBlur(np.random.default_rng(i).normal(0,1,(H+64,W+64)).astype(np.float32),(0,0),.8) for i in range(5)]
def vhs(x,d,f):
    if d<=.01: return x
    r=np.random.default_rng(f); s=int(round(1+4.5*d)); y=x.copy(); y[:,:,0]=np.roll(x[:,:,0],s,1); y[:,:,2]=np.roll(x[:,:,2],-s,1); y[:,:s,0]=x[:,:s,0]; y[:,-s:,2]=x[:,-s:,2]
    if d>.55:
        for _ in range(int(6*d)): a=int(r.integers(0,H-60)); h=int(r.integers(4,46)); y[a:a+h]=np.roll(y[a:a+h],int(r.normal(0,26*d)),1)
    b=H-int(26+36*d); jj=r.integers(-60,60,(H-b+3)//4+1).repeat(4)[:H-b]
    for i in range(0,H-b,4): y[b+i:b+i+4]=np.roll(y[b+i:b+i+4],int(jj[i]*d*1.6),1)
    n=(cv2.resize(r.random(((H-b)//4+1,W//10)).astype(np.float32),(W,H-b),interpolation=cv2.INTER_NEAREST)>.93-.10*d)[...,None]; y[b:]=np.where(n,np.minimum(y[b:]*.4+150*d+40,235),y[b:]*(1-.25*d)).astype(np.uint8)
    if r.random()<.35*d+.08:
        for _ in range(int(r.integers(1,4))): a=int(r.integers(0,H-3)); q=int(r.integers(0,W-200)); L=int(r.integers(60,360)); y[a:a+2,q:q+L]=np.minimum(y[a:a+2,q:q+L].astype(np.int16)+int(110*d+40),240).astype(np.uint8)
    m=np.ones((H,1,1),np.float32); m[::4]=1-.10*min(1,d+.25); m[1::4]=1-.05*min(1,d+.25); return (y*m).astype(np.uint8)
# ------------------------------------------------ words
def wrap(ws):
    if len(ws)<=3 and sum(len(w)+1 for w in ws)<=19: return [ws]
    best=min(range(1,len(ws)),key=lambda i:abs(sum(len(w)+1 for w in ws[:i])-sum(len(w)+1 for w in ws[i:]))+(6 if i==len(ws)-1 and len(ws)>2 else 0)+(40 if ws[i-1]=='Robert' else 0)); return [ws[:best],ws[best:]]
HL={'himself','sixteen','fifteen','price','eight','hundred','one','every','hat','sink','sumter','signal','right','free','congress','nobody','enslaved'}
HLL={'01b':['himself.'],'02b':['fifteen.'],'03b':['Eight','hundred','dollars.'],'03c':['one','hundred.'],'04c':['hat.'],'05d':['hat.'],'06b':['Sixteen'],'06c':['sink'],'07a':['Sumter.'],'07b':['One'],'08c':['signal.'],'09b':['All','right.'],'10b':['free.'],'11a':['house'],'11b':['Congress.'],'12b':['Nobody']}
SPL={'01a':[3,3],'02a':[4,5],'02b':[5,2],'03a':[5,3],'04c':[3,3],'05a':[2,2,1],'05b':[3,3],'06a':[3,5],'06c':[4,3],'07a':[1,2],'07b':[3,5],'08a':[2,3],'08b':[2,2],'10a':[5,5],'11a':[3,3,3],'11b':[3,3],'12a':[3,3,3],'12b':[3,3],'01b':[2,4],'04a':[2,3]}
DISP={'05a':'May 13th, 1862.'}
CU=[]
def K(w): return re.sub(r"[^a-z0-9']",'',w.lower())
for n,l in S.items():
    tx=l['text'].replace('eighteen sixty two','eighteen-sixty-two').split(); g=SPL.get(n) or [len(tx)]
    if sum(g)!=len(tx): g=[len(tx)] if len(tx)<=5 else [len(tx)//2,len(tx)-len(tx)//2]
    hw=[list(w) for w in l['words']]; hw=[w for i,w in enumerate(hw) if not(w[0].lower().startswith('sheet') and i and hw[i-1][0].lower()=='bed')]; dur=l['t1']-l['t0']-.12; tot=sum(len(w)+1.5 for w in tx); pos=[]; c=0
    for w in tx: pos.append(l['t0']+.02+dur*c/tot); c+=len(w)+1.5
    if len(hw)==len(tx): pos=[x[1] for x in hw]
    i=0
    for k in g: CU.append([pos[i] if i else l['t0'],None,tx[i:i+k],n]); i+=k
if '05a' in S: 
    cc=[c for c in CU if c[3]=='05a']; CU=[c for c in CU if c[3]!='05a']; CU.append([cc[0][0],None,['May','13th,','1862.'],'05a']); CU.sort(key=lambda c:c[0])
for i,c in enumerate(CU): e=S[c[3]]['t1']; nx=CU[i+1][0] if i+1<len(CU) else 1e9; c[1]=min(nx-.0,e+.55 if nx>e+.55 else nx)
for c in CU:
    if c[3]=='08c': c[1]=min(c[1],J['whistle']+.05)
    if c[3]=='05d': c[1]=min(c[1],at('kin'))
_cu=[q['f0']/24 for q in CUT]
for i,c in enumerate(CU):
    nx=CU[i+1] if i+1<len(CU) else None; last=nx is None or nx[3]!=c[3]
    if last:
        e=S[c[3]]['t1']-.10; cc=[x for x in _cu if e<=x<c[1]]; c[1]=min([c[1]]+cc)
    if nx: c[1]=min(c[1],nx[0]-.04-1.01/24)
fC=F('CormorantGaramond-Bold',112); _cc={}
def cap(ws,n):
    k=(tuple(ws),n)
    if k in _cc: return _cc[k]
    im=Image.new('RGBA',(W,360),(0,0,0,0)); sh=Image.new('L',(W,360),0); L=wrap(ws); d=ImageDraw.Draw(im); ds=ImageDraw.Draw(sh); sp=d.textlength(' ',font=fC)*.92; y=(360-104*len(L))//2+52
    for ln in L:
        w=sum(d.textlength(q,font=fC) for q in ln)+sp*(len(ln)-1); f=fC
        if w>980: f=F('CormorantGaramond-Bold',int(112*980/w)); w=sum(d.textlength(q,font=f) for q in ln)+sp*(len(ln)-1)
        x=(W-w)/2
        for q in ln: ds.text((x,y),q,font=f,fill=255,anchor='lm',stroke_width=7,stroke_fill=255); d.text((x,y),q,font=f,fill=(GOLD if q in HLL.get(n,[]) else CREAM)+(255,),anchor='lm',stroke_width=3,stroke_fill=(12,10,9,255)); x+=d.textlength(q,font=f)+sp
        y+=104
    s=np.maximum(cv2.GaussianBlur(np.array(sh),(0,0),7),cv2.GaussianBlur(np.array(sh),(0,0),20)*.8).astype(np.float32)/255*.92; a=np.array(im).astype(np.float32); al=a[...,3:]/255; _cc[k]=(a[...,:3]*al,np.maximum(al,s[...,None]*(1-al)+al),al); return _cc[k]
def comp(x,rgbp,alpha,y,o=1.):
    h=rgbp.shape[0]; y=int(y); a=max(0,y); b=min(H,y+h); x[a:b]=x[a:b]*(1-alpha[a-y:b-y]*o)+rgbp[a-y:b-y]*o
def layer(fn): im=Image.new('RGBA',(W,H),(0,0,0,0)); fn(ImageDraw.Draw(im),im); a=np.array(im).astype(np.float32); return a[...,:3]*a[...,3:]/255,a[...,3:]/255
def spaced(d,xy,s,f,fill,tr,anchor='mm',**k):
    w=sum(d.textlength(c,font=f)+tr for c in s)-tr; x=xy[0]-(w/2 if anchor[0]=='m' else w if anchor[0]=='r' else 0)
    for c in s: d.text((x,xy[1]),c,font=f,fill=fill,anchor='l'+anchor[1],**k); x+=d.textlength(c,font=f)+tr
def _name(d,im):
    f=F('Anton',292); 
    for s,y,c in(('ROBERT',330,CREAM),('SMALLS',622,GOLD)): 
        q=f; w=d.textlength(s,font=q); q=F('Anton',int(292*900/w)); d.text((540,y),s,font=q,fill=c+(255,),anchor='mm',stroke_width=2,stroke_fill=(10,8,7,255))
def _handles(d,im): f=F('Bebas',47); spaced(d,(540,1692),'@TRUECRIMESBYAMMA  ×  @NDCHVISION',f,CREAM+(235,),2,stroke_width=2,stroke_fill=(0,0,0,200))
def _bug(d,im): f=F('Bebas',34); spaced(d,(540,1630),'@TRUECRIMESBYAMMA  ×  @NDCHVISION',f,CREAM+(120,),2)
em=Image.open('fonts/emblem.png').convert('RGBA'); em=em.crop(em.getbbox()); em=em.resize((int(em.width*150/em.height),150),Image.LANCZOS)
def _end(d,im):
    y=150
    for s,c in(('THE MAN WHO',CREAM),('STOLE HIMSELF',GOLD)): f=F('Anton',150); w=d.textlength(s,font=f); q=F('Anton',int(150*760/w)); a=q.getbbox(s); d.text((540,y),s,font=q,fill=c+(255,),anchor='mt',stroke_width=2,stroke_fill=(14,9,5,220)); y+=a[3]-a[1]+30
    im.alpha_composite(em,(540-em.width//2,1360)); f=F('Bebas',50); spaced(d,(540,1585),'@TRUECRIMESBYAMMA  ×  @NDCHVISION',f,CREAM+(255,),2,stroke_width=2,stroke_fill=(14,9,5,200))
LN,LH,LB,LE=layer(_name),layer(_handles),layer(_bug),layer(_end); _os={}
def osd(l,r):
    k=(l,r)
    if k not in _os:
        def fn(d,im): f=F('VT323',80); d.text((92,150),l,font=f,fill=(235,235,240,255),anchor='lm'); d.text((988,150),r,font=f,fill=(235,235,240,255),anchor='rm'); (d.polygon([(236,130),(236,172),(268,151)],fill=(235,235,240,255)) if l=='PLAY ' else 0)
        _os[k]=layer(fn)
    return _os[k]
def clock(t):
    if t<at('coins'): return '1862'
    if t<at('tray'): return 'EXHIBIT A: WAGES'
    if t<at('shadow'): return 'EXHIBIT B: HIS FAMILY'
    if t<at('wharf'): return 'EXHIBIT C: DISGUISE'
    if t<at('fort'): return 'MAY 13, 1862  3:25 AM'
    return 'MAY 13, 1862  4:15 AM'
T_END=S['12b']['t1']+.55
W0=lambda n,k=0:S[n]['words'][k][1]-.06
PUNCH={'coins':[(W0('02a',5),1.38,.50,.30),(W0('02b'),1.55,.50,.80)],'tray':[(W0('03b'),1.62,.60,.62),(W0('03c'),1.70,.24,.34)],
 'wharf':[(W0('05b'),2.2,.10,.80),(W0('05b',3),2.05,.02,.47)],'dawn':[(W0('10a',2),1.62,.46,.66),(W0('10a',5),1.0,.5,.5),(W0('10a',8),2.0,.22,.40)],'house':[(W0('11a',5),1.55,.50,.52)],'wide':[(W0('10b',2),1.85,.78,.50)],'low':[(W0('08b',2),1.42,.50,.46)],'bow':[(W0('06c',4),2.3,.30,.36)],'below':[(W0('06b',1),1.16,.50,.62)],'kin':[(0,1.06,.42,.46)],'gun':[(W0('07b',4),1.50,.36,.56)],'hold':[(S['09a']['t0']-.10,1.40,.86,.42)],
 'whistle':[(W0('04d',3),1.35,.55,.30)],'free':[(W0('12b',3),1.28,.46,.42)]}
MATCH=(1.10,-27.,-22.); SPILL=.30; SWAY={'free':0,'h1':0}
def punch(x,c,t):
    """word-timed punch-ins, over a camera that never stops: a slow push plus a small hand-held sway in every shot"""
    P=[p for p in PUNCH.get(c['id'],[]) if t>=p[0]]; z,ax,ay=(P[-1][1:] if P else (1.,.5,.5)); t0=max(P[-1][0],c['f0']/24) if P else c['f0']/24; u=t-t0
    if c['id']=='h1': return x
    z*=1.03+{'wide':.075,'house':.05,'dome':.05}.get(c['id'],.035)*u+.10*math.exp(-u*9); i=CUT.index(c); q=.55*SWAY.get(c['id'],1); X=(W*(1-z))*ax+q*13*math.sin(t*1.9+i)+q*5*math.sin(t*4.3+2*i); Y=(H*(1-z))*ay+q*11*math.sin(t*1.5+2.1*i)
    e=NF-t*24
    if c['id']=='free' and e<=PULL:
        k=SM((PULL-e)/(PULL-7)); z1,x1,y1=MATCH; z,X,Y=z+(z1-z)*k,X+(x1-X)*k,Y+(y1-Y)*k
    X=min(0,max(W*(1-z),X)); Y=min(0,max(H*(1-z),Y)); return cv2.warpAffine(x,np.float32([[z,0,X],[0,z,Y]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def zoom(x,z,ay=.5):
    if z<1.0005: return x
    M=np.float32([[z,0,W/2*(1-z)],[0,z,H*ay*(1-z)]]); return cv2.warpAffine(x,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
Z0=1.32
def cam(x,c,t):
    """rule 35: the film opens on a move (close on the hat, pulled back hard), and the last hold keeps drifting in"""
    if t<at('h2'): return zoom(x,1+(Z0-1)*math.exp(-t*2.6),.62)
    return x
def frame(f,capt=True):
    t=f/24; x,c=pic(f); x=cam(punch(x,c,t),c,t); cx,cy,bw,bh=box(t); d=tape(t)
    if bw<1079.5 or bh<1919:
        k=max(bw/W,bh/H*.60); k=max(k,bw/W); sw,shh=int(round(W*k)),int(round(H*k)); y=cv2.resize(x,(sw,shh),interpolation=cv2.INTER_AREA); fo=FOC.get(c['shot'],.5); w,h=min(int(bw),sw),min(int(bh),shh); oy=int(np.clip(fo*shh-h/2,0,shh-h)); ox=(sw-w)//2; sp=cv2.resize(cv2.GaussianBlur(cv2.resize(y,(54,96),interpolation=cv2.INTER_AREA).astype(np.float32),(0,0),3.2),(W,H),interpolation=cv2.INTER_CUBIC); o=np.clip(sp*SPILL+9,0,255).astype(np.uint8); X=int(cx-w/2); Y=int(max(0,min(H-h,cy-h/2+(960-cy)*max(0,(h-1330)/590)))); o[Y:Y+h,X:X+w]=y[oy:oy+h,ox:ox+w]; x=o
    if SL<=t<SL+.3: s=int(10*math.exp(-(t-SL)*14)*math.sin((t-SL)*90)); x=np.roll(x,s,0)
    x=vhs(x,d,f).astype(np.float32); boxed=SL+.05<t<AR
    # loop: the hat in the sun gives way to the hat in the dark
    e=NF-f
    if e<=22:      # the light leaves the wall and stays on the hat, so the loop closes dark on dark
        a=SM((22-e)/15); yy,xx=np.ogrid[0:H,0:W]; rs=1+max(0,e-10)*.014; m=np.clip((1.0-np.sqrt(((xx-550)/(293.*rs))**2+((yy-927)/(308.*rs))**2))/.10,0,1)[...,None].astype(np.float32); m=m*m*(3-2*m); x=x*(1-a*(1-m)*np.array([.90,.87,.80],np.float32))*(1-.16*a*m)
    if e<=6: q=zoom(PT.get('h1',-e),Z0,.62).astype(np.float32); a=SM(1-e/7); x=x*(1-a)+q*a
    if t<at('h2')-.02 or e<=6:
        a=1. if e>6 else SM(1-e/7); a*=1 if e<=6 else SM((at('h2')-.02-t)/.18); comp(x,*LN,0,a); comp(x,*LH,0,a)
    if t<AR+.3:
        a=.92*(1-SM((t-AR)/.3)); bl=(int(t*1.6)%2==0); comp(x,*osd('PLAY ' if bl else 'PLAY',clock(t)),0,a)
    if boxed: comp(x,*LB,0,1.)
    if t>=T_END and e>0: a=SM((t-T_END)/.6); x=x*(1-.45*a*SM((e-24)/22)); comp(x,*LE,0,a*SM((e-PULL)/10))
    if capt:
        for a,b,ws,n in CU:
            if a-.04<=t<b:
                P,al,_=cap(ws,n); yy=1392-180 if boxed or t<SL else 1382-180; k=SM((t-a+.04+1/24)/.09)
                if not boxed or box(t)[3]>1150:      # scrim only as strong as the picture needs
                    band=x[int(yy)+60:int(yy)+300]; lum=float(((band/255.)**2.2@np.array([.2126,.7152,.0722])).mean()); s=np.clip(1-.13/max(lum,1e-4),0,.34 if t>AR else .62)*k
                    if s>0: g=np.exp(-.5*((np.arange(H)-yy-200)/190.)**2)[:,None,None].astype(np.float32); x=x*(1-s*g)
                comp(x,P,al,yy,k)
    g=GR[f%5]; r=np.random.default_rng(f+9); a,b=r.integers(0,64,2); x=x+(g[a:a+H,b:b+W]*2.1)[...,None]
    return np.clip(x,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='srt':     # captions + word timings for the hub's release gate
        T=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t//60%60,t%60,round(t%1*1000)%1000)
        open(sys.argv[2]+'.srt','w').write('\n'.join(f"{i+1}\n{T(max(0,a-.04))} --> {T(min(b,NF/24))}\n{' '.join(ws)}\n" for i,(a,b,ws,n) in enumerate(CU)))
        json.dump([{'word':w,'startSeconds':a,'endSeconds':b} for l in S.values() for w,a,b in l['words']],open(sys.argv[2]+'.words.json','w')); sys.exit()
    if sys.argv[1]=='still':
        I=[cv2.resize(frame(round(float(s)*24)),(360,640),interpolation=cv2.INTER_AREA) for s in sys.argv[2].split(',')]
        while len(I)%6: I.append(np.zeros_like(I[0]))
        cv2.imwrite(sys.argv[3],np.vstack([np.hstack(I[i:i+6]) for i in range(0,len(I),6)])[...,::-1],[1,88])
    else:
        a=(sys.argv[4:] or ['mix.wav'])[0]; cl='clean' in sys.argv; p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',sys.argv[3] if len(sys.argv)>3 else 'mix.wav','-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','15','-maxrate','40M','-bufsize','60M','-minrate','10M','-profile:v','high','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','320k','-ar','48000','-movflags','+faststart','-shortest',sys.argv[2]],stdin=subprocess.PIPE)
        for f in range(NF): p.stdin.write(frame(f).tobytes()); print(f,end='\r') if f%50==0 else 0
        p.stdin.close(); p.wait(); print('done',sys.argv[2],p.returncode)
