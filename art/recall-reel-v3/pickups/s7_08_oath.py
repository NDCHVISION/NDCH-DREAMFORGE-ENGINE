# S7 slide VIII from 3.25 s: he raises a front leg and leans to the crocodile as he swears, and sets it down on "dawn"
import cv2,numpy as np,sys
from s7_03_figs import load,ez,pipe,keep,sheet,U,V,shade,over,R,H,W
cl=cv2.imread('clean8.png').astype(np.float32);LG=load('denleg.png');yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
A0,K2=np.array([469.,611.]),np.array([414.,675.]);FT=np.array([380.,776.])        # knee, ankle, foot
s3=np.clip((xx-K2[0])*(-.35)+(yy-K2[1])*.94+.5,0,1).astype(np.float32);mk=lambda s:LG*cv2.GaussianBlur(s,(3,3),0)[...,None]
SEG=[mk(1-s3),mk(s3)]
T0,UP,TOP,DN,SET=3.25,3.58,4.16,5.38,5.76
rng=np.random.default_rng(8);mot=np.c_[rng.uniform(0,1080,40),rng.uniform(0,1920,40),rng.uniform(1.,2.2,40),rng.uniform(-10,10,40),rng.uniform(-22,-6,40)]
w=np.clip(1.5-np.hypot((xx-618)/1.0,(yy-690)/1.05)/120,0,1);w=w*w*(3-2*w)
def raise_(t):
    if t<SET: return ez((t-UP)/(TOP-UP))*(1-ez((t-DN)/(SET-DN))**1.4)
    return 0
def rot(a): a=np.radians(a);return np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
C1,C2=4.48,5.36
def cam(t):
    if t<C1: v=(t-T0)/(C1-T0);z,cx,cy=1.80+.12*ez(v),520+8*v,742-8*v
    elif t<C2: v=(t-C1)/(C2-C1);z,cx,cy=2.5+.22*v,548+6*v,672+4*v     # the raised foot, the elder's snout, his eyes
    else: v=(t-C2)/1.3;z,cx,cy=1.66+.14*v,505+6*v,770-4*v
    u=t-SET;cy+=7*np.exp(-u*9)*np.sin(u*60) if 0<u<.5 else 0;return cx,cy,z
def frame(t):
    cx,cy,z=cam(t);mx=((U-540)/z+cx).astype(np.float32);my=((V-960)/z+cy).astype(np.float32);e=raise_(t);b=cv2.remap(w,mx,my,1)
    lx,ly=(-13*e)*b,(5*e+3.4*np.sin(t*3.2))*b                          # he leans toward the elder
    f=cv2.remap(cl,(mx-lx).astype(np.float32),(my-ly).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    fx,fy=(FT[0]-cx)*z+540,(FT[1]-cy)*z+960;f=shade(f,.5*(1-e)*np.exp(-((U-fx-16)/60)**2-((V-fy-4)/14)**2))
    n=15 if UP<t<TOP or DN<t<SET+.03 else 1;acc=0
    for k in range(n):
        q=raise_(t+(k-(n-1)/2)*.0016);tr=(2.6*np.sin(t*9)+1.2*np.sin(t*23))*q;q2=raise_(t-.07);a1,a2=72*q+tr,172*q2+tr*2.2;g=1+.10*q;kx,ky=int(A0[0]),int(A0[1])
        S=A0+[-13*e*w[ky,kx],5*e*w[ky,kx]];p2=S+rot(a1)@(K2-A0)*g;lay=0
        for sp,piv,at,an in ((SEG[1],K2,p2,a2),(SEG[0],A0,S,a1)):
            K=g*z;M=K*rot(an);o=np.array([(at[0]-cx)*z+540,(at[1]-cy)*z+960]);s=cv2.warpAffine(sp,np.float32(np.c_[M,o-M@piv]),(1080,1920),flags=cv2.INTER_CUBIC,borderValue=0)
            a=np.clip(s[...,3:],0,1);lay=s if np.isscalar(lay) else lay*(1-a)+s
        acc=acc+lay
    acc=acc/n;a=np.clip(acc[...,3],0,1);d=cv2.GaussianBlur(np.roll(np.roll(a,14,1),20,0),(0,0),9)*.6*e;f=shade(f,d*(1-a));f=over(f,acc)
    u=t-SET
    if 0<u<.7:
        r=np.random.default_rng(2)
        for _ in range(46): vx,vy=r.normal(0,70),-r.gamma(2.2,30);X,Y=FT[0]+vx*u,FT[1]+vy*u+170*u*u;cv2.circle(f,(int(((X-cx)*z+540)*8),int(((Y-cy)*z+960)*8)),int(r.uniform(1,3)*8),tuple(float(v)*(1-u/.7) for v in (48,84,120)),-1,cv2.LINE_AA,3)
    for a_,b_,r_,vx,vy in mot: cv2.circle(f,(int((a_+vx*t)%1080*8),int((b_+vy*t)%1920*8)),int(r_*8),(150,180,205),-1,cv2.LINE_AA,3)
    return np.clip(f,0,255).astype(np.uint8)
if __name__=='__main__':
    if len(sys.argv)>1: sheet(frame,[3.3,3.8,4.1,4.4,4.5,4.9,5.3,5.4,5.5,5.6,5.75,6.2],'/tmp/wt/den.jpg')
    else:
        o=keep('t08');N=int(o.get(7));q=pipe(R+'shots/t08.mp4')
        for n in range(N):
            t=n/30-.5;_,f=o.read();q.stdin.write((f if t<T0-1e-3 else frame(t)).tobytes())
        q.stdin.close();q.wait();print('den ok',N)
