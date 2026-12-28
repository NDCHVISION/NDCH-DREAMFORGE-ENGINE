"""Finishing: air, particles, glow, grade, captions.
  python3 comp.py <film> still ren "[0,320]" [height]     python3 comp.py <film> range ren A B out.mp4"""
import numpy as np,cv2,ctypes as ct,sys,os,subprocess,importlib,time
from math import *
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,HERE+'/films',HERE+'/../resonance-blender']
from clock import *
from prev import load
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1); L=ct.CDLL('./fx2.so'); FP=ct.POINTER(ct.c_float); Fl=ct.c_float; I=ct.c_int
def P(a): return a.ctypes.data_as(FP)
def fa(x): return np.ascontiguousarray(np.array(x,'f4'))
class Cam(ct.Structure): _fields_=[('p',Fl*3),('R',Fl*9),('f',Fl)]
def smoke():
    r=np.random.default_rng(1); n=512; q=np.fft.fftfreq(n)*n; k=np.hypot(*np.meshgrid(q,q)); k[0,0]=1; x=np.fft.ifft2(np.fft.fft2(r.normal(size=(n,n)))*k**-1.75*(k>=2)).real; return fa(np.clip(.5+.26*x/x.std(),0,1))
NZ=smoke(); W,H=1080,1920
def cam(F,f):
    c=F.camera(f); p=c['p']; d=c['t']-p; d/=np.linalg.norm(d); r=np.cross(d,[0,0,1.]); r/=np.linalg.norm(r)+1e-9; u=np.cross(r,d); a,b=cos(c['roll']),sin(c['roll'])
    M=np.stack([r*a+u*b,-r*b+u*a,-d],1); k=Cam(); k.p[:]=p.tolist(); k.R[:]=M.ravel().tolist(); k.f=c['lens']/36*H; return k
def projp(k,q):
    M=np.array(k.R[:]).reshape(3,3); a=M.T@(np.array(q,float)-np.array(k.p[:])); return W/2+k.f*a[0]/-a[2],H/2-k.f*a[1]/-a[2],-a[2]
CREAM=(245,242,235); GOLD=(233,196,106); FT='CG7.ttf'
def capimg(lines,size,base,track=0.):
    """'plain *gold* plain' lines; base = y of the last baseline at 1080x1920"""
    s=H/1920; fnt=ImageFont.truetype(FT,round(size*s)); a=Image.new('L',(W,H)); g=Image.new('RGB',(W,H),CREAM); da,dg=ImageDraw.Draw(a),ImageDraw.Draw(g); bl=Image.new('L',(W,H)); db=ImageDraw.Draw(bl)
    for i,l in enumerate(lines):
        y=(base-(len(lines)-1-i)*size*1.02)*s; toks=[]; on=False
        for part in l.split('*'):
            if part: toks.append((part,on))
            on=not on
        wd=lambda t:sum(fnt.getlength(ch)+track*size*s for ch in t) if track else fnt.getlength(t)
        x=(W-sum(wd(t) for t,_ in toks)+(track*size*s if track else 0))/2
        for t,o in toks:
            for ch in (t if track else [t]):
                da.text((x,y),ch,255,fnt,anchor='ls'); db.text((x,y),ch,255,fnt,anchor='ls',stroke_width=round(5*s)); 
                if o: dg.text((x,y),ch,GOLD,fnt,anchor='ls',stroke_width=2)
                x+=wd(ch)
    b=np.asarray(bl,'f4'); sh=np.clip(cv2.GaussianBlur(b,(0,0),3.2*s)*1.05+cv2.GaussianBlur(b,(0,0),26*s)*.95,0,222)/255; al=np.asarray(a,'f4')/255; rgb=np.asarray(g,'f4')*al[...,None]
    return np.ascontiguousarray(np.clip(np.dstack([rgb,(al+sh*(1-al))*255]),0,255).astype('u1'))
_cap={}
def caption(F,f):
    if os.environ.get('NOCAP'): return None,0.   # clean master
    for i,c in enumerate(F.CAPS):
        ln,a,b=c[:3]; o=c[3] if len(c)>3 else {}
        if a<=f<b:
            if i not in _cap: _cap[i]=capimg(ln,o.get('size',108),o.get('y',1385),o.get('track',0.))
            return _cap[i],(1 if a<=0 else cl((f-a+1)/7))*cl((b-f)/7)
    return None,0.
