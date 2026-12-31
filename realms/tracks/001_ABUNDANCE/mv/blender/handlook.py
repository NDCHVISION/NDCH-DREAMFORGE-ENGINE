"""handlook.py: the solved hands on their bars, seen from four sides, before any shot uses them"""
import bpy,json,math,numpy as np,cv2,ext as E,keeper as K,move as M
from mathutils import Vector,Matrix
P=K.P; G=json.load(open(E.ROOT+'/grip.json')); rows=[]
for nm in('rope','rail','wire'):
    bpy.ops.wm.open_mainfile(filepath=E.ROOT+'/man0.blend'); rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; rig.animation_data_clear(); sc=bpy.context.scene; vl=bpy.context.view_layer; pb=rig.pose.bones; row=[]
    for o in bpy.data.objects:
        if o.name not in('Human',rig.name): o.hide_render=True
    M.BAR.clear(); M.BAR.update(Left=nm,Right=nm); w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=.9; w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.85,.9,1); l=bpy.data.lights.new('k','SUN'); l.energy=3; o=bpy.data.objects.new('k',l); o.rotation_euler=(.8,.3,1.); sc.collection.objects.link(o)
    r=sc.render; r.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.use_denoising=True; r.resolution_x=r.resolution_y=330; r.image_settings.media_type='IMAGE'; r.image_settings.file_format='PNG'
    for s in('Right','Left'):
        M.close(rig,s); vl.update(); g=G[f'{s}_{nm}']; W=rig.matrix_world@pb[P+s+'Hand'].matrix; c=W@Vector(g['c']); R=W.to_3x3(); a,y,n=[(R@Vector(g[q])).normalized() for q in('a','y','n')]
        bpy.ops.mesh.primitive_cylinder_add(radius=g['rr'],depth=.4,location=c,rotation=a.to_track_quat('Z','Y').to_euler()); b=bpy.context.object; b.data.materials.append(E.flat('bar'+s,(.75,.65,.4),.8).m)
        for v in((n*.8+y*.5),(y*.9-a*.3+n*.2),(-n+y*.3),(a*1.+n*.15+y*.1)) if s=='Right' else ((n*.8+y*.5),(y*.9-a*.3+n*.2)):
            q=c+v.normalized()*.42; E.camera(tuple(q),tuple(c),60); r.filepath='/tmp/h.png'; bpy.ops.render.render(write_still=True); row.append(cv2.imread('/tmp/h.png'))
    rows.append(np.hstack(row))
cv2.imwrite(E.ROOT+'/out/hands.jpg',np.vstack(rows))
