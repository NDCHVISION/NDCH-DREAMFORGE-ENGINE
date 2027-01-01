"""Clothes cut from the body they are for, then dropped on it by Blender's cloth solver. A draped garment can be carried back to rest space, so it follows later poses."""
import bpy,bmesh,numpy as np,os,hashlib
from math import *
import figure as F
from figure import BI,BN,FACES
from scipy.spatial import cKDTree
CACHE=os.environ.get('DRAPE',os.path.join(os.path.dirname(os.path.abspath(__file__)),'drapes')); W0=F.RG['bw']; B0=F.RG['bi'].astype(int)
def wsum(names):
    ids=[i for i,n in enumerate(BN) if any(n.startswith(q) for q in names)]; return (W0*np.isin(B0,ids)).sum(1)
ARM=['shoulder01','upperarm','lowerarm','wrist','finger','metacarpal']; HAND=['wrist','finger','metacarpal']; LEG=['upperleg','lowerleg','foot','toe']; HEAD=['neck02','neck03','head','eye']
def frac(b,k,A,B,v):
    a,c=b.h[BI[A+'.'+k]],b.h[BI[B+'.'+k]]; d=c-a; return (v-a)@d/d.dot(d)
def region(b,kind,sleeve=1.,hem=None,neck=.0,leg=1.,top=.115):
    v=b.v0; al,ar=wsum([x for x in ARM]),0; hd=wsum(HEAD); hn=wsum(HAND); lg=wsum(LEG); side=np.where(v[:,0]>0,1,0); hipz=(b.h[BI['upperleg01.L']][2]); m=np.ones(len(v),bool)
    if kind in('coat','shirt'):
        nz=b.h[BI['neck01']]; up=(b.h[BI['neck03']]-nz); up=up/np.linalg.norm(up); m&=((v-nz)@up<neck*b.H/1.7+.035*b.H/1.7)|(al>.3); m&=hd<.6
        for k,s in(('L',v[:,0]>0),('R',v[:,0]<=0)):
            f=frac(b,k,'lowerarm01','wrist',v); fu=frac(b,k,'upperarm01','lowerarm01',v); on=s&(al>.5)
            m&=~(on&((f>sleeve*1.02-0) if sleeve>.0 else (fu>1+sleeve))); m&=~(on&(hn>.55)&(sleeve<1.01))
        m&=v[:,2]>hipz+(-.055 if hem is None else hem)*b.H/1.7
    else:
        m&=(v[:,2]<hipz+top*b.H/1.7)&(al<.2)
        for k,s in(('L',v[:,0]>0),('R',v[:,0]<=0)): m&=~(s&(frac(b,k,'lowerleg01','foot',v)>leg)&(lg>.5))
    return m
