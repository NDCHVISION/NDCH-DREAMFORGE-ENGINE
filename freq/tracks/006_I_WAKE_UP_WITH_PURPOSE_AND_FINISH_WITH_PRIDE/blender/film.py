# FREQ 006 · the film. Every shot is a function of song time t (120 BPM, bar = 2 s).
import sys,os,math,time,json,numpy as np; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import bpy, world as w, scenes as sn
from mathutils import Vector as V, Quaternion, Matrix
D=math.radians; G=os.environ.get('GLB','/home/claude/machu/glb'); X=V((1,0,0)); C=w.C
S=lambda a,b,x:(lambda q:q*q*(3-2*q))(min(1,max(0,(x-a)/(b-a)))); mix=lambda a,b,q:a+(b-a)*q
DUR=dict(idle=8.333,box_idle=2.2,walk=1.2333,run=.7,sprint=.5333,stairs=.6); VEL=dict(run=4.3,sprint=5.25,walk=1.12)
class Cast:
    def __init__(s): s.h={}; s.cur=None; s.K=None
    def get(s,c):
        if c not in s.h:
            h=w.Hero(c,G); h.act=h.arm.animation_data.action; h.B={}
            for b in h.arm.pose.bones: h.B.setdefault(b.name.split('mixamorig10')[-1],b)
            s.h[c]=h
        for k,h in s.h.items():
            for o in h.ms: o.hide_render=(k!=c)
            h.arm.hide_viewport=(k!=c)
        return s.h[c]
    def pose(s,c,phase,pos,head):  # phase in cycles; root on the ground plane of the clip
        h=s.get(c); a=h.arm; a.animation_data.action=h.act; f=h.f0+(h.f1-h.f0)*(phase%1); [setattr(b,'matrix_basis',Matrix.Identity(4)) for b in a.pose.bones]; h.e.location=(0,0,0); h.e.rotation_euler=(0,0,0); w.sc.frame_set(int(f),subframe=f%1); a.animation_data.action=None
        h.e.rotation_euler=(0,0,head); h.e.location=(pos[0],pos[1],pos[2]-(.012 if c=='walk' else .003)); bpy.context.view_layer.update(); return h
CAST=None
def hd(h,b): return h.arm.matrix_world@h.B[b].head
def turn(h,b,q):  # world rotation about the bone head
    p=h.B[b]; M=h.arm.matrix_world@p.matrix; T=Matrix.Translation(M.translation); p.matrix=h.arm.matrix_world.inverted()@(T@q.to_matrix().to_4x4()@T.inverted()@M); bpy.context.view_layer.update()
def ax(h,b,deg,side=None):  # pitch about the hero's own left-right axis; negative = limb forward
    r=h.e.matrix_world.to_3x3()@X; turn(h,b,Quaternion(r.normalized(),D(deg)))
def leg(h,s,T,pitch=0.,flat=None):  # two-bone IK, knee forward
    fw=(h.e.matrix_world.to_3x3()@V((0,-1,0))).normalized(); H,K,A=hd(h,s+'UpLeg'),hd(h,s+'Leg'),hd(h,s+'Foot'); a,b=(K-H).length,(A-K).length; d=T-H; L=min(d.length,(a+b)*.998); u=d.normalized(); T=H+u*L
    ca=(a*a+L*L-b*b)/(2*a*L); p=(fw-u*fw.dot(u)).normalized(); K2=H+u*a*ca+p*a*math.sqrt(max(0,1-ca*ca)); q0=(h.arm.matrix_world@h.B[s+'Foot'].matrix).to_quaternion()
    turn(h,s+'UpLeg',(K-H).rotation_difference(K2-H)); A=hd(h,s+'Foot'); K=hd(h,s+'Leg'); turn(h,s+'Leg',(A-K).rotation_difference(T-K))
    if flat is not None:
        q1=(h.arm.matrix_world@h.B[s+'Foot'].matrix).to_quaternion(); r=(h.e.matrix_world.to_3x3()@X).normalized(); turn(h,s+'Foot',Quaternion(r,D(pitch))@(h.e.matrix_world.to_quaternion()@flat)@q1.inverted())
FLAT={}
def flat(h,s):
    if s not in FLAT:
        i=CAST.pose('idle',0,(0,0,0),0); FLAT['Left']=(i.arm.matrix_world@i.B['LeftFoot'].matrix).to_quaternion(); FLAT['Right']=(i.arm.matrix_world@i.B['RightFoot'].matrix).to_quaternion()
    return FLAT[s]
