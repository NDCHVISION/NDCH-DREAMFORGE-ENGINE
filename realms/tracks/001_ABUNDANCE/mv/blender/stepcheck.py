"""stepcheck.py [g|man]: every frame, does a boot cut a tread, and how far does the trailing boot kick up behind him"""
import bpy,sys,math,numpy as np,ext as E,gh as G,move as M,door as d
from mathutils import Vector
from mathutils.bvhtree import BVHTree
src=sys.argv[1] if len(sys.argv)>1 else 'g'; d.NF=120; bpy.ops.wm.open_mainfile(filepath=f'{E.ROOT}/mv_stair_{src}.blend'); sc=bpy.context.scene; rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
c=E.coll('ST'); i=E.flat('i',(.1,.1,.1),.5).m; G.build_stair(c,i,i)
for o in bpy.data.objects:
    for m in o.modifiers:
        if m.type in('SUBSURF','SOLIDIFY','CLOTH'): m.show_viewport=False
def bv(o,dg):
    e=o.evaluated_get(dg); m=e.to_mesh(); V=[e.matrix_world@v.co for v in m.vertices]; f=[tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear(); return BVHTree.FromPolygons(V,f),V
sc.frame_set(1); dg=bpy.context.evaluated_depsgraph_get(); S=[(o.name,bv(o,dg)[0]) for o in c.objects if o.type=='MESH']; hit={}; K=[]; dep=0
for k in range(d.NF):
    sc.frame_set(37+k); dg=bpy.context.evaluated_depsgraph_get(); hp=rig.matrix_world@rig.pose.bones[M.P+'Hips'].head; hd=rig.matrix_world.to_3x3()@Vector((0,-1,0))
    for s in('Left','Right'):
        t,V=bv(bpy.data.objects['boot'+s],dg)
        for n,q in S:
            w=0
            for v in V:
                h=q.ray_cast(v,Vector((0,0,1)),.08)                  # inside the iron only if the way up leaves through a top face
                if h[0] is not None and h[1].z>.2: w=max(w,min(h[3],q.find_nearest(v)[3]))
            if w>.002: hit.setdefault(s+'/'+n,[]).append((k,round(w*1000)))
        an=rig.matrix_world@rig.pose.bones[M.P+s+'Foot'].head; kn=rig.matrix_world@rig.pose.bones[M.P+s+'Leg'].head; sh=(an-kn).normalized(); back=-(an-kn).dot(hd); K.append((math.degrees(math.atan2(back,-(an-kn).z)),k,s))
K.sort(reverse=True); print('shin kicked back deg, worst',[(round(a),k,s) for a,k,s in K[:6]],'frames over 60:',sum(a>60 for a,_,_ in K)); print('boot in stair mm',{a:v for a,v in hit.items()})

print('SUM kick',round(K[0][0]),'deep mm',max([x for v in hit.values() for _,x in v] or [0]),'frames',sum(len(v) for v in hit.values()))
