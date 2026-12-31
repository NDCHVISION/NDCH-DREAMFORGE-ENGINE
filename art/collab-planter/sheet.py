"""the bedsheet: cloth solve, hoisted by its leading edge up the jackstaff, wind over the bow. -> sheet.npz (ship space)"""
import bpy,numpy as np,math
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; q=44; W,H=3.7,2.9; N=170
sm=lambda x:(lambda k:k*k*(3-2*k))(min(1,max(0,x)))
V=[(20.3-W*(j/(q-1))*.55,.06+.10*math.sin(j*1.1)+.02*i/q,2.9+H*(i/(q-1))*.55) for i in range(q) for j in range(q)]
F=[(i*q+j,i*q+j+1,(i+1)*q+j+1,(i+1)*q+j) for i in range(q-1) for j in range(q-1)]
flat=[(20.3-W*(j/(q-1)),0,H*(i/(q-1))) for i in range(q) for j in range(q)]
m=bpy.data.meshes.new('f'); m.from_pydata(V,[],F); o=bpy.data.objects.new('f',m); s.collection.objects.link(o)
o.shape_key_add(name='Basis'); r=o.shape_key_add(name='rest'); [setattr(p,'co',c) for p,c in zip(r.data,flat)]
g=o.vertex_groups.new(name='pin'); g.add([i*q for i in range(q)],1.,'REPLACE')
k=o.shape_key_add(name='up')
hoist=lambda t:6.4*sm((t-.15)/2.9)
for i in range(q):
    k.data[i*q].co=(20.3,.06,2.9+H*(i/(q-1))*.98+0)
for i in range(q):
    for j in range(1,q): k.data[i*q+j].co=V[i*q+j]
# animate: pinned edge straightens then climbs, through an armature-free lattice of keyed shape keys
k2=o.shape_key_add(name='lift')
for n in range(q*q): k2.data[n].co=(V[n][0],V[n][1],V[n][2]+1.)
k2.slider_max=10
for f in range(1,N+1): t=(f-1)/24-.0; k.value=sm(t/.8); k.keyframe_insert('value',frame=f); k2.value=hoist(t); k2.keyframe_insert('value',frame=f)
c=o.modifiers.new('c','CLOTH'); e=c.settings; e.quality=10; e.mass=.16; e.vertex_group_mass='pin'; e.pin_stiffness=1.; e.tension_stiffness=20; e.compression_stiffness=20; e.shear_stiffness=5; e.bending_stiffness=.12; e.tension_damping=5; e.air_damping=1.2; e.rest_shape_key=r; c.collision_settings.use_self_collision=True; c.collision_settings.self_distance_min=.012; c.point_cache.frame_end=N
def eff(t,loc,rot,**kw):
    bpy.ops.object.effector_add(type=t,location=loc,rotation=rot); f=bpy.context.object.field; [setattr(f,a,b) for a,b in kw.items()]
eff('WIND',(26,-1.2,7),(0,-math.pi/2,.18),strength=1500.,flow=.6,noise=3.); eff('TURBULENCE',(22,0,7),(0,0,0),strength=110.,size=1.3,flow=.4)
P=[]; dg=bpy.context.evaluated_depsgraph_get()
for f in range(1,N+1):
    s.frame_set(f); me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; a=np.zeros(q*q*3,np.float32); me.vertices.foreach_get('co',a); P.append(a.reshape(-1,3).copy())
P=np.array(P,np.float32); np.savez_compressed('sheet.npz',co=P.astype(np.float32)); print('sheet',P.shape,P[0].min(0),P[0].max(0),P[-1].min(0),P[-1].max(0))
