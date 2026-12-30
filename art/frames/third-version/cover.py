import cv2,numpy as np,glob
R='/tmp/claude-tool-results/62c8413a-e849-5981-ba94-eed64fb0ef17/mcp-claude-in-chrome-blob-'
a,b,c=[cv2.imread(R+n)[:,:1024] for n in('1798594897217-dzp092-419a1d10.jpg','1798594898995-68tl4y-e3744320.jpg','1798594900640-hm5b0o-7313936f.jpg')]
A=np.zeros((1536,1024,3),np.uint8);A[800:1536]=c[:736];A[600:1340]=b[:740];A[:740]=a[:740]
# emblem inlay on the stone face
e=cv2.imread('/home/claude/hub-frames/assets/brand/ndch_emblem_gold_rgba.png',-1);ys,xs=np.where(e[...,3]>30);e=e[ys.min():ys.max()+1,xs.min():xs.max()+1].astype(np.float32)/255
h=150;w=int(e.shape[1]*h/e.shape[0]);e=cv2.resize(e,(w,h),interpolation=cv2.INTER_AREA);al=e[...,3:];y0,x0=1262,512-w//2
rng=np.random.default_rng(2);wear=cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype(np.float32),(0,0),1.0);wear=np.clip(.97+wear*.22,.7,1.08)[...,None]
F=A.astype(np.float32)/255;q=np.s_[y0:y0+h,x0:x0+w]
sh=np.zeros((1536,1024),np.float32);sh[q]=al[...,0];dn=np.roll(sh,(3,0),(0,1));up=np.roll(sh,(-2,0),(0,1))
F*=(1-.75*np.clip(cv2.GaussianBlur(up,(0,0),2.5)-sh*0,0,1))[...,None]
F+=(np.clip(cv2.GaussianBlur(dn,(0,0),1)-sh,0,1)*.20)[...,None]*np.float32([.35,.65,1])
gr=np.linspace(1.0,.62,h)[:,None,None];F[q]=F[q]*(1-al)+e[...,:3]*wear*gr*1.0*al
F=np.clip(F,0,1)
C=cv2.imread('/home/claude/hub-frames/assets/covers/034_ANECHOIC_vertical.png').astype(np.float32)/255
O=C.copy();X0,X1,Y0,Y1=177,904,357,1444;art=cv2.resize(F,(X1-X0,Y1-Y0),interpolation=cv2.INTER_AREA);art=np.clip(cv2.addWeighted(art,1.25,cv2.GaussianBlur(art,(0,0),1),-.25,0),0,1)
O[Y0:Y1,X0:X1]=art
# keep the gold corner ornaments
for (x0_,x1_,y0_,y1_) in((177,248,357,390),(834,904,357,390),(177,246,1400,1444),(836,904,1400,1444)):
    p=C[y0_:y1_,x0_:x1_];m=np.clip((p[...,2]-p[...,0]-.10)*5,0,1)[...,None];m=cv2.GaussianBlur(m,(0,0),.5)[...,None];O[y0_:y1_,x0_:x1_]=O[y0_:y1_,x0_:x1_]*(1-m)+p*m
# title compartment
P=np.s_[1462:1592,262:820];bg=C[1462:1592,222:262].mean((0,1));O[P]=bg+rng.normal(0,.004,(130,558,1)).astype(np.float32)
old=cv2.imread('/home/claude/hub-frames/assets/covers/024_FRAMES_vertical.png').astype(np.float32)/255
def lift(x0,x1,y0,y1,H_,cx,cy,g=1.45):
    p=old[y0:y1,x0:x1];m=np.clip((p[...,2]-p[...,0]-.16)*4.5,0,1);ys,xs=np.where(m>.6);p=p[ys.min()-2:ys.max()+3,xs.min()-2:xs.max()+3];m=m[ys.min()-2:ys.max()+3,xs.min()-2:xs.max()+3];k=H_/p.shape[0];sz=(int(p.shape[1]*k),int(H_));p=cv2.resize(p,sz,interpolation=cv2.INTER_CUBIC);m=np.clip(cv2.resize(m,sz,interpolation=cv2.INTER_CUBIC),0,1)[...,None]
    a,b=int(cx-sz[0]/2),int(cy-sz[1]/2);O[b:b+sz[1],a:a+sz[0]]=O[b:b+sz[1],a:a+sz[0]]*(1-m)+np.clip(p*g,0,1)*m;return a,a+sz[0]
from PIL import Image,ImageDraw,ImageFont
def setg(txt,size,track,cx,base):
    k=4;f=ImageFont.truetype('/root/.fonts/CormorantGaramond-Bold.ttf',size*k);w=sum(f.getlength(c) for c in txt)+track*k*(len(txt)-1)
    m=Image.new('L',(1080*k,160*k),0);d=ImageDraw.Draw(m);x=cx*k-w/2
    for c in txt:d.text((x,120*k),c,font=f,fill=255,anchor='ls',**({'features':['lnum']} if c.isdigit() else {}));x+=f.getlength(c)+track*k
    M=np.asarray(m,np.float32)/255;top=(120-size*.64)*k;yy=np.clip((np.arange(160*k)-top)/(size*.64*k),0,1)
    st=[(0,(.62,.88,1.)),(.30,(.38,.74,.98)),(.52,(.16,.47,.80)),(.60,(.30,.64,.93)),(1,(.12,.36,.66))];G=np.stack([np.interp(yy,[a for a,_ in st],[c[n] for _,c in st]) for n in range(3)],-1)[:,None]
    bl=cv2.GaussianBlur(M,(0,0),1.1*k);hi=np.clip((M-np.roll(bl,(int(1.1*k),int(.8*k)),(0,1)))*1.5,0,1)[...,None];lo=np.clip((M-np.roll(bl,(-int(1.1*k),-int(.8*k)),(0,1)))*1.4,0,1)[...,None]
    c=np.clip(G*(1-.55*lo)+hi*np.array([.45,.42,.30])*.75,0,1)*M[...,None]
    c=cv2.resize(c.astype(np.float32),(1080,160),interpolation=cv2.INTER_AREA);a=cv2.resize(M,(1080,160),interpolation=cv2.INTER_AREA)[...,None];y=base-120
    O[y:y+160]=O[y:y+160]*(1-a)+c
setg('FRAMES',92,17,540,1532);setg('024',40,10,540,1579)
for s in(np.s_[1558:1574,366:478],np.s_[1558:1574,604:716]):O[s]=C[s]
cv2.imwrite('024_FRAMES_vertical.png',np.clip(O*255+.5,0,255).astype(np.uint8))