class Ctx: pass
def frame(F,f,ren,st):
    if hasattr(F,'engrave'): return F.engrave(f,f'{ren}/{f+100:04d}.exr',W,H,*caption(F,f))   # drawn, not graded: see ll.py
    x=Ctx(); x.f=f; x.k=cam(F,f); s,a,b=shot(F.SHOTS,f); x.s=s; x.a=a; x.b=b; x.k0=cam(F,f-1) if f-1>=a else x.k; x.c=F.camera(f)
    img,Z=load(f'{ren}/{f+100:04d}.exr'); img=np.nan_to_num(img,posinf=20,neginf=0)
    if img.shape[0]!=H: img=cv2.resize(img,(W,H),interpolation=cv2.INTER_LINEAR); Z=cv2.resize(Z,(W,H),interpolation=cv2.INTER_NEAREST)
    x.img=img=fa(np.clip(img,0,20)); x.Z=Z=fa(np.nan_to_num(Z,posinf=1e9)); x.sp=np.zeros((H,W,3),'f4'); t=f/30
    x.st=st; x.proj=lambda q:projp(x.k,q)
    lk=dict(ex=1.1,bloom=.6,thr=.8,tint=(1.,.80,.62),ca=.0011,streak=.25,lens=None,sharp=.12); lk.update(F.look(f,x))
    # soft or motion-blurred edges carry a mix of depths, so the air is laid over a softened depth
    def soften(far):
        """clipped at the fog's own reach first: past it every depth looks the same, and a kink there draws a second outline round things"""
        z=np.clip(Z,1e-3,far).astype('f4')
        if s in getattr(F,'ZSHARP',''): k_=np.ones((max(3,round(13*H/1920)),)*2,'u1'); x.Zf=fa(1/cv2.GaussianBlur(1/cv2.erode(cv2.dilate(z,k_),k_),(0,0),1.6*H/1920+.3)); return   # thin threads: no soft depth, or they wear dark halos
        sg=getattr(F,'ZSOFT',{}).get(s,7 if x.c['foc'] else 1.2)
        if sg<2: x.Zf=fa(1/np.maximum(cv2.GaussianBlur(1/cv2.medianBlur(z,5),(0,0),max(1.6*sg*H/1920,.4)),1e-6)); return
        q=cv2.resize(1/cv2.medianBlur(z,5),(W//4,H//4),interpolation=cv2.INTER_AREA); x.Zf=fa(1/np.maximum(cv2.resize(cv2.GaussianBlur(q,(0,0),sg*H/1920),(W,H),interpolation=cv2.INTER_CUBIC),1e-6))   # cubic overshoot at the sky line can dip below zero: that is a depth of minus a lot, and the fog explodes
    soften(1e4)
    def fog(dens,hfall=.05,h0=0,far=300,noise=.6,ns=1.,wind=(.9,-.3),base=(.02,.02,.025),glow=(0,0,0),dir=(0,1,0),pw=6): soften(far); L.fog(P(img),P(x.Zf),ct.byref(x.k),I(W),I(H),P(NZ),I(512),Fl(t),P(fa([dens,hfall,h0,far,noise,ns,*wind,*base,*glow,*dir,pw])))
    def glow(p,r,col,cut=14): L.glow(P(img),P(x.Zf),ct.byref(x.k),I(W),I(H),P(fa(p)),Fl(r),P(fa(col)),Fl(cut))
    def shaft(p,d,ln,r0,r1,col,stripe=.3): d=np.array(d,float); L.shaft(P(img),P(x.Zf),ct.byref(x.k),I(W),I(H),P(fa(p)),P(fa(d/np.linalg.norm(d))),Fl(ln),Fl(r0),Fl(r1),P(fa(col)),P(NZ),I(512),Fl(t),Fl(stripe))
    def dust(p,pp,col,rad,foc=None,ap=.0,bias=.02,mind=.05): L.dust(I(len(p)),P(fa(p)),P(fa(pp)),P(fa(col)),P(fa(rad)),ct.byref(x.k),ct.byref(x.k0),P(Z),I(W),I(H),Fl(foc or 10),Fl(ap),Fl(bias),Fl(mind),P(x.sp))
    x.fog,x.glow,x.shaft,x.dust,x.st,x.proj=fog,glow,shaft,dust,st,lambda q:projp(x.k,q)
    F.air(f,x); img+=x.sp/(1+.18*x.sp.max(2,keepdims=True))
    bad=~np.isfinite(img).all(2)   # one bad pixel here becomes a white block in the glow: heal it from its neighbours
    if bad.any(): img[bad]=0; g=(~bad).astype('f4'); img[bad]=(cv2.blur(img,(5,5))/np.maximum(cv2.blur(g,(5,5)),.04)[...,None])[bad]
    q=cv2.resize(img,(W//4,H//4),interpolation=cv2.INTER_AREA); hi=np.maximum(q-lk['thr'],0)/(1+.12*q); u=H/1920
    bl=.55*cv2.GaussianBlur(hi,(0,0),3*u)+.55*cv2.GaussianBlur(hi,(0,0),11*u)+.5*cv2.GaussianBlur(hi,(0,0),34*u)+.05*cv2.GaussianBlur(q,(0,0),20*u)
    sk=cv2.GaussianBlur(np.maximum(q-3.,0),(0,0),sigmaX=42*u,sigmaY=1.1)*np.array([.9,.6,.4],'f4')*lk['streak']; bl=fa((bl+sk)*np.array(lk['tint'],'f4'))
    if 'grade' in lk: img=fa(img*np.array(lk['grade'],'f4')); 
    cx,cy,sr,sa=W/2,H/2,[],[]
    if lk['lens']: cx,cy,sr,sa=lk['lens']
    cap,ca=caption(F,f); o=np.empty((H,W,3),'u1')
    flip=x.s in getattr(F,'FLIP','') and (cap,ca)
    if flip: cap,ca=None,0.   # a mirrored shot gets its caption after the mirror
    L.finish(P(img),P(bl),I(W//4),I(H//4),I(W),I(H),Fl(lk['ex']),Fl(cx),Fl(cy),I(len(sr)),P(fa(list(sr)+[0])),P(fa(list(sa)+[0])),Fl(lk['ca']),Fl(lk['bloom']),Fl(lk['sharp']),ct.c_uint32(f+5000),cap.ctypes.data_as(ct.c_void_p) if cap is not None else None,Fl(ca),o.ctypes.data_as(ct.c_void_p))
    if hasattr(F,'over'): o=F.over(f,o,x)
    if flip:
        o=np.ascontiguousarray(o[:,::-1])
        if flip[0] is not None and flip[1]>0: k=flip[1]; al=(flip[0][...,3:].astype('f4')/255)*k; o=np.clip(o*(1-al)+flip[0][...,:3].astype('f4')*k+.5,0,255).astype('u1')
    return o
STP=1
def enc(out): return subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(30//STP),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','13','-g','30','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE)
if __name__=='__main__':
    F=importlib.import_module(sys.argv[1]); mode=sys.argv[2]; ren=sys.argv[3]
    if mode=='still':
        if len(sys.argv)>5: H=int(sys.argv[5]); W=H*9//16
        want=sorted(eval(sys.argv[4])); st=F.start() if hasattr(F,'start') else None; g=-30; sheet=[]
        for f in want:
            while st and g<f: g+=1; F.step(st,g)
            o=frame(F,f,ren,st); cv2.imwrite(f'st_{sys.argv[1]}_{f:04d}.jpg',o[...,::-1],[1,95]); sheet.append(o)
        n=int(os.environ.get('COLS',6)); sheet+= [sheet[0]*0]*(-len(sheet)%n); cv2.imwrite(f'sheet_{sys.argv[1]}.jpg',np.vstack([np.hstack(sheet[i:i+n]) for i in range(0,len(sheet),n)])[...,::-1],[1,90])
    else:
        a,b,out=int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
        if len(sys.argv)>7: H=int(sys.argv[7]); W=H*9//16
        stp=int(sys.argv[8]) if len(sys.argv)>8 else 1; STP=stp; nb0=getattr(F,'BLEND',0)
        st=F.start() if hasattr(F,'start') else None; g=-30; ff=enc(out+'.t.mp4'); nb=nb0 if stp==1 else 0
        # the last BLEND frames dissolve into frames -BLEND..-1, which lead into frame 0; with LOOPCUT they are a straight cut (where the end is another shot, a dissolve reads as a ghost)
        pre={}
        if b==N and nb:
            for f in range(-nb,0):
                while st and g<f: g+=1; F.step(st,g)
                pre[f]=frame(F,f,ren,st)
        for f in range(a,b,stp):
            while st and g<f: g+=1; F.step(st,g)
            cut=getattr(F,'LOOPCUT',0) and pre and f>=N-nb; o=pre[f-N] if cut else frame(F,f,ren,st)
            if f>=N-nb and nb and not cut: w=sm(N-nb-1,N,f); o=cv2.addWeighted(o,1-w,pre[f-N],w,0)
            ff.stdin.write(o.tobytes())
        ff.stdin.close(); assert ff.wait()==0; os.replace(out+'.t.mp4',out)
