"""The one clock: strikes, shots, camera moves, ripples and the fork-to-emblem morph. scene.py, comp.py and audio.py all read it.
"""
import numpy as np
from math import *
FPS=30; N=900
STR=[(36,1.0),(150,.8),(285,.75),(355,.75),(425,.85),(510,1.0),(702,1.35)]
SHOTS=[('A',-34,60),('B',60,120),('C',120,207),('K',207,285),('D',285,510),('E',510,702),('F',702,770),('G',770,822),('F',822,900)]   # G: the close-up that breaks the end hold
def shot(f):
    for s,a,b in SHOTS:
        if a<=f<b: return s,a,b
def ss(a,b,x):
    t=min(1,max(0,(x-a)/(b-a))); return t*t*t*(t*(6*t-15)+10)
def sm(a,b,x):
    t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def lerp(a,b,t): return np.array(a,float)*(1-t)+np.array(b,float)*t
def cr(P,t):  # catmull-rom through P, t 0..1
    P=[np.array(p,float) for p in P]; n=len(P)-1; x=min(max(t,0),.99999)*n; i=int(x); u=x-i
    p0=P[max(i-1,0)];p1=P[i];p2=P[i+1];p3=P[min(i+2,n)]
    return .5*((2*p1)+(-p0+p2)*u+(2*p0-5*p1+4*p2-p3)*u*u+(-p0+3*p1-3*p2+p3)*u**3)
def shake(f):
    o=np.zeros(3)
    for k,a in STR:
        d=f-k
        if d>=0:
            e=a*exp(-d/7.)
            o+=e*np.array([sin(d*2.1+k),cos(d*2.7+k*2),sin(d*3.3+1+k)])
    return o
def camera(f):
    """pos, target, lens(mm on 36mm tall), roll, focus dist or None, fstop"""
    s,a,b=shot(int(floor(f))); t=(f-a)/(b-a)
    if s=='A':
        e=ss(0,1,(f+34)/(60+34))   # already moving on frame 0
        p=cr([(7,-39,10.2),(4.6,-31,7.2),(.6,-20,3.9),(-.9,-12.2,2.2),(-.3,-10.6,1.8)],e*.98)
        tg=lerp((0,0,3.2),(0,0,4.6),t); lens=24; roll=.16*(1-e)*sin(e*5); foc=None
        sh=.10
    elif s=='B':
        e=t*.75+.25*ss(0,1,t)
        p=cr([(-2.5,-3.6,3.2),(-2.9,-3.5,5.4),(-2.5,-4.0,8.6)],e); tg=cr([(.15,0,4.2),(.1,0,6.2),(0,0,8.0)],e); lens=38; roll=-.22+.2*e; foc=True; sh=.02
    elif s=='C':
        t=(f-120)/165; e=.35*t+.65*ss(-.15,1.1,t)
        ang=radians(-62+78*e); R=21-3*e; p=(R*sin(ang),-R*cos(ang),6.2+7.5*e); tg=(0,0,3.6-.5*e); lens=31; roll=.05*sin(t*3); foc=None; sh=.07
    elif s=='K':   # the wide shot refreshes: low, close, the fork towering under the arches
        e=.55*t+.45*ss(0,1,t)
        p=cr([(3.7,-12.1,2.3),(3.3,-10.8,2.0),(1.9,-9.7,2.0)],e); tg=lerp((0,0,4.6),(0,0,5.1),e); lens=27; roll=-.07*(1-e); foc=None; sh=.04
    elif s=='D':
        e=.3*t+.7*ss(0,1,t)
        ang=radians(16+62*e); el=radians(26+37*e); R=14.5+1.0*e-1.2*sin(pi*e)
        p=(R*cos(el)*sin(ang),-R*cos(el)*cos(ang),R*sin(el)); tg=(0,0,1.7*(1-e)+.2); lens=36; roll=.10*e; foc=None; sh=.06
    elif s=='E':
        e=.4*t+.6*ss(0,1,t)
        ang=radians(-75+75*e); R=12.5+7.0*e; p=(R*sin(ang),-R*cos(ang),1.3+2.0*e+2.1*exp(-((f-529)/10.5)**2)); tg=(0,0,4.4+.1*e); lens=30+3*e; roll=-.08*(1-e); foc=None; sh=.07
    elif s=='G':
        e=.6*t+.4*ss(0,1,t)
        p=cr([(-5.2,-6.4,1.3),(-4.2,-7.0,3.2),(-2.6,-7.6,5.4)],e); tg=cr([(-.2,-.5,3.3),(.1,-.5,4.6),(.5,-.5,6.0)],e); lens=33; roll=.16-.20*e; foc=None; sh=0
    else:
        t=(f-702)/198
        e=1-(1-min(1,t*1.02))**2.2
        punch=5.5*max(0,(f-757)/13)**2.4 if f<770 else 4.5*max(0,1-(f-822)/16)**3   # drives into the close-up, eases back out
        d=19.8-1.3*e-punch; ang=radians(-7+15*t); drop=ss(.80,1.08,t)
        p=np.array((d*sin(ang),-d*cos(ang),3.3+1.1*e-.9*drop)); tg=np.array((0,0,3.45-.25*drop)); lens=33; roll=0; foc=None; sh=.12
        p[1]-=5*drop
    k=shake(f)*sh
    return np.array(p,float)+k,np.array(tg,float)+k*.5,lens,roll,foc
def ripple(r,f):
    """travelling wave height & glow at radius r"""
    z=np.zeros_like(r); g=np.zeros_like(r)
    for k,a in STR:
        d=(f-k)/30.
        if 0<=d<5:
            v=17.; x=r-(1.5+v*d); 
            w=np.exp(-(x/2.6)**2)*np.exp(-d*.55)*a
            z+=1.15*w*np.cos(x*1.5)*np.clip((r-5)/6,0,1)
            tr=np.where(x<0,np.exp(x/7.),np.exp(-(x/.7)**2))*np.exp(-d*.9)*a
            g+=tr*(.35+.65*np.cos(x*3.0)**2)
    z+=.10*np.sin(r*.9-f*.12)*np.clip((r-5)/8,0,1)
    return z,g
def heat(f): return sm(560,625,f)*(1-sm(704,752,f))
def goldness(f): return sm(590,690,f)
def morph(f): return ss(570,674,f)
ARCH0=.44   # the arch leaves the Y's arm tips at this angle and runs both ways
def archgrow(f): return ss(660,702,f)
def vib(f):
    o=0
    for k,a in STR[:6]:
        d=f-k
        if d>=0: o+=a*exp(-d/38.)*cos(d*pi*.87)
    return o*(1-sm(560,600,f))
