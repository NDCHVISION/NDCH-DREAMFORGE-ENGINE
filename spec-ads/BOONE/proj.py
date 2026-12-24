import film,json,bpy; from mathutils import Vector; from bpy_extras.object_utils import world_to_camera_view as w
F=film.Film(); F.setup(1080,1); O={}
P=lambda v:(lambda q:[q.x*1080,(1-q.y)*1920])(w(F.sc,F.co,v))
for i in range(66,77): F.set(i); bpy.context.view_layer.update(); m=F.R['head'].matrix_world; O[i]=[P(m@Vector((s*.115,-.95,-.07))) for s in(-1,1)]
for i in range(104,129): F.set(i); bpy.context.view_layer.update(); O[i]=[P(F.D['can'].matrix_world@Vector((0,-.03,.70)))]
json.dump(O,open('vap.json','w')); print(O[69],O[110])
