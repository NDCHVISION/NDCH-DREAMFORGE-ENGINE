"""pondlook.py: look still of the pond. python3 pondlook.py rain|dusk W spp"""
import bpy,sys,math,json,numpy as np
from mathutils import Vector
import ext as E,gh as G,look as L,door as d,mstage as MS,pond as PO,up
m=sys.argv[1]; W,spp=int(sys.argv[2]),int(sys.argv[3]); D=math.radians
bpy.ops.wm.open_mainfile(filepath=E.ROOT+'/ghp.blend')
for o in d.cast(): bpy.data.objects.remove(o)
for n in ('T_BLOOM','B_BLOOM','T_GREEN','B_GREEN','SPROUT','FAR'):
    if m=='dusk' and n=='T_BLOOM': continue
    for o in list(bpy.data.collections[n].objects): bpy.data.objects.remove(o)
sc=bpy.context.scene
with bpy.data.libraries.load(E.ROOT+'/mv_walk_man.blend') as (x,y): y.objects=list(x.objects)
for o in y.objects: sc.collection.objects.link(o)
up.coat(); k=int(sys.argv[4]) if len(sys.argv)>4 else 125; sc.frame_set(37+k); rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; p=rig.matrix_world.translation.copy(); lv=G.pond_level(); L.RT[0]=p+Vector((0,0,1.2))
if m=='rain':
    L.green(0,1.); G.world('rain',0,2.0,1.); G.lamps(lambda k:0.); L.lantern(34,.2); [L.link_to(L.rim(p+Vector(v),e,1.6,(.66,.80,1.)),L.MAN(),'INCLUDE') for v,e in(((3.5,2.6,3.2),70),((-3.,2.5,3.),40))]; PO.set_water(1.3,.9); mt=dict(sky='rain',rot=0,ex=3.2,haze=260,rain=.9,toe=.004)
else:
    L.green(1.,.2); G.world('dusk',D(142.),.13,.36); G.lamps(lambda k:4.); L.lantern(30,.25); PO.set_water(1.3,0.)
    for x in(-15,-11,-7,7,11,15): L.fill((x,0,4.2),2600,.6,(1,.40,.11))
    L.fill((0,0,4.2),3600,.8,(1,.40,.11)); L.fill((0,0,8.6),4600,.8,(1,.40,.11)); mt=dict(sky='dusk',rot=D(142.),ex=2.1,haze=700,toe=.006)
c=Vector((-35.9,-9.2,0)); c.z=lv+.58; cam=E.camera(tuple(c),(-20.,-1.35,lv+2.3),20)
d.setup(W,spp); sc.render.use_motion_blur=False; sc.render.filepath=f'{E.ROOT}/st/pond_{m}.exr'; bpy.ops.render.render(write_still=True); mt.update(n=100,M=[list(q) for q in cam.matrix_world],lens=20); json.dump(mt,open(f'{E.ROOT}/st/pond_{m}.json','w'))
import comp2 as C,cv2; x,z=C.exr(f'{E.ROOT}/st/pond_{m}.exr'); cv2.imwrite(f'{E.ROOT}/out/pond_{m}.jpg',C.finish(x,z,mt,1080,1920),[1,94])