def sit(t,e,pos,head,lean=0.,nod=0.):  # e=1 seated .. 0 standing; ankles stay planted at pos
    h=CAST.pose('idle',t/8.333,(0,0,0),0); L=[('LeftUpLeg',-80*e),('LeftLeg',66*e),('LeftFoot',14*e),('RightUpLeg',-84*e),('RightLeg',80*e),('RightFoot',2*e)]; k=math.sin(math.pi*min(1,max(0,e))) if 0<e<1 else 0
    for b,d in L: ax(h,b,d)
    ax(h,'Spine',16*e+16*k+lean); ax(h,'Spine1',14*e+10*k+lean); ax(h,'LeftArm',-34*e-lean); ax(h,'RightArm',-38*e-lean); ax(h,'LeftForeArm',-42*e); ax(h,'RightForeArm',-46*e); ax(h,'Neck',-16*e-10*k+nod)
    h.e.rotation_euler=(0,0,head); bpy.context.view_layer.update(); m=(hd(h,'LeftFoot')+hd(h,'RightFoot'))/2; z=min(hd(h,'LeftToeBase').z,hd(h,'RightToeBase').z)-.022; h.e.location=(pos[0]-m.x,pos[1]-m.y,pos[2]-z); bpy.context.view_layer.update(); return h
def lap(s,R=11.05):  # up the -X straight, round the turn, down the +X straight
    L=math.pi*R
    if s<0: return V((-R,C+s,0)),D(180)
    if s<L: a=math.pi-s/R; return V((R*math.cos(a),C+R*math.sin(a),0)),a
    return V((R,C-(s-L),0)),0.
def fr(head): return V((math.sin(head),-math.cos(head),0)),V((-math.cos(head),-math.sin(head),0))  # forward, right
CAM=None
def cam(loc,tgt,fov,focus=None,f=5.6,roll=0.):
    global CAM
    if CAM is None: CAM=w.camera(loc,tgt,fov,W,H,1,f); CAM.data.dof.use_dof=True
    CAM.location=loc; q=(V(tgt)-V(loc)).to_track_quat('-Z','Y'); CAM.rotation_euler=q.to_euler(); CAM.rotation_euler.rotate_axis('Z',roll); c=CAM.data
    if H>W: c.sensor_fit='VERTICAL'; c.angle=D(fov)
    else: c.sensor_fit='VERTICAL'; c.angle=D(min(fov*.80,70))
    c.dof.focus_distance=focus or (V(tgt)-V(loc)).length; c.dof.aperture_fstop=f
def go(clip,t,s,rate=1.,lapR=11.05):  # run the lap at the clip's true ground speed
    p,h=lap(s,lapR); H_=CAST.pose(clip,t*rate/DUR[clip],p,h); f,r=fr(h); return p,f,r
def rel(p,f,r,a,b,u): return p+f*a+r*b+V((0,0,u))
SP=5.25*1.0667  # sprint played so a foot lands every eighth note
def run(t,t0,s0,clip='run'):
    if clip=='sprint': return go('sprint',t,s0+SP*(t-t0),1.0667)
    return go('run',t,s0+4.3*1.05*(t-t0),1.05)
# ---- shots
def A1(t,u): sit(t,1-S(1.7,3.4,t),(-.02+.0,.75,0),D(-90),0,14*(1-S(0,1.3,t))-4*S(1.2,3,t)); q=S(0,3,t); cam((-1.55+.10*q,-.85+.06*q,.30+.05*q),(.22-.04*q,.78,.60+.12*q),52)
def A1b(t,u): sit(t,1-S(1.7,3.4,t),(-.02,.75,0),D(-90),0,-4); cam((-1.75,.15-.12*u,.62+.35*u),(-.02,.78,1.10+.38*S(3,4.2,t)),40,f=4)
def walk(t,t0,y0,x=-.55): y=y0-1.0*(t-t0); CAST.pose('walk',t*.9/1.2333,(x,y,0),0); return y
def A2(t,u): y=walk(t,5.6,.85,-.50); cam((-1.62,max(-2.35,y-1.35-.5*u),.14),(-.50,y-.10,.26),48,f=4)
def A3(t,u): y=walk(t,8.0,.15); cam((-.10,2.35,1.62),(-.62,y-.8,1.0),50,f=5.6)
Z=lambda y:max(0,y)*.045
def st(t,t0,y0,x=.35,clip='run'):
    v=4.3*1.05 if clip=='run' else SP; y=y0+v*(t-t0); CAST.pose(clip,t*(1.05/.7 if clip=='run' else 2),(x,y,Z(y)),D(180)); return V((x,y,Z(y)))
