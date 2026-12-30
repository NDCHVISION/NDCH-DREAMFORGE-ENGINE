"""Robert Smalls as a silhouette: MPFB body, long coat, arms folded, the captain's straw hat. No likeness is attempted."""
import bpy,math,numpy as np
from mathutils import Vector,Matrix,Quaternion
import ext as E, keeper as K, hat as HT
P=K.P
def ik(rig,s,wrist,elbow):
    """two-bone solve in armature space, bones aim down their own Y"""
    pb=rig.pose.bones; a=pb[P+s+'Arm']; f=pb[P+s+'ForeArm']; vl=bpy.context.view_layer
    A=a.head.copy(); la=a.bone.length; lf=f.bone.length; W=Vector(wrist); d=W-A; L=min(d.length,la+lf-1e-4); d.normalize(); W=A+d*L
    x=(la*la-lf*lf+L*L)/(2*L); h=math.sqrt(max(la*la-x*x,0)); po=Vector(elbow)-A; po-=d*po.dot(d); po.normalize(); EL=A+d*x+po*h
    for b,t0,t1 in((a,A,EL),(f,EL,W)):
        vl.update(); m=b.matrix.copy(); y=(m.to_3x3()@Vector((0,1,0))).normalized(); q=y.rotation_difference((t1-t0).normalized()); n=(q.to_matrix()@m.to_3x3()).to_4x4(); n.translation=b.head if b is f else A; b.matrix=n; vl.update()
def aim(rig,name,dirn,roll=0.):
    b=rig.pose.bones[name]; vl=bpy.context.view_layer; vl.update(); m=b.matrix.copy(); y=(m.to_3x3()@Vector((0,1,0))).normalized(); q=y.rotation_difference(Vector(dirn).normalized()); R=Matrix.Rotation(roll,3,Vector(dirn).normalized())@q.to_matrix()@m.to_3x3(); n=R.to_4x4(); n.translation=m.translation; b.matrix=n; vl.update()
def lapels(coat,rig,c):
    """lapels and the front edge, laid on the smoothed coat in its rest pose, then carried by the spine"""
    from mathutils.bvhtree import BVHTree
    am=[m for m in coat.modifiers if m.type=='ARMATURE']; [setattr(m,'show_viewport',False) for m in am]; oth=[m for m in coat.modifiers if m.type in('SOLIDIFY','SUBSURF')]; [setattr(m,'show_viewport',False) for m in oth]
    bpy.context.view_layer.update(); bv=BVHTree.FromObject(coat,bpy.context.evaluated_depsgraph_get()); [setattr(m,'show_viewport',True) for m in am+oth]
    zt=max(v.co.z for v in coat.data.vertices if abs(v.co.x)<.10); mat=coat.data.materials[0]; dark=E.flat('lap',(.012,.013,.018),.8)
    def patch(name,I,O,n,m,lift,mt):
        V=[];F=[]
        for i in range(n+1):
            for j in range(m+1):
                q=j/m; x=I[i][0]+(O[i][0]-I[i][0])*q; z=I[i][1]+(O[i][1]-I[i][1])*q; h=bv.ray_cast(Vector((x,-1,z)),Vector((0,1,0))); p=h[0] if h[0] else Vector((x,-.1,z)); V.append((p.x,p.y-lift*(.5+.5*q),p.z))
        for i in range(n):
            for j in range(m): a=i*(m+1)+j; F.append((a,a+1,a+m+2,a+m+1))
        o=E.me(name,V,F,mt,True,c); o.modifiers.new('s','SOLIDIFY').thickness=.007; ss=o.modifiers.new('u','SUBSURF'); ss.render_levels=1; ss.levels=0
        for b_,w_ in(('Spine2',.6),('Spine1',.4)): g=o.vertex_groups.new(name=P+b_); g.add(range(len(V)),w_,'REPLACE')
        o.parent=rig; a=o.modifiers.new('Armature','ARMATURE'); a.object=rig; a.use_deform_preserve_volume=True; o.modifiers.move(o.modifiers.find('Armature'),0); return o
    k=E.N('lapm'); k.b.inputs['Base Color'].default_value=(.026,.029,.040,1); k.b.inputs['Roughness'].default_value=.88; k.b.inputs['Sheen Weight'].default_value=.4; n=16; z0=zt-.012; z1=zt-.275
    for s in(1,-1):
        I=[(s*(.052-.050*(i/n)),z0+(z1-z0)*i/n) for i in range(n+1)]; O=[(s*np.interp(i/n,[0,.16,.30,.34,1],[.098,.122,.128,.112,.004]),z0+(z1-z0)*np.interp(i/n,[0,.16,.30,.34,1],[.02,.14,.30,.31,1.0])) for i in range(n+1)]; patch('lapel',I,O,n,6,.011,k.m)
    patch('edge',[(.090,z1+(zt-.62-z1)*i/14+.01) for i in range(15)],[(.101,z1+(zt-.62-z1)*i/14+.01) for i in range(15)],14,2,.010,k.m)
