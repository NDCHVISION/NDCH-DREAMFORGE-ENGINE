"""Shared timing maths: easing, splines, smooth noise, shot lookup. No Blender needed."""
import numpy as np
from math import *
FPS=30; N=900
def cl(x,a=0.,b=1.): return min(b,max(a,x))
def ss(a,b,x):
    t=cl((x-a)/(b-a)); return t*t*t*(t*(6*t-15)+10)
def sm(a,b,x):
    t=cl((x-a)/(b-a)); return t*t*(3-2*t)
def lerp(a,b,t): return np.array(a,float)*(1-t)+np.array(b,float)*t
def cr(P,t):
    """Catmull-Rom through P for t in 0..1"""
    P=[np.array(p,float) for p in P]; n=len(P)-1; x=cl(t,0,.999999)*n; i=int(x); u=x-i
    p0=P[max(i-1,0)];p1=P[i];p2=P[i+1];p3=P[min(i+2,n)]
    return .5*((2*p1)+(-p0+p2)*u+(2*p0-5*p1+4*p2-p3)*u*u+(-p0+3*p1-3*p2+p3)*u**3)
def wob(f,seed=0,sp=1.):
    """smooth handheld drift, 3 axes, about -1..1"""
    return np.array([.6*sin(f*.043*sp+seed)+.4*sin(f*.097*sp+seed*2.1),.6*sin(f*.051*sp+seed*1.7+1)+.4*sin(f*.083*sp+seed+2),.6*sin(f*.039*sp+seed*2.3+3)+.4*sin(f*.109*sp+seed*.7)])
def kicks(f,hits,dec=7.):
    """camera shake from impacts [(frame,amount)]"""
    o=np.zeros(3)
    for k,a in hits:
        d=f-k
        if d>=0:
            e=a*exp(-d/dec); o+=e*np.array([sin(d*2.1+k),cos(d*2.7+k*2),sin(d*3.3+1+k)])
    return o
def flash(f,hits,dec=8.): return sum(a*exp(-(f-k)/dec) for k,a in hits if f>=k)
def shot(S,f):
    g=int(floor(f))
    for s,a,b in S:
        if a<=g<b: return s,a,b
    return S[-1] if f>=S[-1][2] else S[0]
def C(p,t,lens=35,roll=0.,foc=None,fs=2.8): return dict(p=np.array(p,float),t=np.array(t,float),lens=lens,roll=roll,foc=foc,fs=fs)
