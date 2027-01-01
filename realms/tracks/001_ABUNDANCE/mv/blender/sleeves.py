"""sleeves.py: a wool sleeve is cut to the arm and it creases. Slim the rest sleeves, give them enough mesh to fold, then crease them by how far the elbow and shoulder bend."""
import bpy,math,bmesh,numpy as np,keeper as K
P=K.P; ST=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def wts(o):
    n=len(o.data.vertices); g={q.index:q.name for q in o.vertex_groups}; W={}
    for v in o.data.vertices:
        for q in v.groups: W.setdefault(g[q.group],np.zeros(n))[v.index]=q.weight
    return lambda k:W.get(P+k,np.zeros(n))
def slim(rig):
    B=rig.data.bones
    for nm in('coat','cuff'):
        o=bpy.data.objects.get(nm)
        if not o: continue
        w=wts(o); X=np.array([v.co for v in o.data.vertices])
        for s in('Left','Right'):
            h=[np.array(B[P+s+k].head_local) for k in('Arm','ForeArm','Hand')]; wa=np.clip(w(s+'Arm')+w(s+'ForeArm')+w(s+'Hand'),0,1); sd=X[:,0]*(1 if s=='Left' else -1)>0
            d=h[2]-h[0]; L=np.linalg.norm(d); d/=L; u=(X-h[0])@d; e=(h[1]-h[0])@d; ax=np.where((u<e)[:,None],h[0]+(h[1]-h[0])*(u/e)[:,None],h[1]+(h[2]-h[1])*((u-e)/(L-e))[:,None]); r=X-ax; r-=(r@d)[:,None]*d; f=np.interp(u/L,[-.05,.10,.30,.52,.80,1.05],[1.,.93,.83,.82,.80,.80]); k=(1+(f-1)*wa)*sd+(1-sd); X=X+r*(k-1)[:,None]
        for v,c in zip(o.data.vertices,X): v.co=c
        if nm=='coat':
            hem(o,B)
            bm=bmesh.new(); bm.from_mesh(o.data); w=wts(o); q=np.maximum(w('LeftArm')+w('LeftForeArm'),w('RightArm')+w('RightForeArm')); bm.verts.ensure_lookup_table(); ed=[e for e in bm.edges if all(q[v.index]>.45 for v in e.verts)]; n0=len(bm.verts); bmesh.ops.subdivide_edges(bm,edges=ed,cuts=1,smooth=.6,use_grid_fill=True); bm.to_mesh(o.data); print('sleeves: verts',n0,'->',len(bm.verts)); bm.free(); hem(o,B); o.data.shade_smooth()
        o.data.update()
def hem(o,B):
    """a cuff is cut straight: the sleeve ends in one clean ring at the wrist, and it belongs to the forearm, so a bent wrist cannot flare it"""
    me=o.data; cnt={}
    for p in me.polygons:
        for k in p.edge_keys: cnt[k]=cnt.get(k,0)+1
    bd={i for k,c in cnt.items() if c==1 for i in k}; X=np.array([v.co for v in me.vertices])
    for s in('Left','Right'):
        h=[np.array(B[P+s+k].head_local) for k in('ForeArm','Hand')]; d=h[1]-h[0]; L=np.linalg.norm(d); d/=L; u=(X-h[0])@d; r=X-h[0]-np.outer(u,d); R=np.linalg.norm(r,axis=1); sd=X[:,0]*(1 if s=='Left' else -1)>0
        ring=[i for i in bd if sd[i] and u[i]>L*.7 and R[i]<.16]; near=np.where(sd&(u>L*.55)&(R<.16))[0]; e1=np.cross(d,[0,1,0]); e1/=np.linalg.norm(e1); e2=np.cross(d,e1); um=u[near].max(); u0=L*.55; ue=L*1.0; rm=np.median(R[ring]); print('cuff',s,len(ring),'points; was uneven by mm',round(float(np.ptp(u[ring]))*1000),'radius mm',round(float(R[ring].min())*1000),round(float(R[ring].max())*1000))
        lo=np.median(u[ring])
        for i in near:
            t=np.clip((u[i]-u0)/(lo-u0),0,1); k=ST(.35,1.,t); un=u0+(ue-u0)*t if i not in ring else ue; X[i]=h[0]+d*un+(r[i]/max(R[i],1e-6))*(R[i]*(1-k)+rm*k)
        fa=o.vertex_groups[P+s+'ForeArm']; hg={g.index for g in o.vertex_groups if g.name.startswith(P+s+'Hand')}
        for i in near:
            v=me.vertices[int(i)]; w=sum(g.weight for g in v.groups if g.group in hg)
            if w>0:
                f0=sum(g.weight for g in v.groups if g.group==fa.index); [o.vertex_groups[q].remove([int(i)]) for q in [g.group for g in v.groups if g.group in hg]]; fa.add([int(i)],min(1.,f0+w),'REPLACE')
    for v,c in zip(me.vertices,X): v.co=c
    me.update()