def square(coat):
    """a heavy, straight-hung coat front: no bust, no waist. Rest-pose shape first, then the arms lose their pull on the chest."""
    N={g.index:g.name for g in coat.vertex_groups}; isarm=lambda n:'Arm' in n or 'Hand' in n; sm=lambda x:(lambda q:q*q*(3-2*q))(min(1,max(0,x)))
    sp={k:coat.vertex_groups[P+k] for k in('Spine1','Spine2')}; g=coat.vertex_groups.new(name='TS')
    for v in coat.data.vertices:
        w=[(q.group,q.weight) for q in v.groups]; aw=sum(b for a,b in w if isarm(N[a])); x,y,z=v.co; ax=abs(x)
        if ax>.215 or not .86<z<1.44 or y>.03: continue
        k=sm((.215-ax)/.04)*sm((.03-y)/.05)                      # front of the torso, fading into the sleeve and the side
        if z<1.33:
            for a,b in w:
                if isarm(N[a]): coat.vertex_groups[a].add([v.index],b*(1-k),'REPLACE')
            q=aw*k; u=sm((z-1.10)/.12); sp['Spine2'].add([v.index],q*u,'ADD'); sp['Spine1'].add([v.index],q*(1-u),'ADD')
        d=float(np.interp(z,[.86,1.0,1.10,1.20,1.28,1.34,1.40,1.44],[.182,.186,.190,.190,.182,.160,.126,.10])); e=max(0,1-(ax/.222)**3.4)**(1/3.4)
        ty=.02-(d+.02)*e; f=k*sm((z-.86)/.10)*sm((1.44-z)/.05); v.co.y=y+(ty-y)*f; g.add([v.index],max(.001,f),'REPLACE')
    m=coat.modifiers.new('sq','SMOOTH'); m.factor=.5; m.iterations=8; m.vertex_group='TS'; coat.modifiers.move(coat.modifiers.find('sq'),0)
def buttons(coat):
    """set the brass back on the squared front (rest pose), clear of the lapels"""
    from mathutils.bvhtree import BVHTree
    B=[o for o in bpy.data.objects if o.name.startswith('btn')]; bpy.context.view_layer.update()
    V=[v.co.copy() for v in coat.data.vertices]; bv=BVHTree.FromPolygons(V,[tuple(p.vertices) for p in coat.data.polygons]); n=0
    for o in B:
        q=sum((v.co for v in o.data.vertices),Vector())/len(o.data.vertices)
        if q.y>0 or abs(q.x)>.16: continue
        h=bv.ray_cast(Vector((q.x,-1,q.z)),Vector((0,1,0)))
        if h[0]: o.data.transform(Matrix.Translation((0,h[0].y-.017-q.y,0))); n+=1
    print('buttons',n,len(B))
