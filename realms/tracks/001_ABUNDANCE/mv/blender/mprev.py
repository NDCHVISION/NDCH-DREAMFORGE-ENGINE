"""mprev.py BEAT a:b  a moving look at the acting, plain light, before the long render"""
import bpy,sys,os,math,numpy as np,ext as E,gh as G,move as M,door as d
from mathutils import Vector
b=sys.argv[1]; a0,a1=[int(x) for x in sys.argv[2].split(':')]; d.NF=int(M.LEN[b]*24); bpy.ops.wm.open_mainfile(filepath=f'{E.ROOT}/mv_{b}_man.blend'); sc=bpy.context.scene; rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; r=sc.render; r.engine='CYCLES'; sc.cycles.samples=6; sc.cycles.use_denoising=True; sc.cycles.max_bounces=2; r.resolution_x=406; r.resolution_y=720; r.resolution_percentage=100; r.use_motion_blur=False; r.use_persistent_data=True
f=r.image_settings; f.media_type='IMAGE'; f.file_format='PNG'; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.45,.52,.62,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
l=bpy.data.lights.new('k','SUN'); l.energy=3.2; l.color=(1,.86,.7); o=bpy.data.objects.new('k',l); sc.collection.objects.link(o); g=E.flat('gnd',(.16,.14,.12),.9).m
az,el,dist,tz={'walk':(62,4,4.0,-.02),'stair':(-72,2,4.0,-.05),'rope':(-22,4,3.9,.02)}[b]; o.rotation_euler=(.85,0,{'walk':2.2,'stair':.3,'rope':0.}[b])
if b=='walk':
    X=np.arange(-46,-28,.10); Y=np.arange(-7,3,.10); ny=len(Y); me=bpy.data.meshes.new('g'); me.from_pydata([(x,y,float(G.ground(x,y))) for x in X for y in Y],[],[(i*ny+j,(i+1)*ny+j,(i+1)*ny+j+1,i*ny+j+1) for i in range(len(X)-1) for j in range(ny-1)]); me.materials.append(g); me.shade_smooth(); q=bpy.data.objects.new('g',me); sc.collection.objects.link(q)
if b=='stair':
    iron=E.flat('iron',(.10,.12,.10),.5).m; c=E.coll('ST'); G.build_stair(c,iron,g); me=[x for x in c.objects if x.name.startswith('treads')][0]; me.data.materials.clear(); me.data.materials.append(g); bpy.ops.mesh.primitive_cylinder_add(radius=.07,depth=8,location=(G.ST[0],G.ST[1],4)); bpy.context.object.data.materials.append(iron)
if b=='rope':
    import ropemesh; ropemesh.build(d.NF,36,24,E.flat('rp',(.55,.40,.24),.9).m,sc.collection); R=M.Rope; bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,G.GZ)); bpy.context.object.data.materials.append(g); o.rotation_euler=(.85,0,R.az+math.pi+R.YAW+.5)
os.makedirs('/tmp/mp_'+b,exist_ok=True); P=[]
for k in range(-12,d.NF+3): sc.frame_set(37+k); h=rig.matrix_world@rig.pose.bones[M.P+'Hips'].head; P.append((h.x,h.y,h.z,rig.rotation_euler.z))
P=np.array(P); P[:,3]=np.unwrap(P[:,3]); w_=np.hanning(23); w_/=w_.sum(); P=np.stack([np.convolve(np.pad(P[:,i],11,'edge'),w_,'valid') for i in range(4)],1)
if b=='rope': P[:]=P.mean(0)
for k in range(a0,min(a1,d.NF)):
    fn=f'/tmp/mp_{b}/{k:04d}.png'
    if os.path.exists(fn): continue
    sc.frame_set(37+k); x,y,z,yw=P[k+12]; hd=yw-math.pi/2+math.radians(az); E.camera((x+dist*math.cos(hd),y+dist*math.sin(hd),z+dist*math.tan(math.radians(el))),(x,y,z+tz),52); r.filepath=fn; bpy.ops.render.render(write_still=True)
print('done',b)
