"""mstage.py: the movement test in the real set. python3 mstage.py stage BEAT | render BEAT a:b:n W spp OUT"""
import bpy,math,sys,os,json,time
import numpy as np
from mathutils import Vector,Matrix
import ext as E,gh as G,keeper as K,look as L,door as d,up,move as M,pond as PO
D=math.radians; PRE=36; FPS=24; R=E.ROOT; P=K.P
def campath(b,t,H):
    k=int(round(t*FPS))+PRE; H=np.array(H); w=np.hanning(31); w/=w.sum(); h=np.stack([np.convolve(np.pad(H[:,i],15,'edge'),w,'valid') for i in range(3)],1)[min(k,len(H)-1)]; u=t/M.LEN[b]; n=[.012*math.sin(t*1.7+q)+.007*math.sin(t*3.1+q*2) for q in range(3)]
    if b=='walk':
        x,y=h[:2]; hd=math.atan2(float(G.track_y(x+1)-G.track_y(x-1)),2.); f=Vector((math.cos(hd),math.sin(hd),0)); l=Vector((-f.y,f.x,0)); p=Vector(h)-f*(3.7-.5*u)+l*(1.75+.2*u); p.z=float(G.ground(p.x,p.y))+1.18+.1*u; a=Vector(h)+f*.65-l*.55+Vector((0,0,-.02)); return p+Vector(n),a+Vector(n)*.6,31
    if b=='stair': a=D(-8+92*u); r=4.1; p=Vector((G.ST[0]+r*math.cos(a),G.ST[1]+r*math.sin(a),h[2]-.55)); return p+Vector(n),Vector(((h[0]+G.ST[0])/2*.4+h[0]*.6,(h[1]+G.ST[1])/2*.4+h[1]*.6,h[2]+.02)),36
    if b=='rope': a=M.Rope.az+D(35-3*u); r=6.32; return Vector((r*math.cos(a),r*math.sin(a),G.GZ+1.12))+Vector(n),Vector((M.Rope.r*math.cos(M.Rope.az),M.Rope.r*math.sin(M.Rope.az),G.GZ+1.10)),30
