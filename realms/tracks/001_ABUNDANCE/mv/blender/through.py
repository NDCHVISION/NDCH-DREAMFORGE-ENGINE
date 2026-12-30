"""through.py: does any part of him pass through the set? python3 through.py mvs_stair.blend treads,stairrail,newel,galrail"""
import bpy,sys,door as d,numpy as np
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=d.R+'/'+sys.argv[1]); sc=bpy.context.scene; NF=sc.frame_end-d.PRE-3
def bv(o,dg):
    e=o.evaluated_get(dg); m=e.to_mesh(); M=e.matrix_world; t=BVHTree.FromPolygons([M@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]); e.to_mesh_clear(); return t
for o in bpy.data.objects:
    for m in o.modifiers:
        if m.type=='SUBSURF': m.levels=0; m.show_viewport=False
dg=bpy.context.evaluated_depsgraph_get(); S={n:bv(bpy.data.objects[n],dg) for n in sys.argv[2].split(',')}; Hh=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Human')]
kid=[o for o in bpy.data.objects['LANTERN'].children if o.type=='MESH'] if 'LANTERN' in bpy.data.objects else []; W={n:[bpy.data.objects[n]] for n in('coat','trousers','bootLeft','bootRight','cap')}; W['lantern']=kid; W['body']=Hh; hit={}
for k in range(0,NF,int(sys.argv[3]) if len(sys.argv)>3 else 2):
    sc.frame_set(d.PRE+1+k); dg=bpy.context.evaluated_depsgraph_get()
    for n,L in W.items():
        for o in L:
            t=bv(o,dg)
            for s,b in S.items():
                q=t.overlap(b)
                if q: hit.setdefault((n,s),[]).append((k,len(q)))
for a,v in hit.items(): print('THROUGH',a,len(v),'frames',v[:10])
print('checked',NF,'none' if not hit else '')
