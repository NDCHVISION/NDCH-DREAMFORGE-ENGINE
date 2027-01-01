
import bpy,door as d,math,ext as E,numpy as np,cv2,sys
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=d.R+'/man0.blend'); S=d.cast()
for o in list(bpy.data.objects):
    if o not in S: bpy.data.objects.remove(o)
d.fitcap(); sc=bpy.context.scene; r=sc.render; r.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; r.resolution_x=500; r.resolution_y=560; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.65,.75,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7
l=bpy.data.lights.new('k','SUN'); l.energy=2.5; o=bpy.data.objects.new('k',l); o.rotation_euler=(.9,0,.6); sc.collection.objects.link(o)
cap=bpy.data.objects['cap']; z=np.mean([(cap.matrix_world@v.co).z for v in cap.data.vertices]); I=[]
print([(o.name,o.hide_render) for o in S if o.type=='MESH'][:30])
for a in(90,180,225,270):
    a=math.radians(a); E.camera((.85*math.cos(a),.85*math.sin(a),z+.06),(0,0,z-.05),50); f=r.image_settings; f.media_type='IMAGE'; f.file_format='PNG'; r.filepath='/tmp/h.png'; bpy.ops.render.render(write_still=True); I.append(cv2.imread('/tmp/h.png'))
cv2.imwrite('out/head.jpg',np.hstack(I))
