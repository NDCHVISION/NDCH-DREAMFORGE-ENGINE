import sys,time,math; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); import world as w, scenes as s, bpy
name,sz,S=sys.argv[1],sys.argv[2],int(sys.argv[3]); W,H=map(int,sz.split('x')); V=H>W; G=__import__('os').environ['GLB']; w.reset(); D=math.radians; t0=time.time(); ev=0; X=(1,0,0)
if name=='room':
    s.room(); h=w.Hero('idle',G); h.pose(.1,(0,0,0),0); h.e.location=(0,0,0)
    s.bend(h.arm,[('LeftUpLeg',(X,-80)),('LeftLeg',(X,66)),('LeftFoot',(X,14)),('RightUpLeg',(X,-84)),('RightLeg',(X,80)),('RightFoot',(X,2)),('10Spine',(X,16)),('10Spine1',(X,14)),('LeftArm',(X,-34)),('RightArm',(X,-38)),('LeftForeArm',(X,-42)),('RightForeArm',(X,-46)),('10Neck',(X,-16))])
    h.e.rotation_euler=(0,0,D(-90)); lo,hi=h.box(); h.e.location=(-.36-lo.x+.12,.78-(lo.y+hi.y)/2,-lo.z); print('SEAT',lo,hi)
    w.camera((-1.55,-.85,.30),(.22,.78,.60),52 if V else 54,W,H,2.3,2.8); ev=.7
if name=='street':
    z=s.street(); h=w.Hero('run',G).pose(.62,(.35,12,z(12)),D(180)); w.camera((-.55,7.9,z(8)+.95),(.25,20,z(20)+2.7),66 if V else 62,W,H,4.3,4); ev=.7
if name=='over':
    w.build('night'); a=D(35); w.Hero('sprint',G).pose(.02,(11.05*math.cos(a),w.C+11.05*math.sin(a),0),a+D(180)); w.camera((0,w.C-1,41),(0,w.C-.99,0),62,W,H); ev=.7
print('BUILD',round(time.time()-t0,1)); t=time.time(); w.render(f'out/{name}_{W}.png',W,H,S,ev); print('RENDER',round(time.time()-t,1))
if name=='room':
    a=h.arm; print('CHECK bed edge x=.13; hips',[round(v,2) for v in a.matrix_world@next(b for b in a.pose.bones if b.name.endswith('10Hips')).head]); 
    for n in('LeftLeg','RightLeg','LeftFoot','RightFoot'): print('CHECK',n,[round(v,2) for v in a.matrix_world@next(b for b in a.pose.bones if b.name.endswith('10'+n)).head])
