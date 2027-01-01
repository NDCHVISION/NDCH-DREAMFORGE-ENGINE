"""key-frame look stills. python3 look.py name[,name] W spp"""
import bpy,math,sys,os,json,time,pickle
import numpy as np
from mathutils import Vector,Matrix,Quaternion,noise
import ext as E,gh as G,keeper as K
R=G.R_; D=math.radians
def clipc(n):
    p=f'{R}/clip_{n}.pkl'
    if os.path.exists(p):
        T,o,r,c=pickle.load(open(p,'rb')); mm=lambda d:{k:Matrix(v) for k,v in d.items()}; K._C[n]=(T,[mm(x) for x in o],mm(r),{k:(Vector(v) if v else None) for k,v in c.items()})
    else:
        T,o,r,c=K.clip(n); tl=lambda d:{k:[list(q) for q in v] for k,v in d.items()}; pickle.dump((T,[tl(x) for x in o],tl(r),{k:(list(v) if v else None) for k,v in c.items()}),open(p,'wb'))
def sm(x): x=min(1,max(0,x)); return x*x*(3-2*x)
ARM=[D(13)]
def swing(rig,a):
    """carry the lantern clear of the coat with the arm itself: turn the upper arm outward about his fore-aft axis. The lantern always hangs from the fist"""
    b=rig.pose.bones[K.P+'RightArm']; bpy.context.view_layer.update(); M=b.matrix.copy(); h=M.translation.copy(); ax=Vector((0,1,0)); s=1 if h.x>0 else -1
    b.matrix=Matrix.Translation(h)@Matrix.Rotation(-a*s,4,ax)@Matrix.Translation(-h)@M; bpy.context.view_layer.update()
def keeper(pos,hd,clip,ph,z=None,lantern=True,fr=46,play=True,curl=(.45,1.25)):
    """pose and simulate the coat up to this instant; feet set down by the boot soles"""
    clipc(clip); rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; sc=bpy.context.scene; coat=bpy.data.objects['coat']; coat.modifiers['Cloth'].point_cache.frame_start=1; coat.modifiers['Cloth'].point_cache.frame_end=fr+2; sc.frame_start=1; sc.frame_end=fr+2; rig.rotation_mode='XYZ'; pb=rig.pose.bones; last={}
    Tc=K._C[clip][0][-1]; spd=1.35 if clip=='walk' else 0.
    for f in range(1,fr+1):
        lt=(f-fr)/24.; K.pose_at(rig,clip,(ph+lt)%Tc if play else ph%Tc); swing(rig,ARM[0]*(1. if lantern else 0.)); K.fingers(rig,'Right',curl[1]); K.fingers(rig,'Left',curl[0]); k=min(1.,(f-1)/12.)
        for b in pb:
            if b.rotation_mode=='QUATERNION':
                if b.name.replace(K.P,'') in K.MAIN and k<1: b.rotation_quaternion=Quaternion().slerp(b.rotation_quaternion if b.rotation_quaternion.w>=0 else -b.rotation_quaternion,sm(k)); b.location=b.location*sm(k)
                if b.name in last and last[b.name].dot(b.rotation_quaternion)<0: b.rotation_quaternion=-b.rotation_quaternion
                last[b.name]=b.rotation_quaternion.copy(); b.keyframe_insert('rotation_quaternion',frame=f)
            else: b.keyframe_insert('rotation_euler',frame=f)
        pb[K.P+'Hips'].keyframe_insert('location',frame=f); p=Vector((pos[0]+math.cos(hd)*spd*lt,pos[1]+math.sin(hd)*spd*lt,0)); rig.location=p; rig.rotation_euler=(0,0,hd+math.pi/2); bpy.context.view_layer.update(); gz=lambda x,y:G.walk(x,y) if z is None else z
        dg=bpy.context.evaluated_depsgraph_get(); low=9
        for bn in('bootLeft','bootRight'):
            eo=bpy.data.objects[bn].evaluated_get(dg); m=eo.to_mesh(); co=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',co); co=co.reshape(-1,3); M=np.array(eo.matrix_world); co=co@M[:3,:3].T+M[:3,3]; q=co[np.argsort(co[:,2])[:30:6]]; low=min(low,min(v[2]-gz(v[0],v[1]) for v in q)); eo.to_mesh_clear()
        rig.location=p+Vector((0,0,-low+.004)); rig.keyframe_insert('location',frame=f); rig.keyframe_insert('rotation_euler',frame=f)
    if not bpy.data.objects.get('WIND'): bpy.ops.object.effector_add(type='WIND'); w=bpy.context.object; w.name='WIND'; w.field.strength=16; w.field.noise=3.; w.rotation_euler=(D(80),0,D(40))
    for f in range(1,fr+1): sc.frame_set(f)
    e=bpy.data.objects['LANTERN']
    if lantern: h=rig.matrix_world@pb[K.P+'RightHand'].matrix; g=h@Vector((0,.085,0)); e.rotation_euler=(.03,.08,hd); e.location=g-e.rotation_euler.to_matrix()@Vector((0,0,.302))
    else:
        for o in [e]+list(e.children): o.hide_render=True
    return rig
