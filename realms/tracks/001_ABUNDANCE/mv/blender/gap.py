"""gap.py: M14, the lantern against coat, trousers and boots on every frame of the shot. Prints the closest distance in cm and any overlap"""
import sys,bpy,door as d,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
bpy.ops.wm.open_mainfile(filepath=d.R+'/'+(sys.argv[1] if len(sys.argv)>1 else 'door_man.blend')); sc=bpy.context.scene; d.NF=sc.frame_end-d.PRE-3; L=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Lantern')]; B=[bpy.data.objects[n] for n in('coat','trousers','bootLeft','bootRight')]; out=[]; hit=[]; hd=[]
def tree(o,dg): e=o.evaluated_get(dg); m=e.to_mesh(); v=[e.matrix_world@q.co for q in m.vertices]; t=BVHTree.FromPolygons([x[:] for x in v],[tuple(p.vertices) for p in m.polygons]); e.to_mesh_clear(); return v,t
rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for k in range(d.NF):
    sc.frame_set(d.PRE+1+k); dg=bpy.context.evaluated_depsgraph_get(); la=[tree(o,dg) for o in L]; g=9
    for o in B:
        v,t=tree(o,dg); 
        for lv,lt in la:
            if t.overlap(lt): hit.append((k,o.name))
            g=min(g,min(t.find_nearest(p)[3] for p in lv[::7]))
    out.append(g); hd.append([(rig.matrix_world@rig.pose.bones[d.P+q].head)[:] for q in('Head','LeftShoulder','RightShoulder','Hips')])
print('LANTERN closest cm',round(min(out)*100,1),'at frame',int(np.argmin(out)),'overlaps',len(hit),hit[:4])
print('gap cm', {k:round(out[k]*100,1) for k in range(40,d.NF,3)})
h=np.array(hd); s=h[:,1]-h[:,2]; tw=np.degrees(np.arctan2(s[:,0],s[:,1])); print('shoulder turn while walking, degrees',tw[32:84].min().round(1),tw[32:84].max().round(1)); st=h[110:]; print('standing: head travel cm',((st[:,0].max(0)-st[:,0].min(0))*100).round(1))
