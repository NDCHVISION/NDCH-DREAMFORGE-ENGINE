"""cut.py NAME FORMAT [--clean] : edit list -> graded, titled picture. Graded poses are cached in g/<dir>/"""
import cv2,numpy as np,sys,subprocess,os,json
from PIL import ImageDraw
import comp as C
from film_times import L,VO,TX
S={'main':'out/f','a1':'ren1','a2':'ren2','sip':'ren3'}
T1=[('main',77,128),('sip',0,14),('main',129,269)]
E=dict(full=([('main',0,128)]+T1[1:],VO),alt1=([('a1',0,32)]+T1,dict(x1=1.05)),alt2=([('a2',0,43)]+T1,dict(x2=1.05)),six=([('main',0,43),('main',232,259)],dict(a1=1.05,a2=2.75)))
TXT=dict(TX,x1="You\u2019re early. Good.",x2="Alarms are for people\nwho need one.")
def plan(name):
    """poses in order, lines moved with their pictures, captions that never outlive their shot"""
    segs,v0=E[name]; vo={}; out=[]; n=0; caps=[]
    for d,a,b in segs:
        own=v0 if (d!='main' or name in('full','six')) else VO
        for k,s in own.items():
            if (d=='main' or k[0]=='x') and d!='sip' and a/12<=s<(b+1)/12: vo[k]=s-a/12+n/12
        out+=[(d,p,p/12) for p in range(a,b+1)]; n+=b-a+1
    cuts=sorted({i/12 for i in range(1,n) if out[i][0]!=out[i-1][0] or out[i][1]!=out[i-1][1]+1 or (out[i][0]=='main' and out[i][1] in(77,104,129,180,203))}|{n/12}); ks=sorted(vo,key=vo.get)
    for i,k in enumerate(ks): s=vo[k]; e=min(s+L[k]['dur']+(.35 if k!='b4' else -.02),min(c for c in cuts if c>s+.1),vo[ks[i+1]] if i+1<len(ks) else 99); caps.append((s,e,TXT[k]))
    return out,vo,caps
VP=json.load(open('vap.json'))
def vapour(im,p):
    """breath and can hiss: soft particles redrawn every pose"""
    if str(p) not in VP: return im
    nose=p<90; t=p/12-(5.60 if nose else 8.84)
    if t<=0: return im
    D=np.zeros((480,270),np.float32); yy,xx=np.mgrid[0:480,0:270].astype(np.float32)
    for q,(x,y) in enumerate(VP[str(p)]):
        r=np.random.default_rng(40+q); s=-1 if q==0 else 1
        for _ in range(70 if nose else 60):
            b=r.uniform(0,.20 if nose else .13); a=t-b; life=r.uniform(.40,.72) if nose else r.uniform(.45,1.0); sp=r.uniform(.45,1.1); an=r.normal(0,.20); 
            if a<=0 or a>life: continue
            g=1-np.exp(-a*6); u=a/life
            if nose: dx,dy=s*(150*sp*g*np.cos(an)),200*sp*g*(1+an)-90*a*a*3
            else: dx,dy=(26+150*a)*an*2.2+40*a,-250*sp*g-60*a
            rad=(9+95*a)/4*r.uniform(.8,1.3); j=np.random.default_rng(p*131+_).normal(0,1.2,2)
            D+=np.exp(-(((xx-(x+dx)/4-j[0])**2+(yy-(y+dy)/4-j[1])**2)/(2*rad*rad)))*(1-u)**1.3*min(1,a/.05)*(.20 if nose else .13)*min(1,14/rad)
    n=np.random.default_rng(p).standard_normal((48,27)).astype(np.float32); n=cv2.resize(cv2.GaussianBlur(n,(0,0),.8),(270,480),interpolation=cv2.INTER_CUBIC); A=1-np.exp(-D*np.clip(1+.9*n,.15,2.4)); A=cv2.resize(cv2.GaussianBlur(A,(0,0),.8),(1080,1920),interpolation=cv2.INTER_CUBIC)[...,None]*(.72 if nose else .62)
    A=np.clip(A,0,1); return im*(1-A)+np.array([196,208,222],np.float32)*A
def graded(d,p):
    f=f'g3/{d}/{p:04d}.png'
    if not os.path.exists(f):
        os.makedirs(f'g3/{d}',exist_ok=True); im=cv2.imread(f'{S[d]}/f{p:04d}.png'); cv2.imwrite(f,np.clip(C.grade(vapour(im,p) if d=='main' else im,p+(0 if d=="main" else 5000),0)+.5,0,255).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
    return cv2.imread(f)
CY={TX['b1']:{'9x16':1108,'4x5':978},TX['b3']:{'9x16':1212,'4x5':1062},TX['b4']:{'9x16':1212,'4x5':1062}}   # clear of the crate lettering
FM={'9x16':(1920,lambda p:0),'4x5':(1350,lambda p:180 if p<77 else 130 if p<104 else 330 if p<129 else 150 if p<180 else 180),'1x1':(1080,lambda p:430)}
if __name__=='__main__':
    name,fm=sys.argv[1:3]; clean='--clean' in sys.argv; fr,vo,caps=plan(name); H,oy=FM[fm]; C.H=H; W=1080
    import importlib; LY=C.titles(H); cp=[(s,e,LY['cap'](t,CY.get(t,{}).get(fm))) for s,e,t in caps]; cd=20.05
    out=f'work/{name}_{fm}{"_clean" if clean else ""}.mp4'; os.makedirs('work',exist_ok=True)
    pr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-crf','17','-preset','medium','-vf','scale=out_color_matrix=bt709','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE)
    for i,(d,p,t0) in enumerate(fr):
        o_=oy(p) if d!='sip' else (0 if H==1920 else 250); im=graded(d,p)[o_:o_+H]
        for k in(0,1):
            t=(2*i+k)/24; b=t0+k/24; y=im
            if not clean:
                y=y.astype(np.float32)
                if d=='main' and b>=cd: o=min(1,(b-cd)/.16); y=y*(1-.90*o*LY['top']); y=C.put(y,LY['card'],o)
                for s,e,l in cp:
                    if s<=t<e: y=C.put(y,l)
                y=y*(1-LY['strip']); y=np.clip(C.put(y,LY['lab'])+.5,0,255).astype(np.uint8)
            pr.stdin.write(cv2.cvtColor(y,cv2.COLOR_BGR2RGB).tobytes())
    pr.stdin.close(); pr.wait(); print(out,len(fr)/12)
