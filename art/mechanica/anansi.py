"""Anansi as a rig: built once, then set down on any surface with eight feet that stay where they are put. Local frame: f forward, s left, u up; scale = about one leg span."""
import numpy as np,bpy
from math import *
from mathutils import Matrix
HIPS=(.19,.12,.05,-.015); RAD=(.030,.030,.027,.022,.0165,.0115,.0055)
REST=[np.array(p) for p in ((.62,.34),(.26,.52),(-.16,.52),(-.56,.36))]   # where the left feet like to stand
def ell(c,r,n=36,fn=None):
    V=[];h=n//2
    for i in range(h+1):
        for k in range(n): p,q=pi*i/h,2*pi*k/n; f=1 if fn is None else fn(p,q); V.append((c[0]+r[0]*f*sin(p)*cos(q),c[1]+r[1]*f*sin(p)*sin(q),c[2]+r[2]*f*cos(p)))
    return V,[(i*n+k,(i+1)*n+k,(i+1)*n+(k+1)%n,i*n+(k+1)%n) for i in range(h) for k in range(n)]
class Spider:
    def __init__(s,K,body,dark,eye,scale=1.):
        s.K=K; s.sc=scale; s.root=bpy.data.objects.new('anansi',None); K.COL.objects.link(s.root); s.root.rotation_mode='QUATERNION'; s.parts=[]; s.pitch=0.; s.yaw=0.; s.abp=bpy.data.objects.new('abp',None); K.COL.objects.link(s.abp); s.abp.parent=s.root; s.abp.location=(-.07,0,.01)   # the abdomen hangs from the waist and can swing
        def add(nm,VF,m): o=K.mesh(nm,*VF,m,60); o.parent=s.root; s.parts.append(o); return o
        add('ceph',ell((.10,0,0),(.150,.118,.080),44,lambda p,q:1+.05*cos(8*q)*sin(p)**3),body); add('hp',ell((.205,0,.022),(.075,.075,.060)),body); add('waist',ell((-.055,0,0),(.042,.034,.034),20),dark)
        s.abd=add('abd',ell((-.265,0,.055),(.225,.165,.155),64,lambda p,q:1+.018*cos(14*q)*sin(p)**2),body)
        for k in range(5): a=-.40+.075*k; rr=sqrt(max(0,1-((a+.265)/.225)**2)); o=K.tube('band',[(a,.169*rr*sin(t),.055+.159*rr*cos(t)) for t in np.linspace(-1.9,1.9,40)],.0055,dark); o.parent=s.root; s.parts.append(o)
        for a,b,c,r in((.268,.018,.052,.0155),(.250,.045,.055,.011),(.225,.030,.083,.010),(.215,.060,.070,.0095)):
            for k in(-1,1): add('eye',ell((a,k*b,c),(r,)*3,14),eye)
        def seg(nm,a,b,r0,r1,m):
            a,b=np.array(a,float),np.array(b,float); d=b-a; L=np.linalg.norm(d); d/=L; w=np.cross(d,[.13,.21,.97]); w/=np.linalg.norm(w); v=np.cross(d,w); n=12; V=[a+d*L*t+(w*cos(2*pi*k/n)+v*sin(2*pi*k/n))*(r0*(1-t)+r1*t) for t in np.linspace(0,1,5) for k in range(n)]; add(nm,(V,[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(4) for k in range(n)]),m)
        for k in(-1,1):
            seg('chel',(.255,k*.026,-.005),(.292,k*.03,-.062),.026,.020,body); seg('fang',(.292,k*.03,-.062),(.283,k*.012,-.105),.011,.002,dark); P=[(.22,k*.06,-.02),(.30,k*.10,.015),(.37,k*.085,-.03),(.395,k*.06,-.085)]; [seg('palp',P[i],P[i+1],.017,.014,body) for i in range(3)]; seg('spin',(-.48,k*.022,.045),(-.525,k*.03,.03),.016,.006,dark)
        s.legs=[]
        for i in range(8):
            L=[]
            for j in range(6):
                R=14;n=14;V=[]; r0,r1=RAD[j],RAD[j+1]*.86; bl=.22 if j in(1,3) else .05
                for q in range(R+1):
                    t=q/R; r=(r0*(1-t)+r1*t)*(1+bl*sin(pi*min(1,t*1.25))**2)*(.7 if q in(0,R) else 1); V+=[(r*cos(2*pi*k/n),r*sin(2*pi*k/n),t) for k in range(n)]
                o=K.mesh('leg',V,[(q*n+k,q*n+(k+1)%n,(q+1)*n+(k+1)%n,(q+1)*n+k) for q in range(R) for k in range(n)],body if j%2 else dark,60); o.rotation_mode='QUATERNION'; jn=K.mesh('jn',*ell((0,0,0),(RAD[j]*1.12,)*3,14),dark,60); L.append((o,jn)); s.parts+=[o,jn]
            s.legs.append(L)
        for o in s.parts:
            if o.name.split('.')[0] in('abd','band','spin'): o.parent=s.abp; o.location=(.07,0,-.01)
        s.out=None
    def pose(s,loc,f,u,tips,lift=.42,flat=1.,knee=None):
        """tips: world points L1..L4,R1..R4. flat: 1 stands, 0 is a drawing of himself on the paper. knee: per-leg extra lift"""
        S=s.sc; f=np.array(f,float); u=np.array(u,float); f/=np.linalg.norm(f); u=u-f*(u@f); u/=np.linalg.norm(u); sd=np.cross(u,f); loc=np.array(loc,float); M=Matrix(np.c_[f,sd,u].tolist()); s.root.location=loc; s.root.rotation_quaternion=M.to_quaternion(); s.root.scale=(S,S,S*max(flat,.012)); s.abp.rotation_euler=(0,s.pitch,s.yaw); s.out=[]
        for i,t in enumerate(tips):
            k=1 if i<4 else -1; j=i%4; hip=loc+(f*HIPS[j]+sd*k*.085-u*.012*flat)*S; t=np.array(t,float); d=t-hip; dh=d-u*(d@u); L=np.linalg.norm(d); dh/=np.linalg.norm(dh)+1e-9; lf=(lift+(knee[i] if knee is not None else 0))*flat; up=u; kn=hip+d*.36+up*lf*L*1.05; pt=hip+d*.46+up*lf*L; ti=hip+d*.78+up*lf*L*.40
            if flat<.5: sw=sd*0+f*(.10*(1 if j<2 else -1))*L*(1-2*flat); kn=kn+sw; pt=pt+sw; ti=ti+sw*.4
            P=[hip,hip+dh*.05*S,kn,pt,ti,t+(ti-t)*.30+up*.012*S*flat,t]; s.out.append(P)
            for q in range(6):
                a,b=P[q],P[q+1]; D=b-a; l=np.linalg.norm(D)+1e-9; o,jn=s.legs[i][q]; z=D/l; x=np.cross(u,z); nx=np.linalg.norm(x); x=x/nx if nx>1e-4 else f; y=np.cross(z,x); R=np.c_[x,y,z]; o.rotation_quaternion=Matrix(R.tolist()).to_quaternion(); o.location=a; o.scale=(S,S*max(flat,.05),l); jn.location=a; jn.scale=(S,S,S*max(flat,.05))
    def show(s,on):
        for o in s.parts: o.hide_render=not on
def gait(s_,frame,stride,sc,off=REST,lift=.10,duty=.68):
    """feet for a walk. frame(d)->(point on the surface, forward, up) at distance d along the way. Four feet hold while four travel, a little out of step."""
    T=[]
    for i in range(8):
        k=1 if i<4 else -1; j=i%4; ph=(0. if (j+(i>=4))%2==0 else .5)+.045*j; x=s_/stride+ph; n=floor(x); fr=x-n
        def at(n): d=(n-ph+duty/2)*stride; p,f,u=frame(d); f=np.array(f,float);u=np.array(u,float); f/=np.linalg.norm(f); u/=np.linalg.norm(u); sd=np.cross(u,f); return p+(f*off[j][0]+sd*k*off[j][1])*sc
        if fr<duty: T.append(at(n))
        else: w=(fr-duty)/(1-duty); w=w*w*(3-2*w); a,b=at(n),at(n+1); _,_,u=frame(s_); T.append(a*(1-w)+b*w+np.array(u,float)*lift*sc*sin(pi*w))
    return T
