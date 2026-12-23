# wavefront composite: light where the sound is now, then a short afterglow, over the 3D cave
import OpenEXR,numpy as np,cv2
import os
C='/home/claude/work/s36/'
def load(f,cam=''):
    d={}
    for p in OpenEXR.File(f'{C}cave/{cam}f{f:04d}.exr').parts:
        for k,v in p.channels.items():d[k]=v.pixels
    c=next(v for k,v in d.items() if 'Combined' in k)[...,:3].astype(np.float32);p=np.dstack([d['ViewLayer.Position.'+a] for a in 'XYZ']).astype(np.float32);return c,p
M=np.load(C+'mat/nar.npy');cap=cv2.VideoCapture(C+'new2/sounding_narrows_clip_take2.mp4');N=[]
while 1:
    o,x=cap.read()
    if not o:break
    N.append(x)
def her(i):  # her cut-out at clip frame i (float), as RGB + matte
    k=min(int(i),79);u=np.float32(i-k);return (N[k]*(1-u)+N[k+1]*u).astype(np.float32)/255,(M[k]*(1-u)+M[k+1]*u).astype(np.float32)/255
_r=np.random.default_rng(5)
def _tile(n,b):
    o=np.zeros((n,n),np.float32);A=1
    while b<n:
        x=_r.normal(0,1,(b,b)).astype(np.float32);x=np.pad(x,2,mode='wrap');y=cv2.resize(x,None,fx=n/b,fy=n/b,interpolation=cv2.INTER_CUBIC);k=int(2*n/b);o+=A*np.abs(y[k:k+n,k:k+n]);A*=.62;b*=2
    o=(o-o.mean())/o.std();return o
TX=_tile(1024,6)
def tri(p,sc=.17):   # rock grain fixed to the 3D surface (triplanar), so it moves with the cave
    g=lambda a,b:cv2.remap(TX,((a*sc)%1*1023).astype(np.float32),((b*sc)%1*1023).astype(np.float32),1)
    nx=cv2.GaussianBlur(p,(0,0),1.2);dx=cv2.Sobel(nx,5,1,0);dy=cv2.Sobel(nx,5,0,1);n=np.cross(dx,dy);n=np.abs(n)/(np.linalg.norm(n,axis=2,keepdims=True)+1e-9);n=n**3;n/=n.sum(2,keepdims=True)+1e-6
    x,y,z=p[...,0],p[...,1],p[...,2];return n[...,0]*g(y,z)+n[...,1]*g(x,z)+n[...,2]*g(x,y)
def shot(c,p,f,events,clip,W=1080,H=1920,speed=13.,amb=.012,raw=False,at=(1.5,1.15,.85),place=(558,1290,405)):
    q=f/30;src=np.float32([.35,.95*q+7.3,1.75]);D=np.linalg.norm(p-src,axis=2)*(1);bad=np.linalg.norm(p,axis=2)<1e-4;D[bad]=99
    c=np.minimum(c,np.percentile(c,99.7));lum=c.mean(2,keepdims=True);lq=np.log1p(lum[...,0]*(np.clip(D,3,60)/8)[...]**.75).astype(np.float32);lq=cv2.medianBlur(lq,3);lq=cv2.bilateralFilter(lq,5,.18,2);fl=np.clip((.45-p[...,2])/.35,0,1)*np.clip((14-D)/6,0,1);lq=lq*(1-fl)+cv2.GaussianBlur(cv2.medianBlur(lq,5),(0,0),2.4)*fl
    g=np.expm1(lq)[...,None];g=np.clip(g/5.,0,4)**1.12;g=g/(1+g*.55)*1.55;g=g*(1-.45*fl[...,None]);tx=tri(p);far=np.clip(1-D/75,.25,1);g=(g*np.clip(1-.30*tx*far,.25,1.7)[...,None])**1.28;g=cv2.GaussianBlur(g,(0,0),.7)[...,None]            # shaded rock, highlights held
    E=np.zeros(D.shape,np.float32);A=E.copy()
    for t0,gain,sp,h in events:   # h: 0 = from her feet
        s=q-t0
        if s<0:continue
        r=sp*s**.92;w=.35+.05*r;d=D
        b=np.exp(-((d-r)/w)**2);tr=np.exp(-np.clip(r-d,0,None)/(2.2+.28*r))*(d<r);fd=np.exp(-s/3.6)*gain
        E=np.maximum(E,b*fd);A=np.maximum(A,tr*fd)
    L=((1.75*E+.50*A)*(1-.5*fl*np.clip(D-2,0,1)));L=cv2.GaussianBlur(cv2.medianBlur(L.astype(np.float32),5),(0,0),.8)[...,None];gold=np.float32([.22,.62,1.0]);bone=np.float32([.78,.93,1.0]);k=np.clip(E*1.0,0,1)[...,None]
    img=g*L*(gold*(1-.45*k)+bone*.45*k)+g*amb*np.float32(at)
    img=cv2.resize(img,(W,H),interpolation=cv2.INTER_CUBIC);img=np.clip(img,0,None)
    fog=cv2.GaussianBlur(cv2.resize(img,(W//4,H//4)),(0,0),14);img+=.22*cv2.resize(fog,(W,H))
    # her, 6.3 m ahead of the camera
    b,m=her(clip);sc=400/335*1.0;hd=(0.62*480,0)  # px size
    ys,xs=np.where(m>.5);foot=(np.median(xs),np.percentile(ys,99.6));hgt=foot[1]-np.percentile(ys,.3);sc=place[2]/hgt
    T=np.float32([[sc,0,place[0]-foot[0]*sc],[0,sc,place[1]-foot[1]*sc]]);b=cv2.warpAffine(b,T,(W,H),flags=cv2.INTER_AREA);m=cv2.warpAffine(m,T,(W,H),flags=cv2.INTER_LINEAR);m=np.clip((m-.25)/.6,0,1)
    back=cv2.GaussianBlur(cv2.resize(img.max(2),(270,480)),(0,0),16);back=cv2.resize(back,(W,H));inner=cv2.GaussianBlur(m,(0,0),5);rim=np.clip(m*(1-inner)*2.6,0,1)
    lb=b.mean(2,keepdims=True);b=lb*.68+b*.32;b=b*(np.float32(at)/np.mean(at)*.45+.55)*.9   # her clothes take the cave's colour
    fig=b*np.float32([.8,.95,1.0])*(.13+.42*back[...,None])+rim[...,None]*back[...,None]*np.float32([.42,.78,1.0])*1.3
    Y,X=np.ogrid[0:H,0:W];img*=(1-.72*np.exp(-((X-place[0])/(95.*place[2]/405))**2-((Y-place[1]-2)/(20.*place[2]/405))**2))[...,None].astype(np.float32)
    m=m[...,None];img=img*(1-m)+fig*m
    if raw:return np.clip(img*1.05,0,None)**(1/1.42)
    x=np.clip(img,0,None);x=x/(1+x*.35);x=np.clip(x,0,1)**(1/2.0);return np.clip(x*255,0,255).astype(np.uint8)
if __name__=='__main__':
    c,p=load(60);print(p[640,360],p[1000,360],np.percentile(c,[50,90,99]))
    o=[shot(c,p,60,[(2-a,1,13.,1)],30) for a in (.35,.9,1.8,3.0)];cv2.imwrite('/tmp/cc.jpg',cv2.resize(np.hstack(o),None,fx=.42,fy=.42,interpolation=3))
