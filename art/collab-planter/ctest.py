import sys,math,bpy; sys.path.insert(0,'/home/claude/pl')
from mathutils import Vector
import ext as E,captain as C
E.reset(); s=bpy.context.scene; c=E.coll('CAP'); cap=C.build(c); C.nod(cap,6)
s.render.engine='CYCLES'; s.cycles.samples=16; s.cycles.use_denoising=True; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.05,.06,.08,1)
for l,e_,cl in(((1.2,-1.6,2.4),60,(1,.8,.6)),((-1.4,1.2,2.2),120,(1,.6,.3)),((-1.2,-1.8,1.9),30,(.7,.8,1))):
    q=bpy.data.lights.new('a','AREA'); q.energy=e_; q.color=cl; q.size=.5; o=bpy.data.objects.new('a',q); o.location=l; o.rotation_euler=(Vector((0,0,1.3))-Vector(l)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(o)
cam=bpy.data.cameras.new('c'); cam.lens=60; co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; s.render.resolution_x=620; s.render.resolution_y=620
for i,p in enumerate(((0,-1.9,1.5),(1.1,-1.55,1.5))):
    co.location=p; co.rotation_euler=(Vector((0,0,1.27))-Vector(p)).to_track_quat('-Z','Y').to_euler(); s.render.filepath=f'/home/claude/pl/t/cap{i}.png'; bpy.ops.render.render(write_still=True)
