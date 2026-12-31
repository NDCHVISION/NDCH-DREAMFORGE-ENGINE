import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
def pre(f):
    s=open(f).read();return s[:s.index("p=subprocess.Popen")]
a={};exec(pre('cut.py'),a);b={};exec(pre('cut_b.py'),b)
f,x,z,cy=a['frames'][7];A=np.clip(a['look'](f,x,z,cy),0,1)
def bf(i):
    f,x,cy,z=b['fr'][i];return np.clip(b['look'](f,x,cy,z),0,1)
B=bf(25)
BG=(27,27,27);CR=(242,235,221)
FP='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
L=Image.open('docs/apparel/brand/brand_sonnara_color.png').convert('RGB')
la=np.asarray(L).astype(int);m=(np.abs(la-la[5,5]).max(2)>30);ys,xs=np.where(m);L=L.crop((xs.min()-6,ys.min()-6,xs.max()+7,ys.max()+7))
print('logo bg',la[5,5]);BG=tuple(int(v) for v in la[5,5])
def make(g,y0,out):
    im=Image.new('RGB',(1080,1920),BG)
    ph=Image.fromarray((g[...,::-1]*255).astype(np.uint8))
    X0,Y0,X1,Y1=130,270,1050,1330;w,h=X1-X0,Y1-Y0;ch=int(1080*h/w)
    ph=ph.crop((0,y0,1080,y0+ch)).resize((w,h),Image.LANCZOS)
    k=Image.new('L',(w*2,h*2),0);ImageDraw.Draw(k).rounded_rectangle((0,0,w*2-1,h*2-1),56,fill=255);im.paste(ph,(X0,Y0),k.resize((w,h),Image.LANCZOS))
    d=ImageDraw.Draw(im)
    for y in range(-60,1920,265): d.rounded_rectangle((34,y,96,y+88),14,fill=CR)
    fs=ImageFont.truetype(FP,168);t='YOU FILMED IT.';bx=d.textbbox((0,0),t,font=fs)
    s=(w)/(bx[2]-bx[0]);fs=ImageFont.truetype(FP,min(int(168*s),190));bx=d.textbbox((0,0),t,font=fs)
    d.text((X0+(w-(bx[2]-bx[0]))/2-bx[0],1372-bx[1]),t,font=fs,fill=CR);print('text bottom',1372+bx[3]-bx[1])
    l=L.resize((330,int(330*L.size[1]/L.size[0])),Image.LANCZOS);im.paste(l,(X0+(w-330)//2,1590))
    print('logo bottom',1590+l.size[1]);im.save(out)
make(A,0,'out/SONNARA91_You_Filmed_It_Cover_A.png');make(B,668,'out/SONNARA91_You_Filmed_It_Cover_B.png')
P=[Image.open(f'out/SONNARA91_You_Filmed_It_Cover_{c}.png') for c in 'AB']
s=Image.new('RGB',(1640,900),(255,255,255))
for i,p in enumerate(P): s.paste(p.resize((506,900)),(i*520,0));s.paste(p.crop((0,240,1080,1680)).resize((255,340)),(1060+i*275,100))
s.save('covs.png')
