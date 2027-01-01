"""People: pose, reach, grasp, dress. Joints rotate in rest-space axes (x to her left, -y ahead, z up). Fingers close until they touch what they hold."""
import numpy as np,os
from math import *
D=os.path.dirname(os.path.abspath(__file__))+'/people/'
RG=np.load(D+'rig.npz'); PAR=RG['par']; BN=[str(x) for x in RG['names']]; BI={n:i for i,n in enumerate(BN)}; FN=[str(x) for x in RG['fn']]; FACES=RG['faces']; NB=len(BN)
_told=set()
def nrm(v): v=np.array(v,float); return v/(np.linalg.norm(v)+1e-12)
def rot(ax,a):
    x,y,z=nrm(ax); c,s=cos(a),sin(a); C=1-c; return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]])
def frm(a,b):
    """orthonormal frame, first axis a, second near b"""
    a=nrm(a); b=np.array(b,float); b=nrm(b-a*a.dot(b)); return np.stack([a,b,np.cross(a,b)],1)
def eul(x=0,y=0,z=0): return rot((0,0,1),radians(z))@rot((0,1,0),radians(y))@rot((1,0,0),radians(x))
class Body:
    def __init__(s,name,height=None):
        d=np.load(D+name+'.npz'); s.name=name; s.v0=d['v'].astype(float); s.h=d['h'].astype(float); s.f=d['face']; q=(height or s.v0[:,2].max())/s.v0[:,2].max(); s.v0*=q; s.h*=q; s.f=s.f*q; s.bi=RG['bi'].astype(int); s.bw=RG['bw'].astype(float); s.fn=[str(x) for x in d['fn']] if 'fn' in d.files else FN; s.reset(); s.H=s.v0[:,2].max()
    def reset(s,loc=(0,0,0),R=None):
        s.R=np.repeat(np.eye(3)[None],NB,0); s.loc=np.array(loc,float); s.Rw=np.eye(3) if R is None else R; s.fw={}; return s
    def set(s,**k):
        """set(spine03=(x,y,z), head=...) degrees"""
        for n,e in k.items(): s.R[BI[n.replace('_L','.L').replace('_R','.R')]]=eul(*e) if np.ndim(e)<2 else e
        return s
    def fk(s):
        G=np.zeros((NB,3,3)); P=np.zeros((NB,3))
        for i in range(NB):
            p=PAR[i]
            if p<0: G[i]=s.Rw@s.R[i]; P[i]=s.loc+s.Rw@s.h[i]
            else: G[i]=G[p]@s.R[i]; P[i]=P[p]+G[p]@(s.h[i]-s.h[p])
        s.G,s.P=G,P; return s
    def j(s,n): return s.P[BI[n]]
    def pt(s,n,off):
        """a rest-space point carried by bone n"""
        i=BI[n]; return s.P[i]+s.G[i]@(np.array(off,float)-s.h[i])
    def _limb(s,A,B,Cj,tgt,pole):
        ia,ib,ic=BI[A],BI[B],BI[Cj]; S=s.P[ia]; d1,d2=s.h[ib]-s.h[ia],s.h[ic]-s.h[ib]; a,b=np.linalg.norm(d1),np.linalg.norm(d2); T=np.array(tgt,float)-S; d=min(np.linalg.norm(T),(a+b)*.9995); t=nrm(T); p=np.array(pole,float); p=nrm(p-t*t.dot(p))
        ca=(a*a+d*d-b*b)/(2*a*d); ca=max(-1,min(1,ca)); (np.linalg.norm(T)>(a+b)*1.03) and (s.name,Cj) not in _told and (_told.add((s.name,Cj)),print('OUT OF REACH',s.name,Cj,'by %.3f m'%(np.linalg.norm(T)-a-b))); E=S+t*a*ca+p*a*sqrt(1-ca*ca); W=S+t*d; D1,D2=E-S,W-E; n0=np.cross(d1,d2); 
        N=np.cross(D1,D2); N=nrm(N) if np.linalg.norm(N)>1e-6 else nrm(np.cross(t,p))*-1
        return frm(D1,N)@frm(d1,n0).T,frm(D2,N)@frm(d2,n0).T,d2
    def _setg(s,n,Gw): i=BI[n]; s.R[i]=s.G[PAR[i]].T@Gw
    def arm(s,k,tgt,pole=(0,.6,-1),hand=None,tw=.55):
        """wrist to tgt; hand = world rotation of the hand relative to rest, or (palm normal, finger direction)"""
        s.fk(); ga,gb,d2=s._limb('upperarm01.'+k,'lowerarm01.'+k,'wrist.'+k,tgt,pole); s._setg('upperarm01.'+k,ga); s.R[BI['upperarm02.'+k]]=np.eye(3); s.fk(); s._setg('lowerarm01.'+k,gb); s.R[BI['lowerarm02.'+k]]=np.eye(3); s.fk()
        if hand is not None:
            if np.ndim(hand)==2 and np.shape(hand)==(2,3): hand=s.handrot(k,*hand)
            rel=gb.T@hand; ax=nrm(d2); q=np.array([rel[2,1]-rel[1,2],rel[0,2]-rel[2,0],rel[1,0]-rel[0,1]]); an=atan2(q.dot(ax),1+np.trace(rel))*2; an=(an+pi)%(2*pi)-pi
            s.R[BI['lowerarm02.'+k]]=rot(ax,an*tw); s.fk(); s._setg('wrist.'+k,hand); s.fk()
        return s
    def leg(s,k,tgt,pole=(0,-1,.1),foot=None):
        s.fk(); ga,gb,_=s._limb('upperleg01.'+k,'lowerleg01.'+k,'foot.'+k,tgt,pole); s._setg('upperleg01.'+k,ga); s.fk(); s._setg('lowerleg01.'+k,gb); s.fk(); s._setg('foot.'+k,np.eye(3) if foot is None else foot); s.fk(); return s
    # ---- hands
    def palm(s,k):
        """rest-space (palm normal, finger direction)"""
        w=s.h[BI['wrist.'+k]]; a,b,m=(s.h[BI[f'finger{i}-1.{k}']] for i in (2,5,3)); n=nrm(np.cross(a-w,b-w))*(1 if k=='R' else -1); f=nrm(m-w)
        t=s.h[BI['finger1-3.'+k]]-w
        return (n if n.dot(t)>0 or 1 else -n),f
    def handrot(s,k,normal,fingers): n,f=s.palm(k); return frm(fingers,normal)@frm(f,n).T
    def curl(s,k,c,spread=0.,thumb=None):
        """c: (index..little) each a number or 3 joint angles in degrees"""
        n,f=s.palm(k)
        for i in range(2,6):
            q=c[i-2] if np.ndim(c) else c; q=(q,q*1.1,q*.75) if np.ndim(q)<1 else q
            for jn in range(3):
                b=BI[f'finger{i}-{jn+1}.{k}']; d=s.h[BI[f'finger{i}-{min(3,jn+2)}.{k}']]-s.h[BI[f'finger{i}-{min(3,jn+2)-1}.{k}']]; A=rot(np.cross(d,n),radians(q[jn]))
                if jn==0 and spread: A=A@rot(n,radians(spread*(3.4-i))*(1 if k=='R' else -1))
                s.R[b]=A
        if thumb is not None:
            d=s.h[BI['finger1-2.'+k]]-s.h[BI['finger1-1.'+k]]; ax=nrm(np.cross(d,n)); x,y=thumb[0],thumb[1]; s.R[BI['finger1-1.'+k]]=rot(ax,radians(x))@rot(f,radians(y)*(1 if k=='R' else -1)); z=thumb[2] if len(thumb)>2 else x*.6
            side=nrm(np.cross(f,n))*(1 if k=='R' else -1); a2=nrm(np.cross(d,-side*1.+n*.4))
            s.R[BI['finger1-2.'+k]]=rot(a2,radians(z)); s.R[BI['finger1-3.'+k]]=rot(a2,radians(z*.8))
        return s
    def _fr(s): return .0082*s.H/1.7
    def slimhands(s,k=.84):
        """Finer fingers: the flesh between the joints drawn in, the knuckles left, the tips tapered. Call before the body and clothes are built."""
        for sd in 'LR':
            for i in range(1,6):
                B=[BI[f'finger{i}-{q}.{sd}'] for q in(1,2,3)]; J=[s.h[b].copy() for b in B]; J.append(J[2]+(J[2]-J[1])*.95); w=sum((s.bw*(s.bi==b)).sum(1) for b in B); on=np.where(w>.35)[0]; P=s.v0[on]; best=np.full(len(on),1e9); Q=P.copy(); U=np.zeros(len(on)); 
                for q in range(3):
                    a,e=J[q],J[q+1]; d=e-a; t=((P-a)@d)/(d@d); c=a+np.clip(t,0,1.25 if q==2 else 1)[:,None]*d; r=np.linalg.norm(P-c,axis=1); m=r<best; best[m]=r[m]; Q[m]=c[m]; U[m]=(q+np.clip(t,0,1.25))[m]
                ki=k if i>1 else (1+k)/2; f=ki+(1-ki)*.55*np.maximum(np.exp(-((U-1)/.13)**2),np.exp(-((U-2)/.13)**2))-.06*np.clip(U-2.3,0,.8)/.8; f=1-(1-f)*np.clip((w[on]-.35)/.5,0,1)*np.clip(U/.35,0,1); s.v0[on]=Q+(P-Q)*f[:,None]
        s._fr0=s._fr; s._fr=lambda:s._fr0()*(k+.02)
    def grasp(s,k,sdf,fingers=(2,3,4,5),pad=0.,mx=(88,100,62),thumb=True,start=0.):
        """close each finger joint by joint until its underside meets the surface sdf(point)=0"""
        n,f=s.palm(k); s.fk(); r0=s._fr()+pad
        def tipoff(i): a,b=s.h[BI[f'finger{i}-2.{k}']],s.h[BI[f'finger{i}-3.{k}']]; return b+(b-a)*.92
        for i in fingers:
            r=r0*(1.12 if i==1 else .86 if i==5 else 1.); B=[BI[f'finger{i}-{q}.{k}'] for q in(1,2,3)]; rest=[s.h[B[0]],s.h[B[1]],s.h[B[2]],tipoff(i)]
            if i==1: continue
            for q in range(3):
                d=rest[q+1]-rest[q]; ax=np.cross(d,n); base=s.R[B[q]].copy(); best=start
                def hit(a):
                    s.R[B[q]]=rot(ax,radians(a))@base; s.fk(); m=1e9
                    for u in range(q,q+1 if q<2 else 3):
                        A=s.P[B[u]]; E=s.P[B[u+1]] if u<2 else s.pt(BN[B[2]],rest[3]); 
                        for z in (.45,.75,1.): m=min(m,sdf(A+(E-A)*z)-r)
                    return m
                a=start
                while a<mx[q] and hit(a)>0: a+=2.
                lo,hi=max(start,a-2),a
                for _ in range(6):
                    m=(lo+hi)/2
                    if hit(m)>0: lo=m
                    else: hi=m
                hit(lo)
        if thumb:
            best=(1e9,None); B=[BI[f'finger1-{q}.{k}'] for q in(1,2,3)]; tp=tipoff(1); r=r0*1.15
            for x in range(-10,70,8):
                for y in range(-60,70,10):
                    for z in (-5,8,20,32,44):
                        s.curl_thumb(k,x,y,z); s.fk(); T=s.pt(BN[B[2]],tp); M=s.P[B[2]]; K0=s.P[B[1]]; md=(T+M)/2
                        e=abs(sdf(T-0*T)-r)*3+abs(sdf(md)-r)*1.5+max(0,r-sdf(M))*8+max(0,r-sdf(K0))*8+max(0,r-sdf(T))*14+.0002*(abs(x)*.4+abs(y)*.5+abs(z)*.5)
                        if e<best[0]: best=(e,(x,y,z))
            s.curl_thumb(k,*best[1]); s.fk(); s.thumb=best
        return s
    def tip(s,k,i): a,b=s.h[BI[f'finger{i}-2.{k}']],s.h[BI[f'finger{i}-3.{k}']]; return s.pt(f'finger{i}-3.{k}',b+(b-a)*.80)
    def pinch(s,k,tgt,normal,fingers,pole=(0,.6,-1),curl=((46,46,16),(50,50,20),(56,54,26),(62,56,30)),gap=.012,it=5):
        """bring thumb and first finger together on a point"""
        s.curl(k,curl); hand=s.handrot(k,normal,fingers); w=np.array(tgt,float)-nrm(fingers)*.13; s.arm(k,w,pole,hand); best=(9,None)
        for x in range(0,66,6):
            for y in range(-60,61,10):
                for z in (0,12,24,36,48):
                    s.curl_thumb(k,x,y,z); s.fk(); d=abs(np.linalg.norm(s.tip(k,1)-s.tip(k,2))-gap)+.00002*(abs(x)+abs(y))
                    if d<best[0]: best=(d,(x,y,z))
        s.curl_thumb(k,*best[1])
        for _ in range(it): s.fk(); w=w+np.array(tgt,float)-(s.tip(k,1)+s.tip(k,2))/2; s.arm(k,w,pole,hand)
        s.fk(); s.miss=np.linalg.norm((s.tip(k,1)+s.tip(k,2))/2-tgt); return s
    def curl_thumb(s,k,x,y,z):
        n,f=s.palm(k); d=s.h[BI['finger1-2.'+k]]-s.h[BI['finger1-1.'+k]]; ax=nrm(np.cross(d,n)); s.R[BI['finger1-1.'+k]]=rot(ax,radians(x))@rot(f,radians(y)*(1 if k=='R' else -1)); side=nrm(np.cross(f,n))*(1 if k=='R' else -1); a2=nrm(np.cross(d,n-side*.6))
        s.R[BI['finger1-2.'+k]]=rot(a2,radians(z)); s.R[BI['finger1-3.'+k]]=rot(a2,radians(z*.8))
    def snap(s): return s.R.copy(),s.loc.copy(),s.Rw.copy(),dict(s.fw)
    def load(s,q): s.R,s.loc,s.Rw,s.fw=q[0].copy(),q[1].copy(),q[2].copy(),dict(q[3]); return s.fk()
    def verts(s,v=None,bi=None,bw=None):
        s.fk(); 
        if v is None:
            v=s.v0.copy(); bi,bw=s.bi,s.bw
            for n,a in s.fw.items():
                for q in ([n] if n in s.fn else [n+'Left',n+'Right']): v=v+s.f[s.fn.index(q)].astype(float)*a
        o=np.zeros_like(v)
        for c in range(bi.shape[1]):
            b=bi[:,c]; o+=bw[:,c,None]*(s.P[b]+np.einsum('nij,nj->ni',s.G[b],v-s.h[b]))
        if bi is s.bi and getattr(s,'dq',False): o=s._wrists(o,v,bi,bw)
        return o
    def _wrists(s,o,v,bi,bw):
        """a bent, turned wrist keeps its thickness: dual quaternions where the forearm becomes the hand"""
        ids=[BI[f'{n}.{k}'] for k in 'LR' for n in('lowerarm01','lowerarm02','wrist')]; m=np.where(np.any(np.isin(bi,ids)&(bw>.02),1))[0]; B=bi[m]; W=bw[m]; Q={}
        for i in np.unique(B):
            G=s.G[i]; q=np.array([1+G[0,0]+G[1,1]+G[2,2],G[2,1]-G[1,2],G[0,2]-G[2,0],G[1,0]-G[0,1]])
            if q[0]<.05:
                w,x=np.linalg.eigh(np.array([[G[0,0]-G[1,1]-G[2,2],0,0,0],[G[1,0]+G[0,1],G[1,1]-G[0,0]-G[2,2],0,0],[G[2,0]+G[0,2],G[2,1]+G[1,2],G[2,2]-G[0,0]-G[1,1],0],[G[2,1]-G[1,2],G[0,2]-G[2,0],G[1,0]-G[0,1],np.trace(G)]])/3.); e=x[:,-1]; q=np.array([e[3],e[0],e[1],e[2]])
            q=q/np.linalg.norm(q); t=s.P[i]-G@s.h[i]; d=.5*np.array([-t@q[1:],*(q[0]*t+np.cross(t,q[1:]))]); Q[i]=np.r_[q,d]
        A=np.stack([Q[i] for i in B.ravel()]).reshape(*B.shape,8); hi=A[np.arange(len(m)),np.argmax(W,1)]; sg=np.sign(np.einsum('ncj,nj->nc',A[...,:4],hi[:,:4])); sg[sg==0]=1; q=np.einsum('nc,nc,ncj->nj',W,sg,A); q/=np.linalg.norm(q[:,:4],axis=1)[:,None]
        r,d=q[:,:4],q[:,4:]; x=v[m]; u=r[:,1:]; c=2*np.cross(u,np.cross(u,x)+r[:,:1]*x)+x; t=2*(r[:,:1]*d[:,1:]-d[:,:1]*u+np.cross(u,d[:,1:])); k=np.clip((W*np.isin(B,ids)).sum(1),0,1)[:,None]; k=.62*k*k*(3-2*k); o[m]=o[m]*(1-k)+(c+t)*k; return o
    def unskin(s,w,bi,bw):
        """inverse of the skinning: posed points back to rest space"""
        s.fk(); M=np.einsum('nc,ncij->nij',bw,s.G[bi]); t=np.einsum('nc,nci->ni',bw,s.P[bi]-np.einsum('ncij,ncj->nci',s.G[bi],s.h[bi])); return np.linalg.solve(M,(w-t)[...,None])[...,0]
def mixpose(a,b,t):
    """blend two snapshots joint by joint"""
    from scipy.spatial.transform import Rotation as Q
    d=Q.from_matrix(np.einsum('nji,njk->nik',a[0],b[0])).as_rotvec(); R=np.einsum('nij,njk->nik',a[0],Q.from_rotvec(d*t).as_matrix()); dw=Q.from_matrix(a[2].T@b[2]).as_rotvec(); fw={k:a[3].get(k,0)*(1-t)+b[3].get(k,0)*t for k in {*a[3],*b[3]}}
    return R,a[1]*(1-t)+b[1]*t,a[2]@Q.from_rotvec(dw*t).as_matrix(),fw
