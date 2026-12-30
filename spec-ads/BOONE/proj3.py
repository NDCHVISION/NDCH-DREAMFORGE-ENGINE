import film3,json,bpy; from mathutils import Vector; from bpy_extras.object_utils import world_to_camera_view as w
F=film3.Film(); F.setup(1080,1); O={}; v2=json.load(open('vap2.json'))
def P(v): q=w(F.sc,F.co,v); return [q.x*1080,(1-q.y)*1920]
for i in range(231):
    if 34<=i<48 and str(i+45) in v2: O[i]=dict(v2[str(i+45)],t0=6.60-45/12); continue
    k='jet' if 70<=i<78 else 'box' if 2<=i<8 else 'dust' if i in range(87,92) or i in range(121,126) or i in range(135,139) else 'slam' if 163<=i<169 else None
    if not k: continue
    F.set(i); bpy.context.view_layer.update(); m=F.R['head'].matrix_world
    if k=='jet': O[i]=dict(k='jet',t0=4.0+1.84,p=[P(m@Vector((s*.115,-.95,-.07))) for s in(-1,1)])
    if k=='dust': r=F.R['root'].matrix_world.translation; s0=[q for q in(87,121,135) if q<=i][-1]; O[i]=dict(k='dust',t0=s0/12,p=[P(Vector((r.x+x,r.y-.1 if s0!=87 else 3.4,.05))) for x in(-.45,0,.45)])
    if k=='box': c=F.D['cc1'].matrix_world; O[i]=dict(k='dust',t0=.17,p=[P(c@Vector((x,-.47,.24))) for x in(-.6,-.2,.2,.6)])
    if k=='slam': O[i]=dict(k='slam',t0=13.0+.59,p=[P(Vector((x,3.15,.05))) for x in(-1.4,-.5,.5,1.4)])
json.dump(O,open('vap3.json','w')); print(len(O))
