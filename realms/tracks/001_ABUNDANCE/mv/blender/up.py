"""up.py: the close-range detail pass for the east doors. Real displaced flagstones, panelled doors in peeling paint, old glass,
pots and litter, far treelines, birds, motes. Call upgrade() after opening ghk.blend."""
import bpy,bmesh,math,os
import numpy as np
from mathutils import Vector,Matrix,noise
import ext as E,gh as G
D=math.radians; HL=G.HL
def C(n):
    c=bpy.data.collections.get(n)
    if not c: c=bpy.data.collections.new(n); bpy.context.scene.collection.children.link(c)
    return c
def grabimg(k,t,key,sc,proj='FLAT',nc=False,coord='Object'):
    d=E.A+'t/'+t+'/'; f=[x for x in os.listdir(d) if x.startswith(key)][0]; tc=k.a('ShaderNodeTexCoord'); mp=k.a('ShaderNodeMapping'); mp.inputs[3].default_value=(1/sc,)*3; k.c(tc.outputs[coord],mp.inputs[0]); i=k.a('ShaderNodeTexImage',projection=proj); i.projection_blend=.25; i.image=E.img(d+f,nc); k.c(mp.outputs[0],i.inputs[0]); return i
FS=2.7                                                             # metres per tile of the flagstone scan
def height():
    im=E.img(E.A+'t/stone_pavers/displacement.jpg',True); w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,4)[...,0]; hi=np.percentile(a,80); lo=np.percentile(a,2); import cv2; a=np.clip((a-hi)/(hi-lo),-1.,.25); s=max(1,h//1024); q=cv2.resize(a,(w//s,h//s),interpolation=cv2.INTER_AREA); lo_=cv2.GaussianBlur(q,(0,0),16); j=np.clip((-q-.45)/.35,0,1); j=cv2.GaussianBlur(cv2.morphologyEx(j,cv2.MORPH_OPEN,np.ones((5,5))),(0,0),1.2); q=q*.10+lo_*.12-.20*j*j*(3-2*j); return q.astype(np.float32)
def flags():
    """real relief: the joints and spalls are geometry, so the low sun rakes them"""
    c=C('UP'); a=height(); h,w=a.shape
    k=E.N('U_flag'); b=k.b; df=grabimg(k,'stone_pavers','diffuse',FS); ro=grabimg(k,'stone_pavers','rough',FS,nc=True); nm=grabimg(k,'stone_pavers','nor_gl',FS,nc=True)
    tc=k.a('ShaderNodeTexCoord'); sx=k.a('ShaderNodeSeparateXYZ'); k.c(tc.outputs['Object'],sx.inputs[0]); n=k.a('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.55; n.inputs['Detail'].default_value=4; k.c(tc.outputs['Object'],n.inputs[0]); n2=k.a('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=5.; n2.inputs['Detail'].default_value=8; n2.inputs['Roughness'].default_value=.7; k.c(tc.outputs['Object'],n2.inputs[0])
    low=k.math('SUBTRACT',k.math('MULTIPLY',n.outputs[0],.022),k.math('ADD',sx.outputs[2],.0170)); wet=k.rng(low,.0030,.0040); damp=k.rng(low,-.0065,.0035)      # the water stands level: low stones and joints only
    base=k.mix(1.,df.outputs[0],(.98,.90,.80,1),'MULTIPLY'); mo=k.math('MULTIPLY',k.rng(sx.outputs[2],-.007,-.014),k.rng(n2.outputs[0],.46,.66)); base=k.mix(k.math('MULTIPLY',mo,.8),base,(.030,.042,.012,1)); base=k.mix(k.math('MULTIPLY',damp,.55),base,k.mix(1.,base,(.36,.34,.33,1),'MULTIPLY')); k.c(base,b.inputs['Base Color'])
    r=k.mix(damp,ro.outputs[0],(.40,.40,.40,1)); k.c(k.mix(wet,r,(.035,.035,.035,1)),b.inputs['Roughness'])
    nn=k.a('ShaderNodeNormalMap'); nn.inputs[0].default_value=.75; k.c(nm.outputs[0],nn.inputs[1]); ge=k.a('ShaderNodeNewGeometry'); mx=k.a('ShaderNodeMix'); mx.data_type='VECTOR'; k.c(wet,mx.inputs[0]); k.c(nn.outputs[0],mx.inputs[4]); cz=k.a('ShaderNodeCombineXYZ'); cz.inputs[2].default_value=1.; k.c(cz.outputs[0],mx.inputs[5]); k.c(mx.outputs[1],b.inputs['Normal'])
    X=np.arange(12.2,20.74,.0135); Y=np.arange(-3.6,3.61,.0135); XX,YY=np.meshgrid(X,Y,indexing='ij'); u=((XX/FS)%1)*w; v=((YY/FS)%1)*h; Z=a[np.clip(v.astype(int),0,h-1),np.clip(u.astype(int),0,w-1)]*.018; Z=np.minimum(Z,.002); sag=np.vectorize(lambda x,y:noise.noise(Vector((x*.7,y*.7,3.))))(XX[::12,::12],YY[::12,::12]); import cv2; sag=cv2.resize(sag.astype(np.float32),(Z.shape[1],Z.shape[0]),interpolation=cv2.INTER_CUBIC); Z=Z+.0025*sag-.002
    V=np.stack([XX,YY,Z],-1).reshape(-1,3); nx,ny=XX.shape; i=np.arange(nx-1)[:,None]*ny+np.arange(ny-1)[None]; F=np.stack([i,i+ny,i+ny+1,i+1],-1).reshape(-1,4); m=bpy.data.meshes.new('flags'); m.vertices.add(len(V)); m.vertices.foreach_set('co',V.ravel()); m.loops.add(len(F)*4); m.loops.foreach_set('vertex_index',F.ravel()); m.polygons.add(len(F)); m.polygons.foreach_set('loop_start',np.arange(len(F))*4); m.update(); m.shade_smooth(); m.materials.append(k.m); o=bpy.data.objects.new('flags',m); c.objects.link(o)
    st=E.N('U_step'); st.c(grabimg(st,'stone_pavers','diffuse',FS*.7,'BOX').outputs[0],st.b.inputs['Base Color']); st.b.inputs['Roughness'].default_value=.8; g_=grabimg(st,'stone_pavers','displacement',FS*.7,'BOX',True); bq=st.a('ShaderNodeBump'); bq.inputs['Distance'].default_value=.02; bq.inputs['Strength'].default_value=.6; st.c(g_.outputs[0],bq.inputs['Height']); st.c(bq.outputs[0],st.b.inputs['Normal'])
    for q in bpy.data.objects:
        if q.name.split('.')[0]=='estep': q.data.materials.clear(); q.data.materials.append(st.m)
        if q.name.split('.')[0]=='fore': q.location.z-=.075; q.data.materials.clear(); q.data.materials.append(k.m)
        if q.name.split('.')[0]=='sill' and q.location.x>0: q.location.z-=.06
        if q.name.split('.')[0]=='floor': q.location.z-=.0       # its top sits under the relief inside the doors
    for q in bpy.data.objects:
        if q.name=='floor': q.location.z=-.05-.030
    for nm in('near','far'):                                     # keep the lawn out from under the landing
        q=bpy.data.objects.get(nm)
        if q: co=np.empty(len(q.data.vertices)*3,np.float32); q.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); s=(co[:,0]>HL-1)&(co[:,0]<HL+2.72)&(np.abs(co[:,1])<3.62); co[s,2]=np.minimum(co[s,2],-.30); a_=q.data.color_attributes.get('m'); cc=np.empty(len(co)*4,np.float32); a_.data.foreach_get('color',cc); cc=cc.reshape(-1,4); s2=(co[:,0]>HL-1)&(co[:,0]<HL+5.2)&(np.abs(co[:,1])<9); cc[s2,1]=1.; a_.data.foreach_set('color',cc.ravel()); q.data.vertices.foreach_set('co',co.ravel()); q.data.update()
    dk=E.flat('U_joint',(.018,.016,.012),.95); r_=np.random.default_rng(5)       # dirt lies in the back of each tread, so the flight reads from above
    for i in range(8): E.tube('tread_dirt',[(20.25+.34*i+.142+.006*r_.normal(),y,-.012-.1875*i-.1875+.004) for y in np.linspace(-1.28,1.28,14)] if i<7 else [(23.0,-1.2,-1.55),(23.,1.2,-1.55)],.016,dk,c)
    # the hall floor beyond the relief keeps its level
    f=bpy.data.materials['M_floor']; o2=E.box('floor2',(12.2+HL+.1,4.4,.10),(12.2/2-HL/2-.05,0,-.05),type('q',(),{'m':k.m}),c);
    return k
def peel(name,t=1.15,val=.62):
    k=E.N(name); b=k.b; df=grabimg(k,'weathered_peeling_timber','diffuse',t,'BOX'); ro=grabimg(k,'weathered_peeling_timber','rough',t,'BOX',True); dp=grabimg(k,'weathered_peeling_timber','displacement',t,'BOX',True); h=k.a('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=.95; h.inputs['Value'].default_value=val; k.c(df.outputs[0],h.inputs['Color']); k.c(h.outputs[0],b.inputs['Base Color']); k.c(ro.outputs[0],b.inputs['Roughness']); bp=k.a('ShaderNodeBump'); bp.inputs['Strength'].default_value=.9; bp.inputs['Distance'].default_value=.006; k.c(dp.outputs[0],bp.inputs['Height']); k.c(bp.outputs[0],b.inputs['Normal']); return k
def rust(name,dark=.75):
    k=E.N(name); b=k.b; df=grabimg(k,'rust_coarse_01','diffuse',.8,'BOX'); ro=grabimg(k,'rust_coarse_01','rough',.8,'BOX',True); tc=k.a('ShaderNodeTexCoord'); n=k.a('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=9; n.inputs['Detail'].default_value=9; n.inputs['Roughness'].default_value=.72; k.c(tc.outputs['Object'],n.inputs[0]); f=k.rng(n.outputs[0],.47,.55); k.c(k.mix(f,k.mix(1.,df.outputs[0],(dark,)*3+(1,),'MULTIPLY'),(.045,.060,.050,1)),b.inputs['Base Color']); k.c(k.mix(f,ro.outputs[0],(.42,.42,.42,1)),b.inputs['Roughness']); bp=k.a('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.003; k.c(k.math('ADD',f,k.math('MULTIPLY',n.outputs[0],.6)),bp.inputs['Height']); k.c(bp.outputs[0],b.inputs['Normal']); return k
def oldglass():
    """hand-drawn panes: slow ripples, grime gathered at the putty, dew that has run"""
    k=E.N('U_glass'); k.n.remove(k.b); uv=k.a('ShaderNodeUVMap'); sx=k.a('ShaderNodeSeparateXYZ'); k.c(uv.outputs[0],sx.inputs[0]); ge=k.a('ShaderNodeTexCoord'); P=ge.outputs['Object']
    ed=lambda s:k.math('MINIMUM',s,k.math('SUBTRACT',1.,s)); e=k.math('MINIMUM',ed(sx.outputs[0]),ed(sx.outputs[1])); n=k.a('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=7; n.inputs['Detail'].default_value=9; n.inputs['Roughness'].default_value=.68; k.c(P,n.inputs[0]); mp=k.a('ShaderNodeMapping'); mp.inputs[3].default_value=(1,26,1.6); k.c(P,mp.inputs[0]); st=k.a('ShaderNodeTexNoise'); st.inputs['Detail'].default_value=5; k.c(mp.outputs[0],st.inputs[0])
    gr=k.math('ADD',k.math('MULTIPLY',k.rng(k.math('ADD',e,k.math('MULTIPLY',n.outputs[0],.16)),.17,.05),.62),k.math('MULTIPLY',k.rng(st.outputs[0],.50,.74),.16)); gr=k.math('ADD',gr,.025)
    vo=k.a('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=95; k.c(P,vo.inputs[0]); dr=k.rng(vo.outputs['Distance'],.34,.05); rp=k.a('ShaderNodeTexNoise'); rp.inputs['Scale'].default_value=2.6; k.c(P,rp.inputs[0]); bp=k.a('ShaderNodeBump'); bp.inputs['Strength'].default_value=.10; bp.inputs['Distance'].default_value=.02; k.c(k.math('ADD',rp.outputs[0],k.math('MULTIPLY',dr,.16)),bp.inputs['Height'])
    t=k.a('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(.90,.965,.93,1); g=k.a('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.02; k.c(bp.outputs[0],g.inputs['Normal']); fr=k.a('ShaderNodeFresnel'); fr.inputs[0].default_value=1.52; k.c(bp.outputs[0],fr.inputs['Normal']); m=k.a('ShaderNodeMixShader'); k.c(k.math('MULTIPLY',fr.outputs[0],1.0,True),m.inputs[0]); k.c(t.outputs[0],m.inputs[1]); k.c(g.outputs[0],m.inputs[2])
    d=k.a('ShaderNodeBsdfTranslucent'); d.inputs[0].default_value=(.62,.58,.48,1); d2=k.a('ShaderNodeBsdfDiffuse'); d2.inputs[0].default_value=(.20,.19,.15,1); dd=k.a('ShaderNodeMixShader'); dd.inputs[0].default_value=.45; k.c(d.outputs[0],dd.inputs[1]); k.c(d2.outputs[0],dd.inputs[2]); m2=k.a('ShaderNodeMixShader'); k.c(k.math('MINIMUM',gr,.92),m2.inputs[0]); k.c(m.outputs[0],m2.inputs[1]); k.c(dd.outputs[0],m2.inputs[2]); k.c(m2.outputs[0],k.o.inputs[0]); return k
def leaf(sy,wood,iron,glass,brass):
    """one door leaf, hinged at the old empty. width w, height h; y runs from the hinge to the meeting stile"""
    e=bpy.data.objects[f'DE{"S" if sy<0 else "N"}']; c=C('UP')
    for o in list(e.children): bpy.data.objects.remove(o)
    w=1.53; h=3.25; s=-sy; V=[];F=[]; bm=bmesh.new()
    def prism(y0,y1,z0,z1,t,ch,x0=0.):
        """bar with chamfered (moulded) edges, thickness t"""
        q=bmesh.new(); bmesh.ops.create_cube(q,size=1); bmesh.ops.scale(q,vec=(t,abs(y1-y0),z1-z0),verts=q.verts); bmesh.ops.bevel(q,geom=q.edges[:],offset=ch,segments=2,affect='EDGES',profile=.35); bmesh.ops.translate(q,vec=(x0,s*(y0+y1)/2,(z0+z1)/2),verts=q.verts); m=bpy.data.meshes.new('t'); q.to_mesh(m); q.free(); bm.from_mesh(m); bpy.data.meshes.remove(m)
    st=.115; T=.056; Z0=.018; k0,k1=.80,.93                         # lock rail
    prism(0,st,Z0,h,T,.006); prism(w-st,w,Z0,h,T,.006); prism(st-.01,w-st+.01,Z0,.25,T,.006); prism(st-.01,w-st+.01,k0,k1+.03,T,.006); prism(st-.01,w-st+.01,h-.13,h,T,.006)
    prism(st-.01,w-st+.01,.24,k0+.01,.020,.002);
    for a,b in((st+.05,w/2-.035),(w/2+.035,w-st-.05)): prism(a,b,.30,k0-.05,.040,.012)
    ys=np.linspace(st,w-st,4); zs=np.linspace(k1+.03,h-.13,5)
    for y in ys[1:-1]: prism(y-.013,y+.013,k1+.02,h-.12,.040,.005)
    for z in zs[1:-1]: prism(st-.01,w-st+.01,z-.013,z+.013,.040,.005)
    if sy>0: prism(w-.012,w+.030,Z0+.02,h-.02,.014,.003,x0=-.036)   # the overlap strip: pushing this leaf carries the other with it
    m=bpy.data.meshes.new('leaf'); bm.to_mesh(m); bm.free(); m.shade_smooth(); m.set_sharp_from_angle(angle=.5); m.materials.append(wood.m); o=bpy.data.objects.new('leaf',m); c.objects.link(o); o.parent=e
    # panes, each a hair out of true
    r=np.random.default_rng(3+sy); v=[];f=[];uv=[]
    for i in range(3):
        for j in range(4):
            y0,y1=ys[i]+(.013 if i else 0)-.004,ys[i+1]-(.013 if i<2 else 0)+.004; z0,z1=zs[j]+(.013 if j else 0)-.004,zs[j+1]-(.013 if j<3 else 0)+.004; q=r.normal(0,.0022,3); n=7; b0=len(v)
            for a in range(n):
                for b in range(n):
                    U,W_=a/(n-1),b/(n-1); v.append((q[0]*(U-.5)*2+q[1]*(W_-.5)*2+.0012*math.sin(U*3.1)*math.sin(W_*3.1)*q[2]/.0022,s*(y0+(y1-y0)*U),z0+(z1-z0)*W_))
            for a in range(n-1):
                for b in range(n-1): f.append((b0+a*n+b,b0+(a+1)*n+b,b0+(a+1)*n+b+1,b0+a*n+b+1)); uv+=[(a/(n-1),b/(n-1)),((a+1)/(n-1),b/(n-1)),((a+1)/(n-1),(b+1)/(n-1)),(a/(n-1),(b+1)/(n-1))]
    g=E.me('panes',v,f,glass,True,c); g.parent=e; ul=g.data.uv_layers.new(name='UVMap'); ul.data.foreach_set('uv',np.array(uv,np.float32).ravel())
    P=lambda *a,**k:(lambda o:setattr(o,'parent',e) or o)(E.box(*a,c,**k))
    for z in(.42,1.62,2.86):                                         # strap hinges; above the lock rail they stay on the stile, never over glass
        sl=.46 if z<.9 else .105
        P('hinge',(.010,sl,.050),(-.033,s*sl/2,z),iron,bev=.004); P('hinge',(.010,sl,.050),(.033,s*sl/2,z),iron,bev=.004); q=E.tube('knuck',[(0.,-s*.012,z-.055),(0.,-s*.012,z+.055)],.016,iron,c); q.parent=e
        for y in((.08,.22,.38) if z<.9 else(.035,.075)): q=E.lathe('riv',[(.0001,.007),(.008,.005),(.011,0)],12,iron,c); q.parent=e; q.location=(-.038,s*y,z); q.rotation_euler=(0,-math.pi/2,0)
    for x in(-1,1):                                                 # push plate and pull
        P('plate',(.005,.075,.36),(x*.031,s*(w-.058),1.20),brass,bev=.002); q=E.tube('pull',[(x*.033,s*(w-.058),1.08),(x*.075,s*(w-.058),1.09),(x*.080,s*(w-.058),1.12),(x*.080,s*(w-.058),1.30),(x*.075,s*(w-.058),1.33),(x*.033,s*(w-.058),1.34)],.010,brass,c); q.parent=e
        P('kick',(.004,w-.16,.19),(x*.031,s*w/2,.135),iron,bev=.001)
    if sy>0:
        q=E.tube('bolt',[(-.050,s*(w-.10),.05),(-.050,s*(w-.10),.72)],.008,iron,c); q.parent=e
        for z in(.12,.62): P('bkt',(.030,.05,.022),(-.043,s*(w-.10),z),iron,bev=.004)
def litter():
    c=C('UP'); r=np.random.default_rng(12); pm=bpy.data.materials['P_petal']; dl=E.N('U_dry'); dl.b.inputs['Base Color'].default_value=(.13,.060,.020,1); dl.b.inputs['Roughness'].default_value=.7
    src=[]
    for q in range(8):
        L,W=(.05,.015) if q<3 else (.075,.045); lv,lf=G.leafmesh(L,W,r.uniform(-.8,.8),r.uniform(.3,.9),8,5); src.append(E.me(f'lit{q}',lv,lf,pm if q<3 else dl,True));
    def put(x,y,q): o=bpy.data.objects.new('lit',src[q].data); c.objects.link(o); o.matrix_world=Matrix.Translation((x,y,.004))@Matrix.Rotation(r.uniform(0,6.28),4,'Z')@Matrix.Rotation(r.normal(0,.25),4,'X')@Matrix.Scale(r.uniform(.6,1.2),4)
    for _ in range(210): y=r.choice([-1,1])*(3.4-abs(r.normal(0,.75))); put(r.uniform(12.5,20.6),y,r.integers(3,8))
    for _ in range(150): put(r.uniform(18.2,20.6),np.clip(r.normal(0,1.5),-3.4,3.4),r.integers(0,8))
    for _ in range(170):
        i=r.integers(0,8); y=r.uniform(-1.25,1.25); o=bpy.data.objects.new('lit',src[r.integers(0,8)].data); c.objects.link(o); o.matrix_world=Matrix.Translation((20.25+.34*i+r.uniform(-.12,.15),y,-.004-.1875*i))@Matrix.Rotation(r.uniform(0,6.28),4,'Z')@Matrix.Scale(r.uniform(.6,1.1),4)
    for _ in range(60): put(r.uniform(14,18.0),np.clip(r.normal(0,1.2),-3.4,3.4),r.integers(0,8))
def props():
    """what a gardener leaves by a door"""
    c=C('UP')
    def add(n,p,rot=0,s=1.,sub=None):
        try: L=E.load(n,sub)
        except Exception as x: print('no',n,x); return
        ob=[o for o in L.values() if o.type=='MESH' and 'LOD1' not in o.name and 'LOD2' not in o.name and 'LOD3' not in o.name]; lo=min((o.matrix_world@Vector(b)).z for o in ob for b in o.bound_box); cx=np.mean([[*(o.matrix_world@Vector(b))[:2]] for o in ob for b in o.bound_box],0)
        T=Matrix.Translation(p)@Matrix.Rotation(rot,4,'Z')@Matrix.Scale(s,4)@Matrix.Translation((-cx[0],-cx[1],-lo))
        for o in ob: M=o.matrix_world.copy(); c.objects.link(o); o.parent=None; o.matrix_world=T@M
    add('wooden_crate_01',(17.2,-2.62,0),.35); add('watering_can_metal_01',(16.75,-2.05,0),2.2); add('rusted_spade_01',(17.55,2.35,0),1.2); add('wooden_bucket_01',(17.1,2.5,0),.4)
def distance():
    """treelines and copses, so the valley has scale to the horizon"""
    c=C('UP'); r=np.random.default_rng(31); S=[]; bk=E.flat('U_bark',(.030,.022,.015),.9); lm=E.N('U_crown'); lm.b.inputs['Roughness'].default_value=.8; tc=lm.a('ShaderNodeTexCoord'); vo=lm.a('ShaderNodeTexNoise'); vo.inputs['Scale'].default_value=2.2; vo.inputs['Detail'].default_value=6; lm.c(tc.outputs['Object'],vo.inputs[0]); lm.c(lm.mix(lm.rng(vo.outputs[0],.35,.65),(.020,.030,.010,1),(.075,.080,.022,1)),lm.b.inputs['Base Color'])
    for q in range(5):                                               # five crowns: a trunk, limbs, and a few thousand leaf cards on clumps
        V=[];F=[];M=[]; cl=[(np.array([r.normal(0,1.5),r.normal(0,1.5),r.uniform(3.2,7.4)]),r.uniform(1.0,1.9)) for _ in range(15)]
        def cone(a,b,ra,rb):
            d=Vector(b-a).normalized(); x=d.orthogonal().normalized(); y=d.cross(x); b0=len(V)
            for p,R in((a,ra),(b,rb)):
                for i in range(6): t=i*math.pi/3; V.append(tuple(Vector(p)+x*R*math.cos(t)+y*R*math.sin(t)))
            for i in range(6): F.append((b0+i,b0+(i+1)%6,b0+6+(i+1)%6,b0+6+i)); M.append(0)
        top=np.array([0,0,3.]); cone(np.array([0,0,-.6]),top,.28,.17)
        for p,R in cl:
            cone(top*r.uniform(.6,1.),p,.09,.03); n=230; g=r.normal(0,1,(n,3)); g/=np.linalg.norm(g,axis=1)[:,None]; pos=p+g*R*r.uniform(.55,1.05,(n,1))*np.array([1,1,.75])
            for w in pos:
                t=r.normal(0,1,3); t/=np.linalg.norm(t); s2=np.cross(t,r.normal(0,1,3)); s2/=np.linalg.norm(s2)+1e-6; L=r.uniform(.14,.30); b0=len(V); V+= [tuple(w-t*L),tuple(w+s2*L*.6),tuple(w+t*L),tuple(w-s2*L*.6)]; F.append((b0,b0+1,b0+2,b0+3)); M.append(1)
        m=bpy.data.meshes.new(f'crown{q}'); m.from_pydata(V,[],F); m.polygons.foreach_set('material_index',M); m.materials.append(bk.m); m.materials.append(lm.m); m.update(); S.append((m,8.6,0.))
    n=0
    def put(x,y,H):
        nonlocal n; m,z,l=S[r.integers(len(S))]; k=H/z; o=bpy.data.objects.new('far_tree',m); c.objects.link(o); o.matrix_world=Matrix.Translation((x,y,float(G.ground(x,y))-l*k-.3))@Matrix.Rotation(r.uniform(0,6.28),4,'Z')@Matrix.Diagonal((k*r.uniform(1.,1.5),k*r.uniform(1.,1.5),k,1)); n+=1
    for x0,L,sl in((215,330,.10),(330,420,-.12),(470,560,.06),(640,700,.0)):
        for y in np.arange(-L,L,x0*.022):
            if abs(y)<8 and x0<300: continue
            if noise.noise(Vector((x0,y*.012,0)))>-.18: put(x0+sl*y+r.normal(0,x0*.012),y+r.normal(0,2),r.uniform(6,11))
    for _ in range(26):
        x=r.uniform(260,900); y=r.uniform(-.7,.7)*x
        for _ in range(r.integers(4,14)): put(x+r.normal(0,14),y+r.normal(0,18),r.uniform(6,12))
    print('far trees',n)
def birds(n=17):
    c=C('UP'); m=E.flat('U_bird',(.012,.012,.014),.8); r=np.random.default_rng(8); B=[]
    for i in range(n):
        e=bpy.data.objects.new(f'BIRD{i}',None); c.objects.link(e); b=E.me('bb',[(.20,0,0),(0,.035,.02),(-.22,0,0),(0,-.035,.02),(0,0,-.03)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(0,3,2,1)],m,False,c); b.parent=e; W=[]
        for s in(-1,1): w=E.me('bw',[(.07,0,0),(-.07,0,0),(-.11,s*.26,0),(.03,s*.28,0),(-.16,s*.58,0),(-.05,s*.55,0)],[(0,1,2,3),(3,2,4,5)],m,False,c); w.parent=e; W.append(w)
        B.append((e,W,r.uniform(-9,9),r.uniform(-7,7),r.uniform(-3,3),r.uniform(0,6.28),r.uniform(2.6,3.4)))
    return B
def fly(B,t):
    for e,W,a,b,h,ph,fr in B:
        p=Vector((92+a+t*1.2,-34+b+t*7.6,13+h+.35*math.sin(t*1.1+ph)+t*.35)); e.location=p; e.rotation_euler=(0,0,math.atan2(7.6,1.2)); g=.25+.55*math.sin(2*math.pi*fr*t+ph)*(1. if math.sin(t*.7+ph)>-.3 else .15)
        for w,s in zip(W,(-1,1)): w.rotation_euler=(s*g,0,0);
        for w in(e,): w.scale=(1.5,)*3
def coat():
    """cloth that belongs to the body: patterns are pinned to the rest shape (never to space, or they swim as he moves), and the wool
    gets a real herringbone laid along torso and sleeves"""
    P='mixamorig:'; ms=[o for o in bpy.data.objects if o.type=='MESH' and any(m and m.name.startswith('K_') for m in o.data.materials)]; mats={m for o in ms for m in o.data.materials if m}
    rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; B=rig.data.bones
    for o in ms:
        m=o.data; co=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',co); a=m.attributes.get('rest') or m.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',co); co=co.reshape(-1,3); nm={g.index:g.name.replace(P,'') for g in o.vertex_groups if g.name.startswith(P)}
        dom=[max(((g.weight,nm[g.group]) for g in v.groups if g.group in nm),default=(0,'Spine'))[1] for v in m.vertices]; ul=m.uv_layers.get('weave') or m.uv_layers.new(name='weave'); W=np.empty((len(m.loops),2),np.float32); H={}
        for s in('Left','Right'): h=np.array(B[P+s+'Arm'].head_local); t=np.array(B[P+s+'Hand'].head_local); d=(t-h)/np.linalg.norm(t-h); x=np.cross(d,[0,1,0]); x/=np.linalg.norm(x); H[s]=(h,d,x,np.cross(d,x))
        for p in m.polygons:
            vi=list(p.vertices); n=[dom[i] for i in vi]; arm=next((s for s in('Left','Right') if sum(q in(s+'Arm',s+'ForeArm',s+'Hand') for q in n)*2>=len(n)),None); q=[]
            for i in vi:
                c=co[i]
                if arm: h,d,x,y=H[arm]; e=c-h; q.append((math.atan2(e@y,e@x),e@d,.075))
                else: q.append((math.atan2(c[0],c[1]),c[2],.185))          # the join runs down the front, under the button edge
            a0=q[0][0]
            for l,(an,v,R) in zip(p.loop_indices,q): an=a0+((an-a0+math.pi)%(2*math.pi)-math.pi); W[l]=(an*R,v)
        ul.data.foreach_set('uv',W.ravel())
    for mt in mats:
        nt=mt.node_tree
        if not nt: continue
        for tc in [q for q in nt.nodes if q.type=='TEX_COORD']:
            at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='rest'; at.attribute_type='GEOMETRY'
            for l in list(tc.outputs['Object'].links): nt.links.new(at.outputs['Vector'],l.to_socket)
    for nme,pitch,wd,amp,c1,c2 in(('K_wool',.0042,.0135,.0011,(.036,.040,.050,1),(.125,.128,.135,1)),('K_trouser',.0034,.010,.0007,(.022,.021,.021,1),(.060,.056,.052,1))):
        mt=bpy.data.materials.get(nme); nt=mt.node_tree; b=nt.nodes['Principled BSDF']; k=E.N.__new__(E.N); k.m=mt; k.t=nt; k.n=nt.nodes; k.l=nt.links; k.b=b
        uv=k.a('ShaderNodeUVMap'); uv.uv_map='weave'; s=k.a('ShaderNodeSeparateXYZ'); k.c(uv.outputs[0],s.inputs[0]); U,V=s.outputs[0],s.outputs[1]
        nz=k.a('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=95; nz.inputs['Detail'].default_value=5; k.c(uv.outputs[0],nz.inputs[0]); n2=k.a('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=6; n2.inputs['Detail'].default_value=5; k.c(uv.outputs[0],n2.inputs[0])
        zig=k.math('ABSOLUTE',k.math('SUBTRACT',k.math('FRACT',k.math('DIVIDE',U,wd*2)),.5)); ph=k.math('DIVIDE',k.math('ADD',k.math('ADD',V,k.math('MULTIPLY',zig,wd*2*1.0)),k.math('MULTIPLY',nz.outputs[0],.0012)),pitch); tw=k.math('ADD',k.math('MULTIPLY',k.math('SINE',k.math('MULTIPLY',ph,2*math.pi)),.5),.5)
        yarn=k.math('ADD',k.math('MULTIPLY',tw,.72),k.math('MULTIPLY',nz.outputs[0],.45)); col=k.mix(k.math('MULTIPLY',yarn,1.,True),c1,c2); col=k.mix(1.,col,k.mix(k.rng(n2.outputs[0],.32,.68),(.62,.62,.64,1),(1.22,1.18,1.12,1)),'MULTIPLY'); k.c(col,b.inputs['Base Color'])
        old=b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].links else None; bp=k.a('ShaderNodeBump'); bp.inputs['Strength'].default_value=.85; bp.inputs['Distance'].default_value=amp; k.c(yarn,bp.inputs['Height'])
        if old: k.c(old,bp.inputs['Normal'])
        k.c(bp.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=.95; b.inputs['Sheen Weight'].default_value=.45; b.inputs['Sheen Tint'].default_value=(1.,.82,.66,1)
def upgrade(far=True):
    flags(); w=peel('U_paint'); i=rust('U_iron'); g=oldglass(); br=E.N('U_brass'); br.b.inputs['Metallic'].default_value=1.; tc=br.a('ShaderNodeTexCoord'); n=br.a('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=24; n.inputs['Detail'].default_value=7; br.c(tc.outputs['Object'],n.inputs[0]); br.c(br.mix(br.rng(n.outputs[0],.4,.62),(.60,.40,.15,1),(.10,.065,.028,1)),br.b.inputs['Base Color']); br.c(br.rng(n.outputs[0],.35,.65,.22,.60),br.b.inputs['Roughness'])
    for s in(-1,1): leaf(s,w,i,g,br)
    for o in bpy.data.objects:                                       # the frame round the doors takes the same rust as the hinges
        if o.type=='MESH':
            for sl in o.material_slots:
                if sl.material and sl.material.name=='M_iron': sl.material=i.m
    E.box('thresh',(.15,3.3,.030),(HL,0,.000),i,C('UP'),bev=.008); litter(); props()
    if far: distance()
def walk(x,y):
    """floor under his boots in this set"""
    if 12.<x<HL+2.72 and abs(y)<3.6: return .015 if abs(x-HL)<.085 else 0.
    return G.walk(x,y)
def sky_split(k=.85,cam=1.,rot=0.):
    """small photographed sky for light, its sharp slice for the eye (saves about 1 GB)"""
    G.world('reveal_s',rot,k,cam); nt=bpy.context.scene.world.node_tree; L=nt.links; n=nt.nodes.new; mx=next(q for q in nt.nodes if q.type=='MIX_SHADER'); bg=mx.inputs[2].links[0].from_node; tc=n('ShaderNodeTexCoord'); s=n('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'],s.inputs[0])
    def M(op,a,b=None):
        x=n('ShaderNodeMath'); x.operation=op
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: L.new(v,x.inputs[i])
        return x.outputs[0]
    az=M('ARCTAN2',s.outputs[1],s.outputs[0]); el=M('ARCSINE',s.outputs[2]); u=M('SUBTRACT',.5,M('DIVIDE',az,D(150))); v=M('DIVIDE',M('ADD',el,D(6)),D(86)); c=n('ShaderNodeCombineXYZ'); L.new(u,c.inputs[0]); L.new(v,c.inputs[1]); t=n('ShaderNodeTexImage'); t.image=E.img(E.ROOT+'/sky/reveal_view.hdr'); t.extension='EXTEND'; t.interpolation='Cubic'; L.new(c.outputs[0],t.inputs[0]); L.new(t.outputs[0],bg.inputs[0])
def slim(xmin=8.):
    """drop everything behind the camera and every hidden set"""
    for n in('DEAD','SPROUT','B_GREEN'):
        for o in list(bpy.data.collections[n].objects): bpy.data.objects.remove(o)
    keep={'LANTERN','KLIGHT','SUN'}; bpy.context.view_layer.update()
    for o in list(bpy.data.objects):
        if o.type=='MESH' and o.parent is None and o.name.split('.')[0] not in('near','far','floor','coat') and not any(m.type=='ARMATURE' for m in o.modifiers):
            if max((o.matrix_world@Vector(b)).x for b in o.bound_box)<xmin: bpy.data.objects.remove(o)
    for _ in range(3): bpy.ops.outliner.orphans_purge(do_recursive=True)

def fill_back(p=(12.6,.6,2.6),en=55.,to=(19.,0,1.2)):
    """soft light from the hall behind the lens, on him only, so the wool reads"""
    import look as L
    o=L.area(p,to,en,2.2,(1,.80,.62)); L.link_to(o,L.MAN(),'INCLUDE'); return o