def cut(b,kind,ease=.02,smooth=14,skirt=0.,flare=.25,sub=1,slit=0.,level=False,**k):
    """returns rest verts, faces, skin indices, skin weights, boundary flags"""
    m=region(b,kind,**k); fc=FACES[m[FACES].all(1)]; u=b.H/1.7; bm=bmesh.new(); ids=np.unique(fc); mp={i:bm.verts.new(b.v0[i]) for i in ids}
    for f in fc:
        try: bm.faces.new([mp[i] for i in f])
        except ValueError: pass
    # largest connected island only (drops stray eye or mouth pieces)
    seen={};isl=[]
    for v in bm.verts:
        if v in seen: continue
        st=[v];g=[];seen[v]=1
        while st:
            q=st.pop();g.append(q)
            for e in q.link_edges:
                w=e.other_vert(q)
                if w not in seen: seen[w]=1;st.append(w)
        isl.append(g)
    isl.sort(key=len); bmesh.ops.delete(bm,geom=[v for g in isl[:-1] for v in g],context='VERTS'); bm.normal_update()
    if kind!='pants':   # the body's own small rings on the chest would pucker the cloth: merge them out of the pattern
        zc=b.h[BI['upperarm01.L']][2]; ch=[v for v in bm.verts if v.co.y<b.h[BI['spine02']][1]-.03*u and zc-.26*u<v.co.z<zc-.02*u and .03*u<abs(v.co.x)<.16*u and not v.is_boundary]; bmesh.ops.remove_doubles(bm,verts=ch,dist=.017*u); bm.normal_update()
    if skirt:
        zm=min(v.co.z for v in bm.verts); low=[e for e in bm.edges if e.is_boundary and max(v.co.z for v in e.verts)<zm+.16*u and abs(e.verts[0].co.x)<.32*u]
        zl=np.mean([v.co.z for e in low for v in e.verts]); n=max(3,int(skirt/.035)); cur=low
        cx=np.mean([v.co[:] for e in low for v in e.verts],0)
        for i in range(n):
            r=bmesh.ops.extrude_edge_only(bm,edges=cur); nv=[x for x in r['geom'] if isinstance(x,bmesh.types.BMVert)]; cur=[x for x in r['geom'] if isinstance(x,bmesh.types.BMEdge) and all(q in nv for q in x.verts)]
            for v in nv:
                d=np.array([v.co.x-cx[0],v.co.y-cx[1]]); L=np.linalg.norm(d); v.co.x+=d[0]/L*flare*skirt/n; v.co.y+=d[1]/L*flare*skirt/n; v.co.z=(v.co.z if i else zl*.5+v.co.z*.5)-skirt/n
    if slit:
        zt=min(v.co.z for v in bm.verts)+skirt+slit; ed=[e for e in bm.edges if all(abs(v.co.x)<.004*u and v.co.y<0 and v.co.z<zt for v in e.verts)]
        if len(ed)<4:
            bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(1,0,0)); ed=[e for e in bm.edges if all(abs(v.co.x)<1e-4 and v.co.y<b.h[BI['pelvis.L']][1] and v.co.z<zt for v in e.verts)]
        bmesh.ops.split_edges(bm,edges=ed)
    if sub: bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=sub,use_grid_fill=True,smooth=.6)
    bm.normal_update(); bm.verts.ensure_lookup_table()
    for i in range(smooth):
        bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
        bm.normal_update()
    V=np.array([v.co[:] for v in bm.verts]); N=np.array([v.normal[:] for v in bm.verts]); FF=[tuple(v.index for v in f.verts) for f in bm.faces]; bd=np.array([v.is_boundary for v in bm.verts]); bm.free()
    if np.mean(((V-V.mean(0))*N).sum(1))<0: N=-N; FF=[f[::-1] for f in FF]
    t=cKDTree(b.v0); d,i=t.query(V); V=V+N*ease*u
    form=torso(b); t=cKDTree(form)   # stay outside the form
    for _ in range(3):
        d,i=t.query(V); out=((V-form[i])*norms(b)[i]).sum(1); push=np.maximum(0,.010*u-out)*(d<.08*u); V+=norms(b)[i]*push[:,None]
    t=cKDTree(b.v0); d,i=t.query(V,k=6); w=1/(d+.004); w/=w.sum(1,keepdims=True); full=np.zeros((len(V),F.NB)); 
    for q in range(6): np.add.at(full,(np.arange(len(V))[:,None],B0[i[:,q]]),W0[i[:,q]]*w[:,q,None])
    if skirt:
        lz=b.h[BI['upperleg01.L']][2]; s=np.clip((lz-V[:,2])/(.45*u),0,1); r=np.clip(.5+V[:,0]/(.16*u),0,1); leg=np.zeros(F.NB); G=np.zeros_like(full); sl=.95 if slit else .8; G[:,BI['upperleg01.L']]=r*s*sl; G[:,BI['upperleg01.R']]=(1-r)*s*sl; G[:,BI['root']]=1-s*sl; k=V[:,2]<lz; full[k]=G[k]*np.clip((lz-V[k,2])/(.05*u),0,1)[:,None]+full[k]*(1-np.clip((lz-V[k,2])/(.05*u),0,1))[:,None]
    adj=[[] for _ in V]
    for f in FF:
        for a,c in zip(f,f[1:]+f[:1]): adj[a].append(c);adj[c].append(a)
    import scipy.sparse as sp
    I=np.concatenate([np.full(len(a),n) for n,a in enumerate(adj)]); J=np.concatenate([np.array(a,int) for a in adj]); A=sp.csr_matrix((np.ones(len(I)),(I,J)),(len(V),)*2); A=sp.diags(1/np.maximum(1,A.sum(1).A1 if hasattr(A.sum(1),'A1') else np.asarray(A.sum(1)).ravel()))@A
    for _ in range(12): full=.5*full+.5*(A@full)
    if kind!='pants':
        mv=(~bd)[:,None]
        for _ in range(14): V=V+mv*.5*(A@V-V)
        V=V+N*.004*u
        if level:   # an even hem: the cut follows the body's own mesh, which leaves teeth
            from collections import Counter
            ec=Counter(tuple(sorted(e)) for f in FF for e in zip(f,f[1:]+f[:1])); zb=V[bd&(abs(V[:,0])<.26*u)][:,2].min(); on=bd&(V[:,2]<zb+.13*u)&(abs(V[:,0])<.30*u); E_=np.array([e for e,c_ in ec.items() if c_==1 and on[e[0]] and on[e[1]]]); B_=sp.csr_matrix((np.ones(len(E_)*2),(np.r_[E_[:,0],E_[:,1]],np.r_[E_[:,1],E_[:,0]])),(len(V),)*2); dg_=np.asarray(B_.sum(1)).ravel(); ok=dg_>=2; B_=sp.diags(1/np.maximum(1,dg_))@B_
            for _ in range(60): V=V+(ok[:,None]*.5)*(B_@V-V); full=full+(ok[:,None]*.3)*(B_@full-full)
            V[on,2]=V[on,2]*.25+np.median(V[on,2])*.75
            band=(~bd&(V[:,2]<zb+.18*u))[:,None]
            for _ in range(30): V=V+band*.5*(A@V-V)
        if kind=='shirt':   # tucked: the hem goes in under the waistband
            z0=np.percentile(V[bd&(abs(V[:,0])<.2*u)&(V[:,2]<b.h[BI['spine02']][2]),2],50); tk=np.clip((z0+.055*u-V[:,2])/(.045*u),0,1)*(abs(V[:,0])<.24*u); near=np.linalg.norm(V-form[t.query(V)[1]],axis=1)<.06*u; V=V-N*(tk*near)[:,None]*(ease*.85*u+.004*u)
    bi=np.argsort(-full,1)[:,:8]; bw=np.take_along_axis(full,bi,1); bw/=bw.sum(1,keepdims=True); return dict(v=V,f=FF,bi=bi,bw=bw,bd=bd,tuck=tk*near if kind=='shirt' else None)
