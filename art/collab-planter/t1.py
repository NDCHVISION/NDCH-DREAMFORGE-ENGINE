import bpy,sys,math,time
from mathutils import Vector
import ext as E,kit as K
def setup(W=360,H=640,spp=24):
    s=bpy.context.scene; r=s.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y=W,H; c=s.cycles; c.samples=spp; c.use_denoising=True; c.max_bounces=6; c.sample_clamp_indirect=4; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; return s
def cam(p,t,l):
    s=bpy.context.scene; d=bpy.data.cameras.new('C'); d.lens=l; d.sensor_fit='VERTICAL'; d.sensor_height=36; d.clip_end=20000; o=bpy.data.objects.new('C',d); s.collection.objects.link(o); s.camera=o; o.location=p; K.aimq(o,t); bpy.context.view_layer.update(); return o
if __name__=='__main__':
    t0=time.time(); E.reset(); s=setup(); c=E.coll('W'); K.sky('night',35,17); S=K.steamer(c); so=K.build_sea(c); print('ship',time.time()-t0)
    K.setship(S,0,0,0,2.,4.); s.view_settings.exposure=2.6
    for i,(p,t,l) in enumerate((((34,-30,3.2),(3,0,4.5),32),((-30,-26,9),(4,0,3),30),((38,-9,2.2),(6,0,4.6),45))):
        C=cam(p,t,l); K.sea(so,C,2.,ship=(0,0,0,4.),fov=1.0); s.render.filepath=f'/home/claude/pl/t/s{i}.png'; t1=time.time(); bpy.ops.render.render(write_still=True); print('r',time.time()-t1)
