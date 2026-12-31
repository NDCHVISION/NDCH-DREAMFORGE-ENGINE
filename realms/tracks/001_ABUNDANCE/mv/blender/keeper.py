"""The keeper: MPFB body, wool coat with a simulated skirt, cap, trousers, rubber boots, hurricane lantern. Motion: Mixamo clips retargeted (never committed)."""
import bpy,bmesh,math,sys,os
import numpy as np
from mathutils import Vector,Matrix,Quaternion
import ext as E
from ext import N,A,tex,me,link
P='mixamorig:'
def ids(o,name,thr=.5):
    g=o.vertex_groups[name].index; return np.array([any(x.group==g and x.weight>thr for x in v.groups) for v in o.data.vertices])
def bonew(o):
    """dominant bone per vertex"""
    nm={g.index:g.name for g in o.vertex_groups if g.name.startswith(P)}; return [max(((x.weight,nm[x.group]) for x in v.groups if x.group in nm),default=(0,''))[1].replace(P,'') for v in o.data.vertices]
def cloth_mat(name,tn,sc,tint,val,fold=6.,nstr=1.):
    k=tex(name,tn,sc,tint=tint,val=val,sat=.25,nstr=nstr,rough=.92,coord='UV' if 0 else 'Object')
    b0=k.b.inputs['Normal'].links[0].from_node; tc=k.a('ShaderNodeTexCoord'); mp=k.a('ShaderNodeMapping'); mp.inputs[3].default_value=(1,1,.55); nz=k.a('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=fold; nz.inputs['Detail'].default_value=3; nz.inputs['Distortion'].default_value=1.2; k.c(tc.outputs['Object'],mp.inputs[0]); k.c(mp.outputs[0],nz.inputs[0]); b2=k.a('ShaderNodeBump'); b2.inputs['Strength'].default_value=.55; b2.inputs['Distance'].default_value=.035; k.c(nz.outputs[0],b2.inputs['Height']); k.c(b2.outputs[0],b0.inputs['Normal'])
    
    if name=='K_wool':
        sx=k.a('ShaderNodeSeparateXYZ'); k.c(tc.outputs['Object'],sx.inputs[0]); fr=k.math('LESS_THAN',sx.outputs[1],-.02); e1=k.rng(sx.outputs[0],.098,.104); ln=k.math('MULTIPLY',fr,e1); st=k.math('MULTIPLY',k.math('LESS_THAN',k.math('ABSOLUTE',k.math('SUBTRACT',sx.outputs[0],.090)),.0016),k.math('GREATER_THAN',k.math('FRACT',k.math('MULTIPLY',sx.outputs[2],70.)),.4)); bk=k.math('MULTIPLY',k.math('GREATER_THAN',sx.outputs[1],.02),k.math('LESS_THAN',k.math('ABSOLUTE',sx.outputs[0]),.0022)); hh=k.math('SUBTRACT',k.math('MULTIPLY',ln,-1.),k.math('ADD',k.math('MULTIPLY',st,.35),k.math('MULTIPLY',bk,.5))); b3=k.a('ShaderNodeBump'); b3.inputs['Strength'].default_value=1.; b3.inputs['Distance'].default_value=.004; k.c(hh,b3.inputs['Height']); k.c(b2.outputs[0],b3.inputs['Normal']); k.c(b3.outputs[0],b0.inputs['Normal'])
    k.b.inputs['Sheen Weight'].default_value=.35; k.b.inputs['Sheen Roughness'].default_value=.5; return k
def shell(body,keepmask,name,off,smooth,mat,c,wmap=None):
    """clothing shell from the body surface: smoothed, then pushed out"""
    m=body.data; co=np.array([v.co for v in m.vertices]); idx=-np.ones(len(co),int); fs=[tuple(p.vertices) for p in m.polygons if all(keepmask[i] for i in p.vertices)]
    use=sorted({i for f in fs for i in f}); idx[use]=np.arange(len(use)); Q=co[use].copy(); F=[tuple(int(idx[i]) for i in f) for f in fs]
    nb=[set() for _ in use]; ec={}
    for f in F:
        for a,b in zip(f,f[1:]+f[:1]): nb[a].add(b); nb[b].add(a); ec[(min(a,b),max(a,b))]=ec.get((min(a,b),max(a,b)),0)+1
    o=me(name,Q,F,None,True,c); no=np.array([v.normal for v in o.data.vertices]); O=off(Q) if callable(off) else off; Q=Q+no*np.reshape(O,(-1,1))
    bd={i for e,k in ec.items() if k==1 for i in e}
    for it in range(smooth):
        R=np.array([np.mean([Q[j] for j in (nb[i]&bd if i in bd else nb[i])],0) if nb[i] else Q[i] for i in range(len(Q))]); Q=Q+.55*(R-Q)
        if it%2: 
            R=np.array([np.mean([Q[j] for j in (nb[i]&bd if i in bd else nb[i])],0) if nb[i] else Q[i] for i in range(len(Q))]); Q=Q-.42*(R-Q)
    for v,q in zip(o.data.vertices,Q): v.co=q
    for g in body.vertex_groups:
        if g.name.startswith(P): o.vertex_groups.new(name=g.name)
    nm={g.index:g.name for g in body.vertex_groups if g.name.startswith(P)}
    for k,i in enumerate(use):
        for x in m.vertices[i].groups:
            if x.group in nm: o.vertex_groups[nm[x.group]].add([k],x.weight,'REPLACE')
    o.data.materials.append(mat.m); return o
def make(c):
    with bpy.data.libraries.load(E.ROOT+'/human.blend') as (a,b): b.objects=list(a.objects)
    body=[o for o in b.objects if o.type=='MESH'][0]; rig=[o for o in b.objects if o.type=='ARMATURE'][0]
    for o in b.objects: link(o,c)
    # bake shape keys
    dg=bpy.context.evaluated_depsgraph_get(); mk=body.shape_key_add(name='mix',from_mix=True); co=np.array([v.co for v in mk.data]); body.shape_key_clear()
    for v,q in zip(body.data.vertices,co): v.co=q
    hz_=max(v.co.z for v in body.data.vertices if abs(v.co.x)<.12 and v.co.z<2.2)
    for v in body.data.vertices:
        if v.co.z>hz_-.24 and abs(v.co.x)>.074: v.co.x=math.copysign(.074+(abs(v.co.x)-.074)*.22,v.co.x)
    body.data.update(); co=np.array([v.co for v in body.data.vertices]); bone=np.array(bonew(body)); isb=ids(body,'body'); z=co[:,2]; H=z[isb].max(); ar=rig.data.bones
    # --- skin, eyes
    sk=N('K_skin'); b=sk.b; tc=sk.a('ShaderNodeTexCoord'); n1=sk.a('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=14; n1.inputs['Detail'].default_value=6; sk.c(tc.outputs['Object'],n1.inputs[0]); sk.c(sk.mix(sk.rng(n1.outputs[0],.3,.7),(.105,.052,.030,1),(.165,.085,.050,1)),b.inputs['Base Color']); b.inputs['Roughness'].default_value=.52; bx=sk.b.inputs['Base Color'].links[0].from_socket; sp_=sk.a('ShaderNodeSeparateXYZ'); sk.c(tc.outputs['Object'],sp_.inputs[0]); hz0=float(H); bn=sk.a('ShaderNodeTexNoise'); bn.inputs['Scale'].default_value=260; bn.inputs['Detail'].default_value=2; sk.c(tc.outputs['Object'],bn.inputs[0]); be=sk.math('MULTIPLY',sk.rng(sp_.outputs[2],hz0-.150,hz0-.178),sk.rng(sp_.outputs[1],.035,-.005)); be=sk.math('MULTIPLY',be,sk.rng(bn.outputs[0],.36,.60,.45,1.)); sk.c(sk.mix(sk.math('MULTIPLY',be,.86),bx,(.014,.010,.008,1)),b.inputs['Base Color']); b.inputs['Subsurface Weight'].default_value=.12; b.inputs['Subsurface Radius'].default_value=(.02,.008,.004); b.inputs['Coat Weight'].default_value=.08
    pv=sk.a('ShaderNodeTexVoronoi'); pv.inputs['Scale'].default_value=420; sk.c(tc.outputs['Object'],pv.inputs[0]); bp=sk.a('ShaderNodeBump'); bp.inputs['Strength'].default_value=.25; bp.inputs['Distance'].default_value=.0012; sk.c(pv.outputs[0],bp.inputs['Height']); sk.c(bp.outputs[0],b.inputs['Normal'])
    ey=E.flat('K_eye',(.20,.17,.15),.18); ir=E.flat('K_iris',(.02,.010,.006),.08); body.data.materials.clear()
    for m in(sk,ey,ir): body.data.materials.append(m.m)
    eye=ids(body,'helper-l-eye')|ids(body,'helper-r-eye'); vis=isb|eye|ids(body,'helper-l-eyelashes-1')|ids(body,'helper-r-eyelashes-1')
    lo=np.array([.0]); neck=float(ar[P+'Neck'].head_local.z)
    wr0=[np.array(ar[P+q+'Hand'].head_local) for q in('Left','Right')]; dw=np.minimum(*[np.linalg.norm(co-w,axis=1) for w in wr0]); hide=isb&(z<neck-.05)&~np.isin(bone,[n for n in set(bone) if 'Hand' in n])&(dw>.12)
    bm=bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table(); 
    ex=eye&(co[:,1]<0); ec=[co[eye&(co[:,0]*s>0)].mean(0) for s in(1,-1)]
    for f in bm.faces:
        vi=[v.index for v in f.verts]
        if all(eye[i] for i in vi):
            ce=np.mean([co[i] for i in vi],0); e0=ec[0] if ce[0]>0 else ec[1]; f.material_index=2 if math.hypot(ce[0]-e0[0],ce[2]-e0[2])<.0065 and ce[1]<e0[1] else 1
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if (not vis[v.index]) or hide[v.index]],context='VERTS'); 
    # --- garments (built from the full body before trimming)
    full=body.data.copy(); src=bpy.data.objects.new('full',full); 
    for g in body.vertex_groups: src.vertex_groups.new(name=g.name)
    bm.to_mesh(body.data); bm.free(); body.data.shade_smooth()
    wool=cloth_mat('K_wool','poly_wool_herringbone',.16,(.155,.18,.245,1),.52,5.); tw=cloth_mat('K_trouser','poly_wool_herringbone',.12,(.12,.115,.12,1),.38,8.); knit=cloth_mat('K_knit','poly_wool_herringbone',.05,(.10,.095,.10,1),.55,14.,1.6)
    hips=float(ar[P+'Hips'].head_local.z); wrist=lambda q:0
    arm=np.array([('Arm' in n or 'Shoulder' in n) for n in bone]); leg=np.array([('UpLeg' in n or n.endswith('Leg')) for n in bone]); tor=np.array([n in('Hips','Spine','Spine1','Spine2','Neck') for n in bone]); hand=np.array(['Hand' in n for n in bone])
    waist=hips+.06
    def coff(Q): 
        return np.full(len(Q),.030)+.010*np.clip((neck-Q[:,2])/.5,0,1)
    wr={s:np.array(ar[P+s+'Hand'].head_local) for s in('Left','Right')}
    dl=np.minimum(np.linalg.norm(co-wr['Left'],axis=1),np.linalg.norm(co-wr['Right'],axis=1))
    coat=shell(src,isb&((tor&(z>waist-.02)&(z<neck+.005))|arm|(hand&(dl<.035)))&(z>waist-.02),'coat',coff,10,wool,c)
    # skirt: rings from the coat hem, flaring to the knee
    bmh=bmesh.new(); bmh.from_mesh(coat.data); lay=bmh.verts.layers.deform.verify(); bmh.edges.ensure_lookup_table()
    hem=[e for e in bmh.edges if e.is_boundary and max(v.co.z for v in e.verts)<waist+.06 and all(abs(v.co.x)<.30 for v in e.verts)]
    knee=float(ar[P+'LeftLeg'].head_local.z); nr=20; hv0=sum(v.co.z for e in hem for v in e.verts)/(2*len(hem)); cx=0.; cy=sum(v.co.y for e in hem for v in e.verts)/(2*len(hem))
    cur=hem; ring0=None; pins={}
    for v in bmh.verts: pins[v]=1.
    drop=(hv0-(knee-.17))/nr
    for i in range(nr):
        r=bmesh.ops.extrude_edge_only(bmh,edges=cur); nv=[g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)]; cur=[g for g in r['geom'] if isinstance(g,bmesh.types.BMEdge) and all(v in nv for v in g.verts)]
        for v in nv:
            a=math.atan2(v.co.y-cy,v.co.x); g=1+.012+(.012*math.sin(a*8+.7) if i>3 else 0); v.co.x*=g; v.co.y=cy+(v.co.y-cy)*(g+.012); v.co.z=(v.co.z+(hv0-v.co.z)*.5 if i<3 else v.co.z)-drop*(1 if i>=3 else 1) if False else v.co.z-drop+((hv0-(i)*drop)-v.co.z)*.4; pins[v]=max(0.,1-(i+1)/2.5)
            v[lay].clear()
            for gg in coat.vertex_groups:
                pass
            v[lay][coat.vertex_groups[P+'Hips'].index]=1.
    bmh.verts.index_update(); pv_=[pins[v] for v in bmh.verts]; bmesh.ops.recalc_face_normals(bmh,faces=bmh.faces); bmh.to_mesh(coat.data); bmh.free(); coat.data.shade_smooth()
    # soft pin: shoulders fixed, sleeves and body a little loose
    pg=coat.vertex_groups.new(name='PIN')
    for i,w in enumerate(pv_): pg.add([i],w,'REPLACE')
    # upturned collar
    nk=np.array(ar[P+'Neck'].head_local); hd=np.array(ar[P+'Head'].head_local); V=[];F=[];W=[]; sg=48; prof=[(-.085,.135),(-.05,.110),(-.01,.092),(.03,.090),(.062,.098),(.070,.108),(.058,.122),(.022,.134),(-.020,.146),(-.040,.152)]
    for j in range(sg+1):
        a=-math.pi/2+.16+(2*math.pi-.32)*j/sg; fr=max(0,-math.sin(a))
        for h,r in prof: V.append((r*1.02*math.cos(a),nk[1]+.012+r*1.12*math.sin(a),nk[2]+.012+h*(1-.50*fr**3)))
    n=len(prof)
    for j in range(sg):
        for i in range(n-1): F.append((j*n+i,(j+1)*n+i,(j+1)*n+i+1,j*n+i+1))
    col=me('collar',V,F,wool,True,c); g=col.vertex_groups.new(name=P+'Neck'); g.add(range(len(V)),.55,'REPLACE'); g=col.vertex_groups.new(name=P+'Spine2'); g.add(range(len(V)),.45,'REPLACE')
    sc_=cloth_mat('K_scarf','poly_wool_herringbone',.045,(.36,.085,.060,1),.60,16.,1.8); V=[];F=[]; sg=120; mm=18
    for w_,(dz_,rr_,tl,th_,ph_) in enumerate(((.012,.100,.030,.030,0.),(.048,.094,-.022,.027,2.1))):
        b0=len(V)
        for j in range(sg):
            a=2*math.pi*j/sg; q_=1+.05*math.sin(a*3+ph_)+.03*math.sin(a*7+ph_*2); cx_=rr_*1.0*math.cos(a)*q_; cy_=nk[1]+.008+rr_*1.12*math.sin(a)*q_; cz_=nk[2]+dz_+tl*math.sin(a)+.006*math.sin(a*5+ph_)-.030*max(0,-math.sin(a))**2
            for i in range(mm): b_=2*math.pi*i/mm; f_=1+.14*math.sin(b_*3+a*4+ph_); ro_=th_*.62*math.cos(b_)*f_; zo_=th_*1.05*math.sin(b_)*f_; V.append((cx_+ro_*math.cos(a),cy_+ro_*math.sin(a),cz_+zo_))
        for j in range(sg):
            for i in range(mm): F.append((b0+j*mm+i,b0+((j+1)%sg)*mm+i,b0+((j+1)%sg)*mm+(i+1)%mm,b0+j*mm+(i+1)%mm))
    scarf=me('scarf',V,F,sc_,True,c); g=scarf.vertex_groups.new(name=P+'Neck'); g.add(range(len(V)),.6,'REPLACE'); g=scarf.vertex_groups.new(name=P+'Spine2'); g.add(range(len(V)),.4,'REPLACE')
    # trousers, cap
    tr=shell(src,isb&(leg|tor)&(z<waist+.05)&(z>.20),'trousers',lambda Q:np.where(Q[:,2]<.47,-.002+.018*np.clip((Q[:,2]-.40)/.07,0,1),.016+.008*np.clip((.9-Q[:,2])/.5,0,1)),8,tw,c)
    hz=float(H); head=np.array([n in('Head','HeadTop_End') for n in bone])
    cy_h=co[isb&head][:,1].mean(); capm=isb&head&(z>hz-.112+.16*np.clip(-(co[:,1]-cy_h),-.06,.06))
    cap=shell(src,capm,'cap',.011,5,knit,c)
    cq=np.array([v.co for v in cap.data.vertices]); c0=np.array([0,cq[:,1].mean(),0]); lowz=cq[:,2].min()
    V=[];F=[];sg=96; ang=np.arctan2(cq[:,1]-c0[1],cq[:,0]); rad=np.hypot(cq[:,0],cq[:,1]-c0[1])
    pr=[(.012,-.004),(.0135,.012),(.0135,.040),(.010,.047),(.004,.046)]
    band=cq[(cq[:,2]<lowz+.075)]; ba=np.arctan2(band[:,1]-c0[1],band[:,0]); br=np.hypot(band[:,0],band[:,1]-c0[1])
    c0=np.array([0,(np.percentile(band[:,1],2)+np.percentile(band[:,1],98))/2,0]); EX=float(np.percentile(np.abs(band[:,0]),96)); EY=float((np.percentile(band[:,1],98)-np.percentile(band[:,1],2))/2)
    for j in range(sg):
        a=-math.pi+2*math.pi*j/sg; d=np.abs((ba-a+math.pi)%(2*math.pi)-math.pi); w=np.exp(-(d/.30)**2); r_=1./math.sqrt((math.cos(a)/EX)**2+(math.sin(a)/EY)**2)+.002; zb=lowz+.016+.020*(.5-.5*math.sin(a))
        for q,h in pr: V.append(((r_+q-.006)*math.cos(a),c0[1]+(r_+q-.006)*math.sin(a),zb+h))
    n_=len(pr)
    for j in range(sg):
        for i in range(n_-1): F.append((j*n_+i,((j+1)%sg)*n_+i,((j+1)%sg)*n_+i+1,j*n_+i+1))
    kr=E.N('K_rib'); kb=kr.b; kb.inputs['Base Color'].default_value=(.020,.021,.027,1); kb.inputs['Roughness'].default_value=.95; kb.inputs['Sheen Weight'].default_value=.4; kt=kr.a('ShaderNodeTexCoord'); ks=kr.a('ShaderNodeSeparateXYZ'); kr.c(kt.outputs['Object'],ks.inputs[0]); at=kr.math('ARCTAN2',kr.math('SUBTRACT',ks.outputs[1],float(c0[1])),ks.outputs[0]); sn=kr.math('ABSOLUTE',kr.math('SINE',kr.math('MULTIPLY',at,44.))); kz=kr.math('ABSOLUTE',kr.math('SINE',kr.math('ADD',kr.math('MULTIPLY',ks.outputs[2],620.),kr.math('MULTIPLY',at,44.)))); kp=kr.a('ShaderNodeBump'); kp.inputs['Strength'].default_value=1.; kp.inputs['Distance'].default_value=.004; kr.c(kr.math('ADD',sn,kr.math('MULTIPLY',kz,.35)),kp.inputs['Height']); kr.c(kp.outputs[0],kb.inputs['Normal'])
    cuff=me('cuff',V,F,kr,True,c); g=cuff.vertex_groups.new(name=P+'Head'); g.add(range(len(V)),1.,'REPLACE'); cap.data.materials.clear(); cap.data.materials.append(kr.m)
    # buttons and the back belt, riding on the coat
    btn=E.flat('K_btn',(.35,.22,.08),.32,1.); cc=np.array([v.co for v in coat.data.vertices]); extra=[]
    from mathutils.bvhtree import BVHTree
    bv=BVHTree.FromObject(coat,bpy.context.evaluated_depsgraph_get())
    for sx in(-.062,.062):
        for zz in np.linspace(waist+.03,neck-.17,4):
            h=bv.ray_cast(Vector((sx,-1,zz)),Vector((0,1,0)))
            if not h[0]: continue
            o=E.lathe('btn',[(.0001,.0045),(.008,.004),(.0115,.002),(.012,-.004)],24,btn,c); o.data.transform(Matrix.Translation(h[0]+h[1]*.009)@h[1].to_track_quat('Z','Y').to_matrix().to_4x4()); 
            for b_,w_ in(('Spine1',.6),('Spine',.4)) if zz<waist+.2 else (('Spine2',.7),('Spine1',.3)): g=o.vertex_groups.new(name=P+b_); g.add(range(len(o.data.vertices)),w_,'REPLACE')
            extra.append(o)
    V=[];F=[]
    for j,xx in enumerate(np.linspace(-.13,.13,15)):
        h=bv.ray_cast(Vector((xx,1,waist+.045)),Vector((0,-1,0)))
        if h[0]:
            for dz,q in((-.024,.004),(-.021,.013),(.021,.013),(.024,.004)): V.append(h[0]+h[1]*q+Vector((0,0,dz)))
    for j in range(len(V)//4-1):
        for i in range(3): F.append((j*4+i,j*4+i+1,j*4+5+i,j*4+4+i))
    if V: o=me('belt',V,F,wool,True,c); g=o.vertex_groups.new(name=P+'Spine'); g.add(range(len(V)),1.,'REPLACE'); extra.append(o)
    # eyebrow/jaw hair suggestion: very short beard shell
    bz=co[isb&head]; hair=E.flat('K_hair',(.012,.010,.009),.75)
    # boots
    bt=E.load('rubber_boots',['rubber_boots_dirty_l_LOD0','rubber_boots_dirt_r_LOD0'])
    for nme,s in(('rubber_boots_dirty_l_LOD0','Left'),('rubber_boots_dirt_r_LOD0','Right')):
        o=bt[nme]; q=np.array([o.matrix_world@v.co for v in o.data.vertices]); q-=np.array([(q[:,0].min()+q[:,0].max())/2,0,q[:,2].min()]); link(o,c); o.matrix_world=Matrix.Identity(4)
        an=np.array(ar[P+s+'Foot'].head_local); toe=np.array(ar[P+s+'ToeBase'].tail_local); 
        # which way does the scan point? put the shaft over the ankle
        sh=q[q[:,2]>.25].mean(0); ft=q[q[:,2]<.06]; tdir=ft[np.abs(ft[:,1]-sh[1]).argmax()]; 
        if tdir[1]>sh[1]: q[:,1]*=-1; q[:,0]*=-1
        sh=q[q[:,2]>.25].mean(0); fx=1.06+.14*np.clip((q[:,2]-.10)/.12,0,1); q=np.stack([sh[0]+(q[:,0]-sh[0])*fx,sh[1]+(q[:,1]-sh[1])*np.where(q[:,2]>.10,fx,1.04),q[:,2]*1.05],1); q+=np.array([an[0]-sh[0],an[1]-sh[1]+.005,0])
        for v,x in zip(o.data.vertices,q): v.co=x
        o.data.update()
        for g in list(o.vertex_groups): o.vertex_groups.remove(g)
        w=np.clip((q[:,2]-.07)/.10,0,1); gl=o.vertex_groups.new(name=P+s+'Leg'); gf=o.vertex_groups.new(name=P+s+'Foot'); gt=o.vertex_groups.new(name=P+s+'ToeBase'); tb=np.clip((np.array(ar[P+s+'ToeBase'].head_local)[1]+.01-q[:,1])/.04,0,1)
        for i,x in enumerate(w): gl.add([i],float(x),'REPLACE'); gf.add([i],float((1-x)*(1-tb[i])),'REPLACE'); gt.add([i],float((1-x)*tb[i]),'REPLACE')
        rb=bpy.data.materials.get('K_boot')
        if not rb:
            q_=E.N('K_boot'); rb=q_.m; q_.b.inputs['Base Color'].default_value=(.012,.012,.013,1); tc_=q_.a('ShaderNodeTexCoord'); nz_=q_.a('ShaderNodeTexNoise'); nz_.inputs['Scale'].default_value=22; nz_.inputs['Detail'].default_value=7; q_.c(tc_.outputs['Object'],nz_.inputs[0]); q_.c(q_.rng(nz_.outputs[0],.35,.7,.24,.62),q_.b.inputs['Roughness']); q_.c(q_.mix(q_.rng(nz_.outputs[0],.52,.75),(.011,.011,.012,1),(.06,.045,.03,1)),q_.b.inputs['Base Color'])
        o.data.materials.clear(); o.data.materials.append(rb)
        o.name='boot'+s; am=o.modifiers.new('Armature','ARMATURE'); am.object=rig; o.parent=rig
    body.modifiers.clear()
    for o in [body,coat,col,tr,cap,cuff,scarf]+extra:
        o.parent=rig; am=o.modifiers.new('Armature','ARMATURE'); am.object=rig; am.use_deform_preserve_volume=True
    sb=body.modifiers.new('s','SUBSURF'); sb.levels=0; sb.render_levels=1
    cl=coat.modifiers.new('Cloth','CLOTH'); s=cl.settings; s.quality=8; s.mass=.8; s.tension_stiffness=25; s.compression_stiffness=25; s.shear_stiffness=8; s.bending_stiffness=1.6; s.air_damping=2.; s.vertex_group_mass='PIN'; cl.collision_settings.collision_quality=3; cl.collision_settings.distance_min=.008; cl.collision_settings.use_self_collision=False
    for o in(tr,): k=o.modifiers.new('Collision','COLLISION'); o.collision.thickness_outer=.012; o.collision.cloth_friction=8
    for o,t in((coat,.007),(tr,.004),(cap,.005)):
        if o is tr: pass
        sd=o.modifiers.new('sol','SOLIDIFY'); sd.thickness=t; sd.offset=1; ss=o.modifiers.new('ss','SUBSURF'); ss.levels=1; ss.render_levels=2
    ss=col.modifiers.new('ss','SUBSURF'); ss.render_levels=1
    bpy.data.meshes.remove(full)
    # buttons down the front, coat belt line left plain
    # --- lantern in the right hand
    lt=E.load('Lantern_01'); emp=bpy.data.objects.new('LANTERN',None); link(emp,c)
    for o in lt.values(): link(o,c); o.parent=emp
    fp,fk=E.flame('k',.030,.0062,38.); f=E.lathe('kflame',fp,24,fk,c); f.location=(0,0,.096); f.parent=emp; f.visible_shadow=False
    l=bpy.data.lights.new('KLIGHT','POINT'); l.energy=11; l.color=(1,.56,.22); l.shadow_soft_size=.045; lo=bpy.data.objects.new('KLIGHT',l); lo.location=(0,0,.12); lo.parent=emp; link(lo,c); f.visible_shadow=False
    for o in lt.values():
        o.visible_shadow=False
    return dict(rig=rig,body=body,coat=coat,lantern=emp)
_C={}; SRC=dict(heavy='/home/claude/r3/david_walk_brutal.glb',haul='/home/claude/r3/haul.fbx',upstairs='/home/claude/r3/upstairs.fbx')      # clips that do not come from the first set
def clip(n):
    if n in _C: return _C[n]
    before=set(bpy.data.objects); f_=SRC.get(n,f'/home/claude/r2/keeper_{n}.glb'); (bpy.ops.import_scene.fbx if f_.endswith('.fbx') else bpy.ops.import_scene.gltf)(filepath=f_); new=[o for o in bpy.data.objects if o not in before]; ar=[o for o in new if o.type=='ARMATURE'][0]
    act=ar.animation_data.action; f0,f1=act.frame_range; s=bpy.context.scene; pre=next(b.name for b in ar.data.bones if b.name.split('.')[0].endswith('Hips')).split('.')[0][:-4]
    for b in ar.data.bones:
        if pre!='mixamorig' and b.name.startswith(pre): b.name='mixamorig'+b.name[len(pre):]      # other characters number their rig (mixamorig10Hips)
    bn=[b.name for b in ar.data.bones]; rest={b.name:(ar.matrix_world@b.matrix_local) for b in ar.data.bones}; fr=np.arange(f0,f1+1e-3,1.); out=[]
    for f in fr:
        s.frame_set(int(f),subframe=float(f-int(f))); out.append({b:(ar.matrix_world@ar.pose.bones[b].matrix).copy() for b in bn})
    tails={b.name:(ar.matrix_world@b.tail_local) for b in ar.data.bones}
    ch={}
    for b in ar.data.bones:
        kd=[k for k in b.children if '.' not in k.name] or list(b.children); ch[b.name]=(rest[kd[0].name].translation-rest[b.name].translation).normalized() if kd else None      # skip the .001 twins some characters carry
    for o in new: bpy.data.objects.remove(o,do_unlink=True)
    _C[n]=(fr/24.,out,rest,ch); return _C[n]
MAIN=['Hips','Spine','Spine1','Spine2','Neck','Head']+[s+b for s in('Left','Right') for b in('Shoulder','Arm','ForeArm','Hand','UpLeg','Leg','Foot','ToeBase')]
def pose_at(rig,n,t,scale=None,inplace=True):
    """retarget clip n at time t onto the rig (world rotations relative to rest, bone directions aligned). returns pelvis travel"""
    T,out,rest,ch=clip(n); D=T[-1]; k=(t%D)*24.; i=int(k); j=min(i+1,len(out)-1); w=k-i; ar=rig.data.bones; pb=rig.pose.bones; W={}
    for m in MAIN:
        s='mixamorig'+m; q0=out[i][s].to_quaternion(); q1=out[j][s].to_quaternion(); q=q0.slerp(q1,w); rs=rest[s].to_quaternion(); dq=q@rs.inverted()
        b=ar[P+m]; rt=b.matrix_local.to_quaternion(); d_t=(b.tail_local-b.head_local).normalized(); d_s=ch[s]
        kid={'LeftHand':None,'RightHand':None,'Head':None}.get(m,1)
        al=d_t.rotation_difference(d_s) if (d_s is not None and kid and ('Arm' in m or 'Leg' in m)) else (W['_al'+m[:-4]+'ForeArm'] if m.endswith('Hand') else Quaternion())
        W['_al'+m]=al; W[m]=dq@al@rt
    h0=rest['mixamorigHips'].translation; h=out[i]['mixamorigHips'].translation.lerp(out[j]['mixamorigHips'].translation,w); k_=ar[P+'Hips'].head_local.z/h0.z; off=(h-h0)*k_
    if inplace: off.y=0
    par={}
    for m in MAIN:
        b=pb[P+m]; R=W[m].to_matrix().to_4x4()
        # local basis from desired armature-space rotation
        p=b.parent
        while p is not None and p.name.replace(P,'') not in W: p=p.parent
        restl=b.bone.matrix_local.to_quaternion(); 
        if p is None: basis=restl.inverted()@W[m]
        else:
            prest=p.bone.matrix_local.to_quaternion(); basis=restl.inverted()@prest@W[p.name.replace(P,'')].inverted()@W[m]
        b.rotation_mode='QUATERNION'; b.rotation_quaternion=basis
        b.scale=(1,1,1)      # never let a bone keep a stretch from the frame before
        if m=='Hips': b.location=restl.inverted()@Vector(off)
    return off
_AX={}
def hinge(rig,side,f,i):
    """the axis a finger joint really bends on: across the finger, towards the palm. (Until Dec 30 the joints turned on the bone's X axis, which on this rig is sideways: no hand ever made a fist)"""
    k=(side,f,i)
    if k not in _AX:
        B=rig.data.bones; h=lambda n,t=0:Vector(B[f'{P}{side}Hand{n}'].tail_local if t else B[f'{P}{side}Hand{n}'].head_local); y=(h('Middle1')-Vector(B[f'{P}{side}Hand'].head_local)).normalized(); ax=(h('Index1')-h('Pinky1')).normalized(); n=y.cross(ax); n=n if side=='Left' else -n; b=B[f'{P}{side}Hand{f}{i}']; d=(Vector(b.tail_local)-Vector(b.head_local)).normalized(); _AX[k]=(b.matrix_local.to_3x3().inverted()@d.cross(n).normalized()).normalized()
    return _AX[k]
def bend(rig,side,f,i,a):
    b=rig.pose.bones.get(f'{P}{side}Hand{f}{i}')
    if b: b.rotation_mode='XYZ'; b.rotation_euler=Matrix.Rotation(a,3,hinge(rig,side,f,i)).to_euler('XYZ')
def fingers(rig,side,curl):
    for f in('Index','Middle','Ring','Pinky'):
        for i in(1,2,3): bend(rig,side,f,i,curl*(1.0 if i>1 else .8))
    for i in(1,2,3): bend(rig,side,'Thumb',i,curl*.25)
if __name__=='__main__':
    E.reset(); s=bpy.context.scene; c=E.coll('KEEPER'); K=make(c); bpy.ops.mesh.primitive_plane_add(size=20); bpy.context.object.data.materials.append(tex('gg','rock_path',2.).m)
    s.view_settings.look='AgX - Medium High Contrast'; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.14,.22,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
    l=bpy.data.lights.new('k','SUN'); l.energy=1.6; l.angle=.05; o=bpy.data.objects.new('k',l); o.rotation_euler=(.9,0,2.2); s.collection.objects.link(o)
    rig=K['rig']; mode=sys.argv[1] if len(sys.argv)>1 else 'rest'; cl=sys.argv[2] if len(sys.argv)>2 else 'walk'; s.frame_start=1; s.frame_end=60; K['coat'].modifiers['Cloth'].point_cache.frame_end=60
    if mode=='rest': K['coat'].modifiers['Cloth'].show_render=K['coat'].modifiers['Cloth'].show_viewport=False
    else:
        for f in range(1,61):
            k=min(1,(f-1)/12); pose_at(rig,cl,(f-1)/24.); 
            for b in rig.pose.bones:
                if f<13 and b.rotation_mode=='QUATERNION': b.rotation_quaternion=Quaternion().slerp(b.rotation_quaternion,k); b.location*=k
                b.keyframe_insert('rotation_quaternion' if b.rotation_mode=='QUATERNION' else 'rotation_euler',frame=f); b.keyframe_insert('location',frame=f)
        for f in range(1,46): s.frame_set(f)
    s.render.engine='CYCLES'; s.cycles.samples=16; s.cycles.use_denoising=True; s.render.resolution_x=420; s.render.resolution_y=720
    bpy.context.view_layer.update(); hb=rig.matrix_world@rig.pose.bones[P+'RightHand'].matrix; K['lantern'].location=(hb@Vector((0,.09,0)))-Vector((0,0,.33))
    for i,(p,l_,f) in enumerate([((1.2,-4.2,1.5),(0,0,1.0),70),((-1.6,4.0,1.4),(0,0,1.0),70),((4.2,-.4,1.3),(0,0,1.0),70),((.45,-1.35,1.75),(0,-.02,1.72),80)]):
        E.camera(p,l_,f); s.render.filepath=f'/home/claude/sov/out/k_{i}.png'; bpy.ops.render.render(write_still=True)