_n={}
def norms(b):
    if b.name in _n: return _n[b.name]
    me=bpy.data.meshes.new('t'); me.from_pydata(b.v0.tolist(),[],FACES.tolist()); me.update(); n=np.empty(len(b.v0)*3); me.vertices.foreach_get('normal',n) if hasattr(me.vertices[0],'normal') else 0; _n[b.name]=n.reshape(-1,3); bpy.data.meshes.remove(me); return _n[b.name]
_t={}
def torso(b):
    """the body as a tailor's form: chest and back smoothed flat, a little fuller, so cloth hangs instead of clinging"""
    if b.name in _t: return _t[b.name]
    import scipy.sparse as sp
    e=np.vstack([FACES[:,[i,(i+1)%4]] for i in range(4)]); e=np.vstack([e,e[:,::-1]]); n=len(b.v0); A=sp.csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)); A.data[:]=1; d=np.maximum(1,np.asarray(A.sum(1)).ravel()); A=sp.diags(1/d)@A
    m=np.clip((wsum(['spine','clavicle','breast','pelvis'])-.35)/.4,0,1)[:,None]; V=b.v0.copy()
    for _ in range(90): V=V+m*.6*(A@V-V)
    V=V+norms(b)*m*.012*b.H/1.7; _t[b.name]=V; return V
def drape(b,g,frames=40,stiff=8.,mass=.35,shrink=0.,pins=None,col=(),grav=1.,key='',body=True,thick=.006,wind=None):
    """drop garment g on the body as posed now; returns world verts. Cached by content."""
    b.fk(); hs=hashlib.md5(b''.join([np.round(x,3).astype('f4').tobytes() for x in (g['v'],b.R,b.loc,b.Rw,b.h)])+repr((frames,stiff,mass,shrink,grav,thick,wind,key)).encode()).hexdigest()[:12]; os.makedirs(CACHE,exist_ok=True); p=f'{CACHE}/{b.name}_{hs}.npz'
    if os.path.exists(p): return np.load(p)['w'].astype(float)
    sc=bpy.context.scene; keep=sc.frame_current; coll=sc.collection
    P=b.verts(g['v'],g['bi'],g['bw']); me=bpy.data.meshes.new('g'); me.from_pydata(P.tolist(),[],g['f']); o=bpy.data.objects.new('g',me); coll.objects.link(o)
    o.shape_key_add(name='Basis'); rk=o.shape_key_add(name='rest'); rk.data.foreach_set('co',(g['v']*(1-shrink)).astype('f4').ravel()); rk.value=0
    vg=o.vertex_groups.new(name='pin'); pn=g.get('pin'); 
    if pn is None:
        z=g['v'][:,2]; u=b.H/1.7; top=np.linalg.norm(g['v']-b.h[BI['neck01']],axis=1); pn=np.clip(1-(top-.10*u)/(.06*u),0,1) if g.get('kind','coat')=='coat' else np.clip((z-(z.max()-.05*u))/(.03*u),0,1)
    if g.get('kind','coat')=='coat' and g.get('cuffs',True):
        for k in 'LR': a,c=b.h[BI['lowerarm01.'+k]],b.h[BI['wrist.'+k]]; f=(g['v']-a)@(c-a)/((c-a)@(c-a)); s_=(g['v'][:,0]>0)==(k=='L'); near=np.linalg.norm(g['v']-(a+np.outer(f,c-a)),axis=1)<.12*b.H; pn=np.maximum(pn,np.where(s_&near&(f>0)&(abs(g['v'][:,0])>.5*abs(a[0])),np.clip((f-.86)/.08,0,1),0))
    if g.get('tuck') is not None: pn=np.maximum(pn,np.clip(g['tuck']*1.6,0,1))
    for i in np.where(pn>0)[0]: vg.add([int(i)],float(pn[i]),'REPLACE')
    tmp=[o]
    if body:
        bv=b.verts(torso(b),b.bi,b.bw); bm=bpy.data.meshes.new('b'); bm.from_pydata(bv.tolist(),[],FACES.tolist()); bo=bpy.data.objects.new('b',bm); coll.objects.link(bo); bo.modifiers.new('c','COLLISION'); bo.collision.thickness_outer=thick; bo.collision.thickness_inner=.05; bo.collision.cloth_friction=12; bo.collision.damping=.8; tmp.append(bo)
    for V,Fc in col: cm=bpy.data.meshes.new('c'); cm.from_pydata([tuple(map(float,x)) for x in V],[],Fc); co=bpy.data.objects.new('c',cm); coll.objects.link(co); co.modifiers.new('c','COLLISION'); co.collision.thickness_outer=thick; tmp.append(co)
    m=o.modifiers.new('cl','CLOTH'); s=m.settings; s.quality=8; s.mass=mass; s.tension_stiffness=s.compression_stiffness=25; s.shear_stiffness=12; s.bending_stiffness=stiff; s.tension_damping=s.compression_damping=12; s.bending_damping=.8; s.air_damping=2.; s.vertex_group_mass='pin'; s.pin_stiffness=2.; s.rest_shape_key=rk; s.effector_weights.gravity=grav
    c=m.collision_settings; c.collision_quality=4; c.distance_min=thick; c.use_self_collision=False; m.point_cache.frame_start=1; m.point_cache.frame_end=frames
    if wind: fe=bpy.data.objects.new('w',None); coll.objects.link(fe); fe.field.type='WIND' if hasattr(fe.field,'type') else None
    for f in range(1,frames+1): sc.frame_set(f)
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); w=np.empty(len(e.vertices)*3); e.vertices.foreach_get('co',w); w=w.reshape(-1,3).copy()
    for q in tmp: 
        d=q.data; bpy.data.objects.remove(q); bpy.data.meshes.remove(d)
    sc.frame_set(keep); np.savez_compressed(p,w=w.astype('f4')); return w
