"""Grade the render and set it in the locked Dreamforge plaque. python3 comp.py art.png out.png"""
import sys,cv2,numpy as np,cairocffi as cairo
from pathlib import Path
HUB=Path.cwd(); src=cv2.imread(str(HUB/'assets/covers/034_ANECHOIC_vertical.png'))
P=src[307:1613,165:915].astype('f4')/255
AX0,AX1,AY0,AY1=11,739,52,1066+0
# measured art window: under the header rules, above the title rules
AY1=1137
a=cv2.imread(sys.argv[1]).astype('f4')/255
w,h=AX1-AX0,AY1-AY0; k=max(w/a.shape[1],h/a.shape[0]); a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC)
x=(a.shape[1]-w)//2; y=(a.shape[0]-h)//2; a=np.clip(a[y:y+h,x:x+w],0,1)
a=np.clip((a-.035)/.93,0,1)**1.20*1.12                                   # deeper blacks, light held
g=a@np.float32([.114,.587,.299]); g=g[...,None]
a=g+(a-g)*np.float32([1.32,1.12,1.18])
gl=cv2.GaussianBlur(np.clip(a-.55,0,1),(0,0),16)*np.float32([.25,.55,.85]); a=1-(1-np.clip(a,0,1))*(1-gl*.55)
yy,xx=np.mgrid[0:h,0:w].astype('f4'); d=np.hypot((xx-w/2)/(w*.70),(yy-h*.46)/(h*.66)); a*=(1-.62*np.clip(d-.45,0,1)**1.3)[...,None]
out=P.copy(); base=P[AY0:AY1,AX0:AX1]
# keep the gold frame lines and corner ornaments, drop the old artwork
gold=np.clip(((base[...,2]-base[...,0])-.10)/.16,0,1)*np.clip((base[...,2]-.22)/.2,0,1)
z=np.zeros((h,w),'f4'); z[:70,:60]=z[:70,-60:]=1; z[-46:,:60]=z[-46:,-60:]=1; z[:,:7]=z[:,-7:]=1; z[-6:]=1
m=(gold*z)[...,None]; out[AY0:AY1,AX0:AX1]=a*(1-m)+base*m
# title band: clear the old lettering, keep its frame
T0=1160
out[T0:1282,62:688]=np.float32([.012,.010,.010])
s=cairo.ImageSurface(cairo.FORMAT_ARGB32,750*4,1306*4); c=cairo.Context(s); c.scale(4,4)
c.select_font_face('Cormorant Garamond',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD)
def text(t,size,gap,yb):
    c.set_font_size(size); W_=[c.text_extents(q)[4] for q in t]; x=375-(sum(W_)+gap*(len(t)-1))/2
    for q,v in zip(t,W_): c.move_to(x,yb); c.text_path(q); x+=v+gap
    c.set_source_rgb(1,1,1); c.fill()
def num(t,size,gap,yb):
    # lining figures, so 0, 2 and 3 stand the same height
    from fontTools.ttLib import TTFont; from fontTools.pens.recordingPen import DecomposingRecordingPen
    f=TTFont(str(HUB/'assets/fonts/CormorantGaramond-Bold.ttf')); gs=f.getGlyphSet(); k=size/f['head'].unitsPerEm*1.0; names=[LF[q] for q in t]
    W_=[gs[n].width*k for n in names]; x=375-(sum(W_)+gap*(len(t)-1))/2
    for n,v in zip(names,W_):
        p=DecomposingRecordingPen(gs); gs[n].draw(p); cur=None
        T=lambda q:(x+q[0]*k,yb-q[1]*k)
        for op,ar in p.value:
            if op=='moveTo': c.move_to(*T(ar[0])); cur=ar[0]
            elif op=='lineTo': c.line_to(*T(ar[0])); cur=ar[0]
            elif op=='curveTo': c.curve_to(*T(ar[0]),*T(ar[1]),*T(ar[2])); cur=ar[2]
            elif op=='qCurveTo':
                pts=list(ar)
                for i in range(len(pts)-1):
                    q=pts[i]; e=pts[i+1] if i==len(pts)-2 else ((pts[i][0]+pts[i+1][0])/2,(pts[i][1]+pts[i+1][1])/2)
                    c1=(cur[0]+2/3*(q[0]-cur[0]),cur[1]+2/3*(q[1]-cur[1])); c2=(e[0]+2/3*(q[0]-e[0]),e[1]+2/3*(q[1]-e[1])); c.curve_to(*T(c1),*T(c2),*T(e)); cur=e
            elif op=='closePath': c.close_path()
        x+=v+gap
    c.set_source_rgb(1,1,1); c.fill()
LF={'0':'zero.lf','2':'two.lf','3':'three.lf'}
text('AXIOM',92,36,1224); num('023',34,10,1272)
for q in ((203,1259.3),(440,1259.3)): c.rectangle(q[0],q[1],107,2); c.fill()
al=np.frombuffer(bytes(s.get_data()),'u1').reshape(1306*4,3000,4)[...,3].astype('f4')/255
# bevelled metal from the letter shapes
dist=cv2.distanceTransform((al>.5).astype('u1'),cv2.DIST_L2,5); hgt=cv2.GaussianBlur(np.minimum(dist,9),(0,0),1.6)
gx=cv2.Sobel(hgt,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(hgt,cv2.CV_32F,0,1,ksize=3)/8
nz=1/np.sqrt(1+gx*gx+gy*gy); li=np.clip((-(-gx)*-.45+(-gy)*-.75)*nz+nz*.55,0,1.4)
t=np.clip((np.mgrid[0:1306*4,0:1][0]/4-1160)/68,0,1); lit=np.clip(.36+.70*li-.10*t,0,1.15)[...,None]
col=np.where(lit<.6,np.float32([.05,.22,.42])+(np.float32([.22,.60,.86])-np.float32([.05,.22,.42]))*lit/.6,np.float32([.22,.60,.86])+(np.float32([.62,.88,1])-np.float32([.22,.60,.86]))*np.clip((lit-.6)/.45,0,1))
al1=cv2.resize(al,(750,1306),interpolation=cv2.INTER_AREA)[...,None]; pm=cv2.resize(col*al[...,None],(750,1306),interpolation=cv2.INTER_AREA)
out=out*(1-al1)+pm
plate=cv2.imread(str(HUB/'assets/covers/034_ANECHOIC_vertical.png')); plate[307:1613,165:915]=np.clip(out*255+.5,0,255).astype('u1')
cv2.imwrite(sys.argv[2],plate)