def B1(t,u): p=st(t,10,10.5); cam((-1.1,30.2,Z(30.2)+.22),(mix(.35,-.2,u),min(p.y+1,29),Z(p.y)+.95),50,max(.8,30.2-p.y),4)
def B2(t,u): p=st(t,14,40,-.2); cam((-2.35,56-1.5*u,Z(56)+6.4),p+V((0,.8,.6)),54)
def B3(t,u): p=st(t,18,64); cam(p+V((-.85,-4.0,.95-.1*u)),p+V((-.1,8,2.4)),64,4.2,4)
def B4(t,u): p=st(t,22,88,.9); cam(p+V((-3.3,.5+.6*u,1.05)),p+V((0,.35,1.0)),46,3.4,4)
def B5(t,u): p=st(t,26,20,-.1); cam(p+V((.9,3.6+.3*u,.55)),p+V((0,0,1.08)),50,3.7,4)
def B6(t,u): p=st(t,30,100); cam(p+V((-.6,-3.6-1.5*u,.35+4.2*S(.2,1,u))),p+V((0,9,2.2+1.2*u)),62,5)
def C1(t,u):
    y=-117+4.5*(t-34); CAST.pose('run',t*1.05/.7,(2.2,y,0),D(180)); q=S(.15,1,u); cam((3.4-1.6*q,y-4.0-6*q,1.2+6.3*q),(2.0-1.2*q,y+mix(26,13,q),mix(2.6,1.2,q)),58,8,8)
def C2(t,u): run(t,42,-110); cam((3-2*u,C+52-7*u,24.5-2*u),(0,-45,2),60,60,11)
def C3(t,u): p,f,r=run(t,48,-30); cam(rel(p,f,r,1.9,.75-.2*u,1.55),rel(p,f,r,0,0,1.52),30,2.0,2.8)
def lapc(cl,s0,a,b,up,ta,tb,tu,fov,da=0,db=0,du=0,f=5.6):
    def g(t,u,t0): p,fw,r=run(t,t0,s0,cl); cam(rel(p,fw,r,a+da*u,b+db*u,up+du*u),rel(p,fw,r,ta,tb,tu),fov,None,f)
    return g
LL=math.pi*11.05
Dn=[lapc('run',LL+14,4.1,-.9,.36,0,0,1.10,56),lapc('run',LL+34,.6,3.4,1.0,.4,0,.98,46,da=-.5),lapc('run',LL+70,1.5,4.2,6.2,.3,0,.6,44,da=-2.5),lapc('run',-34,-3.6,.8,.5,6,0,1.5,58),
    lapc('run',LL-16,3.0,1.3,.18,.0,0,.55,50,f=4),lapc('run',12,2.4,-3.2,2.2,0,0,1.0,50,da=-1.2),lapc('run',LL+6,-3.4,-1.5,2.4,3.2,-.35,.9,54,du=-1.2),lapc('run',LL+22,2.9,.55,1.15,0,0,1.28,42,da=.6)]
