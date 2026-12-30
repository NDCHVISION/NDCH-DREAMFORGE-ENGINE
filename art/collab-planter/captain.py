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
def build(c,arms='folded'):
    r=K.make(c); rig=r['rig']
    for n in('cap','cuff','scarf','boots'):
        o=bpy.data.objects.get(n)
        if o: bpy.data.objects.remove(o)
    for o in list(r['lantern'].children)+[r['lantern']]: bpy.data.objects.remove(o)
    for o in bpy.data.objects:
        for m in list(o.modifiers):
            if m.type in('CLOTH','COLLISION'): o.modifiers.remove(m)
    vl=bpy.context.view_layer; vl.update(); pb=rig.pose.bones
    sh={s:pb[P+s+'Arm'].head.copy() for s in('Left','Right')}; z=sh['Left'].z; y=sh['Left'].y
    if arms=='folded':
        ik(rig,'Right',(.020,y-.250,z-.235),(-.50,y-.02,z-.42)); ik(rig,'Left',(-.015,y-.205,z-.275),(.50,y-.02,z-.42))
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
