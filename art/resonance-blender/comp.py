"""Finishing: sand, fog, light shaft, glow, shock lens, grade and captions over the Blender EXRs.

  python3 comp.py still "[0,320,760]"      # st_<frame>.jpg stills
  python3 comp.py range 450 900 part.mp4   # silent part; the range that ends at 900 holds the loop blend
"""
import numpy as np,cv2,ctypes as ct,sys,os,subprocess,time
from math import *
from scipy.special import jn
from timeline import *
from prev import load
cv2.setNumThreads(1)
L=ct.CDLL('./fx.so'); fp=ct.POINTER(ct.c_float)
W,H=1080,1920
def P(a): return a.ctypes.data_as(fp)
F=ct.c_float; I=ct.c_int
class Cam(ct.Structure): _fields_=[('p',F*3),('R',F*9),('f',F)]
def cam(f):
    p,tg,lens,roll,foc=camera(f); p=np.array(p,float); d=np.array(tg,float)-p; d/=np.linalg.norm(d)
    r=np.cross(d,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,d); c,s=cos(roll),sin(roll)
    M=np.stack([r*c+u*s,-r*s+u*c,-d],1)
    k=Cam(); k.p[:]=p.tolist(); k.R[:]=M.ravel().tolist(); k.f=lens/36*H; return k
def projp(k,q):
    M=np.array(k.R[:]).reshape(3,3); a=M.T@(np.array(q,float)-np.array(k.p[:])); return W/2+k.f*a[0]/-a[2],H/2-k.f*a[1]/-a[2]
# ---- cymatic maps
MM=900; LL=5.1
g=np.linspace(-LL,LL,MM); X,Y=np.meshgrid(g,g); Rr=np.hypot(X,Y); Th=np.arctan2(Y,X)
def mode(s):
    s=s/s.std(); gy,gx=np.gradient(cv2.GaussianBlur(np.abs(s)/(np.abs(s)+.35),(0,0),1.4),g,g); return [m.astype('f4').copy() for m in (s,gx,gy)]
q=np.clip(Rr/1.6,0,1)
MODES={285:mode(np.sin(3.3*Rr*(1+.13*np.cos(6*Th)))),
       355:mode(np.sin(2.35*Rr+1.0*q*np.cos(8*Th))*np.sin(2.35*Rr-1.0*q*np.cos(8*Th))),
       425:mode(np.sin(3.1*Rr+1.35*q*np.cos(12*Th))*np.sin(3.1*Rr-1.35*q*np.cos(12*Th)))}
FLAT=[np.full((MM,MM),.15,'f4'),np.zeros((MM,MM),'f4'),np.zeros((MM,MM),'f4')]
N=300000
class Sand:
    def __init__(s):
        r=np.random.default_rng(3); R=np.sqrt(r.uniform(.55**2,4.95**2,N)); T=r.uniform(0,2*pi,N)
        s.p=np.stack([R*np.cos(T),R*np.sin(T),np.full(N,.01)],1).astype('f4').copy(); s.v=np.zeros((N,3),'f4'); s.en=np.full(N,.05,'f4'); s.pp=s.p.copy(); s.f=-35
    def step(s):
        s.f+=1; f=s.f; s.pp[:]=s.p; kick=sum(a for k,a in STR if k==f)
        m=FLAT
        for k in MODES:
            if f>=k: m=MODES[k]
        last=[k for k,a in STR if k<=f]; d=f-last[-1] if last else 999
        if f<510: env=(1. if f>=285 else .35)*min(1,exp(-(d-22)/16.)); ph=0; kk=kick*(2.3 if f>=285 else 3.0 if f==36 else 1.6)
        else: env=0; ph=1 if f<702 else 2; kk=kick
        L.sim(I(N),P(s.p),P(s.v),P(s.en),I(f),P(m[0]),P(m[1]),P(m[2]),I(MM),F(LL),F(env if d<900 else 0),F(kk),F(archgrow(f)),I(ph))
rng=np.random.default_rng(9); NM=3200
mb=rng.uniform(0,1,(NM,3)); mv=rng.normal(0,.35,(NM,3))+[.25,.1,.22]; mp=rng.uniform(0,6.28,(NM,3)); msz=(rng.uniform(.5,1,NM)**2*2.2).astype('f4'); men=rng.uniform(.0,.55,NM).astype('f4')
def motes(f):
    t=f/30; box=np.array([44,44,17.]); q=mb*box+mv*t+.5*np.sin(mp+t*.7)
    q=np.mod(q,box)-[22,24,-.6]; return q.astype('f4').copy(order='C')