def build(c,arms='folded'):
    r=K.make(c); rig=r['rig']
    for n in('cap','cuff','scarf','boots'):
        o=bpy.data.objects.get(n)
        if o: bpy.data.objects.remove(o)
    for o in list(r['lantern'].children)+[r['lantern']]: bpy.data.objects.remove(o)
    for o in bpy.data.objects:
        for m in list(o.modifiers):
            if m.type in('CLOTH','COLLISION'): o.modifiers.remove(m)
    for m in r['body'].data.materials:      # hand in shade: darker, rougher skin so the lamp doesn't pick out the fingers
        if m and m.name.startswith('K_skin'):
            b_=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b_.inputs['Roughness'].default_value=.78; b_.inputs['Specular IOR Level'].default_value=.18; lk=b_.inputs['Base Color'].links[0]; src=lk.from_socket; g_=m.node_tree.nodes.new('ShaderNodeHueSaturation'); g_.inputs['Value'].default_value=.46; m.node_tree.links.new(src,g_.inputs['Color']); m.node_tree.links.new(g_.outputs[0],b_.inputs['Base Color'])
    square(r['coat']); buttons(r['coat'])
    lapels(r['coat'],rig,c)
    vl=bpy.context.view_layer; vl.update(); pb=rig.pose.bones
    sh={s:pb[P+s+'Arm'].head.copy() for s in('Left','Right')}; z=sh['Left'].z; y=sh['Left'].y
    if arms=='folded':
        ik(rig,'Right',(.035,y-.262,z-.185),(-.44,y-.05,z-.40)); ik(rig,'Left',(-.035,y-.212,z-.225),(.44,y-.05,z-.40))
        aim(rig,P+'RightHand',(1,.42,.10),math.radians(-70)); aim(rig,P+'LeftHand',(-1,.55,.05),math.radians(60))
    else:
        for s,k in(('Left',1),('Right',-1)): ik(rig,s,(k*.27,y-.03,z-.56),(k*.40,y+.2,z-.3))
    K.fingers(rig,'Right',.42); K.fingers(rig,'Left',.30)
    h=HT.make(c); vl.update(); H=pb[P+'Head']; body=r['body']; g=[v.co for v in body.data.vertices]; top=max(v.z for v in g); hv=[v for v in g if v.z>top-.12]; cy=(min(v.y for v in hv)+max(v.y for v in hv))/2
    e=bpy.data.objects.new('HAT',None); E.link(e,c); h.parent=e; h.scale=(1.0,1.0,1.0)
    M=Matrix.Translation((0,cy-.004,top-.092))@Matrix.Rotation(math.radians(9),4,'X')
    e['off']=[list(x) for x in (H.bone.matrix_local.inverted()@M)]
    return dict(rig=rig,hat=e,H=H,**{k:r[k] for k in('body','coat')})
def nod(cap,deg=0.,turn=0.,breath=0.):
    """brim down by deg, called per frame"""
    rig=cap['rig']; pb=rig.pose.bones; vl=bpy.context.view_layer
    for n,w in((P+'Neck',.35),(P+'Head',.65)):
        b=pb[n]; b.rotation_mode='QUATERNION'; b.rotation_quaternion=Quaternion((1,0,0),math.radians(deg*w))@Quaternion((0,1,0),math.radians(turn*w))
    b=pb[P+'Spine2']; b.scale=(1+breath,1,1+breath); vl.update()
    cap['hat'].matrix_world=rig.matrix_world@cap['H'].matrix@Matrix(cap['hat']['off'])
if __name__=='__main__':
    import sys
    E.reset(); s=bpy.context.scene; c=E.coll('CAP'); cap=build(c); nod(cap,6)
    s.render.engine='CYCLES'; s.cycles.samples=24; s.cycles.use_denoising=True; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.05,.06,.08,1)
    for l,e_,cl in(((1.2,-1.6,2.4),60,(1,.8,.6)),((-1.4,1.2,2.2),120,(1,.6,.3)),((1.4,1.4,2.),90,(.5,.7,1))):
        q=bpy.data.lights.new('a','AREA'); q.energy=e_; q.color=cl; q.size=.6; o=bpy.data.objects.new('a',q); o.location=l; o.rotation_euler=(Vector((0,0,1.4))-Vector(l)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(o)
    cam=bpy.data.cameras.new('c'); cam.lens=50; co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; s.render.resolution_x=540; s.render.resolution_y=640
    for i,(p,t) in enumerate((((0,-1.9,1.5),(0,0,1.38)),((1.3,-1.4,1.5),(0,0,1.38)))):
        co.location=p; co.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); s.render.filepath=f'/home/claude/pl/t/cap{i}.png'; bpy.ops.render.render(write_still=True)