def show(*on,house=True):
    for n in('T_BLOOM','B_BLOOM','T_GREEN','B_GREEN','SPROUT','DEAD','FAR'): bpy.data.collections[n].hide_render=(n if n!='FAR' else 'T_BLOOM') not in on
def green(v,wet): n=bpy.data.materials['M_land'].node_tree.nodes; n['GREEN'].outputs[0].default_value=v; n['WET'].outputs[0].default_value=wet
def door(nm,s): bpy.data.objects[nm+'S'].rotation_euler[2]=-s; bpy.data.objects[nm+'N'].rotation_euler[2]=s
def area(p,l,en,size,col): a=bpy.data.lights.new('AR','AREA'); a.energy=en; a.size=size; a.color=col; o=bpy.data.objects.new('AR',a); o.location=p; o.rotation_euler=(Vector(l)-Vector(p)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o); o.visible_camera=False; return o
S={}
def fill(p,en,size,col=(1,.60,.28)): l=bpy.data.lights.new('FL','POINT'); l.energy=en; l.color=col; l.shadow_soft_size=size; o=bpy.data.objects.new('FL',l); o.location=p; o.visible_glossy=False; bpy.context.scene.collection.objects.link(o); return o
SUNR=D(-36.1)
def wetcoat():
    for n in('K_wool','K_rib','K_boot','K_trouser'):
        b=bpy.data.materials[n].node_tree.nodes['Principled BSDF']; b.inputs['Coat Weight'].default_value=.55; b.inputs['Coat Roughness'].default_value=.22; b.inputs['Sheen Weight'].default_value=.05
def rim(p,en,size,col): l=bpy.data.lights.new('RM','AREA'); l.energy=en; l.size=size; l.color=col; o=bpy.data.objects.new('RM',l); o.location=p; o.visible_camera=False; o.visible_glossy=True; bpy.context.scene.collection.objects.link(o); t=RT[0]; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); return o
RT=[(0,0,0)]
MAN=lambda:[o for o in bpy.data.objects if o.type=='MESH' and (o.name=='coat' or any(m and m.name.startswith('K_') for m in o.data.materials))]
def link_to(l,objs,mode):
    c=bpy.data.collections.new('LL'); [c.objects.link(o) for o in objs]; l.light_linking.receiver_collection=c
    for q in c.collection_objects: q.light_linking.link_state=mode
def lantern(en,coat=.16,size=.05):
    """his lantern: held clear of the coat; full strength on the world, a fraction on cloth inches from the flame, as a camera's exposure would hold it"""
    e=bpy.data.objects['LANTERN']; k=bpy.data.objects['KLIGHT']; hd=e.rotation_euler.z; k.data.energy=en; k.data.shadow_soft_size=size; w=[o for o in MAN() if o.name.split('.')[0] in('coat','belt','collar','scarf','Human')]; link_to(k,w,'EXCLUDE')
    q=bpy.data.lights.new('KL2','POINT'); q.energy=en*coat; q.color=k.data.color; q.shadow_soft_size=.12; o=bpy.data.objects.new('KL2',q); o.parent=e; o.location=k.location; bpy.context.scene.collection.objects.link(o); link_to(o,w,'INCLUDE')
def s_track():
    show(); green(0,1.); G.world('rain',0,1.0,1.0); G.lamps(lambda k:0.); x=-38.; y=float(G.track_y(x)); hd=math.atan2(float(G.track_y(x+.5)-G.track_y(x-.5)),1.); keeper((x,y),hd,'walk',1.35); lantern(27,.22); f=Vector((math.cos(hd),math.sin(hd),0)); r=Vector((f.y,-f.x,0)); p=Vector((x,y,float(G.ground(x,y)))); c=p-f*3.7+r*.35; c.z=float(G.ground(c.x,c.y))+.55; wetcoat(); RT[0]=p+Vector((0,0,1.3)); rim(p+f*2.6+r*2.2+Vector((0,0,3.4)),15,1.2,(.62,.78,1.)); rim(p+f*2.6-r*2.4+Vector((0,0,3.2)),11,1.2,(.62,.78,1.)); return dict(toe=.004,cam=(c,p+f*3+r*.15+Vector((0,.0,2.15)),25),ex=3.3,rain=1.,haze=120,sky='rain',rot=0)