def rebind(b,g,w):
    """the draped shape, taken back to rest space, so g follows the body from here"""
    h=dict(g); h['v']=b.unskin(w,g['bi'],g['bw']); return h
def cloth_obj(K,name,V,g,m,thick=.004,sub=1):
    o=K.mesh(name,V,g['f'],m,180); a=o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',g['v0' if 'v0' in g else 'v'].astype('f4').ravel())
    if thick: md=o.modifiers.new('s','SOLIDIFY'); md.thickness=thick; md.offset=0
    if sub: sd=o.modifiers.new('d','SUBSURF'); sd.levels=sd.render_levels=sub
    return o
def voxel(V,Fc,size,smooth=6):
    """fuse overlapping parts into one skin"""
    me=bpy.data.meshes.new('v'); me.from_pydata([tuple(map(float,x)) for x in V],[],[tuple(map(int,f)) for f in Fc]); o=bpy.data.objects.new('v',me); bpy.context.scene.collection.objects.link(o)
    m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=size
    if smooth: q=o.modifiers.new('s','SMOOTH'); q.iterations=smooth; q.factor=.5
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); W=np.empty(len(e.vertices)*3); e.vertices.foreach_get('co',W); F_=[tuple(p.vertices) for p in e.polygons]; W=W.reshape(-1,3).copy(); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return W,F_
def loft(secs):
    """closed rings (n,3) -> verts, faces, capped"""
    n=len(secs[0]); V=np.vstack(secs); k=len(secs); return V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(k-1) for j in range(n)]+[tuple(range(n))[::-1],tuple((k-1)*n+j for j in range(n))]