def stage(b):
    t=time.time(); bpy.ops.wm.open_mainfile(filepath=R+'/ghp.blend')
    for o in d.cast(): bpy.data.objects.remove(o)
    kill=['T_BLOOM','B_BLOOM','T_GREEN','B_GREEN','SPROUT','FAR']+(['VEG','POND']+(['LAND'] if b=='stair' else []) if b!='walk' else [])+(['DEAD'] if b=='rope' else [])
    for n in kill:
        for o in list(bpy.data.collections[n].objects): bpy.data.objects.remove(o)
    if b=='walk':
        for o in list(bpy.data.collections['VEG'].objects):
            x_,y_,_=o.matrix_world.translation
            if x_<-39 or (abs(y_)>17 and x_<4) or x_>4: bpy.data.objects.remove(o)
    if b!='walk':
        for o in list(bpy.data.objects):
            if o.type=='MESH' and any(m and 'glass' in m.name.lower() and 'antern' not in m.name for m in o.data.materials): bpy.data.objects.remove(o)
    sc=bpy.context.scene; NF=int(M.LEN[b]*FPS); sc.render.fps=FPS; sc.frame_start=1; sc.frame_end=PRE+NF+3
    with bpy.data.libraries.load(f'{R}/mv_{b}_man.blend') as (x,y): y.objects=list(x.objects)
    for o in y.objects: sc.collection.objects.link(o)
    H=json.load(open(f'{R}/mv_{b}.json')); up.coat(); sc.frame_set(PRE+30); c0=[Vector(H[PRE+NF//2][:3])]; L.RT[0]=c0[0]+Vector((0,0,.4)); q=c0[0]
    if b=='walk': L.green(0,.9); G.world('rain',0,2.4,1.); L.lantern(20,.22); G.lamps(lambda k:0.); [L.link_to(L.rim(q+Vector(v_),e_,1.6,(.66,.80,1.)),L.MAN(),'INCLUDE') for v_,e_ in(((3.5,-2.6,3.2),75),((2.5,3.0,3.),50),((-3.,1.5,3.2),30))]
    if b=='stair': G.world('rain',0,1.1,1.); L.lantern(16,.3); G.lamps(lambda k:3. if k<8 else 0); L.rim(q+Vector((-2.5,2.4,1.6)),150,1.2,(1,.72,.45)); L.rim(q+Vector((3.0,1.0,2.5)),70,1.6,(.66,.80,1.))
    if b=='rope':
        G.world('sunrise',L.SUNR,1.1,1.); G.sun(0.,D(6),5.,(1,.62,.32)); G.lamps(lambda k:0.); [bpy.data.objects.remove(o) for o in [bpy.data.objects['LANTERN'],*bpy.data.objects['LANTERN'].children]]
        r=M.Rope; p=Vector((r.r*math.cos(r.az),r.r*math.sin(r.az),0)); hd=r.az+math.pi/2; x=p+Vector((math.cos(hd),math.sin(hd),0))*M.Rope.FW; m=E.tex('M_rope','poly_wool_herringbone',.03,tint=(.62,.45,.26,1),val=1.1,rough=.95); c=E.coll('ROPE'); v=[];f=[]; n=260; S=12
        for i in range(n):
            z=-2.2+5.4*i/(n-1)
            for j in range(S): a=2*math.pi*j/S; rr=.0108+.0018*math.cos(3*(a-z*95.)); v.append((rr*math.cos(a),rr*math.sin(a),z))
        for i in range(n-1):
            for j in range(S): f.append((i*S+j,i*S+(j+1)%S,(i+1)*S+(j+1)%S,(i+1)*S+j))
        ro=E.me('rope',v,f,m,True,c); rb=type('q',(),{})()
        for f_ in range(1,PRE+NF+4): u=M.Rope.u(None,(f_-1-PRE)/FPS); ro.location=(x.x,x.y,G.GZ+1.612-.60*u); ro.keyframe_insert('location',frame=f_)
        L.rim(p+Vector((0,0,G.GZ+2.8))+Vector((math.cos(r.az-.5),math.sin(r.az-.5),0))*-1.4,60,.9,(.75,.84,1.))
    c=bpy.data.cameras.new('CAM'); o=bpy.data.objects.new('CAM',c); sc.collection.objects.link(o); sc.camera=o; c.sensor_width=36; o.rotation_mode='QUATERNION'
    for f in range(PRE-1,PRE+NF+3): p,a,ln=campath(b,(f-1-PRE)/FPS,H); o.location=p; o.rotation_quaternion=(a-p).to_track_quat('-Z','Y'); c.lens=ln; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f); c.keyframe_insert('lens',frame=f)
    bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=f'{R}/mvs_{b}.blend',compress=False); print('staged',b,round(time.time()-t))
def render(b,fr,W,spp,out):
    os.makedirs(out,exist_ok=True); fr=[k for k in fr if not os.path.exists(f'{out}/{k:04d}.json')]
    if not fr: print('ALL DONE'); return
    bpy.ops.wm.open_mainfile(filepath=f'{R}/mvs_{b}.blend'); d.setup(W,spp); sc=bpy.context.scene; c=sc.cycles; c.adaptive_min_samples=3; c.max_bounces=4; c.diffuse_bounces=2; c.denoising_prefilter='FAST'; sc.render.use_persistent_data=False
    for k in fr[:int(os.environ.get('NMAX','9999'))]:
        t1=time.time(); sc.frame_set(PRE+1+k); t=k/FPS
        if b=='walk': PO.set_water(t,.8)
        sc.render.filepath=f'{out}/tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(f'{out}/tmp.exr',f'{out}/{k:04d}.exr'); o=sc.camera; m=dict(n=k,M=[list(q) for q in o.matrix_world],lens=o.data.lens,sky='sunrise' if b=='rope' else 'rain',rot=L.SUNR if b=='rope' else 0,ex=dict(walk=2.0,stair=2.2,rope=.6)[b],haze=dict(walk=260,stair=200,rope=900)[b],inside=int(b!='walk')); json.dump(m,open(f'{out}/{k:04d}.json','w')); print('F',b,k,round(time.time()-t1),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='stage': stage(sys.argv[2])
    else: a=sys.argv[3]; render(sys.argv[2],[int(q) for q in a.split(',')] if ':' not in a else list(range(*[int(q) for q in a.split(':')])),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6])
