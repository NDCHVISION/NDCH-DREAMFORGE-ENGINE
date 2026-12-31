import bpy,sys,numpy as np,ext as E,gh as G,move as M,door as d
from mathutils.bvhtree import BVHTree
def bv(o,dg):
    e=o.evaluated_get(dg); m=e.to_mesh(); W=e.matrix_world; t=BVHTree.FromPolygons([W@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]); V=[W@v.co for v in m.vertices]; e.to_mesh_clear(); return t,V
for b in('rope','stair'):
    d.NF=int(M.LEN[b]*24); bpy.ops.wm.open_mainfile(filepath=f'{E.ROOT}/mv_{b}_man.blend'); sc=bpy.context.scene
    if b=='rope': import ropemesh; S=[ropemesh.build(d.NF,36,24,E.flat('rp',(.5,.4,.2),.9).m,sc.collection)]
    else: c=E.coll('ST'); i=E.flat('i',(.1,.1,.1),.5).m; G.build_stair(c,i,i); S=list(c.objects)
    for o in bpy.data.objects:
        for m in o.modifiers:
            if m.type in('SUBSURF','SOLIDIFY'): m.show_viewport=False
    hit={}
    for k in range(0,d.NF,5):
        sc.frame_set(37+k); dg=bpy.context.evaluated_depsgraph_get(); T=[(o.name,*bv(o,dg)) for o in S]
        for n in('coat','trousers','bootLeft','bootRight','Human','cap'):
            t,V=bv(bpy.data.objects[n],dg)
            for s,u,_ in T:
                q=t.overlap(u)
                if q:
                    p=np.mean([V[bpy.data.objects[n].data.polygons[a].vertices[0]] for a,_ in q if a<len(bpy.data.objects[n].data.polygons)],0) if n!='x' else 0
                    hit.setdefault((n,s),[]).append((k,len(q)))
    print(b); [print('  ',a,len(v),'of',len(range(0,d.NF,5)),v[:9]) for a,v in hit.items()]