def boots(K,b,m,sole=None,shaft=.55,name='boot',laces=None):
    """work boots built round the posed feet: a last, a shaft, a welted sole with a heel"""
    out=[]; u=b.H/1.7; q=np.linspace(0,2*pi,28,endpoint=False)
    for k in 'LR':
        ft=(wsum(['foot','toe'])>.5)&((b.v0[:,0]>0)==(k=='L')); lg=(wsum(['lowerleg'])>.4)&((b.v0[:,0]>0)==(k=='L')); f=frac(b,k,'lowerleg01','foot',b.v0); P=b.v0[ft]; y0,y1=P[:,1].min(),P[:,1].max(); S=[]; top=[]
        for t in np.r_[np.linspace(0,.78,10),.84,.89,.93,.96,.985,1.]:
            y=y1+(y0-y1)*t; s=P[abs(P[:,1]-y)<.014*u]; s=s if len(s)>5 else P[np.argsort(abs(P[:,1]-y))[:12]]; x0,x1=s[:,0].min(),s[:,0].max(); zt=min(s[:,2].max(),.095*u); e=max(.30,sqrt(max(0,1-((t-.78)/.232)**2)))**.8 if t>.78 else (.86 if t<.05 else 1.); cx=(x0+x1)/2; w=((x1-x0)/2+.007*u)*e; zt=max(zt+.007*u,.040*u) if t<.98 else .032*u
            yy=y-(.022*u*t if t>.5 else 0)+(.008*u if t<.05 else 0); C_=np.cos(q);S_=np.sin(q); S.append(np.c_[cx+w*np.sign(C_)*abs(C_)**.75,np.full(28,yy),np.maximum(.0,(zt*.5)+(zt*.5)*np.sign(S_)*abs(S_)**.8)]); top.append((cx,yy,zt,w))
        A,Fa=loft(S); R=b.v0[lg]; fr=f[lg]; T=[]; h0,h1=b.h[BI['lowerleg01.'+k]],b.h[BI['foot.'+k]]
        for t in np.linspace(shaft,1.02,9):
            s=R[abs(fr-t)<.05]; s=s if len(s)>7 else R[np.argsort(abs(fr-t))[:14]]; c=s.mean(0); r=np.percentile(np.linalg.norm((s-c)[:,:2],axis=1),70)+.010*u; T.append(np.c_[c[0]+r*np.cos(q),c[1]+r*1.06*np.sin(q),np.full(28,c[2])])
        c=T[-1].mean(0); T.append(np.c_[c[0]+.040*u*np.cos(q),c[1]-.012*u+.052*u*np.sin(q),np.full(28,.035*u)]); B,Fb=loft(T); V,Fc=voxel(np.vstack([A,B]),Fa+[tuple(i+len(A) for i in g) for g in Fb],.0055*u,7)
        crease=np.exp(-((V[:,1]-(y0+.32*(y1-y0)))/(.016*u))**2)*np.clip((V[:,2]-.03*u)/(.02*u),0,1); V[:,2]-=crease*.003*u*(1+np.sin(V[:,0]*300/u)*.4)
        an=np.exp(-((V[:,2]-.125*u)/(.012*u))**2)+.8*np.exp(-((V[:,2]-.155*u)/(.010*u))**2); c=np.array([h1[0],h1[1]+.01*u]); d=V[:,:2]-c; V[:,:2]+=d*(an*.10*(1+.5*np.sin(V[:,0]*160/u+V[:,1]*90/u)))[:,None]
        i=BI['foot.'+k]; j=BI['lowerleg02.'+k]; w=np.clip((V[:,2]-h1[2]*.75)/(.055*u),0,1)[:,None]; W=s_carry(b,i,V)*(1-w)+s_carry(b,j,V)*w; o=K.mesh(name+k,W,Fc,m,180); sd=o.modifiers.new('d','SUBSURF'); sd.levels=sd.render_levels=1; out.append(o)
        L=np.array([(x+w_,y) for x,y,z,w_ in top]+[(x-w_,y) for x,y,z,w_ in top][::-1]); tt=np.linspace(0,len(L),120,endpoint=False); H=np.array([L[int(z)%len(L)]*(1-z%1)+L[(int(z)+1)%len(L)]*(z%1) for z in tt])
        for _ in range(6): H=(np.roll(H,1,0)+H*2+np.roll(H,-1,0))/4
        cc=H.mean(0); H=cc+(H-cc)*1.04; n=len(H); rg=lambda s,z:np.c_[cc+(H-cc)*s,np.full(n,z*u)]
        VV,FF=loft([rg(1.0,.012),rg(1.015,.008),rg(1.015,-.004),rg(.99,-.008)]); out.append(K.mesh('sole'+k,s_carry(b,i,VV),FF,sole or m,40)); hy=y1-.082*u; h_=H[H[:,1]>hy]; h_=h_[np.argsort(np.arctan2(h_[:,0]-h_[:,0].mean(),h_[:,1]-hy+.004*u))]; m_=h_.mean(0); hq=[]   # a stacked heel: the back of the sole's own outline, closed by a straight breast
        for z,s in ((.002,.99),(-.0295,.97),(-.030,.94)): X=m_+(h_-m_)*s; fr_=np.linspace(X[-1],X[0],8)[1:-1]; X=np.vstack([X,fr_]); hq.append(np.c_[X,np.full(len(X),z*u)])
        VV,FF=loft(hq); out.append(K.mesh('heel'+k,s_carry(b,i,VV),FF,sole or m,40))
        if laces:
            for z in np.linspace(.25,.62,5):
                a=min(range(len(top)),key=lambda q_:abs((y1-top[q_][1])/(y1-y0)-z)); X=np.array(top[a]); 
                for s in(-1,1): out.append(K.tube('lace',s_carry(b,i,np.array([(X[0]+s*.018*u,X[1]+.004*u,X[2]+.004*u),(X[0],X[1]-.004*u,X[2]+.009*u),(X[0]-s*.018*u,X[1]-.012*u,X[2]+.003*u)])),.0022*u,laces))
    return out