def s_aisle():
    show('DEAD'); green(0,1.); G.world('rain',0,.60,1.0); G.lamps(lambda k:3.2 if k in(0,1,2) else 0.); keeper((-9.6,.35),0.,'walk',1.05,z=0.); lantern(13,.14); e=bpy.data.objects['LANTERN'].location; fill(e+Vector((.95,-.55,.0)),24,.18); fill((-13.6,1.2,2.3),16,.2); fill((-13.6,-1.2,2.3),16,.2); RT[0]=(-9.6,.35,1.4); rim((-6.6,2.0,3.3),60,.9,(1,.70,.42)); rim((-6.4,-1.6,3.2),45,.9,(.60,.76,1.)); return dict(toe=.006,cam=((-15.2,-.95,1.05),(-5.,.30,2.45),23),ex=2.9,haze=60,sky='rain',rot=0,inside=1)
def s_gallery():
    show('DEAD'); green(.15,.5); G.world('sunrise',SUNR,1.,.9); G.sun(0.,D(4.5),6.5,(1,.58,.28)); G.lamps(lambda k:.8); a=D(86); q=6.02; keeper((q*math.cos(a),q*math.sin(a)),D(-8),'idle',1.,z=G.GZ); bpy.data.objects['LANTERN'].location=(-.30,6.38,G.GZ+.004); lantern(9,.5); RT[0]=(q*math.cos(a),q*math.sin(a),G.GZ+1.4); link_to(rim((q*math.cos(a)+1.6,q*math.sin(a)-2.2,G.GZ+3.),130,.7,(1,.66,.38)),MAN(),'INCLUDE'); return dict(cam=((-5.15,4.02,6.95),(.9,5.55,7.0),25),ex=.75,haze=620,sky='sunrise',rot=SUNR,rays=1.,inside=1,sun=(1,0,math.tan(D(3.5))))
def s_doors():
    show('T_BLOOM','B_BLOOM','T_GREEN'); G.face(180); green(1.,.25); G.world('sunrise',SUNR,.42,.9); G.sun(0.,D(8.),11.,(1,.62,.32)); G.lamps(lambda k:.5); door('DE',1.62); keeper((19.75,-.05),0.,'walk',1.05); lantern(14,.25); return dict(cam=((14.75,-.34,2.25),(26,.06,.62),25),ex=.50,haze=900,sky='sunrise',rot=SUNR,rays=.8,inside=1,sun=(1,0,math.tan(D(3.5))))
def s_dusk():
    show('T_BLOOM','B_BLOOM','T_GREEN'); green(1.,.2); G.world('dusk',D(142.),.13,.36); G.lamps(lambda k:4.);
    for x in(-15,-11,-7,7,11,15): fill((x,0,4.2),2600,.6,(1,.40,.11))
    fill((0,0,4.2),3600,.8,(1,.40,.11)); fill((0,0,8.6),4600,.8,(1,.40,.11)); fill((16.5,0,2.4),700,.4,(1,.45,.15))
    door('DE',1.6); keeper((33.2,.0),math.pi,'walk',1.05); lantern(42,.35); RT[0]=(33.2,0,-1.8); [link_to(rim((29.5,s*1.8,2.0),380,1.5,(1,.55,.22)),MAN(),'INCLUDE') for s in(1,-1)]; area((18.6,0,4.2),(40,0,-3.),1700,7.,(1,.52,.20)); return dict(toe=.006,cam=((44.9,-.42,.15),(10.,.10,1.75),36),ex=1.15,haze=900,sky='dusk',rot=D(142))
S=dict(track=s_track,aisle=s_aisle,gallery=s_gallery,doors=s_doors,dusk=s_dusk)
def render(n,W,spp,only=None):
    t0=time.time(); bpy.ops.wm.open_mainfile(filepath=R+'/ghk.blend'); sc=bpy.context.scene; r=sc.render; r.engine='CYCLES'; r.resolution_x=W; r.resolution_y=W*16//9; r.film_transparent=False; c=sc.cycles; c.samples=spp; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=2; c.transmission_bounces=4; c.transparent_max_bounces=24; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4.; c.use_adaptive_sampling=False; c.seed=7; c.use_light_tree=True; sc.view_layers[0].use_pass_z=True
    f=r.image_settings; f.media_type='MULTI_LAYER_IMAGE'; f.file_format='OPEN_EXR_MULTILAYER'; f.color_depth='16'; f.exr_codec='DWAA'
    m=S[n](); p,l,ln=m.pop('cam'); cam=E.camera(tuple(p),tuple(l),ln); m.update(n=100,M=[list(q) for q in cam.matrix_world],lens=ln); t1=time.time(); r.filepath=f'{R}/st/{n}.exr'; bpy.ops.render.render(write_still=True); json.dump(m,open(f'{R}/st/{n}.json','w')); print('DONE',n,'setup',round(t1-t0),'render',round(time.time()-t1),flush=True)
if __name__=='__main__':
    for n in sys.argv[1].split(','):
        try: render(n,int(sys.argv[2]),int(sys.argv[3]))
        except Exception: import traceback; traceback.print_exc()