def crease(RAW,rig,coat):
    """RAW frames in the rig's own space. Folds sit on the cloth (same place every frame) and deepen as the joint closes"""
    sc=bpy.context.scene; w=wts(coat); B=rig.data.bones; pb=rig.pose.bones; X0=np.array([v.co for v in coat.data.vertices]); E=np.array([e.vertices[:] for e in coat.data.edges]); T=[]; coat.data.calc_loop_triangles(); T=np.array([t.vertices[:] for t in coat.data.loop_triangles]); pre=[]
    for s in('Left','Right'):
        h=[np.array(B[P+s+k].head_local) for k in('Arm','ForeArm','Hand')]; wa=np.clip(w(s+'Arm')+w(s+'ForeArm'),0,1); ws=np.clip(w(s+'Arm')*1.2+w(s+'Shoulder'),0,1); d=(h[2]-h[0]); L=np.linalg.norm(d); d/=L; e=(h[1]-h[0])@d; u=(X0-h[0])@d-e; ax=h[0]+np.outer(u+e,d); r=X0-ax; ph=np.arctan2(r[:,2],r[:,1]); pre.append((s,wa,ws,u,ph,e))
    mx=0
    for f in range(len(RAW)):
        sc.frame_set(f+1); X=RAW[f]; N=np.zeros_like(X); fn=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]); [np.add.at(N,T[:,i],fn) for i in range(3)]; N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]; D=np.zeros(len(X))
        for s,wa,ws,u,ph,e in pre:
            a,b,c=[np.array(pb[P+s+k].head) for k in('Arm','ForeArm','Hand')]; ab=(b-a)/np.linalg.norm(b-a); bc=(c-b)/np.linalg.norm(c-b); fl=math.acos(np.clip(ab@bc,-1,1)); k=ST(.25,1.7,fl); inn=(bc-ab); inn/=max(1e-6,np.linalg.norm(inn)); ii=ST(-.5,.8,N@inn); up=ST(-.35,.75,ab[2]+.35)
            near=np.exp(-(u/.085)**2); bow=.045*np.cos(ph*1.0)
            D+=wa*near*k*(.0085*(.30+.9*ii))*np.sin(2*math.pi*(u+bow*.35)/.036+1.1*np.sin(2*ph))
            D-=wa*np.exp(-(u/.035)**2)*k*ii*.010
            run=np.exp(-((u+.12)/.10)**2)+np.exp(-((u-.13)/.09)**2); D+=wa*run*(.0030+.0025*k)*np.sin(2*math.pi*u/.062+2*ph+1.4*np.sin(ph*3+u*30))
            pit=np.exp(-((u+e-.02)/.085)**2); D+=ws*pit*(.0035+.0065*up)*np.sin(2*math.pi*(u+e)/.047+1.5*np.sin(ph+.6))
        mx=max(mx,np.abs(D).max()); RAW[f]=(X+N*D[:,None]).astype(np.float32)
    print('creases up to mm',round(mx*1000,1)); return RAW
