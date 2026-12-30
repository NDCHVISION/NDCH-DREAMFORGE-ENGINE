"""A wide straw hat, woven in code: one spiral braid, flattened, over crown and brim. Original."""
import math,numpy as np
import ext as E
def prof(u):
    """u 0..1 from crown centre to brim edge -> (r,z)"""
    P=[(0,.118),(.035,.120),(.062,.116),(.080,.104),(.088,.085),(.093,.055),(.098,.022),(.103,.004),(.118,-.004),(.150,-.010),(.185,-.012),(.215,-.006),(.232,.002)]
    P=np.array(P); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; d/=d[-1]
    return np.interp(u,d,P[:,0]),np.interp(u,d,P[:,1])
def make(c,name='hat'):
    straw=E.N('straw'); b=straw.b; tc=straw.a('ShaderNodeTexCoord'); n=straw.a('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=160; n.inputs['Detail'].default_value=5; straw.c(tc.outputs['Object'],n.inputs[0]); n2=straw.a('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=9; straw.c(tc.outputs['Object'],n2.inputs[0])
    col=straw.mix(straw.rng(n.outputs[0],.3,.7),(.30,.19,.075,1),(.62,.45,.20,1)); col=straw.mix(straw.rng(n2.outputs[0],.45,.75,0,.55),col,(.16,.095,.04,1)); straw.c(col,b.inputs['Base Color']); b.inputs['Roughness'].default_value=.62
    b.inputs['Transmission Weight'].default_value=0.; b.inputs['Sheen Weight'].default_value=.15
    turns=46; per=150; N=turns*per; u=np.linspace(0.012,1,N); L=np.sqrt(u) if False else u; r,z=prof(L); a=2*math.pi*np.arange(N)/per
    ov=1+.035*np.cos(2*a); lump=.0028*np.sin(a*3+u*9)*np.clip((u-.62)*4,0,1); droop=-.030*np.clip((u-.62)/.38,0,1)**1.6*(np.clip(-np.sin(a),0,1)**1.5)+.012*np.clip((u-.62)/.38,0,1)*np.abs(np.cos(a))**2
    X=r*np.cos(a)/ov*1.0; Y=r*np.sin(a)*ov; Z=z+lump+droop
    P=np.stack([X,Y,Z],1); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]
    # outward surface direction by going one turn on
    Q=np.vstack([P[per:],P[-per:]+(P[-per:]-P[-2*per:-per])]); S=Q-P; w=np.linalg.norm(S,axis=1)[:,None]; S/=np.maximum(w,1e-6); Nn=np.cross(T,S); Nn*=np.sign(Nn[:,2:3]+1e-9)*0+1; Nn/=np.linalg.norm(Nn,axis=1)[:,None]
    V=[];F=[]; m=8
    for s_,(ph,off) in enumerate(((0,0.),(math.pi,0.))):      # two strands plaited over each other
        q=np.arange(N)*2*math.pi/7.5+ph; c0=P+S*(w*.24*np.sin(q)[:,None])+Nn*(.0011*np.cos(2*q)[:,None])
        b0=len(V)
        for i in range(m):
            t=2*math.pi*i/m; V.append(c0+S*(w*.36*math.cos(t))+Nn*(.0011*math.sin(t)))
        VV=np.stack(V[b0:],1).reshape(-1,3); V=V[:b0]+list(VV)
        ii=np.arange(N-1)*m
        for k in range(m): F+=[tuple(x) for x in np.stack([b0+ii+k,b0+ii+m+k,b0+ii+m+(k+1)%m,b0+ii+(k+1)%m],1).tolist()]
    h=E.me(name,V,F,straw,True,c)
    # lining so no light leaks, and the dark ribbon
    e_=np.arange(N-per,N); tb=E.tube(name+'_edge',[tuple(P[i]) for i in e_[::3]],.0036,straw,c,True,3); tb.parent=h
    li=E.lathe(name+'_lin',[(float(a_)*.955+1e-4,float(b_)-.0065) for a_,b_ in zip(*prof(np.linspace(0,.60,30)))],72,E.flat('lin',(.05,.035,.02),.9),c); li.parent=h
    rb=E.flat('ribbon',(.012,.011,.014),.55); rz=np.linspace(.008,.034,5); rr=np.interp(rz,[.004,.022,.055],[.1045,.0995,.0945])+.0022
    rib=E.lathe(name+'_rib',[(float(a_),float(b_)) for a_,b_ in zip(rr,rz)],96,rb,c); rib.parent=h
    li.scale=(1/1.035,1.035,1); rib.scale=(1/1.035*1.012,1.035*1.012,1)
    return h
