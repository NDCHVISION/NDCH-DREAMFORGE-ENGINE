"""ropemesh.py: the bell rope as a thing with length. It is laid in three strands; the strands travel with it through his hands; it is tight while he hauls,
sags and shivers when he lets it, and what he has taken in hangs from the lower hand and piles on the floor. Written to a point cache so any frame renders alone."""
import bpy,math,struct,numpy as np,ext as E,gh as G,move as M
def build(NF,PRE,FPS,mat,coll):
    R=M.Rope; rp=R.__new__(R); d=json_load(); S=np.array(d['S']); A=np.array(d['A']); of=np.array(d['off']); n=PRE+NF+3; ts=(np.arange(n)-PRE)/FPS
    def at(X,t): x=np.clip((R.C0+t*R.TEMPO)*24,0,len(X)-1.001); i=int(x); w=x-i; return X[i]*(1-w)+X[i+1]*w
    Sx=np.array([at(S,t) for t in ts]); Ax=np.array([at(A,t) for t in ts]); Ox=np.array([at(of,t) for t in ts]); k=np.hanning(9); k/=k.sum(); sm=lambda v:np.convolve(np.pad(v,4,'edge'),k,'valid')
    hold=Ox<.12; low=sm(np.array([min([a for a,h in zip(Ax[i],hold[i]) if h] or [Ax[i].min()]) for i in range(n)]))-.055; hi=sm(np.array([max([a for a,h in zip(Ax[i],hold[i]) if h] or [Ax[i].max()]) for i in range(n)]))+.06
    v=np.gradient(Sx)*FPS; load=sm(np.clip(v/.35,0,1)); sag=.075*(1-load)+.008; q=0.;qv=0.; vib=[]
    for i in range(n):
        for _ in range(8): h=1/FPS/8; qv+=(-(2*math.pi*3.1)**2*q-2*.10*(2*math.pi*3.1)*qv+(load[i]-load[max(0,i-1)])*FPS*2.2)*h; q+=qv*h
        vib.append(q)
    vib=np.array(vib); FAR=6.6; dl=.013; L=np.arange(0,FAR+1.2+3.6,dl); m_=FAR+Sx[PRE]-L                 # material label: falls from the bell end to the loose end
    T=R.TH; dv=np.array([-math.cos(T),0,math.sin(T)]); P0=np.array([0,R.Y0,R.HP+R.LIFT]); F0=np.array([.30,-.52,.018]); SD=12; out=[]; ang=2*math.pi*np.arange(SD)/SD
    Mx=np.array(rpM(R)); 
    for f in range(n):
        a=m_-Sx[f]; C=P0+a[:,None]*dv; up=a>hi[f]; x=np.clip((a-hi[f])/(FAR-hi[f]),0,1); C[:,2]-=np.where(up,(sag[f]*4*x*(1-x)*1.2),0); C[:,1]+=np.where(up,.16*vib[f]*np.sin(math.pi*x)*np.sin(math.pi*2*x+.4),0); C[:,2]+=np.where(up,.16*vib[f]*np.sin(math.pi*3*x)*np.minimum(1,x*4),0)
        t=low[f]-a; dn=t>0
        if dn.any():
            tt=t[dn]; Q=P0+low[f]*dv; H=Q[2]-F0[2]; ln=H*1.03; u=np.clip(tt/ln,0,1); e=u*u*(3-2*u); w=np.exp(-tt/.10)
            X=np.empty((len(tt),3)); X[:,0]=Q[0]+(F0[0]-Q[0])*e-dv[0]*.10*(1-w)*(1-e)*1.; X[:,1]=Q[1]+(F0[1]-Q[1])*(e*.75+.25*u); X[:,2]=Q[2]-H*np.clip(u-.03*(1-w)*(1-u),0,1)
            fl=tt>ln; s=tt[fl]-ln
            r0=.115; th=0.; s0=s; turns=s0/(2*math.pi*.15); th=2*math.pi*turns; rr=.15+.035*np.sin(th*.37+1)+.02*np.sin(th*1.7); lay=np.floor(turns)
            blend=np.clip(s0/.12,0,1); X[fl,0]=F0[0]+(rr*np.cos(th)-.15)*blend; X[fl,1]=F0[1]+rr*np.sin(th)*blend; X[fl,2]=F0[2]+.019*np.minimum(turns,4.)*np.clip(1.,0,1)
            C[dn]=X
        W=C@Mx[:3,:3].T+Mx[:3,3]; tg=np.gradient(W,axis=0); tg/=np.maximum(np.linalg.norm(tg,axis=1),1e-9)[:,None]; ref=np.array([Mx[0,1],Mx[1,1],0.]); b=np.cross(tg,ref); b/=np.maximum(np.linalg.norm(b,axis=1),1e-6)[:,None]; c_=np.cross(b,tg)
        rad=R.RR-.0016+.0020*np.abs(np.cos(1.5*(ang[None]-m_[:,None]*62.))); out.append((W[:,None]+rad[...,None]*(np.cos(ang)[None,:,None]*b[:,None]+np.sin(ang)[None,:,None]*c_[:,None])).reshape(-1,3).astype(np.float32))
    N=len(L); fc=[(i*SD+j,i*SD+(j+1)%SD,(i+1)*SD+(j+1)%SD,(i+1)*SD+j) for i in range(N-1) for j in range(SD)]
    o=E.me('rope',out[PRE].tolist(),fc,mat,True,coll); fn=E.ROOT+'/rope.pc2'
    with open(fn,'wb') as h: h.write(struct.pack('<12siiffi',b'POINTCACHE2\0',1,N*SD,1.,1.,n)); np.array(out,np.float32).tofile(h)
    mc=o.modifiers.new('PC','MESH_CACHE'); mc.cache_format='PC2'; mc.filepath=fn; mc.frame_start=1.; mc.interpolation='LINEAR'; print('rope: taken in m',round(float(Sx[-1]-Sx[PRE]),2),'fastest cm/s',round(float(v.max()*100)),'sag cm',round(float(sag.max()*100),1)); return o
def json_load():
    import json; return json.load(open(E.ROOT+'/mv_ropeline.json'))
def rpM(R):
    from mathutils import Matrix,Vector
    p=Vector((R.r*math.cos(R.az),R.r*math.sin(R.az),G.GZ)); return [list(q) for q in Matrix.Translation(p)@Matrix.Rotation(R.az+math.pi+R.YAW,4,'Z')]