tx=cv2.imread('tex.png'); 
def smoke():
    r=np.random.default_rng(1); n=512; Fq=np.fft.fftfreq(n)*n; k=np.hypot(*np.meshgrid(Fq,Fq)); k[0,0]=1; a=k**-1.75*(k>=2)
    x=np.fft.ifft2(np.fft.fft2(r.normal(size=(n,n)))*a).real; x/=x.std(); return np.clip(.5+.26*x,0,1).astype('f4').copy()
NZ=smoke()
# ---- captions
import cairocffi as cairo
from fontTools.ttLib import TTFont
if not os.path.exists('/root/.fonts/CG7.ttf'):
    os.makedirs('/root/.fonts',exist_ok=True); t=TTFont('package/files/cormorant-garamond-latin-700-normal.woff2'); t.flavor=None; t.save('/root/.fonts/CG7.ttf'); subprocess.run(['fc-cache','-f'])
CREAM=(.961,.949,.921); GOLD=(.914,.769,.416)
def capimg(lines,size,bottom,scrim=0):
    """lines: list of [(word,gold?)...]; bottom = px from top of the lowest baseline"""
    def layer(col,out=0):
        s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s); c.select_font_face('NDCHCG',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
        for i,l in enumerate(lines):
            tot=c.text_extents(' '.join(w for w,_ in l))[4]; x=(W-tot)/2; y=bottom-(len(lines)-1-i)*size*1.02
            for w,gd in l:
                c.move_to(x,y); c.text_path(w); c.set_source_rgb(*((0,0,0) if out else (GOLD if gd else CREAM)))
                if out: c.set_line_width(out*2); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
                else: c.fill()
                x+=c.text_extents(w+' ')[4]
        a=np.frombuffer(bytes(s.get_data()),'u1').reshape(H,W,4).astype('f4'); return a[...,[2,1,0,3]]
    sh=layer(0,6); sh=cv2.GaussianBlur(sh,(0,0),3.2)*1.1+cv2.GaussianBlur(sh,(0,0),26)*.9; al=np.clip(sh[...,3:],0,225)
    if scrim:   # soft dark pool behind the words, for shots with bright gold under them
        yy,xx=np.mgrid[0:H,0:W].astype('f4'); cy=bottom-(len(lines)-1)*size*.51-size*.25; hh=size*(1.05+.62*(len(lines)-1))
        al=np.maximum(al,255*scrim*np.exp(-(((yy-cy)/hh)**2*1.1+((xx-W/2)/430)**4))[...,None])
    tx=layer(1); a=tx[...,3:]/255
    o=np.dstack([tx[...,:3],tx[...,3:]+al*(1-a)]); return np.clip(o,0,255).astype('u1').copy()
CB=H-537-22
CAPS=[(capimg([[('You',0),('were',0),('never',0)],[('silent.',1)]],108,CB,.38),-2,78),
      (capimg([[('You',0),('were',0),('waiting',0)],[('to',0),('be',0),('struck.',1)]],108,CB+110,.22),120,263),
      (capimg([[('Every',0),('strike',0)],[('left',0),('a',0),('pattern.',1)]],108,CB+190,.55),306,476),
      (capimg([[('Hold',0),('your',0),('note.',1)]],116,1570),738,872)]
def caption(f):
    for im,a,b in CAPS:
        if a<=f<b: return im,min(1,(f-a+1)/(3 if a<0 else 9))*min(1,(b-f)/(9 if b==872 else 4))   # lines land on the loop point and clear fast before a cut
    return None,0
# ---- frames
def path(f): return f'ren/{f+100:04d}.exr'
def get(f):
    a,z=load(path(f)); return np.ascontiguousarray(a),np.ascontiguousarray(z)
_c={}
def cget(f):
    if f not in _c:
        while len(_c)>2: _c.pop(next(iter(_c)))
        _c[f]=get(f)
    return _c[f]
def base(f,k):
    if os.path.exists(path(f)): a,z=cget(f); return a.copy(),z,0.
    a,za=cget(f-1); b,zb=cget(f+1); ca,cb=cam(f-1),cam(f+1); o=np.empty((H,W,3),'f4'); zo=np.empty((H,W),'f4'); t=np.empty((H,W),'f4')
    L.interp(P(a),P(za),ct.byref(ca),P(b),P(zb),ct.byref(cb),ct.byref(k),I(W),I(H),P(o),P(zo),P(t)); return o,zo,.22
def render(f,S):
    k=cam(f); s,a,_=shot(f); k0=cam(f-1) if f-1>=a else k
    img,Z,sharp=base(f,k)
    img=np.minimum(img,14.)
    if s=='G': img=img*.52/(1+.16*img.max(2,keepdims=True)); img=np.ascontiguousarray(img.astype('f4'))   # keep the gold from glaring this close
    fl=sum(A*exp(-(f-q)/8.) for q,A in STR if f>=q); gl=sum(A*exp(-(f-q)/26.) for q,A in STR if f>=q)
    if s in 'FG': gl+=.15
    L.atmos(P(img),P(Z),ct.byref(k),I(W),I(H),P(NZ),I(512),F(f/30),F(gl*.8),F(((.05 if s=='A' else .09)+.09*min(gl,1.4)+(.05 if s in 'EF' else 0))*(0. if s=='B' else .55 if s=='D' else 1.)),F({'B':.5,'K':.8,'D':.8,'F':1.0,'G':.45}.get(s,1.45)))
    sp=np.zeros((H,W,3),'f4')
    foc=float(np.linalg.norm(np.array(k.p[:])-[0,0,3.])); 
    if s=='B': foc=3.4
    dg={'K':.55,'A':.5,'B':.6,'C':.55,'D':.34,'E':.30-.10*sm(560,640,f),'F':.42,'G':.30}[s]*(1. if f>=285 else .32)
    L.splat(I(N),P(S.p),P(S.pp),P(S.en),None,ct.byref(k),ct.byref(k0),P(Z),I(W),I(H),F(dg),F(.0085),F(foc),F(.05 if s!='B' else .08),I(1),I(f),P(sp))
    m,m0=motes(f),motes(f-1)
    L.splat(I(NM),P(m),P(m0),P(men),P(msz),ct.byref(k),ct.byref(k0),P(Z),I(W),I(H),F(1.5),F(.013),F(foc),F(.16),I(0),I(f),P(sp))
    img+=sp*1.1/(1+.30*sp.max(2,keepdims=True))
    q=cv2.resize(img,(W//4,H//4),interpolation=cv2.INTER_AREA); hi=np.maximum(q-.75,0)/(1+.12*q)
    bl=.55*cv2.GaussianBlur(hi,(0,0),3)+.55*cv2.GaussianBlur(hi,(0,0),11)+.5*cv2.GaussianBlur(hi,(0,0),34)+.05*cv2.GaussianBlur(q,(0,0),20)
    st=cv2.GaussianBlur(np.maximum(q-3.0,0),(0,0),sigmaX=42,sigmaY=1.1)*np.array([.9,.5,.3],'f4')*.30   # anamorphic streak
    bl=np.ascontiguousarray(((bl+st)*[1.,.78,.60]).astype('f4'))
    ex=1.12*(1+.30*fl*(f-max([q for q,_ in STR if q<=f],default=f)<14))
    d=f-702
    if d>=0: ex*=1+.8*exp(-d/2.4)
    ex*=1-.55*sm(684,700,f)*(f<702)
    if f>=846: ex*=1-.72*sm(850,884,f)
    sr=[];sa=[]
    for q_,A in STR:
        dd=(f-q_)/30.
        if 0<=dd<.8: sr.append(.05+1.55*dd); sa.append(.019*A*exp(-dd*3.2))
    cx,cy=projp(k,(0,0,4.6 if f<702 else 4.0)); sr=np.array(sr+[0],'f4'); sa_=np.array(sa+[0],'f4')
    cap,ca_=caption(f); o=np.empty((H,W,3),'u1')
    L.finish(P(img),P(bl),I(W//4),I(H//4),I(W),I(H),F(ex),F(cx),F(cy),I(len(sa)),P(sr),P(sa_),F(.0011+.0035*min(fl,1.2)),F(.62),F(sharp),ct.c_uint32(f+5000),cap.ctypes.data_as(ct.c_void_p) if cap is not None else None,F(ca_),o.ctypes.data_as(ct.c_void_p))
    return o
if __name__=='__main__':
    mode_=sys.argv[1]
    if mode_=='still':
        want=sorted(eval(sys.argv[2])); S=Sand(); ims=[]
        for f in range(-34,want[-1]+1):
            S.step()
            if f in want: t=time.time(); o=render(f,S); print(f,round(time.time()-t,2),flush=True); cv2.imwrite(f'st_{f:04d}.jpg',o[...,::-1],[1,95])
    else:
        a,b,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; S=Sand()
        pre={}
        if b>=900:
            while S.f<-1:
                S.step(); pre[S.f]=render(S.f,S)
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','15','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','2',out+'.tmp.mp4'],stdin=subprocess.PIPE)
        for f in range(S.f+1,b):
            S.step()
            if f<a: continue
            o=render(f,S)
            if f>=866:   # the mark goes dark, then dissolves into the lead-in of the opening dive
                w=sm(866,896,f); o=cv2.addWeighted(o,1-w,pre[f-900],w,0)
            ff.stdin.write(o.tobytes())
            if f%25==0: print(f,flush=True)
        ff.stdin.close(); assert ff.wait()==0; os.replace(out+'.tmp.mp4',out)
