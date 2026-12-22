import cv2,numpy as np,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/ndch-dreamforge-engine/';OW,OH=1080,1920;FPS=30
P=cv2.imread('print.png',-1);P=cv2.resize(P,(1232//2,1726//2),interpolation=cv2.INTER_AREA);PH,PW=P.shape[:2]
PA=P[...,3].astype(np.float32)/255;PC=P[...,:3].astype(np.float32)*PA[...,None]
def frames(f):
  c=cv2.VideoCapture(f);o=[]
  while 1:
    r,x=c.read()
    if not r:return o
    o.append(x)
el=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
YY,XX=np.meshgrid(np.arange(0,1726//2,7),np.arange(0,1232//2,7),indexing='ij')
def warp(mesh,z,x0,y0,h,w):
  # mesh: template grid(step 7 on half template) -> 480 space ; fit global H then residual by inverse map
  p=np.stack([(mesh[...,0]-x0)*z,(mesh[...,1]-y0)*z],-1);gh,gw=p.shape[:2]
  g=np.stack([XX[:gh,:gw],YY[:gh,:gw]],-1).astype(np.float32)
  H,_=cv2.findHomography(p.reshape(-1,2),g.reshape(-1,2),0)
  back=cv2.perspectiveTransform(p.reshape(-1,1,2).astype(np.float32),H).reshape(gh,gw,2);res=(g-back).astype(np.float32)
  full=np.zeros((PH,PW,2),np.float32);rr=cv2.resize(res,(gw*7,gh*7),interpolation=cv2.INTER_CUBIC);full[:min(PH,gh*7),:min(PW,gw*7)]=rr[:PH,:PW]
  X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
  D=H[2,0]*X+H[2,1]*Y+H[2,2];U=((H[0,0]*X+H[0,1]*Y+H[0,2])/D).astype(np.float32);V=((H[1,0]*X+H[1,1]*Y+H[1,2])/D).astype(np.float32)
  r=cv2.remap(full,U,V,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);U+=r[...,0];V+=r[...,1]
  return U,V
def lay(U,V):
  return cv2.remap(PC,U,V,cv2.INTER_AREA if 0 else cv2.INTER_LINEAR),cv2.remap(PA,U,V,cv2.INTER_LINEAR)
def prep(name,tk=1):
  F=frames(f'clips/{name}_take{tk}.mp4');m=np.load(f'trk_{name}{tk}.npz')['m'].astype(np.float32)
  ms=m.copy()
  for i in range(len(m)):
    a,b=max(0,i-1),min(len(m)-1,i+1);ms[i]=.25*m[a]+.5*m[i]+.25*m[b]
  # keep the overall shape of the cloth, drop most of the local kinks that bend letters
  gh,gw=ms[0].shape[:2];gg=np.stack([XX[:gh,:gw],YY[:gh,:gw]],-1).astype(np.float32);keep=.25 if name=='door' else .6
  for i in range(len(ms)):
    H,_=cv2.findHomography(gg.reshape(-1,2),ms[i].reshape(-1,2),cv2.RANSAC,1.5);pl=cv2.perspectiveTransform(gg.reshape(-1,1,2),H).reshape(gh,gw,2);d=ms[i]-pl
    d=cv2.GaussianBlur(d,(0,0),9);ms[i]=pl+keep*d
  C=[];O=[];B=[]
  for f,me in zip(F,ms):
    U,V=warp(me,1,0,0,832,480);al=lay(U,V)[1];box=((U>-40)&(U<PW+40)&(V>-40)&(V<PH+40)).astype(np.uint8)
    b,g_,r=[f[...,i].astype(np.int16) for i in range(3)]
    warmc=((r-b>28)&(f.max(2)>62)).astype(np.uint8);occ=cv2.morphologyEx(warmc,cv2.MORPH_OPEN,el(11));occ=cv2.dilate(occ,el(5))
    near=cv2.dilate((al>.1).astype(np.uint8),el(23))&box&(1-occ)
    base=cv2.erode(np.where(occ[...,None]>0,255,f).astype(np.uint8),el(15));base=cv2.GaussianBlur(base,(0,0),5)
    diff=(f.astype(np.int16)-base).max(2);hit=cv2.dilate(((diff>9)&(near>0)).astype(np.uint8),el(3)).astype(np.float32)
    wt=((hit<.5)&(occ<1)).astype(np.float32);wt=cv2.erode(wt,el(3))+1e-4;fb=cv2.GaussianBlur(f.astype(np.float32)*wt[...,None],(0,0),4)/cv2.GaussianBlur(wt,(0,0),4)[...,None];lim=base.astype(np.float32)
    base=np.minimum(fb,lim+22);hit=cv2.GaussianBlur(hit,(0,0),1)*(1-occ);q=f*(1-hit[...,None])+base*hit[...,None];dk=np.maximum(np.clip((78-q.max(2))/25,0,1)*.75,np.clip((135-q.max(2))/30,0,1)*np.clip((q[...,0]-q[...,2])/8,0,1)*.92*(np.arange(832)[:,None]<me[-1].mean(0)[1]+90))[...,None];C.append((q*(1-dk)+q.mean(2,keepdims=True)*dk).clip(0,255).astype(np.uint8))
    O.append(cv2.GaussianBlur(occ.astype(np.float32),(0,0),1.2));B.append(base.max(2).astype(np.float32))
  return C,O,B,ms
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);G=np.stack(np.meshgrid(np.arange(480,dtype=np.float32),np.arange(832,dtype=np.float32)),-1)
rng=np.random.default_rng(1);grain=[cv2.GaussianBlur(rng.normal(0,5,(OH,OW)).astype(np.float32),(0,0),.8) for _ in range(6)]
def shot(name,start,n,zoom,cy0,push,speed=1.,pin=None,pout=None,matte=False,sway=0):
  C,O,B,ms=D[name];gr=[cv2.cvtColor(c,cv2.COLOR_BGR2GRAY) for c in C];cache={}
  for k in range(n):
    s=min(start+k*16/FPS*speed,len(C)-1.02);i=int(s);t=s-i
    if i not in cache:cache.clear();cache[i]=(dis.calc(gr[i],gr[i+1],None),dis.calc(gr[i+1],gr[i],None))
    f1,f2=cache[i];mv=lambda a,fl,u:cv2.remap(a,(G+fl*u)[...,0],(G+fl*u)[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if t<.02:im,oc,ba=C[i],O[i],B[i]
    else:
      mix=lambda A:mv(A[i],f1,-t)*(1-t)+mv(A[i+1],f2,-(1-t))*t
      im,oc,ba=mix(C).astype(np.uint8),mix(O),mix(B)
    if matte:im=denim(im,ms[i])
    me=ms[i]*(1-t)+ms[i+1]*t;pc=me.reshape(-1,2).mean(0);pwid=.5*np.linalg.norm(me[:,-1]-me[:,0],axis=1).mean()+.5*np.linalg.norm(me[-1]-me[0],axis=1).mean()*PW/PH
    z=max(OH/832*(zoom+push*k/n),OW/480);x0=240+.45*(pc[0]-240)-OW/2/z;y0=pc[1]-cy0*OH/z
    x0+=sway*2.2*np.sin(k*.42);y0+=sway*2.6*np.sin(k*.84+.6)
    e=0
    if pin:e=max(e,(1-min(k/pin,1))**3)
    if pout:e=max(e,max(0,(k-(n-1-pout))/pout)**2.6)
    if e>0:
      zt=800/pwid;x1=pc[0]-OW/2/zt;y1=pc[1]-635/zt
      zz=np.exp(np.log(z)*(1-e)+np.log(zt)*e);u=(1/z-1/zz)/(1/z-1/zt+1e-9);x0=x0+(x1-x0)*u;y0=y0+(y1-y0)*u;z=zz
    x0=np.clip(x0,0,480-OW/z);y0=np.clip(y0,0,832-OH/z)
    A=np.float32([[z,0,-x0*z],[0,z,-y0*z]]);big=cv2.warpAffine(im,A,(OW,OH),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
    big=cv2.addWeighted(big,1.45,cv2.GaussianBlur(big,(0,0),2.2),-.45,0).astype(np.float32)
    oc,ba=[cv2.warpAffine(q,A,(OW,OH),flags=cv2.INTER_LINEAR) for q in(oc,ba)]
    U,V=warp(me,z,x0,y0,OH,OW);c,a=lay(U,V);c=cv2.GaussianBlur(c,(0,0),.7);a=cv2.GaussianBlur(a,(0,0),.7)
    r=a>.5;md=np.median(ba[r]) if r.any() else 30
    sh=np.clip(.9+(ba-md)/70,.6,1.02);v=(1-oc)*.97
    big=big*(1-(a*v)[...,None])+c*(sh*v)[...,None]+grain[k%6][...,None]
    yield big.clip(0,255).astype(np.uint8)
def denim(im,me):
  # matte the leather-like sheen: legs are the blue/teal pixels below the hem; compress highlights, use shot 1's denim colour
  f=im.astype(np.float32);hem=me[-1].mean(0)[1]+(me[-1].mean(0)[1]-me[0].mean(0)[1])*.40
  y=np.arange(832,dtype=np.float32)[:,None];g=np.clip((y-hem)/25,0,1)
  cool=np.clip((f[...,0]-f[...,2]+4)/14,0,1)*g;cool=cv2.GaussianBlur(cv2.morphologyEx(cool,cv2.MORPH_CLOSE,el(9)),(0,0),2)
  L=f.mean(2);lo=cv2.GaussianBlur(L,(0,0),16);L2=34+(lo-34)*.35+(L-lo)*.55
  den=L2[...,None]*np.float32([1.34,.97,.76]);w=cool[...,None]*.92
  return (f*(1-w)+den*w).clip(0,255).astype(np.uint8)
AN=R+'remotion/public/fonts/Anton-Regular.ttf';AB=R+'remotion/public/fonts/ArchivoBlack-Regular.ttf'
def text(items,extra=None):
  im=Image.new('RGBA',(OW,OH),(0,0,0,0));d=ImageDraw.Draw(im)
  for y,size,font,segs in items:
    f=ImageFont.truetype(font,size);w=sum(d.textlength(s,font=f) for s,_ in segs);x=(OW-w)/2
    for s,c in segs:d.text((x,y),s,font=f,fill=c);x+=d.textlength(s,font=f)
  a=np.array(im);sh=cv2.GaussianBlur(a[...,3],(0,0),12).astype(np.float32)/255;sh=np.clip(sh*1.5,0,.8)
  return a[...,[2,1,0]].astype(np.float32),a[...,3].astype(np.float32)/255,sh
CR,GO=(242,235,221),(198,169,79);SZ=104
cap1=text([(1262,SZ,AN,[("YOU AT EVERY PARTY",CR)]),(1378,SZ,AN,[("AFTER ",CR),("10:30.",GO)])])
cap2=text([(1316,SZ,AN,[("OUT BEFORE THE",CR)]),(1432,SZ,AN,[("SECOND ",CR),("GOODBYE.",GO)])])
cap3=text([(1262,88,AN,[("YOUR EXIT. ",CR),("YOUR TERMS.",GO)]),(1394,46,AB,[("THE ART OF LEAVING EARLY TEE",CR)])])
def pill():
  im=Image.new('RGBA',(OW,OH),(0,0,0,0));d=ImageDraw.Draw(im);f=ImageFont.truetype(AB,26);w=d.textlength('AI-generated',font=f)
  d.rounded_rectangle((48,150,48+w+44,202),26,fill=(12,12,12,255));bg=np.array(im);d.text((70,159),'AI-generated',font=f,fill=(255,255,255,255));a=np.array(im)
  return a[...,[2,1,0]].astype(np.float32),a[...,3].astype(np.float32)/255,np.zeros((OH,OW),np.float32)
tag=pill()
def over(f,c,al=1.,dy=0):
  if al<=0:return f
  rgb,a,s=c;y0,y1=(1200,1600) if c is not tag else (100,260)
  g=f[y0:y1].astype(np.float32);R_=lambda q:np.roll(q[y0:y1],dy,0)
  g*=1-(R_(s)*al)[...,None];A=(R_(a)*al)[...,None];f[y0:y1]=(g*(1-A)+R_(rgb)*A).astype(np.uint8);return f
ease=lambda x:1-(1-min(max(x,0),1))**3
D={'door':prep('door'),'door2':prep('door',2),'porch':prep('porch')}
NP=80
def timeline():
  for k,f in enumerate(shot('door',3,72,1.24,.36,.10,speed=1.12,pin=12,matte=True,sway=.6)):yield over(f,cap1)
  c=cv2.VideoCapture(R+'docs/apparel/promo/SONNARA91_The_Art_of_Leaving_Early_Tee_TikTok_A.mp4');fr=c.get(5)
  for k in range(60):
    c.set(1,int(round((1.2+k/30)*fr)));yield cv2.resize(c.read()[1],(OW,OH))
  for k,f in enumerate(shot('door2',36,66,1.22,.37,.10,speed=1.12,matte=True,sway=.6)):yield over(f,cap2)
  for k,f in enumerate(shot('porch',2,NP,1.12,.36,.06,speed=1.08,pout=11)):yield over(f,cap3,min(1,(NP-3-k)/6)) if k>=14 else f
if len(sys.argv)>1:
  want=set(map(int,sys.argv[1].split(',')));o=[]
  for k,f in enumerate(timeline()):
    if k in want:o.append(cv2.resize(over(f,tag,1.),(540,960),interpolation=cv2.INTER_AREA));cv2.imwrite(f'full_{k}.png',f)
  cv2.imwrite('chk.jpg',np.vstack([np.hstack(o[:len(o)//2]),np.hstack(o[len(o)//2:])]));sys.exit()
A='roll.wav';src=R+'remotion/public/sonnara/aud_leaving_A.wav'
subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-filter_complex','[0]atrim=10.8:12,asetpts=PTS-STARTPTS[a];[0]atrim=0:10.8,asetpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=0:a=1',A],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',A,'-filter_complex','[0]atrim=0:8.02,asetpts=PTS-STARTPTS[a];[0]atrim=10.732:12,asetpts=PTS-STARTPTS[b];[a][b]acrossfade=d=0.012:c1=tri:c2=tri','cut.wav'],check=True);A='cut.wav'
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-i',A,'-c:v','libx264','-b:v','17M','-maxrate','22M','-bufsize','34M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:a','aac','-b:a','256k','-t','9.2667','-movflags','+faststart','SONNARA91_The_Art_of_Leaving_Early_Tee_TikTok_Worn_v3.mp4'],stdin=subprocess.PIPE)
for f in timeline():p.stdin.write(over(f,tag,1.).tobytes())
p.stdin.close();print(p.wait())