AY=-6.5
def climb(t,t0,row0,rate=2.):  # stair drill: one half step (19 cm) per eighth note, one row a beat, every foot on its own tread
    n=(t-t0)*rate*2; CAST.get('stairs'); h0=2*row0
    fx=lambda k:w.R1+(k//2)*w.RUN+(.10 if k%2==0 else .45); fz=lambda k:w.Z1+(k//2+1)*w.RISE+(0 if k%2==0 else w.RISE/2)
    k0=math.floor(n); q=n-k0; e=S(0,1,q); gx=mix(fx(h0+k0),fx(h0+k0+1),q); gz=mix(fz(h0+k0),fz(h0+k0+1),q)
    h=CAST.pose('stairs',(n/2+PH)%1,(0,AY,0),D(90)); ax(h,'Spine',7); ax(h,'Neck',-7)
    hp=hd(h,'Hips'); T0=V((gx+.03,AY,gz+.905+.018*math.sin(2*math.pi*q))); h.e.location=h.e.location+(T0-hp); bpy.context.view_layer.update()
    for i,s in enumerate(('Left','Right')):
        k=math.floor((n-i)/2)*2+i; z=(n-i)/2-math.floor((n-i)/2); st_=.54; y=AY+(.09 if s=='Left' else -.09); a=V((fx(h0+k),y,fz(h0+k)+.115)); b=V((fx(h0+k+2),y,fz(h0+k+2)+.115))
        if z<st_: r=S(.5,1,z/st_); T=a+V((.02*r,0,.06*r)); pt=30*r
        else: m=(z-st_)/(1-st_); g=S(0,1,m); T=(a+V((.02,0,.06))).lerp(b,g); T.z+=.19*math.sin(math.pi*m)+.06*(1-m)*m*2; T.x-=.07*math.sin(math.pi*m); pt=mix(30,-3,S(0,.75,m))
        leg(h,s,T,pt,FLAT[s])
    return V((gx+.06,AY,gz))
PH=.19
def E1(t,u): p=climb(t,66,11); q=w.seat(26); cam((q[0]+.4,AY-1.5,q[1]+2.2),p+V((.2,0,1.0)),36,None,8)
def E2(t,u): p=climb(t,70,6); cam(p+V((-.5,-3.4+.4*u,1.55)),p+V((.2,0,.98)),46)
def E3(t,u): p=climb(t,74,4); cam(p+V((-2.7,.9,.55)),p+V((1.0,0,1.35)),54,2.9,4)
def E4(t,u): p=climb(t,78,6); cam(p+V((2.9,-1.0,3.0)),p+V((0,0,1.05)),46,None,4)
def F1(t,u): p,f,r=run(t,82,LL+4,'sprint'); cam(rel(V((11.05,C-34,0)),f,r,16,.4,.9),p+V((0,0,1.0)),mix(15,11,u),None,8)
def F2(t,u): CAST.pose('box_idle',t/2.0,(0,12,0),D(20)); a=D(-62+58*u); cam((3.2*math.sin(a+D(20)),12-3.2*math.cos(a+D(20)),1.05),(0,12,1.22),42,None,4)
def F3(t,u): p,f,r=run(t,90,-60,'sprint'); cam(rel(p,f,r,.9-1.2*u,3.6,.8),rel(p,f,r,.3,0,.95),44)
def F4(t,u): p,f,r=run(t,94,-14,'sprint'); cam(rel(p,f,r,-.6,.4,9.5+3*u),rel(p,f,r,1.2,0,0),46,None,8)
OV=None
def ov():
    r,z=w.seat(45); x,y=-(r+1.25),14.; q=V((798-x,-1148-y,0)).normalized(); return x,y,z,q,V((-q.y,q.x,0))
def G1(t,u): x,y,z,q,s=ov(); CAST.pose('idle',t/8.333,(x,y,z),math.atan2(q.y,q.x)+D(90)); p=V((x,y,z))-q*mix(3.1,2.2,S(0,1,u))+s*(-.62)+V((0,0,2.05)); cam(p,p+q*20+V((0,0,-1.0))+s*1.6,48,2.7,11)
def G2(t,u): x,y,z,q,s=ov(); CAST.pose('idle',t/8.333,(x,y,z),math.atan2(q.y,q.x)+D(90)); p=V((x,y,z)); cam(p-s*mix(2.5,2.1,u)+q*mix(.9,.4,u)+V((0,0,1.48)),p+V((0,0,1.60)),32,None,2.8)
def I1(t,u): p,f,r=run(t,130,LL+10); cam(rel(p,f,r,.8,-3.6,.75),rel(p,f,r,.2,0,1.0),48)
def I2(t,u): p,f,r=run(t,134,6); cam(rel(p,f,r,-3.4,1.2,.6),rel(p,f,r,3,0,1.3),56)
def I3(t,u): p,f,r=run(t,138,LL+30); cam(rel(p,f,r,3.2-.7*u,.7,.9),rel(p,f,r,0,0,1.25),42,None,4)
def J1(t,u):
    r1,z1=w.seat(3); r0,z0=w.seat(2); y=-20.; h=CAST.pose('idle',t/8.333,(0,0,0),D(-90)); 
    for b,d in(('Spine',20),('Spine1',16),('Neck',-4),('LeftArm',-44),('RightArm',-48),('LeftForeArm',-34),('RightForeArm',-30)): ax(h,b,d)
    hp=hd(h,'Hips'); h.e.location=V((r1+.16,y,z1+.115))-hp; bpy.context.view_layer.update()
    for s,dy,dx in(('Left',-.13,.40),('Right',.13,.50)): leg(h,s,V((r0+dx,y+dy,z0+.115)),0,FLAT[s])
    cam((r0-1.9+.35*u,y-1.5,z0+.75),(r1+.0,y,z1+.45),42,None,4)
Ks=[lapc('sprint',LL+6,4.0,-.7,.34,0,0,1.08,52),lapc('sprint',LL+22,.7,3.2,.9,.3,0,.98,46,da=-.8),lapc('sprint',LL-14,-3.4,.9,.45,6,0,1.6,58),lapc('sprint',LL+30,2.7,.5,1.35,0,0,1.42,34,da=.5,f=4),
    lapc('sprint',-20,3.6,-1.2,2.6,0,0,.9,50,da=-1.6),lapc('sprint',LL+26,2.9,1.4,.18,0,0,.80,52,f=4),lapc('sprint',LL+34,-3.6,-.9,1.5,5,-.3,1.1,56)]
def K8(t,u): y=2.8+SP*(161.75-t); CAST.pose('sprint',t*2,(11.0,y,0),0); cam((10.2,.55-1.3*S(.7,1,u),.34),(10.85,min(y,4.6),1.10),52,max(1.2,y-.55),4)
RING=None
def ring(r,on=True):
    global RING
    if RING is None:
        bpy.ops.mesh.primitive_torus_add(major_radius=1,minor_radius=.012,major_segments=160,minor_segments=6); RING=bpy.context.object; RING.data.materials.append(w.mat('ring',(1,.52,.12),.4,haze=False,emit=9))
    RING.hide_render=not on; RING.location=(11,-3.2,.03); RING.scale=(r,r,3)
def L1(t,u): y=2.0-1.05*(t-162); CAST.pose('walk',t*.94/1.2333,(11.0,y,0),0); cam((10.0,y-3.3,.55),(10.95,y,1.12),46,None,4)
def L2(t,u): ring(.3+(((t-166)%2)/2)**.8*3.0); CAST.pose('idle',t/8.333,(11,-3.2,0),0); a=D(-55+75*S(0,1,u)); cam((11+3.6*math.sin(a),-3.2-3.6*math.cos(a),1.0),(11,-3.2,1.10),44,None,4)
def L3(t,u): ring(.3+(((t-172)%2)/2)**.8*3.0); CAST.pose('idle',t/8.333,(11,-3.2,0),0); cam((10.35,-5.9-.5*u,.22+.15*u),(10.95,-3.2,1.30),50,None,5.6)
def M1(t,u): y=3+1.0*(t-178); CAST.pose('walk',t*.9/1.2333,(0,y,0),D(180)); cam((-.35,y-3.3+.4*u,1.05),(.0,y+8,1.45),mix(56,44,u),3.4,4)
def N1(t,u): sit(t-194.4,1,(-.02,.75,0),D(-90),0,14); q=1-S(188,194.2,t); cam((-1.55-.35*q,-.85-.6*q,.30-.14*q),(.22-.5*q,.78-.6*q,.60-.48*q),52)
SH=[]
def add(n,a,b,wd,fn,ev=0.,g='day'): SH.append(dict(n=n,a=a,b=b,w=wd,fn=fn,ev=ev,g=g))
add('A1',0,3,'room',A1,.7,'night'); add('A1b',3,5.6,'room',A1b,.8,'night'); add('A2',5.6,8,'room',A2,.8,'night'); add('A3',8,10,'room',A3,.9,'night')
for n,a,f in(('B1',10,B1),('B2',14,B2),('B3',18,B3),('B4',22,B4),('B5',26,B5),('B6',30,B6)): add(n,a,a+4,'street',f,.7,'night')
add('C1',34,42,'dawn',C1,.35); add('C2',42,48,'dawn',C2,.45); add('C3',48,50,'dawn',C3,.3)
for i,g in enumerate(Dn): add(f'D{i+1}',50+2*i,52+2*i,'dawn',(lambda g,t0:lambda t,u:g(t,u,t0))(g,50+2*i),.3)
for n,a,f in(('E1',66,E1),('E2',70,E2),('E3',74,E3),('E4',78,E4)): add(n,a,a+4,'dawn',f,.2)
for n,a,f in(('F1',82,F1),('F2',86,F2),('F3',90,F3),('F4',94,F4)): add(n,a,a+4,'noon',f,.0)
add('G1',98,106,'gold',G1); add('G2',106,114,'gold',G2,.15)
for n,a,f in(('I1',130,I1),('I2',134,I2),('I3',138,I3)): add(n,a,a+4,'gold',f,.1)
add('J1',142,146,'gold',J1,-.1)
for i,g in enumerate(Ks): add(f'K{i+1}',146+2*i,148+2*i,'night',(lambda g,t0:lambda t,u:g(t,u,t0))(g,146+2*i),.35,'night')
add('K8',160,162,'night',K8,.35,'night'); add('L1',162,166,'night',L1,.35,'night'); add('L2',166,172,'night',L2,.35,'night'); add('L3',172,178,'night',L3,.35,'night')
add('M1',178,188,'tunnel',M1,.4,'night'); add('N1',188,194.4,'room',N1,.7,'night')
MAIN=[b+s for s in('Left','Right') for b in()]
def blur(fn,t,u,du,dt,shut=.38):
    sc=w.sc; r=sc.render; r.use_motion_blur=True; r.motion_blur_shutter=shut; F=100
    st=[]
    for k in(-1,1):
        fn(t+k*dt*shut/2,min(1,max(0,u+k*du*shut/2))); h=CAST.h[next(c for c,x in CAST.h.items() if not x.ms[0].hide_render)]; B=[b for b in h.arm.pose.bones if '.' not in b.name and not any(q in b.name for q in('Thumb','Index','Middle','Ring','Pinky','_End'))]
        st.append(([b.matrix_basis.copy() for b in B],h.e.location.copy(),h.e.rotation_euler.copy(),CAM.location.copy(),CAM.rotation_euler.copy()))
    for k,(M,l,e,cl,ce) in zip((-1,1),st):
        f=F+k*shut/2
        for b,m in zip(B,M): b.matrix_basis=m; [b.keyframe_insert(p,frame=f) for p in(('location','rotation_quaternion') if b.name.endswith('Hips') else ('rotation_quaternion',))]
        h.e.location=l; h.e.rotation_euler=e; ce.make_compatible(st[0][4]); CAM.location=cl; CAM.rotation_euler=ce
        for o in(h.e,CAM): o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
    for o in(h.arm,h.e,CAM):
        for c in curves(o): 
            for p in c.keyframe_points: p.interpolation='LINEAR'
    sc.frame_set(F)
    def clear():
        for o in(h.arm,h.e,CAM):
            ac=o.animation_data.action if o.animation_data else None; o.animation_data and setattr(o.animation_data,'action',None)
            if ac: bpy.data.actions.remove(ac)
        r.use_motion_blur=False
    return clear
def curves(o):
    ac=o.animation_data.action
    if hasattr(ac,'fcurves'): return list(ac.fcurves)
    return [c for l in ac.layers for s_ in l.strips for b in s_.channelbags for c in b.fcurves]
if __name__=='__main__':
    # film.py <world> <WxH> <spp> <fps> <outdir> [shot,shot] [mid]
    wd,sz,spp,fps,out=sys.argv[1:6]; W,H=map(int,sz.split('x')); spp=int(spp); fps=float(fps); only=sys.argv[6].split(',') if len(sys.argv)>6 and sys.argv[6]!='-' else None; mid=len(sys.argv)>7
    os.makedirs(out,exist_ok=True); w.reset(); {'room':sn.room,'street':sn.street,'tunnel':sn.tunnel}.get(wd,lambda:w.build(wd))(); CAST=Cast(); flat(None,'Left'); w.sc.render.fps=24
    sh=[s for s in SH if s['w']==wd and (not only or s['n'] in only)]; t0=time.time(); n=0
    for s in sh:
        fs=[(s['a']+(s['b']-s['a'])*q,f"{s['n']}_{int(q*100)}") for q in map(float,sys.argv[7].split('+'))] if mid else [(k/fps,f'f_{k:05d}') for k in range(math.ceil(s['a']*fps-1e-6),math.ceil(s['b']*fps-1e-6))]
        far=[o for o in w.sc.objects if o.name.startswith(('garden_trees','city','windows','hill.','hill','parthenon','chapel','mtn','plain')) and not o.name.startswith('hills')]
        see=False
        for q in(0,.5,1):
            s['fn'](mix(s['a'],s['b']-1e-3,q),q); see|=(CAM.rotation_euler.to_quaternion()@V((0,0,-1))).y<.05
        for o in far: o.hide_render=not see
        for t,nm in fs:
            p=f'{out}/{nm}.png'
            if os.path.exists(p): continue
            if RING: RING.hide_render=True
            u=(t-s['a'])/(s['b']-s['a']); done=None
            if os.environ.get('BLUR'): done=blur(s['fn'],t,u,1/24/(s['b']-s['a']),1/24)
            else: s['fn'](t,u)
            w.render(p,W,H,spp,s['ev']); n+=1
            if done: done()
        print('SHOT',s['n'],n,round(time.time()-t0),flush=True)