SOLE=.030   # heel height at 1.7 m: lift a booted body by this
def hair(K,b,m,vol=.014,line=.0,back=.0,sub=2,noise=.006,scale=90,bun=None,seed=1,fine=.0022):
    """close hair as a skin over the scalp, broken up by noise; line raises the hairline"""
    v=b.v0; u=b.H/1.7; hd=wsum(['head'])>.5; hc=b.h[BI['head']]; top=v[hd][:,2].max(); c=np.array([0,hc[1]+.0,top-.105*u]); d=(v-c)/u; s=d[:,2]*.80+d[:,1]*.62-(.020+line)+np.where(d[:,1]>.03,.055+back,0)-np.where((abs(d[:,0])>.055)&(d[:,1]<.03),.012,0); on=hd&(s>0); fc=FACES[on[FACES].all(1)]; ids=np.unique(fc); mp=-np.ones(len(v),int); mp[ids]=np.arange(len(ids)); n=norms(b)[ids]; e=np.clip(s[ids]/.03,0,1)
    V=v[ids]+n*(.002+vol*e**.7)[:,None]*u; o=K.mesh('hair',b.verts(V,b.bi[ids],b.bw[ids]),mp[fc],m,180); sd=o.modifiers.new('d','SUBSURF'); sd.levels=sd.render_levels=sub+1
    if noise:
        t=bpy.data.textures.new('hn','CLOUDS'); t.noise_scale=1/scale; t.noise_depth=3; q=o.modifiers.new('n','DISPLACE'); q.texture=t; q.strength=noise*2*u; q.mid_level=.5; q.texture_coords='GLOBAL'
        t2=bpy.data.textures.new('hf','VORONOI'); t2.noise_scale=.0055*u; q=o.modifiers.new('n2','DISPLACE'); q.texture=t2; q.strength=-fine*2*u; q.mid_level=.3; q.texture_coords='GLOBAL'
    return o
def coils(K,b,m,N=26000,L=.022,r=.0022,line=.0,seed=1,wire=.00009,puffs=(),skip=None,rest=False):
    """tight coiled hair, strand by strand, thinning out at the hairline. For portraits: still people only. puffs = [(centre in rest space, radius)]"""
    v=b.v0; u=b.H/1.7; n=norms(b); rg=np.random.default_rng(seed); hd=wsum(['head'])>.5; hc=b.h[BI['head']]; top=v[hd][:,2].max(); c=np.array([0,hc[1],top-.105*u]); T=np.vstack([FACES[:,[0,1,2]],FACES[:,[0,2,3]]]) if FACES.shape[1]==4 else FACES; T=T[hd[T].all(1)]; A=v[T]; ar=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1); k=rg.choice(len(T),N*3,p=ar/ar.sum()); w=rg.dirichlet((1,1,1),N*3); P=(A[k]*w[...,None]).sum(1); Q=(n[T[k]]*w[...,None]).sum(1); Q/=np.linalg.norm(Q,axis=1)[:,None]
    d=(P-c)/u; s=d[:,2]*.80+d[:,1]*.62-(.020+line)+np.where(d[:,1]>.03,.055,0)*np.clip((d[:,1]-.0)/.05,0,1); ear=(abs(d[:,0])>.058)&(abs(d[:,1]-.012)<.026)&(d[:,2]<-.005); s=s+.0035*np.sin(d[:,0]*160)+rg.normal(size=len(P))*.0035; e=np.clip(s/.020,0,1); on=(rg.uniform(size=len(P))<e**.6)&(s>0)&~ear
    if skip is not None: on&=~skip(P)
    P,Q,e=P[on][:N],Q[on][:N],e[on][:N]
    g=np.eye(3) if rest else b.G[BI['head']]; hp=np.zeros(3) if rest else b.P[BI['head']]; W=hp+(P-hc)@g.T; D_=Q@g.T; S=[(W,D_,L*u*(.35+.65*e))]
    for cc,R in puffs:
        q=rg.normal(size=(int(N*.55),3)); q/=np.linalg.norm(q,axis=1)[:,None]; rr=R*(1+.05*np.sin(q[:,0]*9+q[:,2]*7)); S.append((hp+(np.asarray(cc)+q*(rr*.70)[:,None]-hc)@g.T,q@g.T,R*.42*np.ones(len(q))))
    W=np.vstack([x[0] for x in S]); D_=np.vstack([x[1] for x in S]); LL=np.concatenate([x[2] for x in S]); M_=len(W); K_=30; LL=LL*rg.uniform(.7,1.1,M_); D_=D_+rg.normal(size=(M_,3))*.28; D_/=np.linalg.norm(D_,axis=1)[:,None]; a=np.cross(D_,rg.normal(size=(M_,3))); a/=np.linalg.norm(a,axis=1)[:,None]; bb=np.cross(D_,a); t=np.linspace(0,1,K_); ph=rg.uniform(0,2*pi,M_)[:,None]+t[None]*2*pi*rg.uniform(2.6,3.8,M_)[:,None]*rg.choice([-1,1],M_)[:,None]; ra=(r*u*rg.uniform(.6,1.3,M_))[:,None]*np.clip(t*5,0,1)[None]
    X=W[:,None]+D_[:,None]*(LL[:,None]*t[None])[...,None]+a[:,None]*(ra*np.cos(ph))[...,None]+bb[:,None]*(ra*np.sin(ph))[...,None]
    cu=bpy.data.hair_curves.new('coils'); cu.add_curves([K_]*M_); cu.points.foreach_set('position',X.astype('f4').ravel()); cu.points.foreach_set('radius',np.tile(np.linspace(1.,.45,K_)*wire*u,M_).astype('f4')); o=bpy.data.objects.new('coils',cu); cu.materials.append(m); bpy.context.scene.collection.objects.link(o); return o
