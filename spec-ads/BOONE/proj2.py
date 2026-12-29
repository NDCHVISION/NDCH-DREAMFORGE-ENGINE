import film2,json,bpy; from mathutils import Vector; from bpy_extras.object_utils import world_to_camera_view as w
F=film2.Film(); F.setup(1080,1); O={}
def P(v): q=w(F.sc,F.co,v); return [q.x*1080,(1-q.y)*1920]
for i in range(246):
    a=dict(nose=i in range(69,75),can=i in range(79,93),dust=i in range(2,9),slam=i in range(183,189)); 
    if not any(a.values()): continue
    F.set(i); bpy.context.view_layer.update(); m=F.R['head'].matrix_world
    if a['nose']: O[i]=dict(k='nose',p=[P(m@Vector((s*.115,-.95,-.07))) for s in(-1,1)])
    if a['can']: O[i]=dict(k='can',p=[P(F.D['can'].matrix_world@Vector((.0,-.02,.70)))])
    if a['dust']: c=F.D['cc1'].matrix_world; O[i]=dict(k='dust',p=[P(c@Vector((x,-.47,-.24))) for x in(-.6,-.2,.2,.6)])
    if a['slam']: O[i]=dict(k='slam',p=[P(Vector((x,3.35,.05))) for x in(-1.4,-.9,.9,1.4)])
json.dump(O,open('vap2.json','w')); print(len(O))
