"""balance.py: hips, knees and feet through the shot (cm, y is across him). While he stands, the hips stay between the feet (M17)"""
import bpy,door as d,numpy as np
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=d.R+'/door_man.blend');sc=bpy.context.scene
r=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
print([(o.name,len(o.data.vertices)) for o in bpy.data.objects if o.type=='MESH'][:40])
def tree(o,dg):
    e=o.evaluated_get(dg);m=e.to_mesh();v=[(e.matrix_world@q.co)[:] for q in m.vertices];t=BVHTree.FromPolygons(v,[tuple(p.vertices) for p in m.polygons]);e.to_mesh_clear();return np.array(v),t
for k in range(0,202,6):
    sc.frame_set(d.PRE+1+k);dg=bpy.context.evaluated_depsgraph_get();vc,tc=tree(bpy.data.objects['coat'],dg);o=[]
    for n in('trousers','bootLeft','bootRight','coat'):
        v,t=tree(bpy.data.objects[n],dg) if n!='coat' else (vc,tc);h=t.overlap(tc) if n!='coat' else []
        o.append(len(h))
    b=lambda n:np.array(r.matrix_world@r.pose.bones[d.P+n].head)
    print(k,'overlaps trousers,bootL,bootR',o[:3],'hips',(b('Hips')*100).round(1),'knees L/R',(b('LeftLeg')*100).round(0),(b('RightLeg')*100).round(0),'feet',(b('LeftFoot')*100).round(0)[:2],(b('RightFoot')*100).round(0)[:2])