def s_carry(b,i,V): return b.P[i]+(np.array(V)-b.h[i])@b.G[i].T
def eyes(K,b,o,iris=(.09,.045,.02),brow=(.012,.008,.006),look=(0,0),lash=True,browm=None):
    """give the eyeballs already in mesh o an iris, a pupil and a wet surface; add brows and upper lashes. look = degrees (to her left, up). Call before any vertices are dropped."""
    u=b.H/1.7; out=[]; R=.0152*u
    P=np.zeros((len(b.v0),3)); on=np.zeros(len(b.v0),bool); ew=(W0*np.isin(B0,[BI['eye.L']])).sum(1)>.5; ue=u   # a small child's eyes are nearly full size in a small face: measure them
    if ew.any():
        rr_=np.percentile(np.linalg.norm(b.v0[ew]-b.h[BI['eye.L']],axis=1),60)
        if rr_>R*(1.02 if len(b.fn)>18 else 1.10): R=rr_; ue=R/.0152
    for k in 'LR':
        c=b.h[BI['eye.'+k]]; near=np.linalg.norm(b.v0-c,axis=1); q=(near<R*1.035)&((W0*np.isin(B0,[BI['eye.'+k]])).sum(1)>.5 if ((W0*np.isin(B0,[BI['eye.'+k]])).sum(1)>.5).any() else (near<R*1.01)); on|=q; T=(F.rot((0,0,1),radians(look[0]))@F.rot((1,0,0),radians(-look[1]))).T; P[q]=(b.v0[q]-c)@T.T
    at=o.data.attributes.new('eyep','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',(P/ue).astype('f4').ravel())
    def em(t):
        p=t.a('Attribute',attribute_name='eyep').outputs['Vector']; x=t.xyz(p); r=t.m('SQRT',t.add(t.mul(x[0],x[0]),t.mul(x[2],x[2]))); an=t.m('ARCTAN2',x[0],x[2]); fi=t.noise(t.a('CombineXYZ',{'X':t.mul(an,5.),'Y':t.mul(r,260.),'Z':0.}).outputs[0],1.6,4); ir=t.mix(fi,tuple(c*.4 for c in iris),tuple(min(1,c*2.4) for c in iris)); ir=t.mix(t.ramp(r,.0052,.0062),ir,tuple(c*.15 for c in iris))
        c=t.mix(t.ramp(r,.0067,.0061),t.mix(t.ramp(t.noise(p,500.,3),.45,.85),(.56,.50,.46),(.50,.30,.25)),t.mix(t.ramp(r,.0029,.0025),ir,(.002,.002,.002))); return dict(col=c,ro=.22,coat=1.,cr=.02,spec=.5)
    o.data.materials.append(K.mat('eye_'+b.name,em)); mi=np.zeros(len(o.data.polygons),int); mi[on[FACES].all(1)]=len(o.data.materials)-1; o.data.polygons.foreach_set('material_index',mi)
    v=b.v0
    bm=browm or K.mat('brow',col=brow,ro=.6,sh=.2); rng=np.random.default_rng(4); t_=cKDTree(v); N=norms(b); VV=[];FF=[]
    ez=(b.h[BI['eye.L']]+b.h[BI['eye.R']])/2; hf=v+0; bl=getattr(b,'browlen',1)   # shorter hair, lying flat, for close stills
    def stick(p,d,L,w):
        dd,q=t_.query(p); q0=p-N[q]*N[q].dot(p-v[q])+N[q]*.0009*u; a=q0; L=L*bl; e=a+d*L+N[q]*L*(.28 if bl==1 else .07); sd=nrm_(np.cross(d,N[q]))*w; n=len(VV); VV.extend([a-sd,a+sd,e]); FF.append((n,n+1,n+2))
    for s in(1,-1):
        fine=getattr(b,'browfine',0)
        for _ in range(1100 if fine else 380):
            t=rng.random(); x=s*(.013+.040*t)*u if ue==u else s*abs(b.h[BI['eye.L']][0])*(.52+1.0*t); z=ez[2]+(.0205+.0058*sin(pi*min(1,t*.9+.05))-.004*t)*ue+float(np.clip(rng.normal(),-1.5,1.5) if len(b.fn)>18 else rng.normal())*(.0021 if fine else .0017)*u*(1.15-t*.8); p=np.array([x,ez[1]-.02*u+.012*u*t*t,z]); stick(p,nrm_(np.array([s*(.35+.6*t),0,.75*(1-t)-.12])),.0085*u*rng.uniform(.6,1.1),(.00013 if fine else .00042)*u)
        if lash:
            c=b.h[BI['eye.'+('L' if s>0 else 'R')]]
            for _ in range(44): a=rng.uniform(-1,1); p=c+np.array([a*.0135,-.018,.0056*(1-a*a*.75)])*ue; stick(p,nrm_(np.array([a*.5,-1.,.45])),.0038*u,.00013*u)
    VV=np.array(VV); base=np.zeros_like(VV); 
    dq,iq=t_.query(VV); w=b.verts(VV,b.bi[iq],b.bw[iq]); 
    if b.fw:
        off=sum((b.f[b.fn.index(q)].astype(float)*a for n_,a in b.fw.items() for q in ([n_] if n_ in b.fn else [n_+'Left',n_+'Right'])),np.zeros_like(v)); w=w+np.einsum('ij,nj->ni',b.G[BI['head']],off[iq])
    out.append(K.mesh('brows',w,FF,bm)); return out
def nrm_(v): v=np.array(v,float); return v/(np.linalg.norm(v)+1e-12)
def collar(K,b,g,w,m,h=.045,flare=.10,fall=0.,thick=.004,gap=.0,wide=0.):
    """a collar grown from the garment's own neck edge, so it always sits where the cloth ends"""
    u=b.H/1.7; n0=b.h[BI['neck01']]; idx=np.where(g['bd']&(np.linalg.norm(g['v']-n0,axis=1)<.16*u))[0]; r=g['v'][idx]-n0; a=np.arctan2(r[:,0],-r[:,1]); o=np.argsort(a); L=w[idx][o]; a=a[o]; n=len(L); ax_=nrm_(b.j('head')-b.j('neck01')); c=L.mean(0)
    for _ in range(3): L=(np.roll(L,1,0)+2*L+np.roll(L,-1,0))/4
    if gap: k=abs(a)>gap; L=L[k]; a=a[k]; n=len(L); s=np.argsort((a+2*pi)%(2*pi)); L=L[s]
    rad=L-c; rad-=np.outer(rad@ax_,ax_); rad/=np.linalg.norm(rad,axis=1)[:,None]; R=[L-ax_*.006*u,L+ax_*h*.35*u/1.]; 
    H=[(-.12,-.02),(.35,-.05),(.75,.0),(1.,flare)]; 
    if fall: H+=[(1.02,flare+.18),(.75,flare+.42),(1-fall,flare+.55)]
    H=[(z,q+wide*min(1.,max(0,z+.12)/.4)) for z,q in H]   # stands off a turned neck
    V=np.vstack([L+ax_*h*z*u+rad*h*q*u for z,q in H]); k=len(H); ob=K.mesh('collar',V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(k-1) for j in range(n if not gap else n-1)],m,180); md=ob.modifiers.new('s','SOLIDIFY'); md.thickness=thick; sd=ob.modifiers.new('d','SUBSURF'); sd.levels=sd.render_levels=2; return ob

def belt(K,b,g,w,m,h=.036,out=.006,buckle=None):
    """a waistband on the trousers' own top edge, so shirt and trousers meet behind it"""
    u=b.H/1.7; idx=np.where(g['bd']&(g['v'][:,2]>g['v'][:,2].max()-.10*u))[0]; c0=g['v'][idx].mean(0); r=g['v'][idx]-c0; a=np.arctan2(r[:,0],-r[:,1]); o=np.argsort(a); a=a[o]; L=w[idx][o]; t=np.linspace(-pi,pi,72,endpoint=False); L=np.stack([np.interp(t,np.r_[a-2*pi,a,a+2*pi],np.tile(L[:,i],3)) for i in range(3)],1)
    for _ in range(8): L=(np.roll(L,1,0)+2*L+np.roll(L,-1,0))/4
    ax_=nrm_(b.G[BI['spine05']]@np.array([0,0,1.])); c=L.mean(0); rad=L-c; rad-=np.outer(rad@ax_,ax_); rad/=np.linalg.norm(rad,axis=1)[:,None]; n=72
    V=np.vstack([L+rad*q*u+ax_*z*h*u for q,z in ((.002,-.75),(out,-.70),(out+.001,-.1),(out,.45),(.001,.50),(-.006,.4))]); o=K.mesh('belt',V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(5) for j in range(n)],m,50); return o
